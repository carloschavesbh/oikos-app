const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';

const port = 9372;
const userDataDir = path.join(process.env.TEMP, 'chrome_cdp_cat_debug_' + Date.now());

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
      if (msg.method === 'Runtime.consoleAPICalled') {
        console.log('Console:', msg.params.type, msg.params.args.map(a => a.value || a.description).join(' '));
      }
      if (msg.method === 'Runtime.exceptionThrown') {
        console.error('Exception:', JSON.stringify(msg.params.exceptionDetails));
      }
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

    console.log('Navegando para /categorias...');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/categorias' });
    await wait(3000);

    const doc = await send('Runtime.evaluate', {
      expression: `({
        title: document.title,
        bodyBg: window.getComputedStyle(document.body).backgroundColor,
        mainHtmlLen: document.querySelector('main') ? document.querySelector('main').innerHTML.length : -1,
        painelDespesa: !!document.getElementById('painel-categorias-despesa'),
        painelDespesaDisplay: document.getElementById('painel-categorias-despesa') ? window.getComputedStyle(document.getElementById('painel-categorias-despesa')).display : 'n/a'
      })`,
      returnByValue: true
    });
    console.log('DOM info:', doc.result.value);

    const shot = await send('Page.captureScreenshot', { format: 'png' });
    const p = path.join(artifactDir, 'screenshot_seamless_canvas_categorias_1080p.png');
    fs.writeFileSync(p, Buffer.from(shot.result.data, 'base64'));
    console.log('Salvo:', p);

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

