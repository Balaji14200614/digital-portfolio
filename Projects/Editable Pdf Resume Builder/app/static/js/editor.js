/* Resume editor: builds repeatable sections, live preview, autosave and save. */
(function () {
  'use strict';

  var root = document.getElementById('editor');
  var data = JSON.parse(document.getElementById('resume-data').textContent);
  var saveUrl = root.dataset.saveUrl, previewUrl = root.dataset.previewUrl;

  var LABELS = { experience: 'Experience', education: 'Education', projects: 'Project',
                 certifications: 'Certification', languages: 'Language', achievements: 'Achievement' };
  var PRIMARY = { experience: 'company', education: 'institution', projects: 'title',
                  certifications: 'name', languages: 'name', achievements: 'text' };
  var SECTIONS = Object.keys(LABELS);

  var saveStatus = document.getElementById('saveStatus');
  var previewStatus = document.getElementById('previewStatus');
  var errorBox = document.getElementById('errorBox');
  var frame = document.getElementById('previewFrame');
  var stage = document.getElementById('previewStage');
  var fitEl = document.getElementById('previewFit');
  var editorBody = document.getElementById('editorBody');
  var formPane = document.getElementById('formPane');

  var dirty = false, version = 0, saving = null;
  var previewTimer = null, autosaveTimer = null, previewSeq = 0;

  /* ---------- helpers ---------- */
  function getPath(obj, path) {
    return path.split('.').reduce(function (o, k) { return o == null ? undefined : o[k]; }, obj);
  }
  function setPath(obj, path, value) {
    var keys = path.split('.'), last = keys.pop();
    var target = keys.reduce(function (o, k) { o[k] = o[k] || {}; return o[k]; }, obj);
    target[last] = value;
  }
  function setStatus(text, cls) {
    saveStatus.textContent = text;
    saveStatus.className = 'save-status small ' + (cls || 'text-muted');
  }

  /* ---------- populate static fields ---------- */
  root.querySelectorAll('[data-path]').forEach(function (el) {
    var v = getPath(data, el.dataset.path);
    if (el.dataset.type === 'csv') v = (v || []).join(', ');
    el.value = v == null ? '' : v;
  });

  /* ---------- repeatable entries ---------- */
  function container(section) { return root.querySelector('.entries[data-section="' + section + '"]'); }

  function renumber(section) {
    var entries = container(section).querySelectorAll(':scope > .entry');
    entries.forEach(function (entry, i) {
      var primary = entry.querySelector('[data-field="' + PRIMARY[section] + '"]');
      var name = primary && primary.value.trim();
      entry.querySelector('.entry-title').textContent =
        LABELS[section] + ' ' + (i + 1) + (name ? ' \u2013 ' + name.slice(0, 40) : '');
      entry.querySelector('[data-act="up"]').disabled = i === 0;
      entry.querySelector('[data-act="down"]').disabled = i === entries.length - 1;
    });
  }

  function syncCurrent(entry) {
    var cb = entry.querySelector('[data-field="is_current"]');
    var end = entry.querySelector('[data-field="end_date"]');
    if (cb && end) { end.disabled = cb.checked; if (cb.checked) end.value = ''; }
  }

  function addEntry(section, values, focus) {
    var tpl = document.getElementById('tpl-' + section);
    var node = tpl.content.firstElementChild.cloneNode(true);
    node.querySelectorAll('[data-field]').forEach(function (el) {
      var v = values ? values[el.dataset.field] : undefined;
      if (el.type === 'checkbox') el.checked = !!v; else el.value = v == null ? '' : v;
    });
    container(section).appendChild(node);
    syncCurrent(node);
    renumber(section);
    if (focus) {
      var first = node.querySelector('input:not([type=checkbox]):not(:disabled), textarea');
      node.scrollIntoView({ behavior: 'smooth', block: 'center' });
      if (first) first.focus({ preventScroll: true });
    }
    return node;
  }

  SECTIONS.forEach(function (section) {
    (data[section] || []).forEach(function (values) { addEntry(section, values, false); });
  });

  root.addEventListener('click', function (e) {
    var add = e.target.closest('[data-add]');
    if (add) { addEntry(add.dataset.add, null, true); changed(); return; }
    var act = e.target.closest('[data-act]');
    if (!act) return;
    var entry = act.closest('.entry'), cont = entry.parentElement, section = cont.dataset.section;
    if (act.dataset.act === 'remove') {
      entry.remove();
    } else if (act.dataset.act === 'up' && entry.previousElementSibling) {
      cont.insertBefore(entry, entry.previousElementSibling);
    } else if (act.dataset.act === 'down' && entry.nextElementSibling) {
      cont.insertBefore(entry.nextElementSibling, entry);
    }
    renumber(section);
    changed();
  });

  /* ---------- collect ---------- */
  function collect() {
    var out = { skills: {}, personal: {} };
    root.querySelectorAll('[data-path]').forEach(function (el) {
      var v = el.value;
      if (el.dataset.type === 'csv') v = v.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
      setPath(out, el.dataset.path, v);
    });
    SECTIONS.forEach(function (section) {
      out[section] = Array.prototype.map.call(
        container(section).querySelectorAll(':scope > .entry'),
        function (entry) {
          var item = {};
          entry.querySelectorAll('[data-field]').forEach(function (el) {
            item[el.dataset.field] = el.type === 'checkbox' ? el.checked : el.value;
          });
          return item;
        });
    });
    return out;
  }

  /* ---------- change tracking ---------- */
  function changed() {
    version++; dirty = true;
    setStatus('Unsaved changes', 'text-warning');
    clearTimeout(autosaveTimer);
    autosaveTimer = setTimeout(function () { save(true); }, 4000);
    schedulePreview(300);
  }

  function onInput(e) {
    var t = e.target;
    if (t.matches && t.matches('[data-field="is_current"]')) syncCurrent(t.closest('.entry'));
    var entry = t.closest && t.closest('.entry');
    if (entry) renumber(entry.parentElement.dataset.section);
    if (t.id === 'summaryInput') updateCount();
    changed();
  }
  root.addEventListener('input', onInput);
  root.addEventListener('change', function (e) {
    if (e.target.matches('select, input[type="checkbox"], input[type="month"]')) onInput(e);
  });

  /* ---------- summary helpers ---------- */
  var summary = document.getElementById('summaryInput'), counter = document.getElementById('summaryCount');
  function updateCount() {
    var n = summary.value.length;
    counter.textContent = n + ' / 1000';
    counter.className = n > 1000 ? 'text-danger fw-semibold' : 'text-muted';
  }
  updateCount();
  root.querySelectorAll('[data-format]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var marker = btn.dataset.format === 'bold' ? '**' : '*';
      var s = summary.selectionStart, e = summary.selectionEnd, v = summary.value;
      var sel = v.slice(s, e);
      summary.value = v.slice(0, s) + marker + sel + marker + v.slice(e);
      if (sel) summary.setSelectionRange(s + marker.length, e + marker.length);
      else summary.setSelectionRange(s + marker.length, s + marker.length);
      summary.focus();
      summary.dispatchEvent(new Event('input', { bubbles: true }));
    });
  });

  /* ---------- live preview ---------- */
  function fit() {
    var w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    var scale = Math.min(1.2, (w - 16) / 794);
    fitEl.style.width = '794px';
    fitEl.style.height = (h / scale) + 'px';
    fitEl.style.transform = 'scale(' + scale + ')';
    frame.style.width = '794px';
    frame.style.height = (h / scale) + 'px';
  }
  window.addEventListener('resize', fit);

  function schedulePreview(delay) {
    clearTimeout(previewTimer);
    previewTimer = setTimeout(updatePreview, delay);
  }

  function updatePreview() {
    var seq = ++previewSeq;
    previewStatus.textContent = 'Updating\u2026';
    return AppUI.fetchJSON(previewUrl, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(collect())
    }).then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      return res.text();
    }).then(function (html) {
      if (seq !== previewSeq) return;
      var y = 0;
      try { y = frame.contentWindow.scrollY || 0; } catch (err) { /* first load */ }
      frame.onload = function () { try { frame.contentWindow.scrollTo(0, y); } catch (err) { /* ignore */ } };
      frame.srcdoc = html;
      previewStatus.textContent = '';
    }).catch(function () {
      if (seq === previewSeq) previewStatus.textContent = 'Preview unavailable';
    });
  }

  /* ---------- saving ---------- */
  function showErrors(list) {
    errorBox.innerHTML = '';
    var strong = document.createElement('strong'); strong.textContent = 'Please fix the following:';
    var ul = document.createElement('ul'); ul.className = 'mb-0 mt-1';
    list.forEach(function (msg) { var li = document.createElement('li'); li.textContent = msg; ul.appendChild(li); });
    errorBox.appendChild(strong); errorBox.appendChild(ul);
    errorBox.classList.remove('d-none');
  }

  function save(silent) {
    if (saving) return saving;
    clearTimeout(autosaveTimer);
    var startVersion = version;
    setStatus('Saving\u2026');
    saving = AppUI.fetchJSON(saveUrl, {
      method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(collect())
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (body) { return { res: res, body: body }; });
    }).then(function (r) {
      if (r.res.status === 422) {
        showErrors(r.body.errors || ['Validation failed.']);
        setStatus('Fix errors to save', 'text-danger');
        if (!silent) AppUI.toast('Some fields need attention.', 'warning');
        return false;
      }
      if (!r.res.ok) {
        setStatus('Save failed', 'text-danger');
        AppUI.toast((r.body.errors && r.body.errors[0]) || 'Could not save. Please try again.', 'danger');
        return false;
      }
      errorBox.classList.add('d-none');
      dirty = version !== startVersion;
      var t = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
      setStatus(dirty ? 'Unsaved changes' : 'Saved ' + t, dirty ? 'text-warning' : 'text-success');
      if (!silent) AppUI.toast('Resume saved.', 'success');
      return true;
    }).catch(function () {
      setStatus('Offline - not saved', 'text-danger');
      if (!silent) AppUI.toast('Network error. Your changes are not saved yet.', 'danger');
      return false;
    }).then(function (ok) { saving = null; return ok; });
    return saving;
  }

  document.getElementById('saveBtn').addEventListener('click', function () { save(false); });
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); save(false); }
  });

  // Navigate away / export only after the latest edits are stored.
  document.addEventListener('click', function (e) {
    var link = e.target.closest('a[data-save-first]');
    if (!link || (!dirty && !saving)) return;
    e.preventDefault();
    var href = link.href, isDownload = link.hasAttribute('data-loading-link');
    save(true).then(function (ok) {
      if (!ok && !window.confirm('Your latest changes could not be saved. Continue anyway?')) return;
      if (isDownload) {
        AppUI.showLoading(link.dataset.loadingLink); setTimeout(AppUI.hideLoading, 3500);
      }
      window.location.href = href;
    });
  }, true);

  window.addEventListener('beforeunload', function (e) {
    if (dirty) { e.preventDefault(); e.returnValue = ''; }
  });

  /* ---------- section navigation ---------- */
  var navLinks = document.querySelectorAll('#sectionNav a');
  navLinks.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var target = document.getElementById(a.dataset.target);
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
  var sections = Array.prototype.slice.call(document.querySelectorAll('.editor-section'));
  function spy() {
    var top = formPane.getBoundingClientRect().top, current = sections[0];
    sections.forEach(function (s) { if (s.getBoundingClientRect().top - top < 120) current = s; });
    navLinks.forEach(function (a) { a.classList.toggle('active', a.dataset.target === current.id); });
  }
  formPane.addEventListener('scroll', spy); spy();

  /* ---------- mobile tabs ---------- */
  document.querySelectorAll('.editor-tabs [data-pane]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var pane = btn.dataset.pane;
      editorBody.classList.toggle('show-form', pane === 'form');
      editorBody.classList.toggle('show-preview', pane === 'preview');
      document.querySelectorAll('.editor-tabs [data-pane]').forEach(function (b) {
        b.className = 'btn btn-sm ' + (b === btn ? 'btn-primary' : 'btn-outline-primary');
      });
      if (pane === 'preview') { fit(); updatePreview(); }
    });
  });

  /* ---------- init ---------- */
  fit();
  updatePreview();
  setStatus('All changes saved', 'text-success');
})();
