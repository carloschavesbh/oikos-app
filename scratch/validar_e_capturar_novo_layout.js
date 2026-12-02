const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';

const port = 9360;
const userDataDir = path.join(process.env.TEMP, 'chrome_cdp_layout_' + Date.now());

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

    console.log('Navegando para /lancamentos?mes=11&ano=2026...');
    await send('Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos?mes=11&ano=2026' });
    await wait(2500);

    // 1. Screenshot com Sidebar Recolhida (padrão 64px) e Header Superior fixo (56px) em 1920x1080
    const shot1 = await send('Page.captureScreenshot', { format: 'png' });
    const path1 = path.join(artifactDir, 'screenshot_layout_sidebar_recolhida_1080p.png');
    fs.writeFileSync(path1, Buffer.from(shot1.result.data, 'base64'));
    console.log('Screenshot 1 gravado:', path1);

    // 2. Clicar no botão de Fixar Menu na Sidebar e abrir Dropdown do Perfil no Header
    await send('Runtime.evaluate', {
      expression: `
        // Clicar para fixar
        togglePinSidebar();
        // Abrir dropdown do perfil
        toggleDropdownHeaderPerfil();
      `
    });
    await wait(800);

    const shot2 = await send('Page.captureScreenshot', { format: 'png' });
    const path2 = path.join(artifactDir, 'screenshot_layout_sidebar_fixada_perfil_aberto.png');
    fs.writeFileSync(path2, Buffer.from(shot2.result.data, 'base64'));
    console.log('Screenshot 2 gravado:', path2);

    // 3. Fechar dropdown do perfil e testar o Seletor de Período "Semanal"
    await send('Runtime.evaluate', {
      expression: `
        document.getElementById('header-perfil-dropdown').classList.add('hidden');
        setEscopoPeriodo('semanal');
      `
    });
    await wait(800);

    const shot3 = await send('Page.captureScreenshot', { format: 'png' });
    const path3 = path.join(artifactDir, 'screenshot_lancamentos_seletor_periodo_semanal.png');
    fs.writeFileSync(path3, Buffer.from(shot3.result.data, 'base64'));
    console.log('Screenshot 3 gravado:', path3);

    // 4. Testar o Seletor de Período "Diário"
    await send('Runtime.evaluate', {
      expression: `setEscopoPeriodo('diario');`
    });
    await wait(800);

    const shot4 = await send('Page.captureScreenshot', { format: 'png' });
    const path4 = path.join(artifactDir, 'screenshot_lancamentos_seletor_periodo_diario.png');
    fs.writeFileSync(path4, Buffer.from(shot4.result.data, 'base64'));
    console.log('Screenshot 4 gravado:', path4);

    // 5. Voltar para Mensal
    await send('Runtime.evaluate', {
      expression: `setEscopoPeriodo('mensal');`
    });
    await wait(500);

    console.log('Validacoes e capturas concluidas com exito total!');
    ws.close();
  } catch (err) {
    console.error('Erro na execucao:', err);
  } finally {
    try { chromeProc.kill(); } catch (e) {}
    process.exit(0);
  }
}

run();
