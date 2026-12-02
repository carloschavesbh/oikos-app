const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';

const shotCards = path.join(artifactDir, 'screenshot_lancamentos_cards_compactos.png');
const shotDropdownResp = path.join(artifactDir, 'screenshot_lancamentos_dropdown_responsavel_sobreposto.png');
const shotKonos = path.join(artifactDir, 'screenshot_konos_chat_aberto.png');

function wait(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

function getJson(url) {
  return new Promise((resolve, reject) => {
    http.get(url, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => {
        try { resolve(JSON.parse(data)); } catch (e) { reject(e); }
      });
    }).on('error', reject);
  });
}

function sendCommand(ws, method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = Math.floor(Math.random() * 100000);
    const msg = JSON.stringify({ id, method, params });
    const onMessage = (event) => {
      const resp = JSON.parse(event.data);
      if (resp.id === id) {
        ws.removeEventListener('message', onMessage);
        if (resp.error) reject(resp.error);
        else resolve(resp.result);
      }
    };
    ws.addEventListener('message', onMessage);
    ws.send(msg);
  });
}

async function capture() {
  const port = 9223;
  const chromeProc = spawn(chromePath, [
    '--headless=new',
    `--remote-debugging-port=${port}`,
    '--disable-gpu',
    '--no-sandbox',
    '--window-size=1280,900',
    'about:blank'
  ]);

  try {
    await wait(2000);
    const targets = await getJson(`http://127.0.0.1:${port}/json`);
    const pageTarget = targets.find(t => t.type === 'page');
    if (!pageTarget) throw new Error('No page target found');

    const WebSocket = global.WebSocket || require('ws');
    const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);

    await new Promise((res, rej) => {
      ws.onopen = res;
      ws.onerror = rej;
    });

    console.log('Connected to CDP');

    await sendCommand(ws, 'Page.enable');
    await sendCommand(ws, 'Runtime.enable');
    await sendCommand(ws, 'DOM.enable');

    await sendCommand(ws, 'Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos' });
    await wait(2500);

    // 1. Screenshot Cards Compactos & Cabeçalho & Botões Flutuantes
    console.log('Capturing cards compactos...');
    let res = await sendCommand(ws, 'Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(shotCards, Buffer.from(res.data, 'base64'));
    console.log('Saved:', shotCards);

    // 2. Clicar no chip Responsável e verificar sobreposição por cima da tabela
    console.log('Opening Responsavel dropdown...');
    await sendCommand(ws, 'Runtime.evaluate', {
      expression: `
        const btn = document.getElementById('btn-chip-responsavel');
        if (btn) btn.click();
      `
    });
    await wait(600);

    const checkResp = await sendCommand(ws, 'Runtime.evaluate', {
      expression: `
        (() => {
          const drop = document.getElementById('chip-dropdown-responsavel');
          const rect = drop ? drop.getBoundingClientRect() : null;
          const table = document.getElementById('tabela-transacoes');
          const tableRect = table ? table.getBoundingClientRect() : null;
          return {
            visible: drop && !drop.classList.contains('hidden'),
            zIndex: drop ? window.getComputedStyle(drop).zIndex : null,
            rect: rect,
            tableTop: tableRect ? tableRect.top : null,
            text: drop ? drop.innerText : ''
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Dropdown Responsavel Info:', JSON.stringify(checkResp.result.value));

    res = await sendCommand(ws, 'Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(shotDropdownResp, Buffer.from(res.data, 'base64'));
    console.log('Saved:', shotDropdownResp);

    // Fechar dropdown de responsavel
    await sendCommand(ws, 'Runtime.evaluate', {
      expression: `
        const btn = document.getElementById('btn-chip-responsavel');
        if (btn) btn.click();
      `
    });
    await wait(300);

    // 3. Abrir janela do Konos
    console.log('Opening Konos chat...');
    await sendCommand(ws, 'Runtime.evaluate', {
      expression: `
        const btn = document.getElementById('oikos-chat-toggle-btn');
        if (btn) btn.click();
      `
    });
    await wait(800);

    const checkKonos = await sendCommand(ws, 'Runtime.evaluate', {
      expression: `
        (() => {
          const win = document.getElementById('oikos-chat-window');
          const btn = document.getElementById('oikos-chat-toggle-btn');
          return {
            windowVisible: win && !win.classList.contains('hidden'),
            title: btn ? btn.getAttribute('title') : null,
            btnClass: btn ? btn.className : null,
            headerText: win ? win.querySelector('h4').innerText : null
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Konos Info:', JSON.stringify(checkKonos.result.value));

    res = await sendCommand(ws, 'Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(shotKonos, Buffer.from(res.data, 'base64'));
    console.log('Saved:', shotKonos);

    ws.close();
    chromeProc.kill();
    console.log('VALIDATION FINISHED SUCCESSFULLY!');
  } catch (err) {
    console.error('Error during capture:', err);
    chromeProc.kill();
    process.exit(1);
  }
}

capture();

