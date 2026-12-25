const sessionId = 'sess_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
document.getElementById('sessionId').textContent = sessionId.substr(0, 18) + '…';

const messagesEl = document.getElementById('messages');
const form = document.getElementById('chatForm');
const input = document.getElementById('messageInput');
const suggestionsEl = document.getElementById('suggestions');
const leadForm = document.getElementById('leadForm');
let msgCount = 0;
let currentConversationId = null;

function bumpMsgCount() {
  msgCount++;
  document.getElementById('msgCount').textContent = msgCount;
}

function escapeHtml(t) {
  const d = document.createElement('div');
  d.textContent = t;
  return d.innerHTML;
}

function addMessage(role, text, sources) {
  bumpMsgCount();
  const wrapper = document.createElement('div');
  wrapper.className = 'message ' + role;
  let html = `<div class="bubble">${escapeHtml(text)}</div>`;
  if (sources && sources.length) {
    html += '<div class="sources mt-1">' + sources.slice(0, 3).map(s =>
      `<span class="badge bg-secondary me-1">${escapeHtml(s.question || s.document || s.type)}</span>`
    ).join('') + '</div>';
  }
  wrapper.innerHTML = html;
  messagesEl.appendChild(wrapper);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function sendMessage(text) {
  addMessage('user', text);
  input.value = '';
  input.disabled = true;

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId, message: text })
    });
    const data = await res.json();
    if (data.error) {
      addMessage('assistant', 'Error: ' + data.error);
    } else {
      addMessage('assistant', data.message, data.sources);
      currentConversationId = data.conversation_id;
      if (data.needs_lead) showLeadForm();
    }
  } catch (err) {
    addMessage('assistant', 'Sorry, there was a connection error. Please try again.');
  } finally {
    input.disabled = false;
    input.focus();
  }
}

form.addEventListener('submit', (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (text) sendMessage(text);
});

function showLeadForm() {
  leadForm.style.display = 'block';
  document.getElementById('leadName').focus();
}

document.getElementById('submitLead').addEventListener('click', async () => {
  const name = document.getElementById('leadName').value.trim();
  const email = document.getElementById('leadEmail').value.trim();
  const phone = document.getElementById('leadPhone').value.trim();
  const message = document.getElementById('leadMessage').value.trim();
  if (!name || (!email && !phone)) {
    alert('Please provide a name and at least one contact method.');
    return;
  }
  const res = await fetch('/api/leads', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, name, email, phone, message })
  });
  if (res.ok) {
    leadForm.style.display = 'none';
    addMessage('assistant', `Thanks ${name}! We've saved your details and will be in touch soon.`);
    document.getElementById('leadStatus').innerHTML = '<span class="badge bg-success">Captured ✓</span>';
  } else {
    alert('Could not save lead. Please try again.');
  }
});

document.getElementById('skipLead').addEventListener('click', () => {
  leadForm.style.display = 'none';
});

// Load suggested questions
fetch('/api/suggestions').then(r => r.json()).then(data => {
  (data.suggestions || []).forEach(s => {
    const btn = document.createElement('button');
    btn.className = 'suggestion-btn';
    btn.textContent = s;
    btn.addEventListener('click', () => sendMessage(s));
    suggestionsEl.appendChild(btn);
  });
}).catch(() => {});