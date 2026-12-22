/* Shared UI helpers: toasts, loading overlay, confirm modal, CSRF-aware fetch. */
(function () {
  'use strict';
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || '';
  var overlay = document.getElementById('loadingOverlay');
  var overlayText = document.getElementById('loadingText');

  window.AppUI = {
    csrf: csrf,
    toast: function (message, type) {
      var container = document.getElementById('toastContainer');
      var el = document.createElement('div');
      el.className = 'toast align-items-center text-bg-' + (type || 'primary') + ' border-0';
      el.setAttribute('role', 'alert');
      var inner = document.createElement('div'); inner.className = 'd-flex';
      var body = document.createElement('div'); body.className = 'toast-body'; body.textContent = message;
      var btn = document.createElement('button'); btn.type = 'button';
      btn.className = 'btn-close btn-close-white me-2 m-auto'; btn.setAttribute('data-bs-dismiss', 'toast');
      inner.appendChild(body); inner.appendChild(btn); el.appendChild(inner); container.appendChild(el);
      var t = new bootstrap.Toast(el, { delay: 4500 }); t.show();
      el.addEventListener('hidden.bs.toast', function () { el.remove(); });
    },
    showLoading: function (text) {
      if (!overlay) return;
      overlayText.textContent = text || 'Working\u2026';
      overlay.classList.remove('d-none');
    },
    hideLoading: function () { if (overlay) overlay.classList.add('d-none'); },
    fetchJSON: function (url, options) {
      options = options || {};
      options.headers = Object.assign({ 'X-CSRFToken': csrf, 'Accept': 'application/json' }, options.headers || {});
      options.credentials = 'same-origin';
      return fetch(url, options);
    }
  };

  // Flash messages
  document.querySelectorAll('.flash-toast').forEach(function (el) { new bootstrap.Toast(el, { delay: 5000 }).show(); });

  // Loading overlay on forms
  document.addEventListener('submit', function (e) {
    var form = e.target;
    if (form.dataset && form.dataset.loading && !e.defaultPrevented) {
      AppUI.showLoading(form.dataset.loading);
    }
  });
  // Re-enable the page if the user comes back via history (bfcache)
  window.addEventListener('pageshow', function () { AppUI.hideLoading(); });

  // Loading indicator for PDF downloads (we cannot observe a download finishing)
  document.addEventListener('click', function (e) {
    var link = e.target.closest('a[data-loading-link]');
    if (!link || e.defaultPrevented) return;
    AppUI.showLoading(link.dataset.loadingLink);
    setTimeout(AppUI.hideLoading, 3500);
  });

  // Confirmation modal for destructive forms
  var modalEl = document.getElementById('confirmModal');
  if (modalEl) {
    var modal = new bootstrap.Modal(modalEl), pending = null;
    document.addEventListener('submit', function (e) {
      var form = e.target;
      if (form.dataset && form.dataset.confirm && !form.dataset.confirmed) {
        e.preventDefault(); e.stopImmediatePropagation();
        pending = form;
        document.getElementById('confirmMessage').textContent = form.dataset.confirm;
        modal.show();
      }
    }, true);
    document.getElementById('confirmOk').addEventListener('click', function () {
      if (pending) { pending.dataset.confirmed = '1'; modal.hide(); AppUI.showLoading('Working\u2026'); pending.submit(); }
    });
  }
})();
