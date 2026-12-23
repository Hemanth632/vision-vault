const paths = {
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  layers: '<path d="m12 3 9 5-9 5-9-5 9-5ZM3 12l9 5 9-5M3 16l9 5 9-5"/>',
  scan: '<path d="M8 3H5a2 2 0 0 0-2 2v3m13-5h3a2 2 0 0 1 2 2v3M3 16v3a2 2 0 0 0 2 2h3m8 0h3a2 2 0 0 0 2-2v-3"/><circle cx="12" cy="12" r="3"/>',
  cpu: '<rect x="5" y="5" width="14" height="14" rx="3"/><rect x="9" y="9" width="6" height="6" rx="1"/><path d="M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3"/>',
  box: '<path d="m12 3 9 5v8l-9 5-9-5V8l9-5ZM3 8l9 5 9-5m-9 5v8"/>',
  chevron: '<path d="m9 6 6 6-6 6"/>',
  arrow: '<path d="M4 12h15m-6-6 6 6-6 6"/>',
  upload: '<path d="M12 16V4m-5 5 5-5 5 5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
  image: '<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8.5" cy="9" r="1.5"/><path d="m4 17 5-5 4 4 3-3 5 5"/>',
  tag: '<path d="m3 12 9-9h8v8l-9 10-8-8v-1Z"/><circle cx="16.5" cy="7.5" r="1"/>',
  spark: '<path d="m12 2 2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4L12 2Z"/>',
  x: '<path d="m6 6 12 12M18 6 6 18"/>',
  search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/>',
  more: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
  trash: '<path d="M4 7h16M9 7V4h6v3m3 0-1 14H7L6 7m4 4v6m4-6v6"/>',
  edit: '<path d="m4 20 4-1 12-12-4-4L4 15l-1 6Zm10-15 4 4"/>'
};
function icon(name) {
  return `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${paths[name] || ''}</svg>`;
}
function fillIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach(el => {
    el.innerHTML = icon(el.dataset.icon);
    el.removeAttribute('data-icon');
  });
}
const $ = s => document.querySelector(s);
const escapeHTML = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const state = {images: [], status: {}, view: 'overview', query: '', category: 'all', sort: 'newest', similar: null, removeId: null};
let toastTimer;
function toast(message) {
  $('#toast').textContent = message;
  $('#toast').classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $('#toast').classList.remove('show'), 3800);
}
async function api(path, options = {}) {
  const response = await fetch(path, { ...options, headers: {'Content-Type':'application/json', ...options.headers} });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Something went wrong.');
  return data;
}
async function refresh() {
  const [images, status] = await Promise.all([api('/api/images'), api('/api/status')]);
  state.images = images;
  state.status = status;
  $('#side-status').textContent = status.loaded ? 'Model loaded' : 'Loads on first use';
}
function card(item) {
  return `<button class="image-card" data-detail="${escapeHTML(item.id)}" aria-label="View ${escapeHTML(item.name)}">
    <div class="thumb"><img src="${escapeHTML(item.url)}" alt="" loading="lazy">${item.sample ? '<span class="sample-badge">SAMPLE ART</span>' : ''}</div>
    <div class="card-body"><div class="card-title-row"><span class="card-title">${escapeHTML(item.name)}</span><span class="card-action">${icon('more')}</span></div>
    <div class="card-meta"><span class="chip">${escapeHTML(item.category)}</span><span class="meta-dot">·</span><span>${item.sample ? 'Curated sample' : Math.round((item.predictions[0]?.score || 0)*100) + '% confidence'}</span></div></div></button>`;
}
function cards(items) {
  return items.length ? `<div class="gallery">${items.map(card).join('')}</div>` :
    `<div class="empty"><div class="empty-icon">${icon('image')}</div><h3>No images found</h3><p>Add an image or change your filters.</p><button class="button primary" data-upload>${icon('upload')} Add images</button></div>`;
}
function overview() {
  const categories = new Set(state.images.map(i => i.category)).size;
  return `<section class="hero"><img class="hero-art" src="/static/lens.svg" alt="">
    <div class="hero-copy"><span class="eyebrow"><i class="tiny"></i> COMPUTER VISION WORKSPACE</span>
      <h1>Explore your image vault.</h1>
      <p>Classify, organize and discover images with a Vision Transformer.</p>
      <div class="hero-actions"><button class="button primary" data-upload>${icon('upload')} Add images</button>
      <a class="button secondary" href="#library">Browse library ${icon('arrow')}</a></div>
    </div></section>
    <section class="stats" aria-label="Workspace statistics">
      <div class="stat"><div class="stat-icon">${icon('image')}</div><div><div class="stat-value">${state.images.length}</div><div class="stat-label">Images in vault</div></div></div>
      <div class="stat"><div class="stat-icon">${icon('tag')}</div><div><div class="stat-value">${categories}</div><div class="stat-label">Categories</div></div></div>
      <div class="stat"><div class="stat-icon">${icon('cpu')}</div><div><div class="stat-value status">${state.status.loaded ? 'Loaded' : 'On demand'}</div><div class="stat-label">Model status</div></div></div>
    </section>
    <section><div class="section-head"><div><h2>Recent images</h2><p>Your latest additions to the vault.</p></div>
    <a class="text-link" href="#library">View library ${icon('arrow')}</a></div>${cards(state.images.slice(0,6))}</section>`;
}
function library() {
  const categories = [...new Set(state.images.map(i => i.category))].sort();
  return `<div class="page-heading"><div><h1 class="page-title">Image library</h1><p class="page-intro">Browse and search your local image collection.</p></div>
    <button class="button primary" data-upload>${icon('upload')} Add images</button></div>
    <div class="toolbar"><label class="search-wrap">${icon('search')}<input id="search" type="search" placeholder="Search names, categories or tags" value="${escapeHTML(state.query)}"></label>
    <select id="category" aria-label="Filter by category"><option value="all">All categories</option>
    ${categories.map(c => `<option value="${escapeHTML(c)}" ${state.category === c ? 'selected' : ''}>${escapeHTML(c)}</option>`).join('')}</select>
    <select id="sort" aria-label="Sort images"><option value="newest" ${state.sort === 'newest' ? 'selected' : ''}>Newest first</option><option value="name" ${state.sort === 'name' ? 'selected' : ''}>Name A–Z</option></select></div>
    <div id="library-results"></div>`;
}
function updateLibrary() {
  const out = $('#library-results');
  if (!out) return;
  let list = state.similar ? state.similar.items : state.images;
  const q = state.query.toLowerCase().trim();
  list = list.filter(i => (state.category === 'all' || i.category === state.category) &&
    (!q || [i.name, i.category, ...i.tags].join(' ').toLowerCase().includes(q)));
  if (state.sort === 'name') list = [...list].sort((a,b) => a.name.localeCompare(b.name));
  const similar = state.similar ? `<div class="similar-bar"><span>Similar to <strong>${escapeHTML(state.similar.name)}</strong></span><button class="button secondary" id="clear-similar">Clear</button></div>` : '';
  out.innerHTML = similar + `<p class="helper">${list.length} image${list.length === 1 ? '' : 's'}</p>` + cards(list);
}
function analyzePage() {
  return `<div><h1 class="page-title">Analyze image</h1><p class="page-intro">Run the Vision Transformer on a single image.</p></div>
    <div class="analyze-panel"><label class="dropzone" id="analyze-drop"><span class="drop-icon">${icon('scan')}</span><strong>Choose an image to analyze</strong>
    <span>Drop a file here or <b>browse files</b></span><small>JPEG, PNG or WebP · up to 10 MB</small>
    <input id="analyze-file" type="file" accept="image/jpeg,image/png,image/webp" hidden></label>
    <p class="helper">The model downloads on first use. Images are processed on this computer.</p>
    <div id="analyze-result" class="analyze-result" aria-live="polite"></div></div>`;
}
function render() {
  const titles = {overview:'Overview', library:'Image library', analyze:'Analyze image'};
  $('#crumb').textContent = titles[state.view];
  document.querySelectorAll('[data-view]').forEach(el => {
    el.classList.toggle('active', el.dataset.view === state.view);
    el.setAttribute('aria-current', el.dataset.view === state.view ? 'page' : 'false');
    el.setAttribute('aria-label', titles[el.dataset.view]);
  });
  $('#content').innerHTML = state.view === 'overview' ? overview() : state.view === 'library' ? library() : analyzePage();
  if (state.view === 'library') {
    updateLibrary();
    $('#search').addEventListener('input', e => { state.query = e.target.value; updateLibrary(); });
    $('#category').addEventListener('change', e => { state.category = e.target.value; updateLibrary(); });
    $('#sort').addEventListener('change', e => { state.sort = e.target.value; updateLibrary(); });
  }
  if (state.view === 'analyze') {
    $('#analyze-file').addEventListener('change', e => analyzeFile(e.target.files[0]));
    bindDrop($('#analyze-drop'), files => analyzeFile(files[0]));
  }
}
function navigate() {
  const view = location.hash.slice(1);
  state.view = ['overview','library','analyze'].includes(view) ? view : 'overview';
  render();
}
function predictionsHTML(predictions) {
  return predictions.map(p => `<div class="prediction"><div class="prediction-label"><span>${escapeHTML(p.label)}</span><strong>${(p.score*100).toFixed(1)}%</strong></div>
    <div class="progress"><i style="width:${Math.max(0,Math.min(100,p.score*100))}%"></i></div></div>`).join('');
}
function showDetail(id) {
  const item = state.images.find(i => i.id === id);
  if (!item) return;
  const dialog = $('#detail-dialog');
  dialog.innerHTML = `<div class="dialog-heading"><div><span class="eyebrow dark">IMAGE DETAILS</span><h2>${escapeHTML(item.name)}</h2></div>
    <button class="icon-button" data-close="detail-dialog" aria-label="Close">${icon('x')}</button></div>
    <div class="detail-grid"><img class="detail-image" src="${escapeHTML(item.url)}" alt="${escapeHTML(item.name)}"><div>
    <span class="chip">${escapeHTML(item.category)}</span>
    ${item.sample ? '<p class="muted">Curated illustration with a manually assigned category.</p>' : '<p class="helper">Top model predictions</p>' + predictionsHTML(item.predictions)}
    <div class="detail-actions"><button class="button secondary" data-similar="${escapeHTML(id)}">${icon('search')} Find similar</button>
    <button class="button secondary" data-edit="${escapeHTML(id)}">${icon('edit')} Edit</button>
    <button class="button secondary" data-remove="${escapeHTML(id)}">${icon('trash')} Remove</button></div></div></div>`;
  dialog.showModal();
}
function bindDrop(el, callback) {
  ['dragenter','dragover'].forEach(type => el.addEventListener(type, e => { e.preventDefault(); el.classList.add('drag'); }));
  ['dragleave','drop'].forEach(type => el.addEventListener(type, e => { e.preventDefault(); el.classList.remove('drag'); }));
  el.addEventListener('drop', e => callback([...e.dataTransfer.files]));
}
function valid(file) {
  return file && ['image/jpeg','image/png','image/webp'].includes(file.type) && file.size <= 10*1024*1024;
}
function readFile(file) {
  return new Promise((resolve,reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(',')[1]);
    reader.onerror = () => reject(new Error('Could not read file.'));
    reader.readAsDataURL(file);
  });
}
async function analyze(file) {
  const image = await readFile(file);
  return api('/api/analyze', {method:'POST', body:JSON.stringify({name:file.name.replace(/\.[^.]+$/, ''), image})});
}
async function saveToken(token) {
  return api('/api/images', {method:'POST', body:JSON.stringify({token})});
}
let queue = [], busy = false, analyzeSequence = 0;
function queueRender() {
  $('#upload-queue').innerHTML = queue.map(q => `<div class="queue-item"><span>${escapeHTML(q.file.name)}</span><small>${escapeHTML(q.status)}</small></div>`).join('');
  $('#upload-submit').disabled = busy || !queue.some(q => q.status === 'Ready');
}
function addFiles(files) {
  if (busy) return;
  const accepted = files.filter(valid);
  if (accepted.length !== files.length) toast('Use JPEG, PNG or WebP files under 10 MB.');
  queue.push(...accepted.map(file => ({file,status:'Ready'})));
  queueRender();
}
function openUpload() {
  if (busy) return;
  queue = [];
  $('#upload-files').value = '';
  queueRender();
  $('#upload-dialog').showModal();
}
$('#upload-files').addEventListener('change', e => { addFiles([...e.target.files]); e.target.value = ''; });
bindDrop($('#upload-drop'), addFiles);
$('#upload-dialog').addEventListener('cancel', e => { if (busy) e.preventDefault(); });
$('#upload-submit').addEventListener('click', async () => {
  if (busy) return;
  busy = true;
  let added = 0;
  for (const q of queue.filter(q => q.status === 'Ready')) {
    q.status = 'Analyzing…'; queueRender();
    try {
      const result = await analyze(q.file);
      await saveToken(result.token);
      q.status = 'Added'; added++;
    } catch (error) {
      q.status = 'Failed';
      toast(error.message);
      break;
    }
    queueRender();
  }
  busy = false; queueRender();
  try { await refresh(); render(); } catch (error) { toast(error.message); }
  if (added) toast(`${added} image${added === 1 ? '' : 's'} added to the vault.`);
  if (queue.every(q => q.status === 'Added')) $('#upload-dialog').close();
  else queue.filter(q => q.status === 'Failed').forEach(q => { q.status = 'Ready'; });
  queueRender();
});
async function analyzeFile(file) {
  if (!valid(file)) { toast('Use a JPEG, PNG or WebP file under 10 MB.'); return; }
  const sequence = ++analyzeSequence;
  const out = $('#analyze-result');
  const url = URL.createObjectURL(file);
  out.innerHTML = `<p class="muted">Analyzing image. The first run may take a few minutes.</p><img class="result-preview" src="${url}" alt="Selected image">`;
  try {
    const result = await analyze(file);
    if (sequence !== analyzeSequence || !out.isConnected) return;
    out.innerHTML = `<div class="detail-grid"><img class="detail-image" src="${url}" alt="Selected image"><div><h2>Predictions</h2>
      ${predictionsHTML(result.predictions)}<button class="button primary" id="save-analysis">${icon('upload')} Save to vault</button></div></div>`;
    $('#save-analysis').addEventListener('click', async e => {
      const button = e.currentTarget;
      button.disabled = true;
      try { await saveToken(result.token); await refresh(); button.textContent = 'Saved to vault'; toast('Image added to the vault.'); }
      catch (error) { button.disabled = false; toast(error.message); }
    });
    await refresh();
  } catch (error) {
    if (out.isConnected && sequence === analyzeSequence) out.innerHTML = `<p class="muted">${escapeHTML(error.message)}</p>`;
  } finally {
    // Keep the preview alive until this result is replaced or the page is left.
    if (!out.isConnected || sequence !== analyzeSequence) URL.revokeObjectURL(url);
  }
}
document.addEventListener('click', async e => {
  const close = e.target.closest('[data-close]');
  if (close) {
    if (busy && close.dataset.close === 'upload-dialog') return;
    document.getElementById(close.dataset.close).close(); return;
  }
  if (e.target.closest('[data-upload]')) return openUpload();
  const detail = e.target.closest('[data-detail]');
  if (detail) return showDetail(detail.dataset.detail);
  const similar = e.target.closest('[data-similar]');
  if (similar) {
    try {
      const item = state.images.find(i => i.id === similar.dataset.similar);
      const items = await api(`/api/images/${similar.dataset.similar}/similar`);
      state.similar = {name:item.name, items}; state.query = ''; state.category = 'all'; state.sort = 'newest';
      $('#detail-dialog').close();
      if (location.hash === '#library') render(); else location.hash = 'library';
    } catch (error) { toast(error.message); }
    return;
  }
  if (e.target.closest('#clear-similar')) { state.similar = null; updateLibrary(); return; }
  const edit = e.target.closest('[data-edit]');
  if (edit) {
    const item = state.images.find(i => i.id === edit.dataset.edit);
    if (!item) return;
    state.editId = item.id;
    $('#edit-name').value = item.name;
    $('#edit-tags').value = item.tags.join(', ');
    $('#detail-dialog').close(); $('#edit-dialog').showModal(); return;
  }
  const remove = e.target.closest('[data-remove]');
  if (remove) {
    state.removeId = remove.dataset.remove;
    $('#detail-dialog').close(); $('#confirm-dialog').showModal(); return;
  }
});
$('#edit-form').addEventListener('submit', async e => {
  e.preventDefault();
  try {
    await api(`/api/images/${state.editId}`, {method:'PATCH', body:JSON.stringify({
      name:$('#edit-name').value, tags:$('#edit-tags').value.split(',').map(t => t.trim()).filter(Boolean)
    })});
    $('#edit-dialog').close(); await refresh(); state.similar = null; render(); toast('Image details updated.');
  } catch (error) { toast(error.message); }
});
$('#confirm-remove').addEventListener('click', async () => {
  if (!state.removeId) return;
  try {
    await api(`/api/images/${state.removeId}`, {method:'DELETE'});
    state.removeId = null; state.similar = null;
    $('#confirm-dialog').close(); await refresh(); render(); toast('Image removed.');
  } catch (error) { toast(error.message); }
});
window.addEventListener('hashchange', navigate);
fillIcons();
refresh().then(navigate).catch(error => {
  $('#content').innerHTML = `<div class="empty"><h3>Could not connect to the vault</h3><p>${escapeHTML(error.message)}</p></div>`;
});
