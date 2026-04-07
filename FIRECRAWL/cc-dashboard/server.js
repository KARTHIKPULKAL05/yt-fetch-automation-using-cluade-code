const express = require('express');
const http = require('http');
const path = require('path');
const WebSocket = require('ws');
const pty = require('node-pty');

const app = express();
const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

// Serve static files from the public directory
app.use(express.static(path.join(__dirname, 'public')));

// Spawn the Claude Code PTY when the server starts
const shellCommand = `ANTHROPIC_BASE_URL=http://172.28.80.1:11434 ANTHROPIC_API_KEY=ollama claude --model gpt-oss:120b-cloud --allow-dangerously-skip-permissions`;
const ptyProcess = pty.spawn(shellCommand, [], {
  name: 'xterm-color',
  cols: 80,
  rows: 24,
  cwd: process.env.HOME,
  env: process.env
});

// Broadcast PTY data to all connected WebSocket clients
ptyProcess.on('data', (data) => {
  wss.clients.forEach((client) => {
    if (client.readyState === WebSocket.OPEN) {
      client.send(JSON.stringify({ type: 'output', data }));
    }
  });
});

ptyProcess.on('exit', (code, signal) => {
  const msg = `PTY exited with code ${code} (signal ${signal})`;
  wss.clients.forEach((client) => {
    if (client.readyState === WebSocket.OPEN) {
      client.send(JSON.stringify({ type: 'exit', message: msg }));
      client.close();
    }
  });
});

wss.on('connection', (ws) => {
  console.log('WebSocket client connected');

  ws.on('message', (msg) => {
    let message;
    try { message = JSON.parse(msg); } catch (e) { return; }
    if (message.type === 'input') {
      // Write user keystrokes to PTY
      ptyProcess.write(message.data);
    } else if (message.type === 'resize') {
      // Resize PTY terminal
      const { cols, rows } = message;
      ptyProcess.resize(cols, rows);
    }
  });

  ws.on('close', () => {
    console.log('WebSocket client disconnected');
  });
});

const PORT = 3000;
server.listen(PORT, () => {
  console.log(`Server listening on http://localhost:${PORT}`);
});
