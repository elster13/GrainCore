// Print a local HTML file to PDF via Edge headless + CDP (no Office dependency).
// Usage: node cdp_print.js <input.html> <output.pdf>
const { spawn } = require('child_process');
const { pathToFileURL } = require('url');
const fs = require('fs');
const path = require('path');

const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const PORT = 9333;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForTarget(timeoutMs = 20000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const list = await res.json();
      const page = list.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (page) return page;
    } catch (e) {
      /* not ready yet */
    }
    await sleep(300);
  }
  throw new Error('CDP target not available');
}

class CDP {
  constructor(ws) {
    this.ws = ws;
    this.id = 0;
    this.pending = new Map();
    this.events = new Map();
    ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result);
      } else if (msg.method && this.events.has(msg.method)) {
        this.events.get(msg.method).forEach((fn) => fn(msg.params));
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
      const list = this.events.get(method) || [];
      const fn = (p) => {
        const arr = this.events.get(method) || [];
        this.events.set(method, arr.filter((x) => x !== fn));
        resolve(p);
      };
      list.push(fn);
      this.events.set(method, list);
      setTimeout(() => reject(new Error(`event ${method} timeout`)), timeoutMs);
    });
  }
}

async function main() {
  const [input, output] = process.argv.slice(2);
  if (!input || !output) throw new Error('usage: node cdp_print.js <in.html> <out.pdf>');

  const profile = path.join(path.dirname(output), '.edge-profile');
  fs.mkdirSync(profile, { recursive: true });

  const child = spawn(EDGE, [
    '--headless=new',
    '--disable-gpu',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    '--hide-scrollbars',
    `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${profile}`,
    'about:blank',
  ], { stdio: 'ignore', windowsHide: true });

  try {
    const target = await waitForTarget();
    const ws = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((res, rej) => {
      ws.addEventListener('open', res);
      ws.addEventListener('error', rej);
    });
    const cdp = new CDP(ws);
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');

    const url = pathToFileURL(input).href;
    const loaded = cdp.once('Page.loadEventFired', 30000);
    await cdp.send('Page.navigate', { url });
    await loaded;
    await sleep(1200); // let webfonts/images settle

    const footer = '<div style="width:100%;font-size:8pt;font-family:SimSun,serif;color:#6E7B75;'
      + 'padding:0 18mm;display:flex;justify-content:space-between;">'
      + '<span>粮芯智酿 GrainCore · 技术方案 V1.0</span>'
      + '<span>第 <span class="pageNumber"></span> / <span class="totalPages"></span> 页</span></div>';

    const pdf = await cdp.send('Page.printToPDF', {
      printBackground: true,
      scale: 1,
      paperWidth: 8.27,
      paperHeight: 11.69,
      marginTop: 0.75,
      marginBottom: 0.75,
      marginLeft: 0.71,
      marginRight: 0.71,
      displayHeaderFooter: true,
      headerTemplate: '<div></div>',
      footerTemplate: footer,
      preferCSSPageSize: false,
    });

    fs.writeFileSync(output, Buffer.from(pdf.data, 'base64'));
    console.log('pdf written:', output, fs.statSync(output).size, 'bytes');
    ws.close();
  } finally {
    try { child.kill(); } catch (e) { /* ignore */ }
  }
}

main().catch((e) => {
  console.error('FAILED:', e.message);
  process.exit(1);
});
