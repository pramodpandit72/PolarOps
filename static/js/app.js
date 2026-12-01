/* ============================================================
   PolarOps — app.js
   Theme system (Light Mode default + localStorage persistence),
   mobile navigation, user dropdown menu, modals, confirmations
   ============================================================ */

const htmlEl = document.documentElement;
const THEME_KEY = 'polarops-theme';

function getPreferredTheme() {
  const saved = localStorage.getItem(THEME_KEY);
  return saved === 'dark' ? 'dark' : 'light';
}

function applyTheme(theme) {
  if (theme === 'dark') {
    htmlEl.classList.add('dark');
  } else {
    htmlEl.classList.remove('dark');
  }
  document.querySelectorAll('[data-theme-toggle]').forEach((btn) => {
    btn.setAttribute('aria-pressed', theme === 'dark' ? 'true' : 'false');
  });
}

function toggleTheme() {
  const isDark = htmlEl.classList.contains('dark');
  const next = isDark ? 'light' : 'dark';
  localStorage.setItem(THEME_KEY, next);
  applyTheme(next);
}

// Apply theme immediately
applyTheme(getPreferredTheme());

document.addEventListener('DOMContentLoaded', () => {
  // ---------- Theme Toggle Buttons ----------
  applyTheme(getPreferredTheme());
  document.querySelectorAll('[data-theme-toggle]').forEach((btn) => {
    btn.addEventListener('click', toggleTheme);
  });

  // ---------- Public Mobile Menu ----------
  const mobileBtn = document.getElementById('mobile-menu-btn');
  const mobileMenu = document.getElementById('mobile-menu');
  if (mobileBtn && mobileMenu) {
    mobileBtn.addEventListener('click', () => {
      const isHidden = mobileMenu.classList.toggle('hidden');
      mobileBtn.setAttribute('aria-expanded', String(!isHidden));
    });
  }

  // ---------- Accessible Dropdown Menus ----------
  document.querySelectorAll('[data-dropdown-toggle]').forEach((trigger) => {
    const targetId = trigger.getAttribute('data-dropdown-toggle');
    const menu = document.getElementById(targetId);
    if (!menu) return;

    trigger.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = menu.classList.contains('hidden');
      document.querySelectorAll('[data-dropdown-menu]').forEach((m) => {
        m.classList.add('hidden');
      });
      document.querySelectorAll('[data-dropdown-toggle]').forEach((t) => {
        t.setAttribute('aria-expanded', 'false');
      });
      if (willOpen) {
        menu.classList.remove('hidden');
        trigger.setAttribute('aria-expanded', 'true');
      }
    });
  });

  document.addEventListener('click', () => {
    document.querySelectorAll('[data-dropdown-menu]').forEach((m) => m.classList.add('hidden'));
    document.querySelectorAll('[data-dropdown-toggle]').forEach((t) => t.setAttribute('aria-expanded', 'false'));
  });

  // ---------- Policy / Info Modals (Footer) ----------
  document.querySelectorAll('[data-modal-open]').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const modalId = btn.getAttribute('data-modal-open');
      const modal = document.getElementById(modalId);
      if (modal) {
        modal.classList.remove('hidden');
        modal.setAttribute('aria-hidden', 'false');
        const closeBtn = modal.querySelector('[data-modal-close]');
        if (closeBtn) closeBtn.focus();
      }
    });
  });

  document.querySelectorAll('[data-modal-close]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const modal = btn.closest('[role="dialog"]');
      if (modal) {
        modal.classList.add('hidden');
        modal.setAttribute('aria-hidden', 'true');
      }
    });
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      document.querySelectorAll('[role="dialog"]:not(.hidden)').forEach((modal) => {
        modal.classList.add('hidden');
        modal.setAttribute('aria-hidden', 'true');
      });
      document.querySelectorAll('[data-dropdown-menu]').forEach((m) => m.classList.add('hidden'));
    }
  });

  // ---------- Custom Location / Expedition Entry Toggles ----------
  document.querySelectorAll('[data-custom-entry-wrapper]').forEach((wrapper) => {
    const toggleBtn = wrapper.querySelector('[data-custom-toggle]');
    const selectBox = wrapper.querySelector('[data-select-container]');
    const customBox = wrapper.querySelector('[data-custom-container]');
    const label = wrapper.querySelector('[data-custom-label]');
    if (!toggleBtn || !selectBox || !customBox) return;

    const selectEl = selectBox.querySelector('select');
    const customInputs = customBox.querySelectorAll('input');

    toggleBtn.addEventListener('click', () => {
      const enteringCustom = customBox.classList.contains('hidden');
      if (enteringCustom) {
        selectBox.classList.add('hidden');
        customBox.classList.remove('hidden');
        if (selectEl) selectEl.value = '';
        toggleBtn.textContent = toggleBtn.dataset.closeLabel || 'Choose from list';
        toggleBtn.setAttribute('aria-expanded', 'true');
        if (label && label.dataset.customId) label.setAttribute('for', label.dataset.customId);
        if (customInputs[0]) customInputs[0].focus();
      } else {
        customBox.classList.add('hidden');
        selectBox.classList.remove('hidden');
        customInputs.forEach((inp) => { inp.value = ''; });
        toggleBtn.textContent = toggleBtn.dataset.openLabel || '+ Enter your own';
        toggleBtn.setAttribute('aria-expanded', 'false');
        if (label && label.dataset.selectId) label.setAttribute('for', label.dataset.selectId);
        if (selectEl) selectEl.focus();
      }
    });
  });

  // ---------- Delete Confirmation ----------
  document.querySelectorAll('[data-confirm]').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      if (!confirm(btn.dataset.confirm || 'Are you sure you want to proceed?')) {
        e.preventDefault();
      }
    });
  });
});
