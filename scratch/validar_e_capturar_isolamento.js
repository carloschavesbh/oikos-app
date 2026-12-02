const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';

const shotPadrao = path.join(artifactDir, 'screenshot_lancamentos_nov2026_isolado.png');
const shotAtrasadas = path.join(artifactDir, 'screenshot_lancamentos_nov2026_filtro_atrasadas.png');

const port = 9345;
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
    await wait(2000);

    // Avaliação no modo normal de Novembro
    const resEval1 = await send('Runtime.evaluate', {
      expression: `(() => {
        const trs = Array.from(document.querySelectorAll('#tabela-transacoes tbody tr.linha-transacao'));
        const visiveis = trs.filter(tr => tr.style.display !== 'none');
        const passadasVisiveis = trs.filter(tr => tr.getAttribute('data-mes-passado') === '1' && tr.style.display !== 'none');
        const saldo = document.getElementById('valor-saldo-atual-disponivel') ? document.getElementById('valor-saldo-atual-disponivel').innerText.trim() : 'N/A';
        const badgeAtrasadas = document.getElementById('contador-atrasadas') ? document.getElementById('contador-atrasadas').innerText.trim() : 'N/A';
        const primeiraLinha = visiveis.length > 0 ? visiveis[0].innerText.replace(/\\s+/g, ' ').trim() : 'VAZIA';
        return JSON.stringify({
          totalTrs: trs.length,
          totalVisiveis: visiveis.length,
          passadasVisiveis: passadasVisiveis.length,
          primeiraLinha: primeiraLinha.substring(0, 100),
          saldo,
          badgeAtrasadas
        });
      })()`
    });

    console.log('--- ESTADO PADRÃO (NOVEMBRO 2026) ---');
    console.log(resEval1.result.value);

    // Capturar screenshot no estado padrão
    const shot1 = await send('Page.captureScreenshot', { format: 'png' });
    const b64Data1 = shot1.result ? shot1.result.data : shot1.data;
    fs.writeFileSync(shotPadrao, Buffer.from(b64Data1, 'base64'));
    console.log('Screenshot 1 salvo em:', shotPadrao);

    // 2. Aplicar filtro "Atrasadas"
    console.log('2. Aplicando filtro Tipo -> Atrasadas...');
    await send('Runtime.evaluate', {
      expression: `aplicarFiltroTipoStatus('atrasadas', 'Atrasadas')`
    });
    await wait(600);

    const resEval2 = await send('Runtime.evaluate', {
      expression: `(() => {
        const trs = Array.from(document.querySelectorAll('#tabela-transacoes tbody tr.linha-transacao'));
        const visiveis = trs.filter(tr => tr.style.display !== 'none');
        const passadasVisiveis = trs.filter(tr => tr.getAttribute('data-mes-passado') === '1' && tr.style.display !== 'none');
        return JSON.stringify({
          totalVisiveisAtrasadas: visiveis.length,
          passadasVisiveis: passadasVisiveis.length
        });
      })()`
    });

    console.log('--- ESTADO COM FILTRO ATRASADAS ---');
    console.log(resEval2.result.value);

    // Capturar screenshot com filtro atrasadas
    const shot2 = await send('Page.captureScreenshot', { format: 'png' });
    const b64Data2 = shot2.result ? shot2.result.data : shot2.data;
    fs.writeFileSync(shotAtrasadas, Buffer.from(b64Data2, 'base64'));
    console.log('Screenshot 2 salvo em:', shotAtrasadas);

    ws.close();
    chromeProc.kill();
    process.exit(0);
  } catch (err) {
    console.error('Erro na automação CDP:', err);
    chromeProc.kill();
    process.exit(1);
  }
}

run();
