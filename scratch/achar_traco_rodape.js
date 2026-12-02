const { spawn } = require('child_process');
const http = require('http');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const port = 9382;
const userDataDir = path.join(process.env.TEMP, 'chrome_cdp_traco_' + Date.now());

const chromeProc = spawn(chromePath, [
  '--headless=new',
  '--disable-gpu',
  '--no-first-run',
  '--no-default-browser-check',
  `--user-data-dir=${userDataDir}`,
  `--remote-debugging-port=${port}`,
  '--window-size=1920,1080',
  'about:blank'
]);

function wait(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

function getJson(url) {
  return new Promise((resolve, reject) => {
    http.get(url, res => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try {
          resolve(JSON.parse(data));
        } catch (e) {
          reject(e);
        }
      });
    }).on('error', reject);
  });
}

async function run() {
  await wait(1800);
  try {
    const list = await getJson(`http://127.0.0.1:${port}/json`);
    const page = list.find(t => t.type === 'page');
    const ws = new globalThis.WebSocket(page.webSocketDebuggerUrl);
    let idSeq = 1;
    const pending = new Map();

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.id && pending.has(msg.id)) {
        pending.get(msg.id)(msg);
        pending.delete(msg.id);
      }
    };

    await new Promise(r => ws.onopen = r);

    function send(method, params = {}) {
      return new Promise(resolve => {
        const id = idSeq++;
        pending.set(id, resolve);
        ws.send(JSON.stringify({ id, method, params }));
      });
    }

    await send('Page.enable');
    await send('DOM.enable');
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride', {
      width: 1920,
      height: 1080,
      deviceScaleFactor: 1,
      mobile: false
    });

    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos' });
    await wait(2200);

    const res = await send('Runtime.evaluate', {
      expression: `
        (() => {
          // Procurar qualquer elemento visivel com x < 64 e y > 800
          const all = Array.from(document.querySelectorAll('*'));
          const matches = [];
          for (const el of all) {
            const r = el.getBoundingClientRect();
            if (r.width > 0 && r.height > 0 && r.left < 64 && r.top > 800) {
              const cs = window.getComputedStyle(el);
              matches.push({
                tag: el.tagName,
                id: el.id,
                cls: el.className,
                rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.w), h: Math.round(r.h) },
                bg: cs.backgroundColor,
                border: cs.border,
                color: cs.color,
                outer: el.outerHTML.slice(0, 100)
              });
            }
          }
          return matches;
        })()
      `,
      returnByValue: true
    });

    console.log('Elementos encontrados no rodape:', JSON.stringify(res.result.result.value, null, 2));

    ws.close();
    chromeProc.kill();
    process.exit(0);

  } catch (err) {
    console.error(err);
    chromeProc.kill();
    process.exit(1);
  }
}

run();

