"""Resolve each global task on the metrics overlay, without Docker socket access."""
from http.server import BaseHTTPRequestHandler,HTTPServer
import json,re,socket,urllib.request
ports={'physical':8091,'host-node':9100,'cadvisor':8080,'host-gpu':9835}
def tasks(name):
    service='observability_'+name
    try: addresses=socket.gethostbyname_ex('tasks.'+service)[2]
    except socket.gaierror:return {}
    result={}
    for address in addresses:
        try: parts=socket.gethostbyaddr(address)[0].split('.')
        except OSError: continue
        if len(parts)>2 and parts[0]==service:
            result[parts[1]]=address+':'+str(ports[name])
    return result
names={}
def targets(name):
    nodes=tasks('host-node')
    for node,addr in nodes.items():
        if node in names:continue
        try:
            with urllib.request.urlopen('http://'+addr+'/metrics',timeout=2) as response:
                text=response.read(2000000).decode()
            match=re.search(r'^node_uname_info\{[^}]*nodename="([^"]+)"',text,re.M)
            if match:names[node]=match.group(1)
        except OSError:pass
    return [{'targets':[addr],'labels':{'host':names[node],'instance':names[node]}} for node,addr in tasks(name).items() if names.get(node) in ('b760i','x570')]
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        name=self.path.lstrip('/')
        if name not in ports:return self.send_error(404)
        data=json.dumps(targets(name)).encode()
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
HTTPServer(('0.0.0.0',8090),Handler).serve_forever()
