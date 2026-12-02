const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';
const port = 9386;
const userDataDir = path.join(process.env.TEMP, 'chrome_cdp_abast_' + Date.now());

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

    console.log('Navegando para /lancamentos?mes=11&ano=2026 (Dark Mode)...');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos?mes=11&ano=2026' });
    await wait(2200);

    await send('Runtime.evaluate', {
      expression: `
        document.documentElement.classList.add('dark');
        localStorage.setItem('oikos-theme', 'dark');
      `
    });
    await wait(600);

    const shot1 = await send('Page.captureScreenshot', { format: 'png' });
    const p1 = path.join(artifactDir, 'screenshot_lancamentos_abastecimentos_padronizados_dark.png');
    fs.writeFileSync(p1, Buffer.from(shot1.result.data, 'base64'));
    console.log('Salvo Dark:', p1);

    // Zoom específico nas primeiras 6 linhas da tabela de Novembro 2026
    const resZoom = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const tab = document.getElementById('tabela-transacoes');
          if (!tab) return null;
          const r = tab.getBoundingClientRect();
          return {
            x: Math.round(r.x),
            y: Math.round(r.y),
            width: Math.round(r.width),
            height: Math.min(450, Math.round(r.height))
          };
        })()
      `,
      returnByValue: true
    });

    if (resZoom.result && resZoom.result.value) {
      const clip = resZoom.result.value;
      const shotZoom = await send('Page.captureScreenshot', { format: 'png', clip });
      const pZoom = path.join(artifactDir, 'screenshot_tabela_abastecimento_02nov_zoom.png');
      fs.writeFileSync(pZoom, Buffer.from(shotZoom.result.data, 'base64'));
      console.log('Salvo Zoom:', pZoom);
    }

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

