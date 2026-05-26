const API_BASE = "";  // Same origin (FastAPI serves both backend + frontend)
let sessionId = null;

// Initialize session on page load
async function initSession() {
  try {
    const res = await fetch(`${API_BASE}/api/session`);
    if (!res.ok) throw new Error("Server not ready");
    const data = await res.json();
    sessionId = data.sessionId;
    document.getElementById("status").textContent = "Online ✅";
    document.getElementById("status").classList.add("online");
  } catch (err) {
    document.getElementById("status").textContent = "Offline ❌";
    console.error("Failed to connect to backend:", err);
  }
}

// Send message to API
async function sendMessage() {
  const input = document.getElementById("userInput");
  const message = input.value.trim();

  if (!message) return;

  if (!sessionId) {
    alert("Not connected to server. Please refresh the page.");
    return;
  }

  // Add user message to chat
  appendMessage(message, "user");
  input.value = "";

  // Disable send button while waiting
  const btn = document.getElementById("sendBtn");
  btn.disabled = true;

  // Show typing indicator
  const typingId = showTyping();

  try {
    const res = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sessionId, message })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Server error");
    }

    const data = await res.json();
    removeTyping(typingId);
    appendMessage(data.reply, "bot");

  } catch (err) {
    removeTyping(typingId);
    appendMessage("Sorry, something went wrong. Please try again.", "bot");
    console.error(err);
  } finally {
    btn.disabled = false;
    input.focus();
  }
}

// Append a message bubble to chat
function appendMessage(text, sender) {
  const container = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = `message ${sender === "user" ? "user-message" : "bot-message"}`;
  div.innerHTML = `<div class="message-content">${escapeHTML(text)}</div>`;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

// Show typing indicator, return its ID
function showTyping() {
  const container = document.getElementById("chatMessages");
  const id = "typing-" + Date.now();
  const div = document.createElement("div");
  div.className = "message bot-message typing-indicator";
  div.id = id;
  div.innerHTML = `<div class="message-content">Assistant is typing...</div>`;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  return id;
}

// Remove typing indicator by ID
function removeTyping(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

// Escape HTML to prevent XSS
function escapeHTML(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\n/g, "<br>");
}

// Init on page load + Enter key support
document.addEventListener("DOMContentLoaded", () => {
  initSession();
  document.getElementById("userInput").addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendMessage();
  });
});
