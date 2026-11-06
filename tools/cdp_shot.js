// Screenshot a slice of a local HTML page (print media) via Edge headless + CDP.
// Usage: node cdp_shot.js <in.html> <out.png> <yOffsetPx> <heightPx>
const { spawn } = require('child_process');
const { pathToFileURL } = require('url');
const fs = require('fs');
const path = require('path');

const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const PORT = 9334;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForTarget(timeoutMs = 20000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const list = await res.json();
      const page = list.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (page) return page;
    } catch (e) { /* retry */ }
    await sleep(300);
  }
  throw new Error('CDP target not available');
}

class CDP {
  constructor(ws) {
    this.ws = ws; this.id = 0; this.pending = new Map(); this.events = new Map();
    ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result);
      } else if (msg.method && this.events.has(msg.method)) {
        msg.params !== undefined && this.events.get(msg.method).forEach((fn) => fn(msg.params));
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  once(method, timeoutMs = 30000) {
    return new Promise((resolve, reject) => {
      const fn = (p) => {
        this.events.set(method, (this.events.get(method) || []).filter((x) => x !== fn));
        resolve(p);
      };
      this.events.set(method, [...(this.events.get(method) || []), fn]);
      setTimeout(() => reject(new Error(`event ${method} timeout`)), timeoutMs);
    });
  }
}

async function main() {
  const [input, output, yStr, hStr] = process.argv.slice(2);
  const y = Number(yStr || 0), h = Number(hStr || 1123);
  const profile = path.join(path.dirname(output), '.edge-shot');
  fs.mkdirSync(profile, { recursive: true });
  const child = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
    `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, 'about:blank'],
    { stdio: 'ignore', windowsHide: true });
  try {
    const target = await waitForTarget();
    const ws = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((res, rej) => { ws.addEventListener('open', res); ws.addEventListener('error', rej); });
    const cdp = new CDP(ws);
    await cdp.send('Page.enable');
    await cdp.send('Emulation.setEmulatedMedia', { media: 'print' });
    await cdp.send('Emulation.setDeviceMetricsOverride',
      { width: 658, height: 933, deviceScaleFactor: 2, mobile: false });
    const loaded = cdp.once('Page.loadEventFired', 30000);
    await cdp.send('Page.navigate', { url: pathToFileURL(input).href });
    await loaded;
    await sleep(1000);
    const metrics = await cdp.send('Page.getLayoutMetrics');
    const total = Math.ceil(metrics.cssContentSize.height);
    const shot = await cdp.send('Page.captureScreenshot', {
      format: 'png', captureBeyondViewport: true,
      clip: { x: 0, y: Math.min(y, Math.max(0, total - 1)), width: 658, height: h, scale: 1 },
    });
    fs.writeFileSync(output, Buffer.from(shot.data, 'base64'));
    console.log('shot:', output, 'pageHeightPx=', total);
    ws.close();
  } finally {
    try { child.kill(); } catch (e) { /* ignore */ }
  }
}

main().catch((e) => { console.error('FAILED:', e.message); process.exit(1); });
