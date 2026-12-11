"""Expose the health details from the host's OpenZFS 2.3+ CLI."""

import json
import os
import subprocess
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def enter_host():
    os.chroot("/host")
    os.chdir("/")
    os.setgroups([])
    os.setgid(65534)
    os.setuid(65534)


def render(status):
    metrics = defaultdict(list)

    def sample(name, value, **labels):
        label_set = ",".join(
            f'{key}={json.dumps(text, ensure_ascii=False)}'
            for key, text in labels.items()
        )
        metrics[f"homelab_zfs_{name}"].append(f"{{{label_set}}} {int(value)}")

    for pool, details in (status.get("pools") or {}).items():
        if "error_count" in details:
            sample("pool_data_errors", details["error_count"], pool=pool)

        for name, vdev in details.get("vdevs", {}).items():
            if name == pool:
                continue
            labels = {"pool": pool, "vdev": name}
            if "state" in vdev:
                sample("vdev_state", 1, state=vdev["state"], **labels)
            for kind in ("read", "write", "checksum"):
                key = f"{kind}_errors"
                if key in vdev:
                    sample("vdev_errors", vdev[key], kind=kind, **labels)

        scan = details.get("scan_stats") or {}
        if scan.get("function") in {"SCRUB", "RESILVER", "ERRORSCRUB"}:
            labels = {"pool": pool, "scan": scan["function"]}
            state = scan.get("state", "UNKNOWN")
            if state == "SCANNING" and int(scan.get("scrub_pause", 0)):
                state = "PAUSED"
            sample("scan_state", 1, state=state, **labels)
            if "errors" in scan:
                sample("scan_errors", scan["errors"], **labels)
            if state == "FINISHED" and int(scan.get("end_time", 0)) > 0:
                sample("scan_end_timestamp_seconds", scan["end_time"], **labels)

    return "".join(
        f"# TYPE {name} gauge\n" + "".join(f"{name}{sample}\n" for sample in samples)
        for name, samples in metrics.items()
    )


class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return

        try:
            result = subprocess.run(
                [ZPOOL, "status", "-j", "--json-int", "--json-flat-vdevs"],
                check=True,
                capture_output=True,
                timeout=8,
                env={"LC_ALL": "C"},
                preexec_fn=enter_host,
            )
            body = render(json.loads(result.stdout)).encode()
        except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
            self.log_error("%s", error)
            self.send_error(503, "zpool status failed")
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ZPOOL = next(
        (path for path in ("/usr/sbin/zpool", "/sbin/zpool", "/usr/local/sbin/zpool",
                           "/usr/bin/zpool", "/usr/local/bin/zpool")
         if Path("/host" + path).is_file()),
        None,
    )
    if ZPOOL is None:
        raise SystemExit("zpool was not found on the host")
    HTTPServer(("0.0.0.0", 9135), MetricsHandler).serve_forever()
