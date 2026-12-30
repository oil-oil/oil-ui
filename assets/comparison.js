// Shared by the comparison templates. Manifest text only enters the DOM as text.
const $ = selector => document.querySelector(selector);
const $$ = selector => document.querySelectorAll(selector);
const number = i => String(i + 1).padStart(2, '0');
const lang = DATA.lang || (/^zh/i.test(navigator.language) ? 'zh' : 'en');
const ui = lang === 'zh' ? {
  before:'改前', after:'改后', view:'对比方式', copied:'已复制，粘贴给 Agent', manual:'请手动复制以下内容'
} : {
  before:'Before', after:'After', view:'View', copied:'Copied. Paste it to your agent.', manual:'Copy the text below'
};

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
}

function setup(labels, entries, select) {
  Object.assign(ui, labels[lang]);
  document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
  const pro = DATA.edition === 'pro';
  $('#pro-badge').hidden = !pro;
  $('#project').textContent = DATA.project || ui.title;
  document.title = [DATA.project, ui.title, pro ? 'Oil UI Pro' : 'Oil UI'].filter(Boolean).join(' · ');
  $$('[data-label]').forEach(node => node.textContent = ui[node.dataset.label]);
  $$('[data-aria]').forEach(node => node.setAttribute('aria-label', ui[node.dataset.aria]));
  $('#film').append(el('span','film-ind'));
  entries.forEach((entry, i) => {
    const button = el('button');
    button.title = entry.name;
    button.append(el('span','fn',number(i)), el('span','ft',entry.name));
    if (entry.kind) button.append(el('span','fk',entry.kind));
    button.addEventListener('click', () => select(i));
    $('#film').append(button);
  });
  window.addEventListener('resize', () => place(true));
  document.fonts.ready.then(() => place(true));
}

function place(instant = false) {
  $$('.seg,.film').forEach(group => {
    const target = group.querySelector('[aria-pressed=true],[aria-current=true]');
    if (!target?.offsetWidth) return;
    const ind = group.firstElementChild;
    if (instant) ind.style.transition = 'none';
    ind.style.width = target.offsetWidth + 'px';
    ind.style.height = target.offsetHeight + 'px';
    ind.style.transform = 'translate(' + target.offsetLeft + 'px,' + target.offsetTop + 'px)';
    if (instant) { ind.offsetWidth; ind.style.transition = ''; }
  });
}

function selectEntry(i, entry) {
  $$('#film button').forEach((btn, index) => btn.setAttribute('aria-current', index === i));
  $('.idx').textContent = number(i);
  $('.info-body h2').textContent = entry.name;
  place();
}

const resize = new ResizeObserver(changes => {
  for (const {target, contentRect} of changes) {
    const frame = target.querySelector('iframe');
    if (frame && contentRect.width) frame.style.transform = 'scale(' + contentRect.width / frame.width + ')';
  }
});

function mount(box, screen, label, fallback, active) {
  resize.unobserve(box);
  box.replaceChildren();
  box.classList.add('preview');
  box.classList.toggle('inert', !active);
  const image = screen.kind === 'image';
  const size = screen.nativeViewport || fallback;
  box.style.aspectRatio = size.width + ' / ' + size.height;
  const media = el(image ? 'img' : 'iframe');
  if (image) {
    media.alt = label;
    media.draggable = false;
    if (!screen.nativeViewport) {
      media.onload = () => {
        if (media.parentNode === box) box.style.aspectRatio = media.naturalWidth + ' / ' + media.naturalHeight;
      };
    }
    media.src = screen.content;
  } else {
    media.title = label;
    media.referrerPolicy = 'no-referrer';
    media.width = size.width;
    media.height = size.height;
    media.style.width = size.width + 'px';
    media.style.height = size.height + 'px';
    if (!active) media.tabIndex = -1;
    const live = screen.kind === 'url';
    media.setAttribute('sandbox', live ? 'allow-scripts allow-same-origin allow-forms' :
      screen.interactive ? 'allow-scripts allow-forms' : '');
    if (live) media.src = screen.content;
    else media.srcdoc = screen.content;
    resize.observe(box);
  }
  box.append(media);
}

let toastTimer;
async function copyText(message) {
  try {
    await navigator.clipboard.writeText(message);
  } catch {
    const field = el('textarea');
    field.value = message;
    field.readOnly = true;
    field.style.cssText = 'position:fixed;opacity:0';
    document.body.append(field);
    field.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch {}
    field.remove();
    if (!copied) { window.prompt(ui.manual, message); return; }
  }
  const toast = $('#toast');
  toast.replaceChildren(el('span','tick'), el('b',null,ui.copied), el('code',null,message));
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 2600);
}
