// PureFileConverter: tools that run 100% in the visitor's browser (no upload, no size cap, no server cost).
// Libraries are self-hosted in /static/vendor: pdf-lib (MIT), fflate (MIT), pdf.js (Apache-2.0).
// Modes: merge, split, rotate, compress-image, images-to-pdf, organize, sign.
(function () {
  'use strict';

  const root = document.getElementById('localTool');
  if (!root) return;
  const MODE = root.dataset.mode;
  const MAX_BYTES = 500 * 1024 * 1024; // protects phones from running out of memory
  const PDFJS_SRC = '/static/vendor/pdfjs-4.10.38.min.js';
  const PDFJS_WORKER = '/static/vendor/pdfjs-4.10.38.worker.min.js';
  const SIG_KEY = 'pfc_signature_v1';

  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('fileInput');
  const loadingIndicator = document.getElementById('loadingIndicator');
  const loadingText = document.getElementById('loadingText');
  const errorMsg = document.getElementById('errorMsg');
  const work = document.getElementById('localWork');
  const result = document.getElementById('localResult');
  const resultText = document.getElementById('localResultText');
  const downloadLink = document.getElementById('localDownload');
  const againBtn = document.getElementById('localAgain');
  const privacyNote = document.getElementById('privacyNote');
  const optionIds = ['pagesInput', 'angleInput', 'qualityInput', 'pageSizeInput'];
  let lastUrl = null;
  let busy = false;

  // ------------------------------------------------------------------ helpers
  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    Object.entries(attrs || {}).forEach(([k, v]) => {
      if (k === 'text') node.textContent = v;
      else if (k === 'class') node.className = v;
      else if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
      else if (v !== false && v !== null && v !== undefined) node.setAttribute(k, v === true ? '' : v);
    });
    (children || []).forEach((c) => c && node.appendChild(typeof c === 'string' ? document.createTextNode(c) : c));
    return node;
  }

  function icon(name) { return el('i', { class: 'fa-solid ' + name, 'aria-hidden': 'true' }); }

  function fmtBytes(n) {
    if (n < 1024) return n + ' B';
    if (n < 1024 * 1024) return (n / 1024).toFixed(0) + ' KB';
    return (n / 1024 / 1024).toFixed(1) + ' MB';
  }

  function stem(name) { return (name || 'file').replace(/\.[^.]+$/, '').replace(/[^\w\-. ()]/g, '_').slice(0, 100) || 'file'; }

  function showError(message) {
    errorMsg.textContent = message;
    errorMsg.classList.remove('hidden');
  }
  function clearError() { errorMsg.classList.add('hidden'); }

  function setLoading(text) {
    if (text) {
      loadingText.textContent = text;
      loadingIndicator.classList.remove('hidden');
    } else {
      loadingIndicator.classList.add('hidden');
    }
  }

  function toggleOptions(hide) {
    optionIds.forEach((id) => { const n = document.getElementById(id); if (n) n.classList.toggle('hidden', hide); });
  }

  function track(name) { if (window.gtag) window.gtag('event', name, { tool: MODE }); }

  function showResult(blob, filename, message) {
    if (lastUrl) URL.revokeObjectURL(lastUrl);
    lastUrl = URL.createObjectURL(blob);
    downloadLink.href = lastUrl;
    downloadLink.download = filename;
    resultText.textContent = message || ('Done! ' + filename + ' (' + fmtBytes(blob.size) + ') is ready.');
    work.classList.add('hidden');
    dropzone.classList.add('hidden');
    if (privacyNote) privacyNote.classList.add('hidden');
    toggleOptions(true);
    setLoading(null);
    result.classList.remove('hidden');
    downloadLink.focus();
    busy = false;
    track('local_tool_done');
  }

  function startOver() {
    result.classList.add('hidden');
    work.classList.add('hidden');
    work.replaceChildren();
    dropzone.classList.remove('hidden');
    if (privacyNote) privacyNote.classList.remove('hidden');
    toggleOptions(false);
    setLoading(null);
    clearError();
    fileInput.value = '';
    busy = false;
    state = freshState();
  }

  function fail(err, fallback) {
    console.error(err);
    setLoading(null);
    busy = false;
    showError((err && err.userMessage) || fallback || 'Something went wrong. Please try a different file.');
  }

  function userError(message) { const e = new Error(message); e.userMessage = message; return e; }

  async function readPdfBytes(file) {
    if (file.size > MAX_BYTES) throw userError(file.name + ' is larger than 500 MB, which is more than most browsers can handle.');
    const bytes = new Uint8Array(await file.arrayBuffer());
    const head = new TextDecoder('latin1').decode(bytes.subarray(0, 1024));
    if (head.indexOf('%PDF-') === -1) throw userError(file.name + " doesn't look like a PDF file.");
    return bytes;
  }

  async function loadPdfLib(bytes, name) {
    try {
      return await PDFLib.PDFDocument.load(bytes, { updateMetadata: false });
    } catch (err) {
      if (/encrypt/i.test(String(err && err.message))) {
        throw userError(name + ' is password-protected. Remove the password first with the free Unlock PDF tool, then try again.');
      }
      throw userError(name + " couldn't be read. It may be damaged; try opening and re-saving it in your PDF reader.");
    }
  }

  function savePdf(doc) { return doc.save({ useObjectStreams: true }); }
  function pdfBlob(bytes) { return new Blob([bytes], { type: 'application/pdf' }); }

  let pdfjsPromise = null;
  function loadPdfJs() {
    if (!pdfjsPromise) {
      pdfjsPromise = import(PDFJS_SRC).then((lib) => {
        lib.GlobalWorkerOptions.workerSrc = PDFJS_WORKER;
        return lib;
      }).catch((err) => { pdfjsPromise = null; throw err; });
    }
    return pdfjsPromise;
  }

  async function openPdfJs(bytes, name) {
    const lib = await loadPdfJs();
    try {
      // pdf.js may transfer (detach) the buffer it gets, so give it a copy.
      return await lib.getDocument({ data: bytes.slice(), isEvalSupported: false }).promise;
    } catch (err) {
      if (err && err.name === 'PasswordException') {
        throw userError(name + ' is password-protected. Remove the password first with the free Unlock PDF tool, then try again.');
      }
      throw userError(name + " couldn't be read. It may be damaged; try opening and re-saving it in your PDF reader.");
    }
  }

  async function renderPage(pdf, pageNo, width) {
    const page = await pdf.getPage(pageNo);
    const base = page.getViewport({ scale: 1 });
    const scale = width / base.width;
    const viewport = page.getViewport({ scale: scale * (window.devicePixelRatio > 1 ? 2 : 1) });
    const canvas = el('canvas', { width: Math.round(viewport.width), height: Math.round(viewport.height) });
    await page.render({ canvasContext: canvas.getContext('2d'), viewport }).promise;
    return { canvas, viewport, page };
  }

  // "1-3, 7" -> [0,1,2,6], in the order typed. Same rules as the server version.
  function parsePages(spec, n) {
    const bad = userError('Invalid page selection. Use page numbers between 1 and ' + n + ', for example 1-3, 5.');
    const out = [];
    spec.split(',').forEach((part) => {
      const m = part.trim().match(/^(\d{1,6})(?:\s*-\s*(\d{1,6}))?$/);
      if (!m) throw bad;
      const a = parseInt(m[1], 10), b = m[2] ? parseInt(m[2], 10) : a;
      if (!(a >= 1 && a <= b && b <= n)) throw bad;
      for (let i = a - 1; i < b; i++) out.push(i);
    });
    if (!out.length) throw bad;
    return out;
  }

  function moveItem(list, from, to) {
    if (to < 0 || to >= list.length || from === to) return;
    const [item] = list.splice(from, 1);
    list.splice(to, 0, item);
  }

  // Drag-to-reorder for a list of elements carrying data-index. Arrow buttons cover keyboard and touch users.
  function makeSortable(container, list, rerender) {
    let dragFrom = null;
    container.querySelectorAll('[data-index]').forEach((node) => {
      node.draggable = true;
      node.addEventListener('dragstart', (e) => {
        dragFrom = Number(node.dataset.index);
        node.classList.add('pfc-dragging');
        e.dataTransfer.effectAllowed = 'move';
        e.dataTransfer.setData('text/plain', String(dragFrom));
      });
      node.addEventListener('dragend', () => node.classList.remove('pfc-dragging'));
      node.addEventListener('dragover', (e) => { if (dragFrom !== null) { e.preventDefault(); node.classList.add('pfc-dragover'); } });
      node.addEventListener('dragleave', () => node.classList.remove('pfc-dragover'));
      node.addEventListener('drop', (e) => {
        if (dragFrom === null) return;
        e.preventDefault();
        e.stopPropagation();
        moveItem(list, dragFrom, Number(node.dataset.index));
        dragFrom = null;
        rerender();
      });
    });
  }

  function actionButton(label, iconName, onClick, disabled) {
    return el('button', { type: 'button', class: 'pfc-btn pfc-green mt-4', onclick: onClick, disabled: !!disabled }, [icon(iconName), ' ' + label]);
  }

  function smallButton(label, iconName, onClick, extra) {
    return el('button', Object.assign({ type: 'button', class: 'pfc-icon-btn', title: label, 'aria-label': label, onclick: onClick }, extra || {}), [icon(iconName)]);
  }

  // ------------------------------------------------------------------ state
  function freshState() { return { files: [], bytes: null, name: '', pages: [], pdf: null, placements: [], pageNo: 1 }; }
  let state = freshState();

  // ------------------------------------------------------------------ merge
  async function mergeAdd(files) {
    setLoading('Reading your PDFs...');
    for (const file of files) {
      try {
        const bytes = await readPdfBytes(file);
        const doc = await loadPdfLib(bytes, file.name);
        state.files.push({ name: file.name, size: file.size, bytes, pages: doc.getPageCount() });
      } catch (err) {
        fail(err);
      }
    }
    setLoading(null);
    mergeRender();
  }

  function mergeRender() {
    const list = el('ul', { class: 'pfc-list', 'aria-label': 'PDF files to merge, in order' });
    state.files.forEach((f, i) => {
      list.appendChild(el('li', { class: 'pfc-row', 'data-index': i }, [
        el('span', { class: 'pfc-grip', 'aria-hidden': 'true' }, [icon('fa-grip-vertical')]),
        el('span', { class: 'pfc-num', text: String(i + 1) }),
        el('span', { class: 'pfc-name' }, [el('strong', { text: f.name }), el('small', { text: f.pages + (f.pages === 1 ? ' page' : ' pages') + ' · ' + fmtBytes(f.size) })]),
        smallButton('Move ' + f.name + ' up', 'fa-arrow-up', () => { moveItem(state.files, i, i - 1); mergeRender(); }, { disabled: i === 0 }),
        smallButton('Move ' + f.name + ' down', 'fa-arrow-down', () => { moveItem(state.files, i, i + 1); mergeRender(); }, { disabled: i === state.files.length - 1 }),
        smallButton('Remove ' + f.name, 'fa-xmark', () => { state.files.splice(i, 1); mergeRender(); }),
      ]));
    });
    const total = state.files.reduce((s, f) => s + f.pages, 0);
    work.replaceChildren(
      el('p', { class: 'pfc-hint', text: state.files.length < 2 ? 'Add at least one more PDF to merge.' : 'Drag the files, or use the arrows, to set the order. ' + total + ' pages in total.' }),
      list,
      el('button', { type: 'button', class: 'pfc-link-btn', onclick: () => fileInput.click() }, [icon('fa-plus'), ' Add more PDFs']),
      actionButton('Merge ' + state.files.length + ' PDFs', 'fa-object-group', mergeRun, state.files.length < 2),
    );
    makeSortable(list, state.files, mergeRender);
    dropzone.classList.add('hidden');
    work.classList.remove('hidden');
    if (!state.files.length) startOver();
  }

  async function mergeRun() {
    if (busy) return;
    busy = true;
    clearError();
    setLoading('Merging your PDFs...');
    try {
      const out = await PDFLib.PDFDocument.create();
      for (const f of state.files) {
        const src = await loadPdfLib(f.bytes, f.name);
        const copied = await out.copyPages(src, src.getPageIndices());
        copied.forEach((p) => out.addPage(p));
      }
      showResult(pdfBlob(await savePdf(out)), 'merged.pdf');
    } catch (err) { fail(err, 'The PDFs could not be merged. Please check the files and try again.'); }
  }

  // ------------------------------------------------------------------ single-PDF modes (split, rotate)
  async function singlePdfReady(file) {
    setLoading('Reading ' + file.name + '...');
    try {
      const bytes = await readPdfBytes(file);
      const doc = await loadPdfLib(bytes, file.name);
      state.bytes = bytes; state.name = file.name;
      const n = doc.getPageCount();
      setLoading(null);
      const label = MODE === 'split' ? 'Split PDF' : 'Rotate PDF';
      work.replaceChildren(
        el('div', { class: 'pfc-row' }, [
          el('span', { class: 'pfc-grip', 'aria-hidden': 'true' }, [icon('fa-file-pdf')]),
          el('span', { class: 'pfc-name' }, [el('strong', { text: file.name }), el('small', { text: n + (n === 1 ? ' page' : ' pages') + ' · ' + fmtBytes(file.size) })]),
          smallButton('Choose a different file', 'fa-xmark', startOver),
        ]),
        actionButton(label, MODE === 'split' ? 'fa-scissors' : 'fa-rotate', MODE === 'split' ? splitRun : rotateRun),
      );
      dropzone.classList.add('hidden');
      work.classList.remove('hidden');
    } catch (err) { fail(err); fileInput.value = ''; }
  }

  async function splitRun() {
    if (busy) return;
    busy = true; clearError();
    setLoading('Splitting your PDF...');
    try {
      const src = await loadPdfLib(state.bytes, state.name);
      const n = src.getPageCount();
      const spec = (document.getElementById('pagesValue').value || '').trim();
      const base = stem(state.name);
      if (spec) {
        const out = await PDFLib.PDFDocument.create();
        const pages = await out.copyPages(src, parsePages(spec, n));
        pages.forEach((p) => out.addPage(p));
        showResult(pdfBlob(await savePdf(out)), base + '_pages.pdf');
        return;
      }
      if (n === 1) throw userError('This PDF has only one page, so there is nothing to split.');
      const files = {};
      for (let i = 0; i < n; i++) {
        setLoading('Saving page ' + (i + 1) + ' of ' + n + '...');
        const out = await PDFLib.PDFDocument.create();
        const [p] = await out.copyPages(src, [i]);
        out.addPage(p);
        files[base + '-page-' + (i + 1) + '.pdf'] = await savePdf(out);
      }
      const zip = fflate.zipSync(files, { level: 0 });
      showResult(new Blob([zip], { type: 'application/zip' }), base + '_split.zip', 'Done! ' + n + ' single-page PDFs are in ' + base + '_split.zip (' + fmtBytes(zip.length) + ').');
    } catch (err) { fail(err, 'The PDF could not be split. Please check the page numbers and try again.'); }
  }

  async function rotateRun() {
    if (busy) return;
    busy = true; clearError();
    setLoading('Rotating your PDF...');
    try {
      const doc = await loadPdfLib(state.bytes, state.name);
      const angle = parseInt(document.getElementById('angleSelect').value, 10);
      doc.getPages().forEach((p) => p.setRotation(PDFLib.degrees((p.getRotation().angle + angle) % 360)));
      showResult(pdfBlob(await savePdf(doc)), stem(state.name) + '_rotated.pdf');
    } catch (err) { fail(err, 'The PDF could not be rotated. Please try a different file.'); }
  }

  // ------------------------------------------------------------------ compress image
  function canvasToBlob(canvas, type, quality) {
    return new Promise((resolve, reject) => canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('encode failed'))), type, quality));
  }

  async function drawImageFile(file, maxSide, background) {
    const bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
    const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
    const w = Math.max(1, Math.round(bitmap.width * scale)), h = Math.max(1, Math.round(bitmap.height * scale));
    const canvas = el('canvas', { width: w, height: h });
    const ctx = canvas.getContext('2d');
    if (background) { ctx.fillStyle = background; ctx.fillRect(0, 0, w, h); }
    ctx.drawImage(bitmap, 0, 0, w, h);
    if (bitmap.close) bitmap.close();
    return canvas;
  }

  async function compressImage(file) {
    if (busy) return;
    clearError();
    if (!/^image\/(jpeg|png|webp)$/.test(file.type)) { showError('Please choose a JPG, PNG or WebP image.'); fileInput.value = ''; return; }
    if (file.size > MAX_BYTES) { showError('That image is larger than 500 MB.'); fileInput.value = ''; return; }
    busy = true;
    dropzone.classList.add('hidden');
    toggleOptions(true);
    setLoading('Compressing your image...');
    try {
      let q = parseInt(document.getElementById('qualityValue').value, 10);
      if (!(q >= 1 && q <= 100)) q = 70;
      // PNG has no quality setting, so PNG photos are saved as JPG (transparent areas become white).
      const wantType = file.type === 'image/webp' ? 'image/webp' : 'image/jpeg';
      const canvas = await drawImageFile(file, 16384, wantType === 'image/jpeg' ? '#ffffff' : null);
      let blob = await canvasToBlob(canvas, wantType, q / 100);
      if (blob.type !== wantType) blob = await canvasToBlob(canvas, 'image/jpeg', q / 100); // Safari can't write WebP
      const ext = blob.type === 'image/webp' ? 'webp' : 'jpg';
      const name = stem(file.name) + '_compressed.' + ext;
      if (blob.size >= file.size) {
        showResult(file, file.name, 'This image is already well compressed: a smaller copy would not be smaller, so you can keep the original (' + fmtBytes(file.size) + '). Try a lower quality value for a smaller file.');
        return;
      }
      const saved = Math.max(0, Math.round((1 - blob.size / file.size) * 100));
      showResult(blob, name, 'Done! ' + fmtBytes(file.size) + ' → ' + fmtBytes(blob.size) + (saved ? ' (' + saved + '% smaller).' : '.'));
    } catch (err) {
      fail(err, 'This image could not be read. Please try a different JPG, PNG or WebP file.');
      dropzone.classList.remove('hidden');
      toggleOptions(false);
      fileInput.value = '';
    }
  }

  // ------------------------------------------------------------------ images to PDF
  function imagesAdd(files) {
    clearError();
    Array.from(files).forEach((file) => {
      if (!/^image\/(jpeg|png|webp)$/.test(file.type)) { showError(file.name + ' was skipped: please use JPG, PNG or WebP images.'); return; }
      if (file.size > MAX_BYTES) { showError(file.name + ' was skipped: it is larger than 500 MB.'); return; }
      state.files.push({ file, name: file.name, url: URL.createObjectURL(file) });
    });
    imagesRender();
  }

  function imagesRender() {
    if (!state.files.length) { startOver(); return; }
    const grid = el('ul', { class: 'pfc-grid', 'aria-label': 'Images, in page order' });
    state.files.forEach((f, i) => {
      grid.appendChild(el('li', { class: 'pfc-card', 'data-index': i }, [
        el('div', { class: 'pfc-thumb' }, [el('img', { src: f.url, alt: 'Page ' + (i + 1) + ': ' + f.name, draggable: 'false' })]),
        el('span', { class: 'pfc-card-label', text: 'Page ' + (i + 1) }),
        el('div', { class: 'pfc-card-actions' }, [
          smallButton('Move ' + f.name + ' earlier', 'fa-arrow-left', () => { moveItem(state.files, i, i - 1); imagesRender(); }, { disabled: i === 0 }),
          smallButton('Move ' + f.name + ' later', 'fa-arrow-right', () => { moveItem(state.files, i, i + 1); imagesRender(); }, { disabled: i === state.files.length - 1 }),
          smallButton('Remove ' + f.name, 'fa-trash', () => { URL.revokeObjectURL(f.url); state.files.splice(i, 1); imagesRender(); }),
        ]),
      ]));
    });
    work.replaceChildren(
      el('p', { class: 'pfc-hint', text: 'Drag the pictures, or use the arrows, to set the page order.' }),
      grid,
      el('button', { type: 'button', class: 'pfc-link-btn', onclick: () => fileInput.click() }, [icon('fa-plus'), ' Add more images']),
      actionButton('Create PDF (' + state.files.length + (state.files.length === 1 ? ' page)' : ' pages)'), 'fa-file-pdf', imagesRun),
    );
    makeSortable(grid, state.files, imagesRender);
    dropzone.classList.add('hidden');
    work.classList.remove('hidden');
  }

  const PAGE_SIZES = { a4: [595.28, 841.89], letter: [612, 792] };

  async function imagesRun() {
    if (busy) return;
    busy = true; clearError();
    try {
      const sizeSel = document.getElementById('pageSizeSelect');
      const size = sizeSel ? sizeSel.value : 'fit';
      const doc = await PDFLib.PDFDocument.create();
      for (let i = 0; i < state.files.length; i++) {
        setLoading('Adding image ' + (i + 1) + ' of ' + state.files.length + '...');
        const f = state.files[i];
        const isPng = f.file.type === 'image/png';
        const canvas = await drawImageFile(f.file, 4000, isPng ? null : '#ffffff');
        const blob = await canvasToBlob(canvas, isPng ? 'image/png' : 'image/jpeg', 0.92);
        const bytes = new Uint8Array(await blob.arrayBuffer());
        const img = isPng ? await doc.embedPng(bytes) : await doc.embedJpg(bytes);
        let pw, ph, dw, dh;
        if (size === 'fit') {
          const s = Math.min(0.75, 1190 / Math.max(img.width, img.height)); // 96 dpi, capped near A3
          pw = dw = img.width * s; ph = dh = img.height * s;
        } else {
          const [a, b] = PAGE_SIZES[size];
          const landscape = img.width > img.height;
          pw = landscape ? b : a; ph = landscape ? a : b;
          const margin = 28;
          const s = Math.min((pw - 2 * margin) / img.width, (ph - 2 * margin) / img.height);
          dw = img.width * s; dh = img.height * s;
        }
        const page = doc.addPage([pw, ph]);
        page.drawImage(img, { x: (pw - dw) / 2, y: (ph - dh) / 2, width: dw, height: dh });
      }
      const name = state.files.length === 1 ? stem(state.files[0].name) + '.pdf' : 'images.pdf';
      showResult(pdfBlob(await savePdf(doc)), name);
    } catch (err) { fail(err, 'One of the images could not be read. Please remove it and try again.'); }
  }

  // ------------------------------------------------------------------ organize pages
  async function organizeOpen(file) {
    setLoading('Reading ' + file.name + '...');
    try {
      const bytes = await readPdfBytes(file);
      const doc = await loadPdfLib(bytes, file.name);
      state.bytes = bytes; state.name = file.name;
      state.pages = doc.getPages().map((p, i) => ({ index: i, rotate: 0, base: p.getRotation().angle, thumb: null }));
      setLoading('Loading page previews...');
      state.pdf = await openPdfJs(bytes, file.name);
      setLoading(null);
      organizeRender();
      // Thumbnails render one by one so long documents stay responsive.
      for (const p of state.pages) {
        if (!state.pdf) return;
        const { canvas } = await renderPage(state.pdf, p.index + 1, 140);
        p.thumb = canvas.toDataURL('image/jpeg', 0.7);
        const img = work.querySelector('img[data-page="' + p.index + '"]');
        if (img) { img.src = p.thumb; img.classList.remove('pfc-loading'); }
      }
    } catch (err) { fail(err); startOver(); }
  }

  function organizeRender() {
    const grid = el('ul', { class: 'pfc-grid', 'aria-label': 'Pages, in order' });
    state.pages.forEach((p, i) => {
      grid.appendChild(el('li', { class: 'pfc-card', 'data-index': i }, [
        el('div', { class: 'pfc-thumb' }, [el('img', {
          src: p.thumb || 'data:image/gif;base64,R0lGODlhAQABAAAAACw=', 'data-page': p.index, class: p.thumb ? '' : 'pfc-loading',
          alt: 'Original page ' + (p.index + 1), draggable: 'false', style: 'transform: rotate(' + p.rotate + 'deg)',
        })]),
        el('span', { class: 'pfc-card-label', text: (i + 1) + (p.index !== i ? ' (was ' + (p.index + 1) + ')' : '') }),
        el('div', { class: 'pfc-card-actions' }, [
          smallButton('Move page ' + (p.index + 1) + ' earlier', 'fa-arrow-left', () => { moveItem(state.pages, i, i - 1); organizeRender(); }, { disabled: i === 0 }),
          smallButton('Rotate page ' + (p.index + 1), 'fa-rotate-right', () => { p.rotate = (p.rotate + 90) % 360; organizeRender(); }),
          smallButton('Delete page ' + (p.index + 1), 'fa-trash', () => {
            if (state.pages.length === 1) { showError('A PDF needs at least one page.'); return; }
            state.pages.splice(i, 1); organizeRender();
          }),
          smallButton('Move page ' + (p.index + 1) + ' later', 'fa-arrow-right', () => { moveItem(state.pages, i, i + 1); organizeRender(); }, { disabled: i === state.pages.length - 1 }),
        ]),
      ]));
    });
    work.replaceChildren(
      el('div', { class: 'pfc-row' }, [
        el('span', { class: 'pfc-grip', 'aria-hidden': 'true' }, [icon('fa-file-pdf')]),
        el('span', { class: 'pfc-name' }, [el('strong', { text: state.name }), el('small', { text: state.pages.length + ' pages · drag to reorder, rotate or delete' })]),
        smallButton('Choose a different file', 'fa-xmark', startOver),
      ]),
      grid,
      actionButton('Save PDF', 'fa-floppy-disk', organizeRun),
    );
    makeSortable(grid, state.pages, organizeRender);
    dropzone.classList.add('hidden');
    work.classList.remove('hidden');
  }

  async function organizeRun() {
    if (busy) return;
    busy = true; clearError();
    setLoading('Saving your PDF...');
    try {
      const src = await loadPdfLib(state.bytes, state.name);
      const out = await PDFLib.PDFDocument.create();
      const copied = await out.copyPages(src, state.pages.map((p) => p.index));
      copied.forEach((page, i) => {
        const p = state.pages[i];
        if (p.rotate) page.setRotation(PDFLib.degrees((p.base + p.rotate) % 360));
        out.addPage(page);
      });
      showResult(pdfBlob(await savePdf(out)), stem(state.name) + '_organized.pdf');
    } catch (err) { fail(err, 'The PDF could not be saved. Please try a different file.'); }
  }

  // ------------------------------------------------------------------ sign
  const sig = { dataUrl: null, color: '#111827', mode: 'draw', remember: true };

  // Only ever accept a PNG data URL we wrote ourselves; anything else in storage is discarded.
  const SIG_RE = /^data:image\/png;base64,[A-Za-z0-9+/]+=*$/;
  function loadSavedSignature() {
    try {
      const v = localStorage.getItem(SIG_KEY);
      if (v && SIG_RE.test(v) && v.length < 2000000) return v;
      if (v) localStorage.removeItem(SIG_KEY);
    } catch (e) { /* storage blocked */ }
    return null;
  }
  function saveSignature(url) {
    try { if (url) localStorage.setItem(SIG_KEY, url); else localStorage.removeItem(SIG_KEY); } catch (e) { /* private mode */ }
  }

  // Crop transparent borders so the placed signature has a tight box.
  function trimCanvas(canvas) {
    const ctx = canvas.getContext('2d');
    const { width, height } = canvas;
    const data = ctx.getImageData(0, 0, width, height).data;
    let x0 = width, y0 = height, x1 = -1, y1 = -1;
    for (let y = 0; y < height; y++) {
      for (let x = 0; x < width; x++) {
        if (data[(y * width + x) * 4 + 3] > 10) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      }
    }
    if (x1 < 0) return null;
    const pad = 4;
    x0 = Math.max(0, x0 - pad); y0 = Math.max(0, y0 - pad); x1 = Math.min(width - 1, x1 + pad); y1 = Math.min(height - 1, y1 + pad);
    const out = el('canvas', { width: x1 - x0 + 1, height: y1 - y0 + 1 });
    out.getContext('2d').drawImage(canvas, x0, y0, out.width, out.height, 0, 0, out.width, out.height);
    return out;
  }

  function signSetup() {
    const saved = loadSavedSignature();
    const pad = el('canvas', { width: 600, height: 200, class: 'pfc-pad', 'aria-label': 'Signature drawing area. Draw with your mouse, finger or stylus.' });
    const pctx = pad.getContext('2d');
    let drawing = false, last = null, hasInk = false;
    function pos(e) { const r = pad.getBoundingClientRect(); return { x: (e.clientX - r.left) * pad.width / r.width, y: (e.clientY - r.top) * pad.height / r.height }; }
    pad.addEventListener('pointerdown', (e) => { drawing = true; last = pos(e); pad.setPointerCapture(e.pointerId); e.preventDefault(); });
    pad.addEventListener('pointermove', (e) => {
      if (!drawing) return;
      const p = pos(e);
      pctx.strokeStyle = sig.color; pctx.lineWidth = 3.2; pctx.lineCap = 'round'; pctx.lineJoin = 'round';
      pctx.beginPath(); pctx.moveTo(last.x, last.y); pctx.lineTo(p.x, p.y); pctx.stroke();
      last = p; hasInk = true;
    });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach((t) => pad.addEventListener(t, () => { drawing = false; }));

    const typed = el('input', { type: 'text', id: 'sigTyped', class: 'pfc-input', maxlength: '60', placeholder: 'Type your name', autocomplete: 'name' });
    const font = el('select', { id: 'sigFont', class: 'pfc-select' }, [
      el('option', { value: "'Segoe Script', 'Brush Script MT', 'Lucida Handwriting', cursive", text: 'Script' }),
      el('option', { value: "'Brush Script MT', 'Segoe Script', cursive", text: 'Brush' }),
      el('option', { value: "Georgia, 'Times New Roman', serif", text: 'Classic' }),
    ]);
    function typedCanvas() {
      const text = typed.value.trim();
      if (!text) return null;
      const c = el('canvas', { width: 900, height: 220 });
      const ctx = c.getContext('2d');
      ctx.fillStyle = sig.color; ctx.textBaseline = 'middle';
      let px = 110;
      ctx.font = 'italic ' + px + 'px ' + font.value;
      while (ctx.measureText(text).width > 860 && px > 30) { px -= 6; ctx.font = 'italic ' + px + 'px ' + font.value; }
      ctx.fillText(text, 20, 110);
      return c;
    }

    const drawPanel = el('div', { id: 'sigDrawPanel' }, [pad, el('button', { type: 'button', class: 'pfc-link-btn', onclick: () => { pctx.clearRect(0, 0, pad.width, pad.height); hasInk = false; } }, [icon('fa-eraser'), ' Clear'])]);
    const typePanel = el('div', { id: 'sigTypePanel', class: 'hidden' }, [
      el('label', { for: 'sigTyped', class: 'pfc-label', text: 'Your name' }), typed,
      el('label', { for: 'sigFont', class: 'pfc-label', text: 'Style' }), font,
    ]);
    const tabDraw = el('button', { type: 'button', class: 'pfc-tab pfc-tab-on', 'aria-pressed': 'true', text: 'Draw' });
    const tabType = el('button', { type: 'button', class: 'pfc-tab', 'aria-pressed': 'false', text: 'Type' });
    function setTab(m) {
      sig.mode = m;
      drawPanel.classList.toggle('hidden', m !== 'draw'); typePanel.classList.toggle('hidden', m !== 'type');
      tabDraw.classList.toggle('pfc-tab-on', m === 'draw'); tabType.classList.toggle('pfc-tab-on', m === 'type');
      tabDraw.setAttribute('aria-pressed', String(m === 'draw')); tabType.setAttribute('aria-pressed', String(m === 'type'));
    }
    tabDraw.addEventListener('click', () => setTab('draw'));
    tabType.addEventListener('click', () => setTab('type'));

    const colors = el('div', { class: 'pfc-colors', role: 'group', 'aria-label': 'Ink color' }, [['#111827', 'Black'], ['#1d4ed8', 'Blue']].map(([c, n]) =>
      el('button', { type: 'button', class: 'pfc-swatch' + (c === sig.color ? ' pfc-swatch-on' : ''), style: 'background:' + c, 'aria-label': n + ' ink', onclick: (e) => {
        sig.color = c; colors.querySelectorAll('.pfc-swatch').forEach((s) => s.classList.remove('pfc-swatch-on')); e.currentTarget.classList.add('pfc-swatch-on');
      } })));
    const remember = el('input', { type: 'checkbox', id: 'sigRemember', checked: true });
    const savedBox = saved ? el('div', { class: 'pfc-saved' }, [
      el('img', { src: saved, alt: 'Your saved signature', class: 'pfc-saved-img' }),
      el('div', {}, [
        el('button', { type: 'button', class: 'pfc-btn pfc-green', onclick: () => { sig.dataUrl = saved; signAskPdf(); } }, [icon('fa-check'), ' Use my saved signature']),
        el('button', { type: 'button', class: 'pfc-link-btn', onclick: (e) => { saveSignature(null); e.currentTarget.closest('.pfc-saved').remove(); } }, [icon('fa-trash'), ' Forget saved signature']),
      ]),
    ]) : null;

    work.replaceChildren(
      el('h2', { class: 'pfc-step', text: 'Step 1: Create your signature' }),
      savedBox || el('span'),
      el('div', { class: 'pfc-tabs' }, [tabDraw, tabType, colors]),
      drawPanel, typePanel,
      el('div', { class: 'pfc-check' }, [remember, el('label', { for: 'sigRemember', text: 'Remember my signature on this device (stored only in this browser)' })]),
      actionButton('Next: choose the PDF', 'fa-arrow-right', () => {
        clearError();
        const source = sig.mode === 'draw' ? (hasInk ? pad : null) : typedCanvas();
        const trimmed = source && trimCanvas(source);
        if (!trimmed) { showError(sig.mode === 'draw' ? 'Please draw your signature first.' : 'Please type your name first.'); return; }
        sig.dataUrl = trimmed.toDataURL('image/png');
        saveSignature(remember.checked ? sig.dataUrl : null);
        signAskPdf();
      }),
    );
    dropzone.classList.add('hidden');
    if (privacyNote) privacyNote.classList.remove('hidden');
    work.classList.remove('hidden');
  }

  function signAskPdf() {
    work.classList.add('hidden');
    dropzone.classList.remove('hidden');
    dropzone.focus();
  }

  async function signOpen(file) {
    setLoading('Reading ' + file.name + '...');
    try {
      const bytes = await readPdfBytes(file);
      await loadPdfLib(bytes, file.name);
      state.bytes = bytes; state.name = file.name; state.placements = []; state.pageNo = 1;
      state.pdf = await openPdfJs(bytes, file.name);
      setLoading(null);
      dropzone.classList.add('hidden');
      await signRender();
    } catch (err) { fail(err); fileInput.value = ''; }
  }

  async function signRender() {
    const n = state.pdf.numPages;
    const stage = el('div', { class: 'pfc-stage' });
    const width = Math.min(760, work.clientWidth || root.clientWidth || 700);
    const size = el('input', { type: 'range', id: 'sigSize', min: '8', max: '60', value: String(state.sigWidth || 25) });
    const status = el('p', { class: 'pfc-hint', 'aria-live': 'polite' });
    function updateStatus() {
      const here = state.placements.filter((p) => p.page === state.pageNo).length;
      status.textContent = state.placements.length
        ? state.placements.length + ' signature' + (state.placements.length === 1 ? '' : 's') + ' placed' + (here ? ' (' + here + ' on this page). Drag to adjust.' : '.')
        : 'Click or tap on the page where your signature should go.';
    }
    work.replaceChildren(
      el('h2', { class: 'pfc-step', text: 'Step 2: Click where to sign' }),
      el('div', { class: 'pfc-toolbar' }, [
        smallButton('Previous page', 'fa-chevron-left', () => { if (state.pageNo > 1) { state.pageNo--; signRender(); } }, { disabled: state.pageNo === 1 }),
        el('span', { text: 'Page ' + state.pageNo + ' of ' + n }),
        smallButton('Next page', 'fa-chevron-right', () => { if (state.pageNo < n) { state.pageNo++; signRender(); } }, { disabled: state.pageNo === n }),
        el('label', { for: 'sigSize', class: 'pfc-label-inline', text: 'Size' }), size,
        smallButton('Undo last signature', 'fa-rotate-left', () => { state.placements.pop(); signRender(); }, { disabled: !state.placements.length }),
      ]),
      status, stage,
      el('button', { type: 'button', class: 'pfc-link-btn', onclick: () => { state.placements = []; signSetup(); } }, [icon('fa-pen'), ' Change signature']),
      actionButton('Download signed PDF', 'fa-file-signature', signRun, !state.placements.length),
    );
    work.classList.remove('hidden');
    updateStatus();
    setLoading('Loading page ' + state.pageNo + '...');
    const { canvas, viewport } = await renderPage(state.pdf, state.pageNo, width);
    setLoading(null);
    canvas.className = 'pfc-page';
    stage.appendChild(canvas);
    state.viewport = viewport;
    const sigImg = new Image();
    sigImg.src = sig.dataUrl;
    await sigImg.decode().catch(() => {});
    const aspect = sigImg.naturalHeight / sigImg.naturalWidth || 0.3;

    function placeOverlay(pl) {
      const ov = el('img', { src: sig.dataUrl, alt: 'Your signature', class: 'pfc-sig', draggable: 'false' });
      function layout() {
        ov.style.left = (pl.x * 100) + '%'; ov.style.top = (pl.y * 100) + '%';
        ov.style.width = (pl.w * 100) + '%';
      }
      layout();
      let start = null;
      ov.addEventListener('pointerdown', (e) => {
        e.stopPropagation(); e.preventDefault();
        ov.setPointerCapture(e.pointerId);
        start = { x: e.clientX, y: e.clientY, px: pl.x, py: pl.y };
      });
      ov.addEventListener('pointermove', (e) => {
        if (!start) return;
        const r = stage.getBoundingClientRect();
        pl.x = Math.min(Math.max(0, start.px + (e.clientX - start.x) / r.width), 1 - pl.w);
        pl.y = Math.min(Math.max(0, start.py + (e.clientY - start.y) / r.height), 1 - pl.h);
        layout();
      });
      ov.addEventListener('pointerup', () => { start = null; });
      stage.appendChild(ov);
    }

    state.placements.filter((p) => p.page === state.pageNo).forEach(placeOverlay);
    size.addEventListener('input', () => { state.sigWidth = Number(size.value); });
    canvas.addEventListener('click', (e) => {
      const r = canvas.getBoundingClientRect();
      const w = Number(size.value) / 100;
      const h = w * aspect * (r.width / r.height);
      const pl = {
        page: state.pageNo, w, h,
        x: Math.min(Math.max(0, (e.clientX - r.left) / r.width - w / 2), 1 - w),
        y: Math.min(Math.max(0, (e.clientY - r.top) / r.height - h / 2), 1 - h),
      };
      state.placements.push(pl);
      placeOverlay(pl);
      updateStatus();
      work.querySelector('.pfc-green').disabled = false;
      work.querySelector('[aria-label="Undo last signature"]').disabled = false;
    });
  }

  async function signRun() {
    if (busy || !state.placements.length) return;
    busy = true; clearError();
    setLoading('Adding your signature...');
    try {
      const doc = await loadPdfLib(state.bytes, state.name);
      const png = await doc.embedPng(sig.dataUrl);
      const pages = doc.getPages();
      for (const pl of state.placements) {
        const pjPage = await state.pdf.getPage(pl.page);
        const vp = pjPage.getViewport({ scale: 1 });
        // Map the visual box (fractions of the rendered page) to PDF space. Works for rotated and cropped pages.
        const toPdf = (fx, fy) => vp.convertToPdfPoint(fx * vp.width, fy * vp.height);
        const bl = toPdf(pl.x, pl.y + pl.h), br = toPdf(pl.x + pl.w, pl.y + pl.h), tl = toPdf(pl.x, pl.y);
        const width = Math.hypot(br[0] - bl[0], br[1] - bl[1]);
        const height = Math.hypot(tl[0] - bl[0], tl[1] - bl[1]);
        const angle = Math.atan2(br[1] - bl[1], br[0] - bl[0]) * 180 / Math.PI;
        pages[pl.page - 1].drawImage(png, { x: bl[0], y: bl[1], width, height, rotate: PDFLib.degrees(angle) });
      }
      showResult(pdfBlob(await savePdf(doc)), stem(state.name) + '_signed.pdf');
    } catch (err) { fail(err, 'The signature could not be added. Please try a different file.'); }
  }

  // ------------------------------------------------------------------ wiring
  function handleFiles(fileList) {
    const files = Array.from(fileList || []);
    if (!files.length || busy) return;
    clearError();
    fileInput.value = '';
    if (MODE === 'merge') mergeAdd(files);
    else if (MODE === 'images-to-pdf') imagesAdd(files);
    else if (MODE === 'compress-image') compressImage(files[0]);
    else if (MODE === 'organize') organizeOpen(files[0]);
    else if (MODE === 'sign') signOpen(files[0]);
    else singlePdfReady(files[0]);
  }

  dropzone.addEventListener('click', (e) => { if (e.target !== fileInput) fileInput.click(); });
  dropzone.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fileInput.click(); } });
  dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.classList.add('bg-blue-50', 'border-blue-500'); });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('bg-blue-50', 'border-blue-500'));
  dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.classList.remove('bg-blue-50', 'border-blue-500');
    handleFiles(e.dataTransfer.files);
  });
  // Files dropped on the work area (e.g. more PDFs to merge) are added too.
  work.addEventListener('dragover', (e) => { if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files')) e.preventDefault(); });
  work.addEventListener('drop', (e) => {
    if (e.dataTransfer && e.dataTransfer.files.length && (MODE === 'merge' || MODE === 'images-to-pdf')) { e.preventDefault(); handleFiles(e.dataTransfer.files); }
  });
  fileInput.addEventListener('change', (e) => handleFiles(e.target.files));
  againBtn.addEventListener('click', () => { startOver(); if (MODE === 'sign') signSetup(); });

  if (MODE === 'sign') signSetup();
  if (MODE === 'organize' || MODE === 'sign') loadPdfJs().catch(() => {}); // warm up the PDF renderer
})();
