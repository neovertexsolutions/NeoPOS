/**
 * MS Word-style Rich Text Editor for Kelra Support Tickets & Django Admin.
 * Progressively enhances textareas marked with [data-msword-editor] or
 * Django Admin Ticket/TicketReply textareas.
 */
(function () {
  if (window.__kelraMswInit) return;
  window.__kelraMswInit = true;

  function buildButton(iconHtml, title, cmd, arg) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'msw-btn';
    btn.title = title;
    btn.setAttribute('aria-label', title);
    btn.innerHTML = iconHtml;
    btn.dataset.cmd = cmd;
    if (arg !== undefined) btn.dataset.arg = arg;
    return btn;
  }

  function createGroup(labelText, controls) {
    const grp = document.createElement('div');
    grp.className = 'msw-group';
    const row = document.createElement('div');
    row.className = 'msw-group-controls';
    controls.forEach((el) => row.appendChild(el));
    const lbl = document.createElement('div');
    lbl.className = 'msw-group-label';
    lbl.textContent = labelText;
    grp.append(row, lbl);
    return grp;
  }

  function countWords(text) {
    const trimmed = (text || '').trim();
    if (!trimmed) return 0;
    return trimmed.split(/\s+/).length;
  }

  function normalizeInitialHtml(rawValue) {
    const val = (rawValue || '').trim();
    if (!val) return '';
    if (/<[a-zA-Z][\s\S]*>/.test(val)) return val;
    const escaped = val
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
    return '<p>' + escaped.replace(/\n+/g, '</p><p>') + '</p>';
  }

  function enhanceTextarea(textarea) {
    if (!textarea || textarea.dataset.mswordReady === '1') return;
    if (textarea.closest('.empty-form')) return; // Skip Django Admin hidden template row
    textarea.dataset.mswordReady = '1';

    const docTitle = textarea.dataset.mswordTitle || 'Support Document';
    const isCompact = textarea.dataset.mswordCompact === '1' || textarea.closest('.inline-related') !== null;
    const placeholder = textarea.getAttribute('placeholder') || 'Start typing your support document here...';
    const isRequired = textarea.hasAttribute('required');

    // Keep textarea in form submission, hide visually
    textarea.removeAttribute('required');
    textarea.style.display = 'none';

    const shell = document.createElement('div');
    shell.className = 'msw-shell' + (isCompact ? ' is-compact' : '');

    // Title Bar
    const titlebar = document.createElement('div');
    titlebar.className = 'msw-titlebar';
    titlebar.innerHTML =
      '<div class="msw-title-left">' +
      '  <span class="msw-w-badge">W</span>' +
      '  <span class="msw-doc-name"></span>' +
      '</div>' +
      '<div class="msw-tabs">' +
      '  <span class="msw-tab-pill is-active">Home</span>' +
      '  <span class="msw-tab-pill">Insert</span>' +
      '  <span class="msw-tab-pill">Layout</span>' +
      '</div>';
    titlebar.querySelector('.msw-doc-name').textContent = docTitle + ' — Kelra Word';

    // Ribbon Controls
    const ribbon = document.createElement('div');
    ribbon.className = 'msw-ribbon';

    const btnUndo = buildButton('<i class="fa-solid fa-rotate-left"></i>', 'Undo', 'undo');
    const btnRedo = buildButton('<i class="fa-solid fa-rotate-right"></i>', 'Redo', 'redo');
    const btnClear = buildButton('<i class="fa-solid fa-eraser"></i>', 'Clear Formatting', 'removeFormat');

    const fontSelect = document.createElement('select');
    fontSelect.className = 'msw-select';
    fontSelect.title = 'Font Family';
    [
      ['Calibri, Inter, sans-serif', 'Calibri'],
      ['Inter, sans-serif', 'Inter'],
      ['Georgia, serif', 'Georgia'],
      ['"Times New Roman", serif', 'Times New Roman'],
      ['"Courier New", monospace', 'Courier New'],
    ].forEach(([val, text]) => {
      const opt = document.createElement('option');
      opt.value = val;
      opt.textContent = text;
      fontSelect.appendChild(opt);
    });

    const blockSelect = document.createElement('select');
    blockSelect.className = 'msw-select';
    blockSelect.title = 'Paragraph Style';
    [
      ['P', 'Normal'],
      ['H1', 'Heading 1'],
      ['H2', 'Heading 2'],
      ['H3', 'Heading 3'],
      ['BLOCKQUOTE', 'Quote'],
    ].forEach(([val, text]) => {
      const opt = document.createElement('option');
      opt.value = val;
      opt.textContent = text;
      blockSelect.appendChild(opt);
    });

    const sizeSelect = document.createElement('select');
    sizeSelect.className = 'msw-select';
    sizeSelect.title = 'Font Size';
    [
      ['3', '11 pt'],
      ['2', '10 pt'],
      ['4', '14 pt'],
      ['5', '18 pt'],
      ['6', '24 pt'],
    ].forEach(([val, text]) => {
      const opt = document.createElement('option');
      opt.value = val;
      opt.textContent = text;
      sizeSelect.appendChild(opt);
    });

    const btnBold = buildButton('<strong>B</strong>', 'Bold (Ctrl+B)', 'bold');
    const btnItalic = buildButton('<em>I</em>', 'Italic (Ctrl+I)', 'italic');
    const btnUnderline = buildButton('<u>U</u>', 'Underline (Ctrl+U)', 'underline');
    const btnStrike = buildButton('<s>S</s>', 'Strikethrough', 'strikeThrough');

    const colorWrap = document.createElement('label');
    colorWrap.className = 'msw-color-wrap';
    colorWrap.title = 'Font Color';
    colorWrap.innerHTML = '<span>A</span>';
    const foreColor = document.createElement('input');
    foreColor.type = 'color';
    foreColor.className = 'msw-color-input';
    foreColor.value = '#0f172a';
    colorWrap.appendChild(foreColor);

    const hiliteWrap = document.createElement('label');
    hiliteWrap.className = 'msw-color-wrap';
    hiliteWrap.title = 'Text Highlight Color';
    hiliteWrap.innerHTML = '<i class="fa-solid fa-highlighter"></i>';
    const hiliteColor = document.createElement('input');
    hiliteColor.type = 'color';
    hiliteColor.className = 'msw-color-input';
    hiliteColor.value = '#fef08a';
    hiliteWrap.appendChild(hiliteColor);

    const btnUl = buildButton('<i class="fa-solid fa-list-ul"></i>', 'Bullets', 'insertUnorderedList');
    const btnOl = buildButton('<i class="fa-solid fa-list-ol"></i>', 'Numbering', 'insertOrderedList');
    const btnAlignL = buildButton('<i class="fa-solid fa-align-left"></i>', 'Align Left', 'justifyLeft');
    const btnAlignC = buildButton('<i class="fa-solid fa-align-center"></i>', 'Center', 'justifyCenter');
    const btnAlignR = buildButton('<i class="fa-solid fa-align-right"></i>', 'Align Right', 'justifyRight');
    const btnIndent = buildButton('<i class="fa-solid fa-indent"></i>', 'Increase Indent', 'indent');
    const btnOutdent = buildButton('<i class="fa-solid fa-outdent"></i>', 'Decrease Indent', 'outdent');

    const btnLink = buildButton('<i class="fa-solid fa-link"></i>', 'Insert Link', 'createLink');
    const btnHr = buildButton('<i class="fa-solid fa-minus"></i>', 'Horizontal Line', 'insertHorizontalRule');

    ribbon.appendChild(createGroup('History', [btnUndo, btnRedo, btnClear]));
    ribbon.appendChild(createGroup('Styles', [blockSelect, fontSelect, sizeSelect]));
    ribbon.appendChild(
      createGroup('Font', [btnBold, btnItalic, btnUnderline, btnStrike, colorWrap, hiliteWrap])
    );
    ribbon.appendChild(
      createGroup('Paragraph', [btnUl, btnOl, btnAlignL, btnAlignC, btnAlignR, btnOutdent, btnIndent])
    );
    ribbon.appendChild(createGroup('Insert', [btnLink, btnHr]));

    // Ruler
    const ruler = document.createElement('div');
    ruler.className = 'msw-ruler';
    ruler.innerHTML = '<div class="msw-ruler-track"></div>';

    // Desk & Editable Sheet
    const desk = document.createElement('div');
    desk.className = 'msw-desk';
    const editor = document.createElement('div');
    editor.className = 'msw-page';
    editor.contentEditable = 'true';
    editor.setAttribute('role', 'textbox');
    editor.setAttribute('aria-multiline', 'true');
    editor.dataset.placeholder = placeholder;
    editor.innerHTML = normalizeInitialHtml(textarea.value);
    desk.appendChild(editor);

    // Status Bar
    const statusbar = document.createElement('div');
    statusbar.className = 'msw-statusbar';
    const statusLeft = document.createElement('div');
    statusLeft.className = 'msw-status-left';
    const pageInfo = document.createElement('span');
    pageInfo.textContent = 'Page 1 of 1';
    const wordCounter = document.createElement('span');
    statusLeft.append(pageInfo, wordCounter);

    const statusRight = document.createElement('div');
    statusRight.className = 'msw-status-right';
    statusRight.innerHTML = '<span><i class="fa-solid fa-book-open"></i> Print Layout</span><span>100%</span>';
    statusbar.append(statusLeft, statusRight);

    shell.append(titlebar, ribbon, ruler, desk, statusbar);
    textarea.parentNode.insertBefore(shell, textarea.nextSibling);

    function syncToTextarea() {
      const text = (editor.innerText || '').replace(/\u00a0/g, ' ').trim();
      const html = editor.innerHTML.trim();
      textarea.value = text ? html : '';
      const words = countWords(text);
      const chars = text.length;
      wordCounter.textContent = words + (words === 1 ? ' word' : ' words') + ' • ' + chars + ' chars';
    }

    function updateActiveStates() {
      [btnBold, btnItalic, btnUnderline, btnStrike, btnUl, btnOl, btnAlignL, btnAlignC, btnAlignR].forEach(
        (b) => {
          try {
            b.classList.toggle('is-active', document.queryCommandState(b.dataset.cmd));
          } catch (_) {}
        }
      );
    }

    ribbon.addEventListener('mousedown', (e) => {
      if (e.target.closest('button')) {
        e.preventDefault(); // Keep editor selection intact
      }
    });

    ribbon.addEventListener('click', (e) => {
      const btn = e.target.closest('button.msw-btn');
      if (!btn) return;
      const cmd = btn.dataset.cmd;
      editor.focus();
      if (cmd === 'createLink') {
        const url = window.prompt('Enter link URL (https://...):', 'https://');
        if (url && /^https?:\/\//i.test(url.trim())) {
          document.execCommand('createLink', false, url.trim());
        }
      } else {
        document.execCommand(cmd, false, btn.dataset.arg || null);
      }
      syncToTextarea();
      updateActiveStates();
    });

    fontSelect.addEventListener('change', () => {
      editor.focus();
      document.execCommand('fontName', false, fontSelect.value);
      syncToTextarea();
    });

    sizeSelect.addEventListener('change', () => {
      editor.focus();
      document.execCommand('fontSize', false, sizeSelect.value);
      syncToTextarea();
    });

    blockSelect.addEventListener('change', () => {
      editor.focus();
      document.execCommand('formatBlock', false, blockSelect.value);
      syncToTextarea();
    });

    foreColor.addEventListener('input', () => {
      editor.focus();
      document.execCommand('foreColor', false, foreColor.value);
      syncToTextarea();
    });

    hiliteColor.addEventListener('input', () => {
      editor.focus();
      document.execCommand('hiliteColor', false, hiliteColor.value);
      syncToTextarea();
    });

    editor.addEventListener('input', () => {
      syncToTextarea();
      updateActiveStates();
    });
    editor.addEventListener('keyup', updateActiveStates);
    editor.addEventListener('mouseup', updateActiveStates);

    const form = textarea.closest('form');
    if (form) {
      form.addEventListener('submit', (e) => {
        syncToTextarea();
        if (isRequired && !textarea.value.trim()) {
          e.preventDefault();
          editor.focus();
          shell.style.borderColor = '#ef4444';
          window.alert('Please enter your message/description before submitting.');
        } else {
          shell.style.borderColor = '#cbd5e1';
        }
      });
    }

    syncToTextarea();
  }

  function scanAndInit(root) {
    const scope = root || document;
    const targets = scope.querySelectorAll(
      'textarea[data-msword-editor], ' +
        'body.app-support textarea#id_description, ' +
        'body.app-support textarea#id_message, ' +
        'body.app-support textarea[id^="id_replies-"][id$="-message"]'
    );
    targets.forEach(enhanceTextarea);
  }

  document.addEventListener('DOMContentLoaded', () => {
    scanAndInit(document);

    // Watch for newly added Django Admin inline rows ("Add another Ticket reply")
    if (document.body && document.body.classList.contains('app-support')) {
      const observer = new MutationObserver((mutations) => {
        mutations.forEach((m) => {
          m.addedNodes.forEach((node) => {
            if (node.nodeType === 1) scanAndInit(node);
          });
        });
      });
      observer.observe(document.body, { childList: true, subtree: true });
    }
  });
})();
