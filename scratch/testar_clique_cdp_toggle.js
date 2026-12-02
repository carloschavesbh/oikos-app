const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';
const shotBaixado = path.join(artifactDir, 'screenshot_lancamentos_saldo_debito_imediato.png');

const port = 9346;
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
    await send('Runtime.enable');

    console.log('Navegando para /lancamentos?mes=11&ano=2026...');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos?mes=11&ano=2026' });
    await wait(2000);

    // Clicar no botão toggle status de uma despesa de novembro (Copasa 01/11, R$ 72,46 - id 18)
    // Vamos achar uma despesa pendente de novembro
    const evalFind = await send('Runtime.evaluate', {
      expression: `(() => {
        const btn = document.querySelector('tr[data-pago="0"] button[id^="btn-status-toggle-"]');
        if (btn) {
          return btn.id.replace('btn-status-toggle-', '');
        }
        return 'nenhum';
      })()`,
      returnByValue: true
    });

    const targetId = evalFind.result?.result?.value;
    console.log('ID alvo para teste de toggle:', targetId);

    if (targetId && targetId !== 'nenhum') {
      console.log('Executando clique no toggle status do id:', targetId);
      await send('Runtime.evaluate', {
        expression: `document.getElementById('btn-status-toggle-${targetId}').click()`,
        returnByValue: true
      });

      await wait(1500);

      const evalSaldo = await send('Runtime.evaluate', {
        expression: `document.getElementById('valor-saldo-atual-disponivel').innerText.trim()`,
        returnByValue: true
      });
      console.log('Novo saldo visível no card após clique:', evalSaldo.result?.result?.value);

      // Capturar screenshot com o saldo reduzido
      const shot = await send('Page.captureScreenshot', { format: 'png' });
      const b64 = shot.result ? shot.result.data : shot.data;
      fs.writeFileSync(shotBaixado, Buffer.from(b64, 'base64'));
      console.log('Screenshot salvo em:', shotBaixado);

      // Reverter o toggle para deixar o status original
      console.log('Revertendo clique no toggle status para restaurar estado...');
      await send('Runtime.evaluate', {
        expression: `document.getElementById('btn-status-toggle-${targetId}').click()`,
        returnByValue: true
      });
      await wait(1500);

      const evalSaldoRevert = await send('Runtime.evaluate', {
        expression: `document.getElementById('valor-saldo-atual-disponivel').innerText.trim()`,
        returnByValue: true
      });
      console.log('Saldo após reverter toggle:', evalSaldoRevert.result?.result?.value);
    }

    ws.close();
    chromeProc.kill();
    process.exit(0);
  } catch(e) {
    console.error('Erro:', e);
    chromeProc.kill();
    process.exit(1);
  }
}

run();
