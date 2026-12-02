const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const artifactDir = 'C:\\Users\\carlo\\.gemini\\antigravity\\brain\\895538f4-4f0c-45d1-addf-bc17659108ba';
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

async function testKonos() {
  const port = 9224;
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
    const WebSocket = global.WebSocket || require('ws');
    const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);
    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

    await sendCommand(ws, 'Page.enable');
    await sendCommand(ws, 'Runtime.enable');
    await sendCommand(ws, 'Page.navigate', { url: 'http://127.0.0.1:8000/lancamentos' });
    await wait(2500);

    const checkBefore = await sendCommand(ws, 'Runtime.evaluate', {
      expression: `
        (() => {
          const w = document.getElementById('oikos-chat-window');
          return { hasWindow: !!w, isHidden: w ? w.classList.contains('hidden') : null };
        })()
      `,
      returnByValue: true
    });
    console.log('Before click:', checkBefore.result.value);

    // Call toggleOikosChat() directly
    const callResult = await sendCommand(ws, 'Runtime.evaluate', {
      expression: `
        (() => {
          toggleOikosChat();
          const w = document.getElementById('oikos-chat-window');
          return {
            isHiddenAfter: w ? w.classList.contains('hidden') : null,
            rect: w ? w.getBoundingClientRect() : null
          };
        })()
      `,
      returnByValue: true
    });
    console.log('After toggle:', callResult.result.value);
    await wait(500);

    let res = await sendCommand(ws, 'Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(shotKonos, Buffer.from(res.data, 'base64'));
    console.log('Saved screenshot_konos_chat_aberto.png:', fs.statSync(shotKonos).size);

    ws.close();
    chromeProc.kill();
  } catch (e) {
    console.error(e);
    chromeProc.kill();
  }
}

testKonos();

