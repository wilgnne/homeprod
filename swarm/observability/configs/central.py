"""Fixed targets only. The global network collector has no access to Docker."""
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.client import HTTPSConnection
import json
from pathlib import Path
import socket
import sys
import time
from urllib.request import urlopen

hosts = {'b760i': 'enp3s0', 'x570': 'enp4s0'}
paths = {'grafana': '/api/health', 'litellm': '/health/liveliness', 'basalt': '/health'}


def network():
    device = hosts[socket.gethostname()]
    root = Path('/host/sys/class/net') / device
    for group in ('bytes', 'errors', 'dropped'):
        metric = f'physical_{group}_total'
        yield f'# TYPE {metric} counter'
        for direction in ('rx', 'tx'):
            value = int((root / 'statistics' / f'{direction}_{group}').read_text())
            yield f'{metric}{{device="{device}",direction="{direction}"}} {value}'


def probe(app):
    start = time.monotonic()
    conn = HTTPSConnection(app + '.lab.wilgnne.dev', timeout=4)
    status = 0
    try:
        conn.request('GET', paths[app])
        response = conn.getresponse()
        response.read(65536)
        status = response.status
    except Exception as exc:
        print(app, type(exc).__name__, flush=True)
    finally:
        conn.close()
    return app, status, time.monotonic() - start


def checks():
    with ThreadPoolExecutor(max_workers=3) as pool:
        for app, status, elapsed in pool.map(probe, paths):
            yield f'central_https_success{{app="{app}"}} {int(status == 200)}'
            yield f'central_https_status{{app="{app}"}} {status}'
            yield f'central_https_duration_seconds{{app="{app}"}} {elapsed}'


def engine(path):
    with urlopen('http://docker-read:8081/v1.47/' + path, timeout=3) as response:
        return json.load(response)


def swarm():
    for node in engine('nodes'):
        host = node['Description']['Hostname']
        if host in hosts:
            ready = node['Status']['State'] == 'ready'
            active = node['Spec']['Availability'] == 'active'
            yield f'central_node_ready{{host="{host}"}} {int(ready)}'
            yield f'central_node_active{{host="{host}"}} {int(active)}'
    for service in engine('services?status=true'):
        name = service['Spec']['Name']
        if name.startswith(('basalt_', 'litellm_', 'observability_')):
            status = service['ServiceStatus']
            for state in ('Running', 'Desired'):
                yield f'central_tasks_{state.lower()}{{service_name="{name}"}} {status[state+"Tasks"]}'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in routes:
            return self.send_error(404)
        body = ('\n'.join(routes[self.path]()) + '\n').encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain; version=0.0.4')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    routes = {'/metrics': network} if sys.argv[1] == 'physical' else {'/https': checks, '/swarm': swarm}
    ThreadingHTTPServer(('0.0.0.0', 8091), Handler).serve_forever()
