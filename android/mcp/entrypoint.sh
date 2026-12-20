#!/bin/sh
set -eu

if [ "${1:-}" = check ]; then
  shift
  exec node --input-type=module - "$@" <<'JS'
import assert from "node:assert/strict";
import { setTimeout as sleep } from "node:timers/promises";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";

const client = new Client({ name: "homeprod-check", version: "1" });
const token = process.env.MOBILEMCP_AUTH;
const transport = new StreamableHTTPClientTransport(new URL("http://127.0.0.1:8000/mcp"), {
  requestInit: { headers: token ? { Authorization: "Bearer " + token } : {} }
});
const device = "emulator:5555";

async function call(name, args = { device }) {
  const result = await client.callTool({ name, arguments: args });
  assert(!result.isError, name + ": " + result.content[0]?.text);
  return result.content;
}

async function check() {
  const devices = await call("mobile_list_available_devices", {});
  assert(JSON.parse(devices[0].text).devices.some(d => d.id === device && d.state === "online"));
  if (process.argv.includes("--ready")) return;

  console.log(device, "online,", (await client.listTools()).tools.length, "tools");
  const control = process.argv.includes("--control");
  try {
    if (control) {
      await call("mobile_launch_app", { device, packageName: "com.android.settings" });
      await sleep(1500);
      const app = await call("mobile_get_foreground_app");
      assert.match(app[0].text, /com\.android\.settings/);
      console.log("Settings OK");
    }
    const ui = await call("mobile_list_elements_on_screen");
    assert.match(ui[0].text, /@e\d+/);
    const shot = await call("mobile_take_screenshot");
    assert(shot.some(c => c.type === "image" && c.data.length > 1000));
    console.log("UI + screenshot OK");
  } finally {
    if (control) await call("mobile_press_button", { device, button: "HOME" });
  }
}

try {
  await client.connect(transport);
  await check();
} finally {
  if (transport.sessionId) await transport.terminateSession();
  await client.close();
}
JS
fi

(
  while true; do
    if ! adb -s emulator:5555 get-state 2>/dev/null | grep -qx device; then
      timeout 10 adb connect emulator:5555 || true
    fi
    sleep 5
  done
) &
exec ./node_modules/.bin/mcp-server-mobile --listen 0.0.0.0:8000
