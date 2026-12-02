const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';
const outScreenshot = path.join(artifactDir, 'screenshot_gaveta_lancamento_aberta.png');

const port = 9335;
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
      console.error('Sem websocket');
      chromeProc.kill();
      process.exit(1);
    }

    const ws = new globalThis.WebSocket(page.webSocketDebuggerUrl);
    let idSeq = 1;
    const pending = new Map();

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.method === 'Runtime.consoleAPICalled') {
        const args = msg.params.args.map(a => a.value || a.description || JSON.stringify(a)).join(' ');
        console.log('[BROWSER CONSOLE]', msg.params.type, args);
      }
      if (msg.method === 'Runtime.exceptionThrown') {
        console.error('[BROWSER EXCEPTION]', msg.params.exceptionDetails.text, msg.params.exceptionDetails.exception ? msg.params.exceptionDetails.exception.description : '');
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
    await send('Runtime.enable');
    await send('Log.enable');

    console.log('Navegando para /lancamentos?mes=11&ano=2026...');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos?mes=11&ano=2026' });

    await wait(3000);

    // Testar se abrirGavetaEditarLancamentoDireto existe em window
    const checkFn = await send('Runtime.evaluate', {
      expression: `typeof window.abrirGavetaEditarLancamentoDireto`,
      returnByValue: true
    });
    console.log('typeof window.abrirGavetaEditarLancamentoDireto:', checkFn.result ? checkFn.result.value : checkFn);

    const checkTr = await send('Runtime.evaluate', {
      expression: `document.getElementById('linha-tr-2671') !== null`,
      returnByValue: true
    });
    console.log('linha-tr-2671 existe no DOM:', checkTr.result ? checkTr.result.value : checkTr);

    const evalCall = await send('Runtime.evaluate', {
      expression: `
        (() => {
          try {
            if (typeof abrirGavetaEditarLancamentoDireto === 'function') {
              abrirGavetaEditarLancamentoDireto(2671);
              return { sucesso: true, desc: document.getElementById('drawer-lanc-descricao').value };
            } else {
              return { sucesso: false, msg: 'funcao nao encontrada' };
            }
          } catch(e) {
            return { sucesso: false, erro: e.message, stack: e.stack };
          }
        })()
      `,
      returnByValue: true
    });
    console.log('Resultado da chamada:', JSON.stringify(evalCall.result ? evalCall.result.value : evalCall));

    await wait(1000);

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
