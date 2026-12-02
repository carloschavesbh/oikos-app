const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';
const profileDir = path.join(artifactDir, 'scratch', 'chrome_prof_cartoes');

const shotDezembro = path.join(artifactDir, 'screenshot_cartoes_padrao_dezembro.png');
const shotNovembro = path.join(artifactDir, 'screenshot_cartoes_retroativo_novembro.png');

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
  const port = 9226;
  if (!fs.existsSync(profileDir)) fs.mkdirSync(profileDir, { recursive: true });

  const chromeProc = spawn(chromePath, [
    '--headless=new',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${profileDir}`,
    '--disable-gpu',
    '--no-sandbox',
    '--window-size=1280,950',
    'about:blank'
  ]);

  try {
    await wait(2500);
    const targets = await getJson(`http://127.0.0.1:${port}/json`);
    const pageTarget = targets.find(t => t.type === 'page');
    const WebSocket = global.WebSocket || require('ws');
    const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);

    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
    console.log('Connected to CDP');

    await sendCommand(ws, 'Page.enable');
    await sendCommand(ws, 'Runtime.enable');

    // 1. Acesso padrão /cartoes (Dezembro/2026)
    console.log('Navigating to /cartoes...');
    await sendCommand(ws, 'Page.navigate', { url: 'http://127.0.0.1:8000/cartoes' });
    await wait(3000);

    let res = await sendCommand(ws, 'Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(shotDezembro, Buffer.from(res.data, 'base64'));
    console.log('Saved:', shotDezembro, fs.statSync(shotDezembro).size, 'bytes');

    // 2. Navegação retroativa para Novembro/2026
    console.log('Navigating to /cartoes?mes=11&ano=2026...');
    await sendCommand(ws, 'Page.navigate', { url: 'http://127.0.0.1:8000/cartoes?mes=11&ano=2026' });
    await wait(3000);

    res = await sendCommand(ws, 'Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(shotNovembro, Buffer.from(res.data, 'base64'));
    console.log('Saved:', shotNovembro, fs.statSync(shotNovembro).size, 'bytes');

    ws.close();
    chromeProc.kill();
    console.log('ALL SCREENSHOTS CAPTURED SUCCESSFULLY!');
  } catch (err) {
    console.error(err);
    chromeProc.kill();
    process.exit(1);
  }
}

capture();
