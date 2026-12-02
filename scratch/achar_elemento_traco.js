const { spawn } = require('child_process');
const http = require('http');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const port = 9376;
const userDataDir = path.join(process.env.TEMP, 'chrome_cdp_elem_' + Date.now());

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
    await send('Emulation.setDeviceMetricsOverride', {
      width: 1920,
      height: 1080,
      deviceScaleFactor: 1,
      mobile: false
    });

    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos' });
    await wait(2000);

    const res = await send('Runtime.evaluate', {
      expression: `
        (function() {
          // Elementos nas coordenadas do canto inferior esquerdo (x: 20, y: 1000 a 1050)
          const results = [];
          for (let y = 980; y <= 1060; y += 10) {
            const el = document.elementFromPoint(20, y);
            if (el) {
              results.push({
                y,
                tag: el.tagName,
                id: el.id,
                className: el.className,
                outer: el.outerHTML.slice(0, 150)
              });
            }
          }
          return results;
        })()
      `,
      returnByValue: true
    });

    console.log('Elementos no canto inferior esquerdo:');
    console.log(JSON.stringify(res.result.value, null, 2));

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

