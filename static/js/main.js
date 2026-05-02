// ── THEME TOGGLE ──────────────────────────────────────────
const html = document.documentElement;
const themeToggle = document.getElementById('themeToggle');
const THEME_KEY = 'instaclone_theme';

function applyTheme(theme) {
  html.setAttribute('data-theme', theme);
  localStorage.setItem(THEME_KEY, theme);
}

// Load saved theme
const savedTheme = localStorage.getItem(THEME_KEY) || 'dark';
applyTheme(savedTheme);

if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const current = html.getAttribute('data-theme');
    applyTheme(current === 'dark' ? 'light' : 'dark');
  });
}

// ── AUTO-DISMISS ALERTS ────────────────────────────────────
document.querySelectorAll('.alert').forEach(el => {
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(-8px)';
    el.style.transition = 'all 0.3s ease';
    setTimeout(() => el.remove(), 300);
  }, 3500);
});

// ── IMAGE PREVIEW (Create Post) ───────────────────────────
const imageInput = document.getElementById('id_image');
const imagePreview = document.getElementById('imagePreview');
const uploadPlaceholder = document.getElementById('uploadPlaceholder');

if (imageInput) {
  imageInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file && file.type.startsWith('image/')) {
      const reader = new FileReader();
      reader.onload = (ev) => {
        if (imagePreview) {
          imagePreview.src = ev.target.result;
          imagePreview.style.display = 'block';
        }
        if (uploadPlaceholder) uploadPlaceholder.style.display = 'none';
      };
      reader.readAsDataURL(file);
    }
  });

  // Click on placeholder triggers file input
  if (uploadPlaceholder) {
    uploadPlaceholder.addEventListener('click', () => imageInput.click());
  }
}

// ── SEARCH FOCUS ──────────────────────────────────────────
const searchInput = document.getElementById('searchInput');
if (searchInput) {
  searchInput.focus();
}
