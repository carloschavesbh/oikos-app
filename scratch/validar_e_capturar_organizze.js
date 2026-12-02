const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';

const shotCentralizado = path.join(artifactDir, 'screenshot_lancamentos_organizze_centralizado.png');
const shotDropdownOrdem = path.join(artifactDir, 'screenshot_lancamentos_dropdown_ordem.png');
const shotGavetaDetalhes = path.join(artifactDir, 'screenshot_lancamentos_gaveta_detalhes.png');
const shotToggleStatus = path.join(artifactDir, 'screenshot_lancamentos_toggle_status.png');

const port = 9338;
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

    console.log('1. Navegando para /lancamentos?mes=11&ano=2026...');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos?mes=11&ano=2026' });
    await wait(3000);

    // Captura 1: Layout Centralizado com Cabeçalho e Chips
    console.log('Capturando Layout Centralizado...');
    let shot = await send('Page.captureScreenshot', { format: 'png' });
    if (shot && shot.result && shot.result.data) {
      fs.writeFileSync(shotCentralizado, Buffer.from(shot.result.data, 'base64'));
      console.log('Salvo:', shotCentralizado);
    }

    // Captura 2: Abrir Dropdown de Ordenação ⇅
    console.log('Abrindo Dropdown de Ordenacao...');
    await send('Runtime.evaluate', {
      expression: `toggleDropdownTopo('dropdown-ordem');`
    });
    await wait(500);
    shot = await send('Page.captureScreenshot', { format: 'png' });
    if (shot && shot.result && shot.result.data) {
      fs.writeFileSync(shotDropdownOrdem, Buffer.from(shot.result.data, 'base64'));
      console.log('Salvo:', shotDropdownOrdem);
    }
    await send('Runtime.evaluate', {
      expression: `fecharDropdownTopo('dropdown-ordem');`
    });

    // Captura 3: Testar Toggle de Status na linha 2671 (WellHub Fernanda)
    console.log('Testando Toggle de Status...');
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const btn = document.getElementById('btn-status-toggle-2671');
          if (btn) btn.click();
        })()
      `
    });
    await wait(1000);
    shot = await send('Page.captureScreenshot', { format: 'png' });
    if (shot && shot.result && shot.result.data) {
      fs.writeFileSync(shotToggleStatus, Buffer.from(shot.result.data, 'base64'));
      console.log('Salvo:', shotToggleStatus);
    }

    // Captura 4: Abrir Gaveta Lateral (Drawer) de Detalhes na linha 2671
    console.log('Abrindo Gaveta Lateral de Detalhes...');
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          abrirGavetaEditarLancamentoDireto(2671);
        })()
      `
    });
    await wait(1000);
    shot = await send('Page.captureScreenshot', { format: 'png' });
    if (shot && shot.result && shot.result.data) {
      fs.writeFileSync(shotGavetaDetalhes, Buffer.from(shot.result.data, 'base64'));
      console.log('Salvo:', shotGavetaDetalhes);
    }

    ws.close();
    console.log('Todas as validacoes e capturas concluidas com sucesso!');
  } catch(e) {
    console.error('Erro na validacao:', e);
  } finally {
    chromeProc.kill();
  }
}

run();

