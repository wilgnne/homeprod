import { spawn } from 'node:child_process'
import { createInterface } from 'node:readline'

if (!process.env.PENPOT_ACCESS_TOKEN) throw new Error('Falta PENPOT_ACCESS_TOKEN')
const child = spawn('docker', ['exec', '-i', '-e', 'PENPOT_ACCESS_TOKEN',
  'penpot-penpot-rest-mcp-1', 'node', 'dist/index.js'], { stdio: ['pipe', 'pipe', 'ignore'] })
process.exitCode = 1
const timer = setTimeout(() => child.kill(), 30000)
child.on('close', () => clearTimeout(timer))
function send(id, method, params = {}) {
  child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n')
}
send(1, 'initialize', { protocolVersion: '2025-03-26', capabilities: {},
  clientInfo: { name: 'homeprod-check', version: '1' } })
for await (const line of createInterface({ input: child.stdout })) {
  let message
  try { message = JSON.parse(line) } catch { break }
  const { id, result } = message
  if (id === 1 && result?.serverInfo) {
    console.log('initialize OK')
    send(undefined, 'notifications/initialized')
    send(2, 'tools/list')
  } else if (id === 2 && result?.tools?.some(t => t.name === 'list_teams')) {
    console.log('tools/list OK')
    send(3, 'tools/call', { name: 'list_teams', arguments: {} })
  } else {
    if (id === 3 && !result?.isError && /^Found \d+ teams/.test(result?.content?.[0]?.text)) {
      console.log('list_teams OK')
      process.exitCode = 0
    }
    break
  }
}
child.stdin.end()
