// static/script.js
function copySection(selector) {
  const el = document.querySelector(selector);
  if (!el) return;
  const range = document.createRange();
  range.selectNode(el);
  const selection = window.getSelection();
  selection.removeAllRanges();
  selection.addRange(range);
  try {
    document.execCommand('copy');
    showToast('Copied to clipboard!');
  } catch (e) {
    showToast('Copy failed. Select and copy manually.');
  }
  selection.removeAllRanges();
}

function showToast(msg) {
  const toast = document.createElement('div');
  toast.textContent = msg;
  toast.className = 'toast';
  document.body.appendChild(toast);
  setTimeout(() => {
    toast.classList.add('show');
  }, 10);
  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => document.body.removeChild(toast), 250);
  }, 1600);
}

// Lightweight toast styling (injected)
const style = document.createElement('style');
style.textContent = `
.toast {
  position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%) translateY(8px);
  background: rgba(0, 200, 255, 0.12); color: #e8f7ff; border: 1px solid rgba(91,231,255,0.35);
  border-radius: 14px; padding: 10px 16px; opacity: 0; transition: all 220ms ease; backdrop-filter: blur(8px);
  box-shadow: 0 0 8px rgba(0,200,255,0.45);
}
.toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
`;
document.head.appendChild(style);
