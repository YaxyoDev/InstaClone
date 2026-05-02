// ── CHAT WEBSOCKET CLIENT ────────────────────────────────────

const messagesArea = document.getElementById('messagesArea');
const chatInput    = document.getElementById('chatInput');
const sendBtn      = document.getElementById('sendBtn');
const connBanner   = document.getElementById('connBanner');
const connStatus   = document.getElementById('connStatus');

let socket = null;
let reconnectTimer = null;
let reconnectDelay = 2000;

// ── Auto-resize textarea ──────────────────────────────────────
chatInput.addEventListener('input', () => {
  chatInput.style.height = 'auto';
  chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px';
  sendBtn.disabled = chatInput.value.trim() === '';
});

// ── Scroll to bottom ──────────────────────────────────────────
function scrollToBottom(smooth = true) {
  messagesArea.scrollTo({
    top: messagesArea.scrollHeight,
    behavior: smooth ? 'smooth' : 'instant'
  });
}
scrollToBottom(false);

// ── Render a message bubble ───────────────────────────────────
function renderMessage({ message, sender_id, sender_username, sender_avatar, message_id, timestamp }) {
  const isMine = sender_id === CURRENT_USER_ID;

  const row = document.createElement('div');
  row.className = `msg-row ${isMine ? 'mine' : ''}`;
  row.id = `msg-${message_id}`;

  // Avatar (only for other person)
  if (!isMine) {
    if (sender_avatar) {
      row.innerHTML += `<img src="${sender_avatar}" class="msg-avatar" alt="${sender_username}">`;
    } else {
      row.innerHTML += `<div class="msg-avatar-ph">${sender_username[0].toUpperCase()}</div>`;
    }
  }

  // Bubble
  const wrap = document.createElement('div');
  wrap.className = 'msg-bubble-wrap';
  wrap.innerHTML = `
    <div class="msg-bubble">${escapeHtml(message)}</div>
    <div class="msg-time">${timestamp}${isMine ? ' <span style="opacity:0.5;">✓</span>' : ''}</div>
  `;
  row.appendChild(wrap);

  // Insert before typing indicator
  const typingEl = document.getElementById('typingIndicator');
  messagesArea.insertBefore(row, typingEl);
  scrollToBottom();
}

function escapeHtml(text) {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/\n/g, '<br>');
}

// ── WebSocket connect ─────────────────────────────────────────
function connect() {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
  const wsUrl = `${protocol}://${window.location.host}/ws/chat/${CONVERSATION_ID}/`;

  showStatus('connecting');
  socket = new WebSocket(wsUrl);

  socket.onopen = () => {
    hideStatus();
    reconnectDelay = 2000;
    clearTimeout(reconnectTimer);
    connStatus.innerHTML = '<span class="status-dot"></span>Online';
  };

  socket.onmessage = (e) => {
    const data = JSON.parse(e.data);
    renderMessage(data);
  };

  socket.onclose = () => {
    connStatus.textContent = 'Offline';
    showStatus('disconnected');
    // Auto-reconnect
    reconnectTimer = setTimeout(() => {
      reconnectDelay = Math.min(reconnectDelay * 1.5, 15000);
      connect();
    }, reconnectDelay);
  };

  socket.onerror = () => {
    socket.close();
  };
}

function showStatus(type) {
  connBanner.className = `conn-status show ${type}`;
  connBanner.textContent = type === 'connecting' ? 'Ulanmoqda...' : "Ulanish uzildi. Qayta ulanmoqda...";
}
function hideStatus() {
  connBanner.className = 'conn-status';
}

// ── Send message ──────────────────────────────────────────────
function sendMessage() {
  const text = chatInput.value.trim();
  if (!text || !socket || socket.readyState !== WebSocket.OPEN) return;

  socket.send(JSON.stringify({ message: text }));

  chatInput.value = '';
  chatInput.style.height = 'auto';
  sendBtn.disabled = true;
  chatInput.focus();
}

sendBtn.addEventListener('click', sendMessage);

chatInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// ── Init ──────────────────────────────────────────────────────
connect();
