const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';
const outScreenshot = path.join(artifactDir, 'screenshot_gaveta_lancamento_aberta.png');

const port = 9333;
const userDataDir = path.join(process.env.TEMP, 'chrome_cdp_profile_' + Date.now());

const chromeProc = spawn(chromePath, [
  '--headless=new',
  '--disable-gpu',
  '--no-first-run',
  '--no-default-browser-check',
  `--user-data-dir=${userDataDir}`,
  `--remote-debugging-port=${port}`,
  '--window-size=1366,860',
  'about:blank'
]);

function wait(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

function getJson(url) {
  return new Promise((resolve, reject) => {
    http.get(url, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try { resolve(JSON.parse(data)); } catch(e) { reject(e); }
      });
    }).on('error', reject);
  });
}

async function run() {
  await wait(1500);
  try {
    const list = await getJson(`http://127.0.0.1:${port}/json`);
    const page = list.find(t => t.type === 'page');
    if (!page || !page.webSocketDebuggerUrl) {
      console.error('Nao foi possivel obter webSocketDebuggerUrl');
      chromeProc.kill();
      process.exit(1);
    }

    const WebSocket = require('stream'); // Fallback or native WebSocket if available
    // Node v24 tem native WebSocket global!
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

    console.log('Navegando para /lancamentos?mes=11&ano=2026...');
    await send('Page.enable');
    await send('Runtime.enable');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos?mes=11&ano=2026' });

    await wait(2500);

    console.log('Chamando abrirGavetaEditarLancamentoDireto(2671)...');
    const evalRes = await send('Runtime.evaluate', {
      expression: `
        (() => {
          try {
            abrirGavetaEditarLancamentoDireto(2671);
            return { ok: true, drawerClass: document.getElementById('drawer-editar-lancamento').className };
          } catch(err) {
            return { ok: false, error: err.message, stack: err.stack };
          }
        })()
      `,
      returnByValue: true
    });

    console.log('Resultado avaliacao:', JSON.stringify(evalRes.result ? evalRes.result.value : evalRes));

    await wait(600);

    console.log('Capturando screenshot...');
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    if (shot && shot.result && shot.result.data) {
      fs.writeFileSync(outScreenshot, Buffer.from(shot.result.data, 'base64'));
      console.log('Screenshot salva com sucesso em:', outScreenshot);
    }

    ws.close();
  } catch(e) {
    console.error('Erro no fluxo CDP:', e);
  } finally {
    chromeProc.kill();
  }
}

run();

