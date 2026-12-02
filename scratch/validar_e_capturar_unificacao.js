const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';

const port = 9374;
const userDataDir = path.join(process.env.TEMP, 'chrome_cdp_unif_' + Date.now());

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
    if (!page || !page.webSocketDebuggerUrl) {
      console.error('Nao foi possivel encontrar pagina Chrome CDP');
      process.exit(1);
    }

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

    // 1. Lançamentos no Modo Escuro (Dark Mode)
    console.log('Navegando para /lancamentos em Dark Mode...');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos' });
    await wait(2200);

    await send('Runtime.evaluate', {
      expression: `
        document.documentElement.classList.add('dark');
        localStorage.setItem('oikos-theme', 'dark');
      `
    });
    await wait(600);

    const shotDark = await send('Page.captureScreenshot', { format: 'png' });
    const pathDark = path.join(artifactDir, 'screenshot_unificacao_canvas_dark_lancamentos.png');
    fs.writeFileSync(pathDark, Buffer.from(shotDark.result.data, 'base64'));
    console.log('Salvo Dark:', pathDark);

    // 2. Lançamentos no Modo Claro (Light Mode)
    console.log('Alternando para Light Mode...');
    await send('Runtime.evaluate', {
      expression: `
        document.documentElement.classList.remove('dark');
        localStorage.setItem('oikos-theme', 'light');
      `
    });
    await wait(600);

    const shotLight = await send('Page.captureScreenshot', { format: 'png' });
    const pathLight = path.join(artifactDir, 'screenshot_unificacao_canvas_light_lancamentos.png');
    fs.writeFileSync(pathLight, Buffer.from(shotLight.result.data, 'base64'));
    console.log('Salvo Light:', pathLight);

    console.log('Capturas concluidas com sucesso!');
    ws.close();
    chromeProc.kill();
    process.exit(0);

  } catch (err) {
    console.error('Erro na captura:', err);
    chromeProc.kill();
    process.exit(1);
  }
}

run();

