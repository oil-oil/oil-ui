#!/usr/bin/env node
// 动效检查（纯事故安检仪）：静态扫描样式 + 真实运行页面记录动画 + 放慢逐帧截图，输出白话报告。
// 不管曲线审美、时长快慢或滚动节拍，只拦会伤害真实体验与无障碍的工程硬伤；任何 Agent 都能调用，也能放进 CI。
//
// 用法：
//   node scripts/motion_check.mjs <页面路径或 URL> [选项]
//   --action "click:选择器"    点击（含按下反馈检查），可重复
//   --action "hover:选择器"    悬停；"unhover" 移开
//   --action "spam:选择器"     5 次快速连点，检查能否被打断
//   --action "key:Escape"      按键（关弹窗时自动隔离下层元素悬停）；"scroll:像素"；"wait:毫秒"
//   --viewport 1440x900        视口，默认 1440x900；手机可用 390x844
//   --profile app|showcase     可选兼容参数（仅记录在报告中，不施加审美限制）
//   --out 目录                 逐帧图输出目录，默认 ./motion-check
//   --slow 10                  逐帧截图时的放慢倍数，默认 10
//   --no-scroll                跳过滚动检查；--no-reduced 跳过减少动态效果检查
//   --timeline 6000[@选择器]    按真实时间连续截图 6 秒（可只截某个元素），看自动播放、轮播、定时器驱动的动画；可重复
//   --scroll-film 选择器        按滚动进度 0→100% 截 12 帧，再倒回到 50% 截一帧，看滚动驱动的动画和一镜到底；可重复
//   --plan motion-plan.json    按需可选：按动效计划逐条验收（格式见 references/check.md）
//   --audit                    体检：自动找出弹窗、抽屉、菜单、下拉、标签页、折叠面板、预览触发器与首屏主按钮，逐个深度检查
//   --json                     输出 JSON
// 退出码：0 无严重工程事故；1 有严重工程事故；2 用法或运行错误。
// 局限：只记录浏览器动画（CSS 过渡、CSS 动画、Web Animations，含基于它们的动效库）；
// 每帧用 JS 改样式的动画（如 requestAnimationFrame 手写、部分 GSAP 用法）只出现在逐帧图里，不进统计。

import { spawn, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const withTimeout = (promise, ms, label) => Promise.race([promise, sleep(ms).then(() => { throw new Error(`${label} 超时`); })]);
// 仅抓大块容器/iframe 的 width/height/top/left 重排；豁免小局部折叠 max-height 与容器平滑 min-height 过渡。
const LAYOUT_PROPS = /^(width|height|top|left|right|bottom|inset)$/;

const PROFILE_ALIASES = {
  app: "app",
  workspace: "app",
  content: "app",
  form: "app",
  showcase: "showcase",
  editorial: "showcase",
  landing: "showcase",
};

export function normalizeProfile(raw) {
  if (raw === undefined || raw === null || raw === "") return null;
  const key = String(raw).trim().toLowerCase();
  const mapped = PROFILE_ALIASES[key];
  if (!mapped) throw new Error(`不认识的 profile：${raw}（可用 app / showcase，或别名 workspace / content / form / editorial / landing）`);
  return mapped;
}

// ---------- Chrome ----------

function findChrome() {
  if (process.env.CHROME_PATH && existsSync(process.env.CHROME_PATH)) return process.env.CHROME_PATH;
  const candidates = {
    darwin: ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"],
    win32: [`${process.env.PROGRAMFILES}\\Google\\Chrome\\Application\\chrome.exe`, `${process.env["PROGRAMFILES(X86)"]}\\Google\\Chrome\\Application\\chrome.exe`, `${process.env.LOCALAPPDATA}\\Google\\Chrome\\Application\\chrome.exe`],
  }[process.platform] || [];
  for (const path of candidates) if (path && existsSync(path)) return path;
  for (const name of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"]) {
    const found = spawnSync(process.platform === "win32" ? "where.exe" : "which", [name], { encoding: "utf8" });
    if (found.status === 0 && found.stdout.trim()) return found.stdout.trim().split(/\r?\n/)[0];
  }
  throw new Error("没找到 Chrome、Chromium 或 Edge；安装其一，或用环境变量 CHROME_PATH 指定路径。");
}

async function launch() {
  const profile = mkdtempSync(join(tmpdir(), "oil-motion-check-"));
  const chrome = spawn(findChrome(), ["--headless=new", "--use-mock-keychain", "--password-store=basic", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
  const portFile = join(profile, "DevToolsActivePort");
  // 机器忙的时候（CI 上并行跑测试、冷启动）Chrome 起得慢，多等一会儿比误报启动失败好
  for (let i = 0; i < 300 && !existsSync(portFile); i++) await sleep(100);
  if (!existsSync(portFile)) throw new Error("Chrome 没有在 30 秒内启动调试端口。");
  const [port, path] = readFileSync(portFile, "utf8").trim().split("\n");
  const ws = new WebSocket(`ws://127.0.0.1:${port}${path}`);
  await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = () => fail(new Error("连不上 Chrome 调试端口。")); });
  let id = 0;
  const pending = new Map(), listeners = new Set();
  ws.onmessage = ({ data }) => {
    const msg = JSON.parse(data);
    if (msg.id && pending.has(msg.id)) {
      const { ok, fail } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? fail(new Error(msg.error.message)) : ok(msg.result);
    } else for (const fn of listeners) fn(msg);
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, fail) => {
    const msgId = ++id;
    pending.set(msgId, { ok, fail });
    ws.send(JSON.stringify({ id: msgId, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  async function close() {
    const exited = chrome.exitCode !== null ? Promise.resolve() : new Promise((ok) => chrome.once("exit", ok));
    try { await Promise.race([send("Browser.close"), sleep(2000)]); } catch {}
    ws.close();
    await Promise.race([exited, sleep(3000)]);
    chrome.kill();
    for (let i = 0; i < 10; i++) { try { rmSync(profile, { recursive: true, force: true }); break; } catch { await sleep(300); } }
  }
  return { send, listeners, close };
}

// 放慢动画（Animation.setPlaybackRate）会连带放慢 requestAnimationFrame 回调拿到的时间戳，performance.now() 却不变。
// 页面里很常见的「起点取 performance.now()，每帧用回调时间戳相减」会因此算出负的进度（数字倒着跑、弹窗停在透明）。
// 统一把回调时间戳换成 performance.now()：每帧用脚本改样式的动画按真实速度正常播放，不被放慢，也不会算错。
const RAF_CLOCK = String.raw`(() => {
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = (cb) => raf(() => cb(performance.now()));
})()`;

// 一个页面会话：记录动画、控制台报错和长帧。
async function openPage(browser, { width, height, reduced = false }) {
  const { targetId } = await browser.send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await browser.send("Target.attachToTarget", { targetId, flatten: true });
  const send = (method, params) => browser.send(method, params, sessionId);
  const page = { send, targetId, animations: [], errors: [], frames: [], loaded: false, recording: null, resolveQueue: Promise.resolve() };
  const onEvent = async (msg) => {
    if (msg.sessionId !== sessionId) return;
    const p = msg.params;
    if (msg.method === "Page.loadEventFired") page.loaded = true;
    if (msg.method === "Runtime.exceptionThrown") page.errors.push(p.exceptionDetails.exception?.description || p.exceptionDetails.text);
    if (msg.method === "Runtime.consoleAPICalled" && p.type === "error") page.errors.push(p.args.map((a) => a.value ?? a.description ?? "").join(" "));
    if (msg.method === "Animation.animationStarted") {
      const a = p.animation;
      const record = { at: Date.now(), type: a.type, name: a.name, duration: a.source?.duration ?? 0, delay: a.source?.delay ?? 0, iterations: a.source ? (a.source.iterations ?? Infinity) : 1, easing: a.source?.easing ?? "", backendNodeId: a.source?.backendNodeId, target: null, props: [], minScale: null, hasOriginTranslate: false, nonUniform: null, flashReplay: false, inEscOverlay: false, area: 0, inIframe: false, fixedOrSticky: false, isCore: false };
      page.animations.push(record);
      // Chrome 的 Animation.resolveAnimation 会清空同组 "animation" 的旧 remoteObject，并发调用会让前一个 callFunctionOn 失效，必须串行解析。
      page.resolveQueue = page.resolveQueue.then(async () => {
        try {
          const { remoteObject } = await send("Animation.resolveAnimation", { animationId: a.id });
          const { result } = await send("Runtime.callFunctionOn", { objectId: remoteObject.objectId, returnByValue: true, functionDeclaration: DESCRIBE_ANIMATION });
          Object.assign(record, result.value || {});
        } catch { /* 加载期间脚本环境可能还没就绪，稍后用 resolvePending 按元素补查 */ }
      });
    }
  };
  browser.listeners.add(onEvent);
  page.dispose = async () => { browser.listeners.delete(onEvent); await browser.send("Target.closeTarget", { targetId }).catch(() => {}); };
  for (const m of ["Page.enable", "Runtime.enable", "Animation.enable", "DOM.enable"]) await send(m);
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: width < 600 });
  if (reduced) await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
  await send("Page.addScriptToEvaluateOnNewDocument", { source: LOAF_OBSERVER });
  await send("Page.addScriptToEvaluateOnNewDocument", { source: RAF_CLOCK });
  return page;
}

async function navigate(page, url) {
  page.loaded = false;
  await page.send("Page.navigate", { url });
  for (let i = 0; i < 150 && !page.loaded; i++) await sleep(100);
  if (!page.loaded) throw new Error(`页面 15 秒内没有加载完成：${url}`);
}

// 连续截整个视口（录屏接口在模拟视口下会裁切），直到 stopRecording。
function startRecording(page, clip = null) {
  page.frames = [];
  const state = { on: true };
  state.done = (async () => {
    while (state.on) {
      try {
        const { data } = await withTimeout(page.send("Page.captureScreenshot", { format: "jpeg", quality: 60, ...(clip ? { clip, captureBeyondViewport: false } : {}) }), 2000, "截图");
        page.frames.push({ data, t: Date.now() / 1000 });
      } catch { await sleep(30); }
      if (page.frames.length > 400) break;
    }
  })();
  page.recording = state;
}

async function stopRecording(page) {
  if (!page.recording) return;
  page.recording.on = false;
  await Promise.race([page.recording.done, sleep(3000)]);
  page.recording = null;
}

async function evaluate(page, fn, ...args) {
  const { result, exceptionDetails } = await page.send("Runtime.evaluate", { expression: `(${fn.toString()})(...${JSON.stringify(args)})`, returnByValue: true, awaitPromise: true });
  if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
  return result.value;
}

// 等页面里没有正在跑的有限动画（无限循环不算），最多等 maxMs。
async function settle(page, maxMs = 3000, quietMs = 250) {
  const start = Date.now();
  let quietSince = null;
  while (Date.now() - start < maxMs) {
    const running = await evaluate(page, () => document.getAnimations().filter((a) => a.playState === "running" && a.effect?.getTiming().iterations !== Infinity).length);
    if (running === 0) { quietSince ??= Date.now(); if (Date.now() - quietSince >= quietMs) return; } else quietSince = null;
    await sleep(50);
  }
}

// 加载期间查不到的动画，等页面稳定后按元素补查：目标、尺寸，以及从 @keyframes 读出的属性。
async function resolvePending(page) {
  if (page.resolveQueue) await Promise.race([page.resolveQueue, sleep(2000)]);
  await page.send("DOM.getDocument", { depth: 0 }).catch(() => {});
  for (const record of page.animations) {
    if (record.target || !record.backendNodeId || record.resolveTried) continue;
    record.resolveTried = true;
    try {
      const { object } = await page.send("DOM.resolveNode", { backendNodeId: record.backendNodeId });
      const { result } = await page.send("Runtime.callFunctionOn", { objectId: object.objectId, returnByValue: true, functionDeclaration: DESCRIBE_NODE, arguments: [{ value: record.name }, { value: record.type }] });
      Object.assign(record, result.value || {});
    } catch { /* 元素已被移除 */ }
  }
}

// ---------- 页面内函数 ----------

const DESCRIBE_NODE = `function (name, type) {
  const el = this.nodeType === 1 ? this : this.parentElement;
  if (!el) return {};
  let inIframe = false;
  try { inIframe = (el.ownerDocument?.defaultView || window) !== window.top; } catch { inIframe = true; }
  let fixedOrSticky = false;
  for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
    const pos = getComputedStyle(n).position;
    if (pos === 'fixed' || pos === 'sticky') { fixedOrSticky = true; break; }
  }
  const r = el.getBoundingClientRect();
  const label = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + [...el.classList].slice(0, 2).map(c => '.' + c).join('');
  const text = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\\s+/g, ' ').slice(0, 24);
  const tag = el.tagName.toLowerCase();
  const cls = typeof el.className === 'string' ? el.className : '';
  const isCore = !inIframe && el.getAttribute('aria-hidden') !== 'true' && !/^(img|picture|svg|canvas|video)$/.test(tag) && Boolean(text) && !/(bg|plate|fg|backdrop|marquee|blob)/i.test(cls) && (/^(h[1-6]|p|a|button|label|li|span|strong|em)$/.test(tag) || el.matches('[role=button], [class*=title], [class*=lead], [class*=copy], [class*=cta], [class*=action], [class*=sub], [class*=eyebrow], [class*=kicker], [class*=badge]'));
  const props = new Set();
  let minScale = null;
  let hasOriginTranslate = false;
  let nonUniform = null;
  let startOpacity = null;
  let endOpacity = null;
  const inEscOverlay = Boolean(el.closest && el.closest('[data-mc-esc-target]'));
  const w = el.offsetWidth || r.width, h = el.offsetHeight || r.height;
  const hasContent = Boolean((el.innerText || '').trim()) || /^(img|picture|video|canvas|svg|iframe)$/i.test(el.tagName) || Boolean(el.querySelector('img, picture, video, canvas, svg, iframe')) || [...el.children].some((c) => { const cs = getComputedStyle(c); const cr = c.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && cr.width > 4 && cr.height > 4; });
  const checkPair = (sx, sy) => {
    if (inIframe || Math.max(w, h) < 80 || !hasContent) return;
    const ax = Math.abs(sx), ay = Math.abs(sy);
    if (Math.max(ax, ay) <= 0.05) return;
    const ratio = Math.max(Math.max(ax, 0.01) / Math.max(ay, 0.01), Math.max(ay, 0.01) / Math.max(ax, 0.01));
    if (ratio >= 1.35 && (!nonUniform || ratio > nonUniform.ratio)) nonUniform = { ratio: Number(ratio.toFixed(2)), sx: Number(ax.toFixed(2)), sy: Number(ay.toFixed(2)) };
  };
  const translateDist = (v) => {
    let best = 0;
    for (const m of v.matchAll(/translate(?:3d)?\\(\\s*(-?[\\d.]+)px(?:\\s*,\\s*(-?[\\d.]+)px)?/g)) best = Math.max(best, Math.hypot(+m[1], +(m[2] || 0)));
    for (const m of v.matchAll(/translate[XY]\\(\\s*(-?[\\d.]+)px/g)) best = Math.max(best, Math.abs(+m[1]));
    for (const m of v.matchAll(/matrix\\(\\s*-?[\\d.e-]+\\s*,\\s*-?[\\d.e-]+\\s*,\\s*-?[\\d.e-]+\\s*,\\s*-?[\\d.e-]+\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)/g)) best = Math.max(best, Math.hypot(+m[1], +m[2]));
    return best;
  };
  const inspectScaleStr = (prop, v) => {
    const found = [];
    for (const m of v.matchAll(/scale(3d)?\\(\\s*(-?[\\d.]+)\\s*(?:,\\s*(-?[\\d.]+))?/g)) {
      const sx = +m[2], sy = m[3] === undefined ? +m[2] : +m[3];
      found.push(Math.max(Math.abs(sx), Math.abs(sy)));
      checkPair(sx, sy);
    }
    const sxM = /scaleX\\(\\s*(-?[\\d.]+)\\s*\\)/i.exec(v), syM = /scaleY\\(\\s*(-?[\\d.]+)\\s*\\)/i.exec(v);
    if (sxM || syM) checkPair(sxM ? +sxM[1] : 1, syM ? +syM[1] : 1);
    for (const m of v.matchAll(/matrix\\(\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)/g)) {
      const sx = Math.hypot(+m[1], +m[2]), sy = Math.hypot(+m[3], +m[4]);
      found.push(Math.max(sx, sy));
      checkPair(sx, sy);
    }
    for (const m of v.matchAll(/matrix3d\\(\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*-?[\\d.e-]+\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)/g)) {
      const sx = Math.hypot(+m[1], +m[2], +m[3]), sy = Math.hypot(+m[4], +m[5], +m[6]);
      found.push(Math.max(sx, sy));
      checkPair(sx, sy);
    }
    if (prop === 'scale' && v !== 'none') {
      const n = v.split(/\\s+/).map(Number).filter(x => !isNaN(x));
      if (n.length) {
        found.push(n.length === 1 ? Math.abs(n[0]) : Math.max(Math.abs(n[0]), Math.abs(n[1])));
        if (n.length >= 2) checkPair(n[0], n[1]);
      }
    }
    for (const n of found) minScale = minScale === null ? n : Math.min(minScale, n);
    if (found.some((n) => n < 0.5) && translateDist(v) >= 24) hasOriginTranslate = true;
  };
  if (type === 'CSSTransition') props.add(name);
  else {
    const visit = (rules) => { for (const rule of rules) {
      if (rule.type === CSSRule.KEYFRAMES_RULE && rule.name === name) {
        const krs = [...rule.cssRules];
        krs.forEach((k, idx) => {
          for (let i = 0; i < k.style.length; i++) {
            const prop = k.style[i]; props.add(prop);
            const v = k.style.getPropertyValue(prop);
            inspectScaleStr(prop, v);
            if (prop === 'opacity') {
              const num = parseFloat(v);
              if (!isNaN(num)) {
                if (idx === 0) startOpacity = num;
                if (idx === krs.length - 1) endOpacity = num;
              }
            }
          }
        });
      } else if (rule.cssRules) visit(rule.cssRules);
    } };
    for (const sheet of document.styleSheets) { try { visit(sheet.cssRules); } catch {} }
  }
  const wasVis = Boolean(window.__mcWasVisible && window.__mcWasVisible.has(el));
  const flashReplay = Boolean(!inIframe && !fixedOrSticky && wasVis && startOpacity !== null && endOpacity !== null && startOpacity < 0.25 && endOpacity > 0.75);
  return { target: label + (text ? ' “' + text + '”' : ''), props: [...props], minScale, hasOriginTranslate, nonUniform, flashReplay, inEscOverlay, area: (w * h) / (innerWidth * innerHeight), top: r.top + scrollY, inIframe, fixedOrSticky, isCore };
}`;

const DESCRIBE_ANIMATION = `function () {
  const effect = this.effect, el = effect && effect.target;
  if (!el || !el.getBoundingClientRect) return {};
  let inIframe = false;
  try { inIframe = (el.ownerDocument?.defaultView || window) !== window.top; } catch { inIframe = true; }
  let fixedOrSticky = false;
  for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
    const pos = getComputedStyle(n).position;
    if (pos === 'fixed' || pos === 'sticky') { fixedOrSticky = true; break; }
  }
  const inEscOverlay = Boolean(el.closest && el.closest('[data-mc-esc-target]'));
  const r = el.getBoundingClientRect();
  const name = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + [...el.classList].slice(0, 2).map(c => '.' + c).join('');
  const text = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\\s+/g, ' ').slice(0, 24);
  const tag = el.tagName.toLowerCase();
  const cls = typeof el.className === 'string' ? el.className : '';
  const isCore = !inIframe && el.getAttribute('aria-hidden') !== 'true' && !/^(img|picture|svg|canvas|video)$/.test(tag) && Boolean(text) && !/(bg|plate|fg|backdrop|marquee|blob)/i.test(cls) && (/^(h[1-6]|p|a|button|label|li|span|strong|em)$/.test(tag) || el.matches('[role=button], [class*=title], [class*=lead], [class*=copy], [class*=cta], [class*=action], [class*=sub], [class*=eyebrow], [class*=kicker], [class*=badge]'));
  const w = el.offsetWidth || r.width, h = el.offsetHeight || r.height;
  const hasContent = Boolean((el.innerText || '').trim()) || /^(img|picture|video|canvas|svg|iframe)$/i.test(el.tagName) || Boolean(el.querySelector('img, picture, video, canvas, svg, iframe')) || [...el.children].some((c) => { const cs = getComputedStyle(c); const cr = c.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && cr.width > 4 && cr.height > 4; });
  const frames = effect.getKeyframes ? effect.getKeyframes() : [];
  const props = new Set();
  let minScale = null;
  let hasOriginTranslate = false;
  let nonUniform = null;
  const checkPair = (sx, sy) => {
    if (inIframe || Math.max(w, h) < 80 || !hasContent) return;
    const ax = Math.abs(sx), ay = Math.abs(sy);
    if (Math.max(ax, ay) <= 0.05) return;
    const ratio = Math.max(Math.max(ax, 0.01) / Math.max(ay, 0.01), Math.max(ay, 0.01) / Math.max(ax, 0.01));
    if (ratio >= 1.35 && (!nonUniform || ratio > nonUniform.ratio)) nonUniform = { ratio: Number(ratio.toFixed(2)), sx: Number(ax.toFixed(2)), sy: Number(ay.toFixed(2)) };
  };
  const translateDist = (s, trProp) => {
    let best = 0;
    for (const m of s.matchAll(/translate(?:3d)?\\(\\s*(-?[\\d.]+)px(?:\\s*,\\s*(-?[\\d.]+)px)?/g)) best = Math.max(best, Math.hypot(+m[1], +(m[2] || 0)));
    for (const m of s.matchAll(/translate[XY]\\(\\s*(-?[\\d.]+)px/g)) best = Math.max(best, Math.abs(+m[1]));
    for (const m of s.matchAll(/matrix\\(\\s*-?[\\d.e-]+\\s*,\\s*-?[\\d.e-]+\\s*,\\s*-?[\\d.e-]+\\s*,\\s*-?[\\d.e-]+\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)/g)) best = Math.max(best, Math.hypot(+m[1], +m[2]));
    for (const m of s.matchAll(/matrix3d\\((?:\\s*-?[\\d.e-]+\\s*,){12}\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)/g)) best = Math.max(best, Math.hypot(+m[1], +m[2]));
    if (trProp && trProp !== 'none') {
      const nums = String(trProp).split(/\\s+/).map((x) => parseFloat(x) || 0);
      best = Math.max(best, Math.hypot(nums[0] || 0, nums[1] || 0));
    }
    return best;
  };
  for (const f of frames) {
    let frameMinScale = null;
    const frameTr = translateDist(String(f.transform || ''), f.translate);
    for (const [k, v] of Object.entries(f)) {
      if (['offset', 'easing', 'composite', 'computedOffset'].includes(k)) continue;
      props.add(k);
      const s = String(v);
      const scales = [];
      for (const m of s.matchAll(/scale(3d)?\\(\\s*(-?[\\d.]+)\\s*(?:,\\s*(-?[\\d.]+))?/g)) {
        const sx = +m[2], sy = m[3] === undefined ? +m[2] : +m[3];
        scales.push(Math.max(Math.abs(sx), Math.abs(sy)));
        checkPair(sx, sy);
      }
      const sxM = /scaleX\\(\\s*(-?[\\d.]+)\\s*\\)/i.exec(s), syM = /scaleY\\(\\s*(-?[\\d.]+)\\s*\\)/i.exec(s);
      if (sxM || syM) checkPair(sxM ? +sxM[1] : 1, syM ? +syM[1] : 1);
      for (const m of s.matchAll(/matrix\\(\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)/g)) {
        const sx = Math.hypot(+m[1], +m[2]), sy = Math.hypot(+m[3], +m[4]);
        scales.push(Math.max(sx, sy));
        checkPair(sx, sy);
      }
      for (const m of s.matchAll(/matrix3d\\(\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*-?[\\d.e-]+\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)\\s*,\\s*(-?[\\d.e-]+)/g)) {
        const sx = Math.hypot(+m[1], +m[2], +m[3]), sy = Math.hypot(+m[4], +m[5], +m[6]);
        scales.push(Math.max(sx, sy));
        checkPair(sx, sy);
      }
      if (k === 'scale' && s !== 'none') {
        const nums = s.split(/\\s+/).map(Number).filter(n => !isNaN(n));
        if (nums.length) {
          scales.push(nums.length === 1 ? Math.abs(nums[0]) : Math.max(Math.abs(nums[0]), Math.abs(nums[1])));
          if (nums.length >= 2) checkPair(nums[0], nums[1]);
        }
      }
      for (const n of scales) {
        minScale = minScale === null ? n : Math.min(minScale, n);
        frameMinScale = frameMinScale === null ? n : Math.min(frameMinScale, n);
      }
    }
    if (frameMinScale !== null && frameMinScale < 0.5 && frameTr >= 24) hasOriginTranslate = true;
  }
  const op0 = frames.length && frames[0].opacity !== undefined ? parseFloat(frames[0].opacity) : NaN;
  const op1 = frames.length && frames[frames.length - 1].opacity !== undefined ? parseFloat(frames[frames.length - 1].opacity) : NaN;
  const wasVis = Boolean(window.__mcWasVisible && window.__mcWasVisible.has(el));
  const flashReplay = Boolean(!inIframe && !fixedOrSticky && wasVis && !isNaN(op0) && !isNaN(op1) && op0 < 0.25 && op1 > 0.75);
  if (this.transitionProperty) props.add(this.transitionProperty);
  return { target: name + (text ? ' “' + text + '”' : ''), props: [...props], minScale, hasOriginTranslate, nonUniform, flashReplay, inEscOverlay, area: (w * h) / (innerWidth * innerHeight), top: r.top + scrollY, inIframe, fixedOrSticky, isCore };
}`;

const LOAF_OBSERVER = `(() => { window.__longFrames = []; try { new PerformanceObserver(l => { for (const e of l.getEntries()) window.__longFrames.push(Math.round(e.duration)); }).observe({ type: 'long-animation-frame', buffered: true }); } catch {} })();`;

// 静态扫描：读页面上所有能访问的样式规则（仅保留事故类检查：transition: all、无来路 scale(0)、大容器宽高位置重排、reduced-motion 规则）。
function auditStyles() {
  const layoutRe = /^(width|height|top|left|right|bottom|inset)$/;
  // 两个方向都缩得很小才算"从 0 缩放"；横向进度条这类只拉一个方向的不算。
  const effectiveScales = (transform, scaleProp) => {
    const out = [];
    for (const m of transform.matchAll(/scale(3d)?\(\s*([\d.]+)\s*(?:,\s*([\d.]+))?/g)) out.push(Math.max(+m[2], m[3] === undefined ? +m[2] : +m[3]));
    for (const m of transform.matchAll(/matrix\(\s*(-?[\d.e-]+)\s*,\s*(-?[\d.e-]+)\s*,\s*(-?[\d.e-]+)\s*,\s*(-?[\d.e-]+)/g)) out.push(Math.max(Math.hypot(+m[1], +m[2]), Math.hypot(+m[3], +m[4])));
    if (scaleProp && scaleProp !== "none") { const v = scaleProp.split(/\s+/).map(Number).filter((n) => !isNaN(n)); if (v.length) out.push(v.length === 1 ? v[0] : Math.max(v[0], v[1])); }
    return out;
  };
  const splitTop = (str, sepRe) => {
    const parts = [];
    let depth = 0, cur = "";
    for (const ch of str) {
      if (ch === "(") depth++;
      else if (ch === ")") depth = Math.max(0, depth - 1);
      if (depth === 0 && sepRe.test(ch)) { if (cur.trim()) parts.push(cur.trim()); cur = ""; }
      else cur += ch;
    }
    if (cur.trim()) parts.push(cur.trim());
    return parts;
  };
  const parseTimeMs = (tok) => {
    const m = /^([+-]?(?:\d+\.?\d*|\.\d+))(m?s)$/i.exec(tok.trim());
    if (!m) return null;
    return m[2].toLowerCase() === "ms" ? parseFloat(m[1]) : parseFloat(m[1]) * 1000;
  };
  // 含 var() 的 transition 简写在 Chrome CSSOM 中会导致 transitionProperty / transitionDuration 返回空串，需直接拆解简写原文。
  const parseTransitions = (s) => {
    const rawProp = s.transitionProperty || "";
    const rawDur = s.transitionDuration || "";
    const rawTiming = s.transitionTimingFunction || "";
    const rawShort = s.transition || s.getPropertyValue("transition") || "";
    if (rawProp || rawDur) {
      const props = rawProp.split(",").map((p) => p.trim()).filter(Boolean);
      const durs = rawDur.split(",").map((d) => parseTimeMs(d) || 0);
      const timings = rawTiming ? splitTop(rawTiming, /,/) : [];
      const n = Math.max(props.length, durs.length);
      const items = [];
      for (let i = 0; i < n; i++) items.push({ prop: props[i % Math.max(1, props.length)] || "", duration: durs[i % Math.max(1, durs.length)] || 0, timing: timings[i % Math.max(1, timings.length)] || "" });
      return items;
    }
    if (!rawShort || /^\s*none\s*$/i.test(rawShort)) return [];
    const items = [];
    for (const seg of splitTop(rawShort, /,/)) {
      const toks = splitTop(seg, /\s/);
      if (!toks.length || toks.includes("none")) continue;
      let prop = "", duration = null, timing = "";
      for (const tok of toks) {
        const ms = parseTimeMs(tok);
        if (ms !== null) { if (duration === null) duration = ms; continue; }
        if (/^(ease|ease-in|ease-out|ease-in-out|linear|step-start|step-end)$/i.test(tok) || /^(cubic-bezier|steps|linear)\(/i.test(tok)) { timing = tok; continue; }
        if (/^var\(/i.test(tok)) { if (!timing) timing = tok; continue; }
        if (/^(normal|allow-discrete)$/i.test(tok)) continue;
        if (!prop) prop = tok;
      }
      if (!prop && duration !== null) prop = "all";
      if (prop || duration !== null) items.push({ prop: prop || "all", duration: duration ?? -1, timing });
    }
    return items;
  };
  const stripStatePseudos = (sel) => sel
    .replace(/::?[a-z-]+(?:\([^)]*\))?/gi, (m) => (/^:(hover|focus|focus-visible|focus-within|active|visited|target)$/i.test(m) || /^::/.test(m)) ? "" : m)
    .trim();
  const queryMatching = (sel) => {
    const found = [];
    for (const part of splitTop(sel, /,/)) {
      const clean = stripStatePseudos(part);
      if (!clean) continue;
      try { found.push(...document.querySelectorAll(clean)); } catch {}
    }
    return [...new Set(found)];
  };
  const out = { transitionAll: [], scaleFromZero: [], layoutTransitions: [], reducedMotionRules: 0, unreadableSheets: 0 };
  const keyframes = {};
  const walk = (rules, inReduced) => {
    for (const rule of rules) {
      if (rule.type === CSSRule.MEDIA_RULE) { const rm = /prefers-reduced-motion/.test(rule.conditionText || rule.media.mediaText); if (rm) out.reducedMotionRules++; walk(rule.cssRules, inReduced || rm); continue; }
      if (rule.cssRules && rule.type !== CSSRule.KEYFRAMES_RULE && rule.type !== CSSRule.STYLE_RULE) { walk(rule.cssRules, inReduced); continue; }
      if (rule.type === CSSRule.KEYFRAMES_RULE) {
        const scales = [];
        for (const k of rule.cssRules) scales.push(...effectiveScales(k.style.transform || "", k.style.scale || ""));
        keyframes[rule.name] = scales.length ? Math.min(...scales) : null;
        if (scales.length && Math.min(...scales) < 0.5) out.scaleFromZero.push("@keyframes " + rule.name);
        continue;
      }
      if (rule.type !== CSSRule.STYLE_RULE || inReduced) { if (rule.cssRules) walk(rule.cssRules, inReduced); continue; }
      const s = rule.style, sel = rule.selectorText;
      const trans = parseTransitions(s);
      const props = trans.map((t) => t.prop).filter(Boolean);
      if ((s.transition && /(^|[\s,])all([\s,]|$)/.test(s.transition)) || props.includes("all")) out.transitionAll.push(sel);
      const layoutItems = trans.filter((t) => layoutRe.test(t.prop) && (t.duration > 0 || t.duration === -1));
      if (layoutItems.length) {
        const els = queryMatching(sel);
        const visibleBoxes = els.map((el) => { const r = el.getBoundingClientRect(); return { w: el.offsetWidth || r.width, h: el.offsetHeight || r.height }; }).filter((b) => b.w > 0 && b.h > 0);
        const allSmall = visibleBoxes.length > 0 && visibleBoxes.every((b) => (b.w * b.h) / (innerWidth * innerHeight) <= 0.05);
        if (!allSmall) out.layoutTransitions.push(`${sel}：${[...new Set(layoutItems.map((t) => t.prop))].join("、")}`);
      }
    }
  };
  for (const sheet of document.styleSheets) { try { walk(sheet.cssRules, false); } catch { out.unreadableSheets++; } }
  return out;
}

// ---------- 检查流程 ----------

function parseAction(raw) {
  const i = raw.indexOf(":");
  const type = i < 0 ? raw : raw.slice(0, i), arg = i < 0 ? "" : raw.slice(i + 1);
  if (!["click", "hover", "unhover", "spam", "key", "scroll", "wait"].includes(type)) throw new Error(`不认识的操作：${raw}`);
  return { raw, type, arg };
}

async function center(page, selector) {
  const box = await evaluate(page, (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    el.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
    const r = el.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
  }, selector);
  if (!box) throw new Error(`找不到元素：${selector}`);
  return box;
}

const mouse = (page, type, x, y, extra = {}) => page.send("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: 1, ...extra });

function snapshotStyle(selector) {
  const el = document.querySelector(selector);
  if (!el) return "";
  const pick = (e) => { const s = getComputedStyle(e); return [s.transform, s.scale, s.translate, s.backgroundColor, s.boxShadow, s.opacity, s.filter, s.color, s.borderColor].join("|"); };
  return [el, ...el.querySelectorAll("*")].slice(0, 20).map(pick).join("§");
}

async function runAction(page, action, ctx) {
  const result = { action: action.raw, animations: [], iframeAnimations: [], notes: [], sheet: null };
  const before = page.animations.length;
  if (action.type === "wait") { await sleep(Number(action.arg) || 500); return result; }
  if (action.type === "scroll") {
    await evaluate(page, (y) => scrollTo({ top: y, left: 0, behavior: "instant" }), Number(action.arg) || 0);
    await settle(page);
    await resolvePending(page);
    const slice = page.animations.slice(before);
    result.animations = slice.filter((a) => !a.inIframe);
    result.iframeAnimations = slice.filter((a) => a.inIframe);
    return result;
  }

  if (action.type === "spam") {
    const { x, y } = await center(page, action.arg);
    for (let i = 0; i < 5; i++) { await mouse(page, "mousePressed", x, y); await mouse(page, "mouseReleased", x, y); await sleep(40); }
    await settle(page);
    await resolvePending(page);
    const slice = page.animations.slice(before);
    result.animations = slice.filter((a) => !a.inIframe);
    result.iframeAnimations = slice.filter((a) => a.inIframe);
    const restarts = {};
    for (const a of result.animations) if (a.type === "CSSAnimation" && a.target) restarts[a.target] = (restarts[a.target] || 0) + 1;
    result.restarted = Object.entries(restarts).filter(([, n]) => n >= 3).map(([t]) => t);
    return result;
  }

  // 其余操作录逐帧图：放慢全部动画，开始录屏，执行操作，等动画结束。
  let pressFeedback = null;
  let escTargetCount = 0;
  if (action.type === "key" && action.arg === "Escape") {
    // 标记当前打开的弹层与全屏遮罩：关弹窗期间仅归因这些容器及其子树的动画，严禁把指针落在下层卡片触发的悬停算进退场。
    escTargetCount = await evaluate(page, () => {
      document.querySelectorAll("[data-mc-esc-target]").forEach((el) => delete el.dataset.mcEscTarget);
      const ovSel = "dialog[open], [role=dialog], [role=alertdialog], [aria-modal=true], [role=menu], [role=listbox], [popover]:popover-open, [class*=modal], [class*=Modal], [class*=drawer], [class*=Drawer], [class*=sheet], [class*=Sheet], [class*=popover], [class*=Popover], [class*=dropdown], [class*=Dropdown], [class*=menu], [class*=Menu], [class*=dialog], [class*=Dialog], .ov, [data-mc-overlay]";
      const vis = (el) => { const s = getComputedStyle(el); const r = el.getBoundingClientRect(); return s.display !== "none" && s.visibility !== "hidden" && Number(s.opacity) > 0.02 && r.width > 8 && r.height > 8; };
      let count = 0;
      for (const el of document.querySelectorAll(ovSel)) {
        if (!vis(el)) continue;
        el.dataset.mcEscTarget = "1";
        count++;
      }
      for (const el of document.body.querySelectorAll("*")) {
        if (el.dataset.mcEscTarget) continue;
        const s = getComputedStyle(el);
        const r = el.getBoundingClientRect();
        if (s.position === "fixed" && r.width >= innerWidth * 0.9 && r.height >= innerHeight * 0.9 && vis(el)) {
          el.dataset.mcEscTarget = "1";
          count++;
        }
      }
      return count;
    });
  }
  await page.send("Animation.setPlaybackRate", { playbackRate: 1 / ctx.slow });
  startRecording(page);
  await sleep(120);
  const t0 = Date.now() / 1000;
  if (action.type === "hover" || action.type === "click") {
    const { x, y } = await center(page, action.arg);
    await mouse(page, "mouseMoved", x, y);
    if (action.type === "click") {
      const baseline = await evaluate(page, snapshotStyle, action.arg);
      const startCount = page.animations.length;
      await mouse(page, "mousePressed", x, y);
      await sleep(15 * ctx.slow); // 相当于正常速度下按住约 15ms
      const pressed = await evaluate(page, snapshotStyle, action.arg);
      pressFeedback = pressed !== baseline || page.animations.length > startCount;
      await sleep(60 * ctx.slow);
      await mouse(page, "mouseReleased", x, y);
    }
  } else if (action.type === "unhover") {
    await mouse(page, "mouseMoved", 1, 1);
  } else if (action.type === "key") {
    await page.send("Input.dispatchKeyEvent", { type: "keyDown", key: action.arg, code: action.arg, ...(action.arg === "Escape" ? { windowsVirtualKeyCode: 27 } : {}) });
    await page.send("Input.dispatchKeyEvent", { type: "keyUp", key: action.arg, code: action.arg, ...(action.arg === "Escape" ? { windowsVirtualKeyCode: 27 } : {}) });
  }
  await sleep(150);
  await settle(page, 1500 * ctx.slow, 300);
  await sleep(200);
  await stopRecording(page);
  await page.send("Animation.setPlaybackRate", { playbackRate: 1 });
  await resolvePending(page);
  if (escTargetCount > 0) {
    await evaluate(page, () => document.querySelectorAll("[data-mc-esc-target]").forEach((el) => delete el.dataset.mcEscTarget)).catch(() => {});
  }
  const slice = page.animations.slice(before);
  const hostAnims = slice.filter((a) => !a.inIframe);
  result.animations = escTargetCount > 0 ? hostAnims.filter((a) => a.inEscOverlay) : hostAnims;
  result.iframeAnimations = slice.filter((a) => a.inIframe);
  result.pressFeedback = pressFeedback;
  result.sheet = ctx.noSheet ? null : await writeSheet(ctx, page.frames, t0, action.raw);
  return result;
}

// 把逐帧截图拼成一张图：时间标的是正常速度下的毫秒数。
async function writeSheet(ctx, frames, t0, label, slow = ctx.slow, { caption = null, max = 12, keepAll = false } = {}) {
  if (!frames.length) return null;
  const pick = [];
  const unique = keepAll ? frames : frames.filter((f, i) => i === 0 || f.data !== frames[i - 1].data);
  const n = Math.min(max, unique.length);
  for (let i = 0; i < n; i++) pick.push(unique[Math.round((i * (unique.length - 1)) / Math.max(1, n - 1))]);
  const cells = pick.map((f) => `<figure><img src="data:image/jpeg;base64,${f.data}"><figcaption>${caption ? caption(f) : `${Math.max(0, Math.round(((f.t - t0) * 1000) / slow))}ms`}</figcaption></figure>`).join("");
  const html = `<!doctype html><meta charset="utf-8"><style>body{margin:0;padding:16px;background:#f2f2ef;font:13px -apple-system,sans-serif;color:#333}h1{font-size:14px;margin:0 0 12px}div{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}figure{margin:0;background:#fff;border:1px solid #ddd}img{display:block;width:100%}figcaption{padding:4px 8px}</style><h1>${label.replace(/</g, "&lt;")} · ${n} 帧${caption ? "" : "（时间为正常速度下的毫秒）"}</h1><div>${cells}</div>`;
  const sheetPage = await openPage(ctx.browser, { width: 1200, height: 800 });
  try {
    await sheetPage.send("Page.navigate", { url: "about:blank" });
    await sleep(100);
    await evaluate(sheetPage, (h) => { document.open(); document.write(h); document.close(); }, html);
    await evaluate(sheetPage, () => Promise.all([...document.images].map((img) => img.decode().catch(() => {}))));
    const height = await evaluate(sheetPage, () => document.documentElement.scrollHeight);
    await sheetPage.send("Emulation.setDeviceMetricsOverride", { width: 1200, height, deviceScaleFactor: 1, mobile: false });
    const { data } = await sheetPage.send("Page.captureScreenshot", { format: "png" });
    const file = join(ctx.out, `${String(++ctx.sheetIndex).padStart(2, "0")}-${label.replace(/[^\w一-龥-]+/g, "_").slice(0, 40)}.png`);
    writeFileSync(file, Buffer.from(data, "base64"));
    return file;
  } finally { await sheetPage.dispose(); }
}


// ---------- 体检：自动发现需要动效的组件并深度检查 ----------

// 在页面里找候选：弹层触发器、标签页、折叠面板、首屏主按钮。返回可用的唯一选择器。
function discoverComponents() {
  const visible = (el) => { const s = getComputedStyle(el); const r = el.getBoundingClientRect(); return s.display !== "none" && s.visibility !== "hidden" && r.width > 4 && r.height > 4; };
  const sel = (el) => {
    if (el.id && document.querySelectorAll(`#${CSS.escape(el.id)}`).length === 1) return `#${CSS.escape(el.id)}`;
    const parts = [];
    for (let n = el; n && n !== document.body && parts.length < 6; n = n.parentElement) {
      let part = n.tagName.toLowerCase();
      const same = n.parentElement ? [...n.parentElement.children].filter((c) => c.tagName === n.tagName) : [];
      if (same.length > 1) part += `:nth-of-type(${same.indexOf(n) + 1})`;
      parts.unshift(part);
      // 带祖先 id 时从 id 起算；到 body 为止都没有唯一匹配时用完整路径。选择器必须正好指回这个元素。
      const anchor = n.parentElement && n.parentElement !== document.body && n.parentElement.id ? `#${CSS.escape(n.parentElement.id)} > ` : n.parentElement === document.body ? "body > " : "";
      const candidate = anchor + parts.join(" > ");
      const hits = anchor ? document.querySelectorAll(candidate) : [];
      if (anchor && hits.length === 1 && hits[0] === el) return candidate;
    }
    const full = "body > " + parts.join(" > ");
    return document.querySelector(full) === el ? full : null;
  };
  const label = (el) => (el.getAttribute("aria-label") || el.innerText || el.title || "").trim().replace(/\s+/g, " ").slice(0, 20);
  const OPEN_WORDS = /(菜单|更多|设置|分享|打开|新建|筛选|选择|详情|编辑|删除|登录|注册|menu|more|open|share|filter|settings|options|select|edit|delete|new|create|sign|login|⋯|…|\.\.\.)/i;
  // 退出登录这类按钮会离开当前状态，后面的组件就测不到了，体检时跳过
  const LEAVE_WORDS = /(退出|登出|注销|log ?out|sign ?out)/i;
  const clickables = [...document.querySelectorAll("button, [role=button], a[href^='#'], summary, [aria-haspopup], [aria-expanded], [aria-controls], [popovertarget], [commandfor], [data-bs-toggle], [data-toggle], [data-modal], [data-dialog], [data-drawer], [data-preview], a[class*=card-trigger], button[class*=card-trigger]")].filter((el) => visible(el) && el.getAttribute("aria-hidden") !== "true" && !el.closest("[aria-hidden='true']"));
  const overlays = [], seen = new Set(), seenCardKind = new Set();
  for (const el of clickables) {
    if (el.closest("[role=tablist]") || el.tagName === "SUMMARY") continue;
    const isCardPreview = el.matches("[data-modal], [data-dialog], [data-drawer], [data-preview], a[class*=card-trigger], button[class*=card-trigger]");
    const hinted = isCardPreview || el.hasAttribute("aria-haspopup") || el.hasAttribute("aria-controls") || el.hasAttribute("popovertarget") || el.hasAttribute("commandfor") || el.hasAttribute("data-bs-toggle") || el.hasAttribute("data-toggle") || (el.getAttribute("aria-expanded") !== null);
    if (LEAVE_WORDS.test(label(el))) continue;
    if (!hinted && !OPEN_WORDS.test(label(el))) continue;
    // 同类画廊预览卡片只取第一张代表抽检一次，避免 20 张卡重复打开同一弹窗
    if (isCardPreview) {
      const kindKey = `${el.tagName}:${[...el.classList].sort().join(".")}`;
      if (seenCardKind.has(kindKey)) continue;
      seenCardKind.add(kindKey);
    }
    const s = sel(el); if (!s || seen.has(s)) continue; seen.add(s);
    overlays.push({ selector: s, label: label(el) });
  }
  const tabs = [...document.querySelectorAll("[role=tablist]")].filter(visible).map((list) => {
    const items = [...list.querySelectorAll("[role=tab]")].filter(visible);
    const target = items.find((t) => t.getAttribute("aria-selected") !== "true") || items[1];
    const s = target && sel(target);
    return s ? { selector: s, label: label(target) } : null;
  }).filter(Boolean);
  const accordions = [...document.querySelectorAll("details > summary, [aria-expanded][aria-controls]")].filter(visible)
    .filter((el) => el.tagName === "SUMMARY" || !el.hasAttribute("aria-haspopup")).slice(0, 4).map((el) => ({ selector: sel(el), label: label(el) })).filter((x) => x.selector);
  const accSet = new Set(accordions.map((a) => a.selector));
  const buttons = [...document.querySelectorAll("button, [role=button], a.button, a.btn, a[class*=button], a[class*=btn]")].filter(visible)
    .filter((el) => { const r = el.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0 && r.width >= 60; }).slice(0, 6).map((el) => ({ selector: sel(el), label: label(el) })).filter((x) => x.selector);
  return { overlays: overlays.filter((o) => !accSet.has(o.selector)).slice(0, 12), tabs: tabs.slice(0, 4), accordions, buttons };
}

// 在页面里给当前可见的“像弹层的东西”打标记，打开后再找新出现的那个。
const OVERLAY_SCRIPT = String.raw`(() => {
  const OV = 'dialog, [role=dialog], [role=alertdialog], [role=menu], [role=listbox], [role=tooltip], [popover], [aria-modal=true], [class*=modal], [class*=Modal], [class*=drawer], [class*=Drawer], [class*=sheet], [class*=Sheet], [class*=popover], [class*=Popover], [class*=dropdown], [class*=Dropdown], [class*=menu], [class*=Menu], [class*=dialog], [class*=Dialog], [class*=toast], [class*=Toast]';
  const visible = (el) => { const s = getComputedStyle(el); const r = el.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && Number(s.opacity) > 0.02 && r.width > 8 && r.height > 8; };
  const floating = (el) => { const s = getComputedStyle(el); const r = el.getBoundingClientRect(); return (s.position === 'fixed' || s.position === 'absolute') && r.width * r.height > innerWidth * innerHeight * 0.01; };
  // 弹层浮在当前画面上：离视口超过一屏的不算（页面别处自动播放的演示、滚动叙事里的层）；留一屏余量给从屏幕外滑进来的抽屉和底部面板。
  const near = (el) => { const r = el.getBoundingClientRect(); return r.bottom > -innerHeight && r.top < innerHeight * 2 && r.right > -innerWidth && r.left < innerWidth * 2; };
  const candidates = () => [...new Set([...document.querySelectorAll(OV), ...[...document.body.querySelectorAll('*')].filter(floating)])];
  const fresh = () => candidates().filter((el) => !el.dataset.mcSeen && !el.dataset.mcNoise && near(el) && (visible(el) || el.getAnimations().length));
  // 画面签名：整体透明度（连同祖先）、屏幕矩形、裁切和滤镜。每帧用脚本改样式的进出场不进浏览器动画接口，靠它取证。
  const sig = (el) => {
    if (!el.isConnected) return 'gone';
    let o = 1;
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden') return 'hidden'; o *= Number(s.opacity); }
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return [o.toFixed(2), r.left.toFixed(1), r.top.toFixed(1), r.width.toFixed(1), r.height.toFixed(1), s.clipPath, s.filter].join('|');
  };
  let watching = null;
  return { mark() { for (const el of candidates()) if (visible(el)) el.dataset.mcSeen = '1'; },
    // 没有任何操作时自己冒出来的层是页面在自动播放，不是这次点击打开的弹层
    noise() { for (const el of fresh()) el.dataset.mcNoise = '1'; },
    find() {
      const f = fresh();
      const top = f.filter((el) => !f.some((o) => o !== el && o.contains(el)));
      top.sort((a, b) => (b.matches('dialog,[role=dialog],[role=alertdialog],[aria-modal=true],[role=menu],[role=listbox]') - a.matches('dialog,[role=dialog],[role=alertdialog],[aria-modal=true],[role=menu],[role=listbox]')) || (b.getBoundingClientRect().width * b.getBoundingClientRect().height - a.getBoundingClientRect().width * a.getBoundingClientRect().height));
      return top;
    },
    // 逐帧记录 getEls() 给出的元素：画面签名变了几次、从第一次变到最后一次变隔了多久
    watch(getEls, ms = 1500) {
      if (watching) watching.on = false;
      const stats = new Map(), state = { stats, on: true }, t0 = performance.now();
      let scanned = -1e9;
      watching = state;
      const tick = () => {
        if (!state.on) return;
        const now = performance.now();
        if (now - scanned > (stats.size ? 100 : 30)) { scanned = now; for (const el of getEls()) if (el && !stats.has(el) && stats.size < 8) stats.set(el, { last: null, changes: 0, from: 0, to: 0 }); }
        for (const [el, st] of stats) { const g = sig(el); if (st.last === null) st.last = g; else if (g !== st.last) { st.last = g; if (!st.changes) st.from = now; st.changes++; st.to = now; } }
        if (now - t0 < ms) requestAnimationFrame(tick); else state.on = false;
      };
      requestAnimationFrame(tick);
    },
    // ov 自己、它里面或包着它的被记录元素里，变化最多的那一个；ov 为空时取全部记录里最多的
    motionOf(ov) {
      if (!watching) return null;
      let best = null;
      for (const [el, st] of watching.stats) {
        if (ov && !(el === ov || ov.contains(el) || el.contains(ov))) continue;
        const m = { changes: st.changes, ms: st.changes ? Math.round(st.to - st.from) + 16 : 0 };
        if (!best || m.changes > best.changes) best = m;
      }
      return best;
    } };
})()`;

// 画面签名至少连续变了 3 次、前后跨了 40ms 以上，才算脚本逐帧驱动的动画；一次到位的显示和隐藏只变 1 次
const scripted = (m) => !!(m && m.changes >= 3 && m.ms >= 40);

function overlayInfo(triggerSel, phase) {
  const api = window.__mcOverlay;
  const trigger = document.querySelector(triggerSel);
  let ov = document.querySelector("[data-mc-overlay]");
  if (!ov && phase === "open") { const found = api.find(); ov = found[0] || null; if (ov) ov.dataset.mcOverlay = "1"; }
  if (!ov) return null;
  const anims = document.getAnimations().filter((a) => a.effect && a.effect.target && (a.effect.target === ov || ov.contains(a.effect.target) || a.effect.target.contains?.(ov) === false && getComputedStyle(a.effect.target).position === "fixed" && a.effect.target.getBoundingClientRect().width >= innerWidth * 0.9));
  const scales = [];
  for (const a of anims) for (const f of a.effect.getKeyframes()) {
    const t = `${f.transform || ""} ${f.scale || ""}`;
    for (const m of t.matchAll(/scale(3d)?\(\s*([\d.]+)\s*(?:,\s*([\d.]+))?/g)) scales.push(Math.max(+m[2], m[3] === undefined ? +m[2] : +m[3]));
    if (f.scale && f.scale !== "none") { const v = String(f.scale).split(/\s+/).map(Number).filter((n) => !isNaN(n)); if (v.length) scales.push(v.length === 1 ? v[0] : Math.max(v[0], v[1])); }
  }
  const timings = anims.map((a) => { const t = a.effect.getTiming(); return (Number(t.delay) || 0) + (Number(t.duration) || 0); }).filter((d) => d > 0);
  const r = ov.getBoundingClientRect(), tr = trigger?.getBoundingClientRect();
  const s = getComputedStyle(ov);
  const modal = ov.matches("dialog:modal, [aria-modal=true], [role=dialog], [role=alertdialog], [class*=modal], [class*=Modal], [class*=drawer], [class*=Drawer], [class*=sheet], [class*=Sheet]") || r.width * r.height > innerWidth * innerHeight * 0.25;
  const gap = tr ? Math.max(0, Math.max(r.left - tr.right, tr.left - r.right, 0) + Math.max(r.top - tr.bottom, tr.top - r.bottom, 0)) : null;
  const visibleNow = s.display !== "none" && s.visibility !== "hidden" && Number(s.opacity) > 0.02 && r.width > 8 && r.height > 8 && ov.isConnected;
  const root = document.scrollingElement;
  const locked = ["hidden", "clip"].includes(getComputedStyle(document.body).overflowY) || ["hidden", "clip"].includes(getComputedStyle(document.documentElement).overflowY) || !!document.querySelector("dialog:modal");
  const name = ov.tagName.toLowerCase() + (ov.id ? "#" + ov.id : "") + [...ov.classList].slice(0, 2).map((c) => "." + c).join("") + (ov.getAttribute("role") ? `[role=${ov.getAttribute("role")}]` : "");
  return { name, modal, gap: gap === null ? null : Math.round(gap), animations: anims.length, maxMs: Math.round(Math.max(0, ...timings)), minScale: scales.length ? Math.min(...scales) : null,
    focusInside: ov.contains(document.activeElement), focusOnTrigger: document.activeElement === trigger, visible: visibleNow, locked, scrollable: root.scrollHeight > innerHeight + 10, js: api.motionOf(ov) };
}

async function auditOverlay(page, ctx, comp) {
  const result = { kind: "overlay", ...comp, found: false };
  await evaluate(page, (script) => { window.__mcOverlay = eval(script); document.querySelectorAll("[data-mc-overlay],[data-mc-seen]").forEach((el) => { delete el.dataset.mcOverlay; delete el.dataset.mcSeen; }); window.__mcOverlay.mark(); }, OVERLAY_SCRIPT);
  let point;
  try { point = await center(page, comp.selector); } catch { return { ...result, error: "找不到触发器" }; }
  // 不操作先等一小会儿：这段时间里自己冒出来的层是页面在自动播放，后面不当成这次点击打开的弹层
  await sleep(30 * ctx.slow);
  await evaluate(page, () => { window.__mcOverlay.noise(); window.__mcOverlay.mark(); window.__mcOverlay.watch(() => window.__mcOverlay.find()); });
  await page.send("Animation.setPlaybackRate", { playbackRate: 1 / ctx.slow });
  const t0 = Date.now() / 1000;
  startRecording(page);
  await mouse(page, "mouseMoved", point.x, point.y);
  await mouse(page, "mousePressed", point.x, point.y);
  await mouse(page, "mouseReleased", point.x, point.y);
  await sleep(30 * ctx.slow);
  const open = await evaluate(page, overlayInfo, comp.selector, "open");
  await settle(page, 1500 * ctx.slow, 300);
  await stopRecording(page);
  if (!open) { await page.send("Animation.setPlaybackRate", { playbackRate: 1 }); return result; }
  result.found = true;
  result.open = open;
  result.sheetOpen = await writeSheet(ctx, page.frames, t0, `体检 打开 ${comp.label || comp.selector}`);
  const settled = await evaluate(page, overlayInfo, comp.selector, "settled");
  if (settled?.js && (!open.js || settled.js.changes > open.js.changes)) open.js = settled.js;
  result.locked = settled?.locked ?? null;
  result.focusInside = settled?.focusInside ?? null;
  // 关闭：先按 Esc，不行再点页面左上角空白处；30ms 提前探测一次动画启动，区分真无离场与 setTimeout 提前截断。
  const probeClose = async (triggerFn) => {
    await evaluate(page, () => window.__mcOverlay.watch(() => [document.querySelector("[data-mc-overlay]")]));
    const startAt = Date.now();
    await triggerFn();
    await sleep(30);
    const early = await evaluate(page, overlayInfo, comp.selector, "close");
    const rest = Math.max(0, 30 * ctx.slow - 30);
    if (rest > 0) await sleep(rest);
    const late = await evaluate(page, overlayInfo, comp.selector, "close");
    await settle(page, 1200 * ctx.slow, 300);
    const settleEndAt = Date.now();
    const after = await evaluate(page, overlayInfo, comp.selector, "after");
    const picked = (late && late.animations > 0) ? late : (early && early.animations > 0 ? early : (late || early));
    const expectedSlowMs = (picked?.maxMs || 0) * ctx.slow;
    const actualRunMs = Math.max(0, settleEndAt - startAt - 280);
    const cutBeforeLate = ctx.slow > 1 && Boolean(early && early.animations > 0 && early.maxMs >= 80 && (!late || !late.visible || late.animations === 0) && 30 * ctx.slow < early.maxMs * ctx.slow * 0.8);
    const cutDuringSettle = ctx.slow > 1 && Boolean(picked && picked.animations > 0 && picked.maxMs >= 80 && (!after || !after.visible) && actualRunMs < expectedSlowMs * 0.65);
    return { close: picked, after, timerDesync: cutBeforeLate || cutDuringSettle };
  };
  const t1 = Date.now() / 1000;
  startRecording(page);
  let closeAttempt = await probeClose(async () => {
    await page.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 });
    await page.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 });
  });
  let close = closeAttempt.close;
  let after = closeAttempt.after;
  let timerDesync = closeAttempt.timerDesync;
  result.escCloses = !after || !after.visible;
  if (!result.escCloses) {
    closeAttempt = await probeClose(async () => {
      await mouse(page, "mousePressed", 6, 6);
      await mouse(page, "mouseReleased", 6, 6);
    });
    close = closeAttempt.close;
    after = closeAttempt.after;
    timerDesync = closeAttempt.timerDesync;
  }
  await stopRecording(page);
  await page.send("Animation.setPlaybackRate", { playbackRate: 1 });
  result.closed = !after || !after.visible;
  result.close = close;
  result.timerDesync = Boolean(result.closed && timerDesync);
  // 关掉后节点可能已被移除，按记录里的元素取离场的画面取证
  const closeJs = await evaluate(page, () => window.__mcOverlay.motionOf(null));
  if (result.close && closeJs) result.close.js = closeJs;
  else if (closeJs) result.closeJs = closeJs;
  result.focusReturned = after?.focusOnTrigger ?? (await evaluate(page, (sel) => document.activeElement === document.querySelector(sel), comp.selector));
  result.sheetClose = await writeSheet(ctx, page.frames, t1, `体检 关闭 ${comp.label || comp.selector}`);
  // 快速开关：打开后 60ms 内关闭，不能卡在中间
  if (result.closed) {
    await mouse(page, "mousePressed", point.x, point.y); await mouse(page, "mouseReleased", point.x, point.y);
    await sleep(60);
    await page.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 });
    await page.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 });
    if (!result.escCloses) { await mouse(page, "mousePressed", 6, 6); await mouse(page, "mouseReleased", 6, 6); }
    await settle(page, 2000, 250);
    const final = await evaluate(page, overlayInfo, comp.selector, "after");
    result.rapidStuck = !!(final && final.visible);
    if (result.rapidStuck) { await page.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }); await page.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }); await sleep(600); }
  }
  for (const s of [result.sheetOpen, result.sheetClose]) if (s) ctx.sheets.push(s);
  return result;
}

async function auditToggle(page, ctx, comp, kind) {
  const before = page.animations.length;
  const res = await runAction(page, parseAction(`click:${comp.selector}`), ctx);
  if (res.sheet) ctx.sheets.push(res.sheet);
  return { kind, ...comp, animations: res.animations.length, endMs: finiteEnd(res.animations), pressFeedback: res.pressFeedback, layout: layoutOf(page.animations.slice(before)) };
}

async function auditPress(page, comp) {
  const { x, y } = await center(page, comp.selector);
  const baseline = await evaluate(page, snapshotStyle, comp.selector);
  await mouse(page, "mouseMoved", x, y);
  await mouse(page, "mousePressed", x, y);
  await sleep(120);
  const pressed = await evaluate(page, snapshotStyle, comp.selector);
  await page.send("Input.dispatchMouseEvent", { type: "mouseReleased", x: 2, y: 2, button: "left", clickCount: 1 });
  await sleep(200);
  return { kind: "button", ...comp, pressFeedback: pressed !== baseline };
}

async function runAudit(page, ctx, reducedPage) {
  const found = await evaluate(page, discoverComponents);
  const items = [], skipped = [];
  // 前面的操作可能改变了页面（跳转、重绘、删掉了元素），某一项测不了就记下来，继续测后面的
  const attempt = async (comp, run) => {
    try { return await run(); } catch (error) { skipped.push({ ...comp, reason: String(error?.message || error).slice(0, 120) }); return null; }
  };
  for (const comp of found.overlays) {
    const r = await attempt(comp, () => auditOverlay(page, ctx, comp));
    if (r?.error) skipped.push({ ...comp, reason: r.error });
    else if (r?.found) items.push(r);
  }
  for (const comp of found.tabs) { const r = await attempt(comp, () => auditToggle(page, ctx, comp, "tabs")); if (r) items.push(r); }
  for (const comp of found.accordions) { const r = await attempt(comp, () => auditToggle(page, ctx, comp, "accordion")); if (r) items.push(r); }
  for (const comp of found.buttons) { try { items.push(await auditPress(page, comp)); } catch { /* 元素不可点 */ } }
  return { discovered: { overlays: found.overlays.length, tabs: found.tabs.length, accordions: found.accordions.length, buttons: found.buttons.length }, items, skipped };
}

function draftPlan(audit) {
  const items = audit.items.map((it) => ({
    name: `${{ overlay: it.open?.modal ? "弹窗/抽屉" : "弹出层", tabs: "标签页", accordion: "折叠面板", button: "按钮" }[it.kind]}：${it.label || it.selector}`,
    trigger: `click:${it.selector}`,
    purpose: it.kind === "button" ? "feedback" : "origin",
    feel: it.kind === "button" || it.kind === "tabs" ? "snap" : "glide",
  }));
  return {
    note: "由 motion_check --audit 自动生成的可选验收清单；常规页面无需手写 motion-plan.json，仅在需要 CI 固定回归时按需裁剪交给 --plan。",
    items,
  };
}

// ---------- 时间线与滚动录制 ----------

const distinct = (frames) => new Set(frames.map((f) => f.data)).size;

async function rectClip(page, selector) {
  const r = await evaluate(page, (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    el.scrollIntoView({ block: "center", behavior: "instant" });
    const b = el.getBoundingClientRect();
    // 截图的裁切区域用页面坐标，要加上当前滚动距离
    return { x: Math.max(0, b.left) + scrollX, y: Math.max(0, b.top) + scrollY, width: Math.min(innerWidth, b.right) - Math.max(0, b.left), height: Math.min(innerHeight, b.bottom) - Math.max(0, b.top) };
  }, selector);
  if (!r) throw new Error(`找不到元素：${selector}`);
  await sleep(300);
  return { ...r, scale: 1 };
}

// 按真实时间连续截图：定时器、自动播放、轮播不会被慢放，所以这里不放慢。
async function timelineFilm(page, ctx, { ms, focus }) {
  const clip = focus ? await rectClip(page, focus) : null;
  const before = page.animations.length;
  const t0 = Date.now() / 1000;
  startRecording(page, clip);
  await sleep(ms);
  await stopRecording(page);
  await resolvePending(page);
  const frames = page.frames;
  const sheet = await writeSheet(ctx, frames, t0, `时间线 ${focus || "整屏"}`, 1, { max: 16 });
  return { type: "timeline", target: focus || null, ms, frames: frames.length, distinct: distinct(frames), animations: page.animations.slice(before).filter((a) => !a.inIframe).length, sheet };
}

// 按滚动进度截图：0→100% 共 12 帧，再从底部倒回 50% 截一帧，确认能原路退回。
async function scrollFilm(page, ctx, selector) {
  const span = await evaluate(page, (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    const top = el.getBoundingClientRect().top + scrollY;
    const range = el.offsetHeight - innerHeight;
    return range > 40 ? { from: top, to: top + range } : { from: top - innerHeight * 0.8, to: top + el.offsetHeight - innerHeight * 0.2 };
  }, selector);
  if (!span) throw new Error(`找不到元素：${selector}`);
  const frames = [];
  const shoot = async (p, label) => {
    await evaluate(page, (y) => scrollTo({ top: y, left: 0, behavior: "instant" }), span.from + (span.to - span.from) * p);
    await sleep(700); // 等惯性跟随、滚动驱动动画落定
    const { data } = await page.send("Page.captureScreenshot", { format: "jpeg", quality: 60 });
    frames.push({ data, label });
  };
  for (let i = 0; i <= 11; i++) await shoot(i / 11, `${Math.round((i / 11) * 100)}%`);
  await shoot(0.5, "倒回 50%");
  const sheet = await writeSheet(ctx, frames, 0, `滚动 ${selector}`, 1, { caption: (f) => f.label, max: 13, keepAll: true });
  const forward = frames.slice(0, 12);
  return { type: "scroll", target: selector, frames: frames.length, distinct: distinct(forward), sheet };
}

async function scrollCheck(page) {
  const steps = await evaluate(page, () => ({ height: document.documentElement.scrollHeight, view: innerHeight }));
  // 记录滚动前在首屏以下已经清晰可见（有效透明度 > 0.8）的普通元素；
  // 若滚动进入触发区时它们被突然拉回 opacity < 0.25 重播淡入，即命中真实闪灭穿帮事故（scroll-flash-replay）。
  await evaluate(page, () => {
    const set = new WeakSet();
    const effOpacity = (el) => {
      let o = 1;
      for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
        const s = getComputedStyle(n);
        if (s.display === "none" || s.visibility === "hidden") return 0;
        o *= Number(s.opacity);
      }
      return o;
    };
    for (const el of document.body.querySelectorAll("*")) {
      const r = el.getBoundingClientRect();
      if (r.width <= 4 || r.height <= 4) continue;
      if (r.top + scrollY < innerHeight * 0.45) continue;
      let fixed = false;
      for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
        const pos = getComputedStyle(n).position;
        if (pos === "fixed" || pos === "sticky") { fixed = true; break; }
      }
      if (fixed) continue;
      if (effOpacity(el) > 0.8) set.add(el);
    }
    window.__mcWasVisible = set;
  });
  const before = page.animations.length;
  const triggered = new Map();
  const flashReplays = new Set();
  for (let y = steps.view * 0.5, i = 0; y < steps.height && i < 40; y += steps.view * 0.5, i++) {
    const mark = page.animations.length;
    await evaluate(page, (top) => scrollTo({ top, left: 0, behavior: "instant" }), y);
    await sleep(280);
    await resolvePending(page);
    for (const a of page.animations.slice(mark)) {
      if (a.inIframe || a.fixedOrSticky) continue;
      if (a.flashReplay && a.iterations !== Infinity && a.target) flashReplays.add(a.target);
      const reveal = a.props.some((p) => p === "opacity") && a.props.some((p) => /transform|translate|scale|filter|clip/.test(p));
      const revealTransition = a.type === "CSSTransition" && /opacity|transform|translate/.test(a.name);
      if ((reveal || revealTransition) && a.target) triggered.set(a.target, i);
    }
  }
  await evaluate(page, () => { delete window.__mcWasVisible; scrollTo({ top: 0, left: 0, behavior: "instant" }); });
  await sleep(300);
  return { revealed: [...triggered.keys()], steps: new Set(triggered.values()).size, flashReplays: [...flashReplays], total: page.animations.slice(before).filter((a) => !a.inIframe && !a.fixedOrSticky).length };
}

// ---------- 判定（纯事故安检仪：只拦真实体验与无障碍硬伤，不干涉曲线、时长与节奏审美） ----------

const isScaleFromZeroAccident = (x) => x.minScale !== null && x.area > 0.02 && (x.minScale < 0.15 || (x.minScale < 0.5 && !x.hasOriginTranslate));

function judge(report) {
  const issues = [];
  const add = (level, code, message, items = []) => issues.push({ level, code, message, items: items.slice(0, 6), count: items.length });
  const s = report.styles;
  const load = report.load;

  const bigZero = [
    ...load.scaleFromZero,
    ...report.actions.flatMap((a) => a.animations.filter(isScaleFromZeroAccident).map((x) => `${a.action} → ${x.target || x.name}`)),
    ...(report.plan || []).flatMap((p) => (p.scaleFromZero || []).map((x) => `${p.name} → ${x}`)),
  ];
  if (bigZero.length) add("error", "scale-from-zero", "大块元素无来路地从几乎 0 的大小缩放弹入；请从 0.95–0.97 起步配合透明度（真实共享元素卡片起飞不受此限）", [...new Set(bigZero)]);
  const distorted = [
    ...(load.nonUniform || []),
    ...report.actions.flatMap((a) => (a.nonUniform || []).map((x) => `${a.action} → ${x}`)),
    ...(report.plan || []).flatMap((p) => (p.nonUniform || []).map((x) => `${p.name} → ${x}`)),
  ];
  if (distorted.length) add("error", "non-uniform-scale", "大内容容器出现非等比缩放拉伸（纵横比畸变 >= 1.35×），会压扁或拉宽文字、图片与 iframe；改用等比微缩 + clip-path 或带防拉伸护栏的 flip()", [...new Set(distorted)]);
  if (report.scroll?.flashReplays?.length) add("error", "scroll-flash-replay", `滚动时有 ${report.scroll.flashReplays.length} 个原本已清晰可见的元素被突然拉回透明重播淡入；滚入动画必须在首屏渲染前同步预隐（opacity: 0）`, report.scroll.flashReplays);
  if (report.reduced && report.reduced.moving.length) add("error", "reduced-motion-ignored", `开了「减少动态效果」后仍有 ${report.reduced.moving.length} 处位移或缩放动画；这时应剥离位移与缩放，只保留柔和淡入淡出（勿用 0.01ms 敷衍）`, report.reduced.moving);
  if (s.transitionAll.length) add("warn", "transition-all", "用了 transition: all，会把颜色、尺寸、布局一起过渡，容易卡顿和误触发；只写真正会变的属性", s.transitionAll);
  const layoutAnimated = [...new Set([...(s.layoutTransitions || []), ...load.layout, ...report.actions.flatMap((a) => a.layout)])];
  if (layoutAnimated.length) add("warn", "layout-props", "大块容器或 iframe 在直接过渡 width/height/top/left，会逐帧重排或露白边；改用 transform、opacity 或 clip-path", layoutAnimated);
  for (const a of report.actions) {
    if (a.pressFeedback === false) add("warn", "no-press-feedback", `「${a.action}」按下时没有任何变化；按下应有即时反馈，例如缩到 0.97`, [a.action]);
    if (a.restarted?.length) add("warn", "not-interruptible", `「${a.action}」快速连点时动画每次从头重播；状态切换改用可中断 transition，让新动画从当前位置接力`, a.restarted);
  }
  if (!s.reducedMotionRules && report.reduced === null && (load.count || report.actions.some((a) => a.animations.length))) add("warn", "reduced-motion-missing", "样式里没有针对「减少动态效果」的规则");
  if (report.plan) {
    const missing = report.plan.filter((p) => p.animations === 0);
    if (missing.length) add("error", "plan-missing", "动效计划里这些操作执行后没有产生任何宿主动画", missing.map((p) => `${p.name}（${p.trigger}）`));
    const noPress = report.plan.filter((p) => p.purpose === "反馈" && p.pressFeedback === false);
    if (noPress.length) add("warn", "no-press-feedback", "这些反馈类操作按下的瞬间没有变化", noPress.map((p) => p.name));
  }
  if (report.audit) {
    const ov = report.audit.items.filter((x) => x.kind === "overlay");
    const name = (x) => `${x.label || x.selector}（${x.open?.name || "弹层"}）`;
    const noEnter = ov.filter((x) => !x.open.animations && !scripted(x.open.js));
    if (noEnter.length) add("error", "overlay-no-enter", "这些弹窗、抽屉或菜单打开时没有任何动画，直接闪现", noEnter.map(name));
    const noExit = ov.filter((x) => x.closed && (!x.close || !x.close.animations) && !scripted(x.close?.js ?? x.closeJs));
    if (noExit.length) add("error", "overlay-no-exit", "这些弹层关闭时直接消失，没有离场动画（常见原因：用 display:none 或直接移除节点）", noExit.map(name));
    const desync = ov.filter((x) => x.timerDesync);
    if (desync.length) add("warn", "overlay-timer-desync", "这些弹层的离场过渡被固定 setTimeout 提前截断，掉帧或慢放时会突然消失；改用 transitionend（配兜底）或状态机收尾", desync.map(name));
    const byScript = ov.filter((x) => (!x.open.animations && scripted(x.open.js)) || (x.closed && !x.close?.animations && scripted(x.close?.js ?? x.closeJs)));
    if (byScript.length) add("warn", "overlay-script-driven", "这些弹层的进出场由脚本逐帧驱动，不进浏览器动画接口；请直接打开逐帧图确认手感与减少动态效果", byScript.map((x) => `${name(x)}：进场约 ${x.open.js?.ms ?? 0}ms，离场约 ${(x.close?.js ?? x.closeJs)?.ms ?? 0}ms`));
    const zero = ov.filter((x) => x.open.minScale !== null && x.open.minScale < 0.5);
    if (zero.length) add("error", "overlay-scale-zero", "这些弹层从几乎 0 的大小缩放出来", zero.map(name));
    const slowExit = ov.filter((x) => x.close?.animations && x.open.animations && x.close.maxMs > x.open.maxMs);
    if (slowExit.length) add("warn", "overlay-exit-slower", "这些弹层离场比进场还慢；离场建议比进场短 30–40% 并加速收尾", slowExit.map((x) => `${name(x)}：进场 ${x.open.maxMs}ms，离场 ${x.close.maxMs}ms`));
    const far = ov.filter((x) => !x.open.modal && x.open.gap !== null && x.open.gap > 48);
    if (far.length) add("warn", "overlay-not-anchored", "这些菜单或气泡离触发它的按钮太远，看不出是谁打开的", far.map((x) => `${name(x)}：相距 ${x.open.gap}px`));
    const noEsc = ov.filter((x) => !x.escCloses);
    if (noEsc.length) add("warn", "overlay-esc", "这些弹层按 Esc 关不掉", noEsc.map(name));
    const stuck = ov.filter((x) => x.rapidStuck);
    if (stuck.length) add("error", "overlay-rapid-stuck", "快速打开再关闭后，这些弹层卡在了打开状态", stuck.map(name));
    const focus = ov.filter((x) => x.open.modal && x.closed && (x.focusReturned === false || x.focusInside === false));
    if (focus.length) add("warn", "overlay-focus", "这些弹窗打开后未将焦点移入弹窗或关闭后未将焦点归还触发按钮", focus.map(name));
    const lock = ov.filter((x) => x.open.modal && x.open.scrollable && x.locked === false);
    if (lock.length) add("warn", "overlay-scroll-lock", "这些弹窗打开时背景页面还能滚动", lock.map(name));
    const tabs = report.audit.items.filter((x) => x.kind === "tabs" && !x.animations);
    if (tabs.length) add("warn", "tabs-no-motion", "这些标签页切换时没有任何过渡，选中指示直接跳过去", tabs.map((x) => x.label || x.selector));
    const acc = report.audit.items.filter((x) => x.kind === "accordion" && !x.animations);
    if (acc.length) add("warn", "accordion-no-motion", "这些折叠面板展开时高度直接跳变", acc.map((x) => x.label || x.selector));
    if (report.audit.skipped?.length) add("warn", "audit-skipped", "这些组件体检时没能操作（多半是前面的操作改变了页面），请单独用 --action 检查", report.audit.skipped.map((x) => `${x.label || x.selector}：${x.reason}`));
    const btn = report.audit.items.filter((x) => x.kind === "button" && x.pressFeedback === false);
    if (btn.length) add("warn", "no-press-feedback", "首屏这些按钮按下时没有任何变化", btn.map((x) => x.label || x.selector));
  }
  if (report.reduced?.audit?.length) add("error", "overlay-reduced", "开了「减少动态效果」后，这些弹层仍在位移或缩放", report.reduced.audit);
  if (report.reduced?.plan?.length) add("error", "plan-reduced", "开了「减少动态效果」后，计划里这些操作仍在做位移或缩放", report.reduced.plan);
  const staticFilms = report.films.filter((f) => f.distinct < 2);
  if (staticFilms.length) add("warn", "film-static", "录制期间画面没有任何变化：动画可能没有自动开始，或没进入视口", staticFilms.map((f) => `${f.type === "scroll" ? "滚动" : "时间线"} ${f.target || "整屏"}`));
  if (report.errors.length) add("warn", "console-errors", "控制台有报错", report.errors);
  return issues;
}

function summarizeLoad(animations, viewportHeight = Infinity) {
  const host = animations.filter((a) => !a.inIframe);
  const fold = host.filter((a) => a.top === undefined || a.top < viewportHeight * 1.15);
  const finite = fold.filter((a) => a.iterations !== Infinity && a.iterations !== null);
  const totalMs = Math.round(Math.max(0, ...finite.map((a) => a.delay + a.duration * (a.iterations || 1))));
  const coreFinite = finite.filter((a) => a.isCore);
  const coreTotalMs = Math.round(Math.max(0, ...coreFinite.map((a) => a.delay + a.duration * (a.iterations || 1))));
  const sorted = [...finite].sort((a, b) => b.delay + b.duration - (a.delay + a.duration));
  const coreSorted = [...coreFinite].sort((a, b) => b.delay + b.duration - (a.delay + a.duration));
  return {
    count: fold.length,
    offscreenCount: host.length - fold.length,
    totalMs,
    coreTotalMs,
    staggered: new Set(finite.filter((a) => a.props.includes("opacity") || /opacity/.test(a.name)).map((a) => a.target)).size,
    lastTargets: sorted.slice(0, 3).map((a) => `${a.target || a.name}（${Math.round(a.delay + a.duration)}ms）`),
    coreTargets: coreSorted.slice(0, 3).map((a) => `${a.target || a.name}（${Math.round(a.delay + a.duration)}ms）`),
    scaleFromZero: finite.filter(isScaleFromZeroAccident).map((a) => a.target || a.name),
    nonUniform: nonUniformOf(fold),
    layout: layoutOf(fold),
  };
}

function nonUniformOf(animations) {
  return [...new Set(animations
    .filter((a) => !a.inIframe && a.nonUniform && a.nonUniform.ratio >= 1.35)
    .map((a) => `${a.target || a.name}（scaleX=${a.nonUniform.sx}, scaleY=${a.nonUniform.sy}, 畸变 ${a.nonUniform.ratio}×）`))];
}

function layoutOf(animations) {
  return [...new Set(animations.filter((a) => !a.inIframe && a.area > 0.05 && (a.props.some((p) => LAYOUT_PROPS.test(p)) || (a.type === "CSSTransition" && LAYOUT_PROPS.test(a.name)))).map((a) => `${a.target || "?"}：${a.type === "CSSTransition" ? a.name : a.props.filter((p) => LAYOUT_PROPS.test(p)).join("、")}`))];
}

// ---------- 动效计划 ----------

const PURPOSES = { feedback: "反馈", origin: "来路", guide: "引导", brand: "品牌", 反馈: "反馈", 来路: "来路", 引导: "引导", 品牌: "品牌" };
// 每种手感允许的最长时长（毫秒，含延迟）；高光时刻统一放宽到 1200ms
const FEEL_MAX = { snap: 350, glide: 650, flow: 750, pop: 500, out: 300, exit: 300 };

export function loadPlan(path) {
  let raw;
  try { raw = JSON.parse(readFileSync(path, "utf8")); } catch (error) { throw new Error(`读不了动效计划 ${path}：${error.message}`); }
  const items = Array.isArray(raw) ? raw : raw.items;
  if (!Array.isArray(items) || !items.length) throw new Error("动效计划需要 items 数组，至少一条");
  const profile = !Array.isArray(raw) && raw.profile !== undefined ? normalizeProfile(raw.profile) : null;
  const problems = [];
  items.forEach((it, i) => {
    const at = `第 ${i + 1} 条「${it?.name ?? "未命名"}」`;
    if (!it || typeof it !== "object") return problems.push(`${at}不是对象`);
    if (!it.name) problems.push(`${at}缺少 name`);
    try { parseAction(String(it.trigger || "")); } catch { problems.push(`${at}的 trigger 无效：${it.trigger}（写成 click:选择器、hover:选择器、key:Escape 等）`); }
    if (!PURPOSES[it.purpose]) problems.push(`${at}的 purpose 应为 feedback / origin / guide / brand 之一`);
    if (it.feel && it.feel !== "none" && !FEEL_MAX[it.feel]) problems.push(`${at}的 feel 应为 ${Object.keys(FEEL_MAX).join(" / ")} 或 none`);
  });
  if (problems.length) throw new Error("动效计划有问题：\n  " + problems.join("\n  "));
  return {
    profile,
    items: items.map((it) => ({ ...it, purpose: PURPOSES[it.purpose], highlight: Boolean(it.highlight), feel: it.feel || "glide" })),
    timelines: (raw.timelines || []).map((t) => ({ ms: Math.min(20000, Number(t.ms) || 4000), focus: t.focus || null })),
    scrollFilms: raw.scrollFilms || [],
  };
}

const finiteEnd = (anims) => Math.round(Math.max(0, ...anims.filter((a) => !a.inIframe && a.iterations !== Infinity && a.iterations !== null).map((a) => a.delay + a.duration * (a.iterations || 1))));

// ---------- 主程序 ----------

function parseArgs(argv) {
  const opts = { actions: [], timelines: [], scrollFilms: [], plan: null, audit: false, profile: null, viewport: "1440x900", out: "motion-check", slow: 10, scroll: true, reducedCheck: true, json: false, target: null };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--action") opts.actions.push(parseAction(argv[++i]));
    else if (a === "--viewport") opts.viewport = argv[++i];
    else if (a === "--profile") opts.profile = normalizeProfile(argv[++i]);
    else if (a === "--timeline") { const [ms, focus] = String(argv[++i]).split("@"); if (!(Number(ms) > 0)) throw new Error("--timeline 需要毫秒数，例如 6000 或 6000@#hero"); opts.timelines.push({ ms: Math.min(20000, Number(ms)), focus: focus || null }); }
    else if (a === "--scroll-film") opts.scrollFilms.push(argv[++i]);
    else if (a === "--plan") opts.plan = argv[++i];
    else if (a === "--audit") opts.audit = true;
    else if (a === "--out") opts.out = argv[++i];
    else if (a === "--slow") opts.slow = Math.max(1, Number(argv[++i]) || 10);
    else if (a === "--no-scroll") opts.scroll = false;
    else if (a === "--no-reduced") opts.reducedCheck = false;
    else if (a === "--json") opts.json = true;
    else if (!a.startsWith("--") && !opts.target) opts.target = a;
    else throw new Error(`不认识的参数：${a}`);
  }
  if (!opts.target) throw new Error("需要页面路径或 URL");
  const [w, h] = opts.viewport.split("x").map(Number);
  if (!w || !h) throw new Error("--viewport 格式应为 宽x高，例如 390x844");
  opts.width = w; opts.height = h;
  return opts;
}

function collectViewportLoops(hasReducedMotionRules) {
  const anims = document.getAnimations()
    .filter((a) => a.effect?.getTiming().iterations === Infinity && a.effect.target)
    .filter((a) => { const r = a.effect.target.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight && r.width > 0; });
  const labels = [];
  const entries = anims.map((a, idx) => {
    const el = a.effect.target;
    const label = el.tagName.toLowerCase() + [...el.classList].slice(0, 2).map((c) => "." + c).join("");
    labels.push(label);
    return { el, label, animName: a.animationName || "", idx };
  });
  const pauseSelector = "button[aria-pressed], [class*=pause], [class*=toggle], [aria-label*=暂停], [aria-label*=播放], [aria-label*=pause i], [aria-label*=play i]";
  const hasPauseNear = (container) => {
    for (let cur = container, depth = 0; cur && depth < 3; cur = cur.parentElement, depth++) {
      if (cur.querySelector(pauseSelector)) return true;
      for (const b of cur.querySelectorAll("button, [role=button]")) {
        if (/(暂停|播放|pause|play)/i.test(b.innerText || b.getAttribute("aria-label") || "")) return true;
      }
    }
    return false;
  };
  // 同一容器内共享同一 @keyframes 的多排跑马灯（且带暂停控件与减弱动态规则）合并计为 1 组。
  const groups = new Map();
  for (const item of entries) {
    let key = `single:${item.idx}`;
    let groupLabel = item.label;
    if (hasReducedMotionRules && item.animName) {
      let ancestor = item.el.parentElement;
      for (let d = 0; ancestor && d < 3; d++, ancestor = ancestor.parentElement) {
        const siblings = entries.filter((other) => other.animName === item.animName && ancestor.contains(other.el));
        if (siblings.length >= 2 && hasPauseNear(ancestor)) {
          const aid = ancestor.id ? `#${ancestor.id}` : (ancestor.tagName.toLowerCase() + [...ancestor.classList].slice(0, 2).map((c) => "." + c).join(""));
          key = `marquee:${aid}:${item.animName}`;
          groupLabel = `${item.label} ×${siblings.length}（${item.animName}）`;
          break;
        }
      }
    }
    if (!groups.has(key)) groups.set(key, groupLabel);
  }
  return { loops: labels, loopGroups: [...groups.values()] };
}

export async function check(opts) {
  const url = /^(https?|file):/.test(opts.target) ? opts.target : pathToFileURL(resolve(opts.target)).href;
  if (url.startsWith("file:") && !existsSync(new URL(url))) throw new Error(`文件不存在：${opts.target}`);
  const out = resolve(opts.out);
  mkdirSync(out, { recursive: true });
  const plan = opts.plan ? loadPlan(opts.plan) : null;
  const cliProfile = normalizeProfile(opts.profile);
  const profile = cliProfile || plan?.profile || "app";
  const browser = await launch();
  const ctx = { browser, out, slow: opts.slow, sheetIndex: 0 };
  const report = { url, out, viewport: opts.viewport, profile, styles: null, load: null, loops: [], loopGroups: [], scroll: null, actions: [], plan: null, audit: null, films: [], reduced: null, longFrames: [], errors: [], iframeNotes: [], sheets: [] };
  const addIframeNote = (note) => { if (note && !report.iframeNotes.includes(note)) report.iframeNotes.push(note); };
  try {
    const page = await openPage(browser, opts);
    // 首屏出场：录逐帧图
    // 先放慢全部动画再加载；加载过程中截图会卡住，等 load 之后再录，出场动画被放慢了照样能录到
    await page.send("Animation.setPlaybackRate", { playbackRate: 1 / ctx.slow });
    const t0 = Date.now() / 1000;
    await navigate(page, url);
    startRecording(page);
    await settle(page, 4000 * ctx.slow, 300);
    await stopRecording(page);
    await page.send("Animation.setPlaybackRate", { playbackRate: 1 });
    await resolvePending(page);
    const loadIframeCount = page.animations.filter((a) => a.inIframe).length;
    if (loadIframeCount) addIframeNote(`首屏加载期间检测到 ${loadIframeCount} 个同源 iframe 内部动画，已与宿主隔离`);
    report.load = summarizeLoad(page.animations, opts.height);
    const loadSheet = await writeSheet(ctx, page.frames, t0, "首屏出场");
    if (loadSheet) report.sheets.push(loadSheet);
    report.styles = await evaluate(page, auditStyles);
    const loopInfo = await evaluate(page, collectViewportLoops, report.styles.reducedMotionRules > 0);
    report.loops = loopInfo.loops;
    report.loopGroups = loopInfo.loopGroups;
    if (opts.scroll) report.scroll = await scrollCheck(page);
    if (opts.audit) {
      ctx.sheets = [];
      await evaluate(page, () => scrollTo({ top: 0, left: 0, behavior: "instant" }));
      report.audit = await runAudit(page, ctx);
      report.sheets.push(...ctx.sheets);
      writeFileSync(join(out, "motion-plan.draft.json"), JSON.stringify(draftPlan(report.audit), null, 2));
      report.audit.draft = join(out, "motion-plan.draft.json");
    }
    for (const action of opts.actions) {
      const result = await runAction(page, action, ctx);
      if (result.iframeAnimations.length) addIframeNote(`操作「${action.raw}」期间检测到 ${result.iframeAnimations.length} 个 iframe 内部动画，已与宿主隔离`);
      report.actions.push({ action: action.raw, pressFeedback: result.pressFeedback ?? null, restarted: result.restarted || [], sheet: result.sheet, layout: layoutOf(result.animations), nonUniform: nonUniformOf(result.animations), animations: result.animations.map(({ type, name, duration, delay, iterations, easing, target, props, minScale, hasOriginTranslate, nonUniform, area }) => ({ type, name, duration: Math.round(duration), delay: Math.round(delay), iterations, easing, target, props, minScale, hasOriginTranslate, nonUniform, area: Number((area || 0).toFixed(3)) })) });
      if (result.sheet) report.sheets.push(result.sheet);
    }
    if (plan) {
      report.plan = [];
      for (const item of plan.items) {
        const result = await runAction(page, parseAction(item.trigger), ctx);
        if (result.iframeAnimations.length) addIframeNote(`计划「${item.name}」触发期间检测到 ${result.iframeAnimations.length} 个 iframe 内部动画，已与宿主隔离`);
        const end = finiteEnd(result.animations);
        const limit = item.highlight ? 1200 : FEEL_MAX[item.feel] ?? Infinity;
        const scaleFromZero = result.animations.filter(isScaleFromZeroAccident).map((x) => x.target || x.name);
        report.plan.push({ name: item.name, trigger: item.trigger, purpose: item.purpose, feel: item.feel, highlight: item.highlight, animations: result.animations.length, endMs: end, limitMs: limit, pressFeedback: result.pressFeedback ?? null, scaleFromZero, nonUniform: nonUniformOf(result.animations), sheet: result.sheet });
        if (result.sheet) report.sheets.push(result.sheet);
      }
    }
    for (const t of [...opts.timelines, ...(plan?.timelines || [])]) {
      const film = await timelineFilm(page, ctx, t);
      report.films.push(film);
      if (film.sheet) report.sheets.push(film.sheet);
    }
    for (const sel of [...opts.scrollFilms, ...(plan?.scrollFilms || [])]) {
      const film = await scrollFilm(page, ctx, sel);
      report.films.push(film);
      if (film.sheet) report.sheets.push(film.sheet);
    }
    report.longFrames = (await evaluate(page, () => window.__longFrames || [])).filter((d) => d > 50);
    report.errors = page.errors.slice(0, 5);
    await page.dispose();
    if (opts.reducedCheck) {
      const reduced = await openPage(browser, { ...opts, reduced: true });
      await navigate(reduced, url);
      await settle(reduced, 3000);
      await resolvePending(reduced);
      const isMoving = (a) => a.duration > 0 && (a.props.some((p) => /transform|translate|scale|rotate/.test(p)) || (a.type === "CSSTransition" && /transform|translate|scale|rotate/.test(a.name)));
      const moving = reduced.animations.filter((a) => !a.inIframe && isMoving(a));
      const iframeMovingLoad = reduced.animations.filter((a) => a.inIframe && isMoving(a));
      if (iframeMovingLoad.length) addIframeNote(`减少动态效果检查：首屏同源 iframe 内另有 ${iframeMovingLoad.length} 处位移/缩放动画，未计入宿主报错`);
      report.reduced = { moving: [...new Set(moving.map((a) => a.target || a.name))], plan: [], audit: [] };
      if (report.audit) {
        for (const it of report.audit.items.filter((x) => x.kind === "overlay")) {
          await evaluate(reduced, (script) => { window.__mcOverlay = eval(script); document.querySelectorAll("[data-mc-overlay],[data-mc-seen]").forEach((el) => { delete el.dataset.mcOverlay; delete el.dataset.mcSeen; }); window.__mcOverlay.mark(); }, OVERLAY_SCRIPT);
          let pt; try { pt = await center(reduced, it.selector); } catch { continue; }
          await mouse(reduced, "mousePressed", pt.x, pt.y); await mouse(reduced, "mouseReleased", pt.x, pt.y);
          await sleep(40);
          const info = await reduced.send("Runtime.evaluate", { expression: `(() => { const ov = window.__mcOverlay.find()[0]; if (!ov) return null; return document.getAnimations().filter((a) => a.effect && a.effect.target && (a.effect.target === ov || ov.contains(a.effect.target))).some((a) => a.effect.getKeyframes().some((f) => (f.transform && f.transform !== 'none') || (f.translate && f.translate !== 'none') || (f.scale && f.scale !== 'none' && f.scale !== '1'))); })()`, returnByValue: true });
          if (info.result?.value) report.reduced.audit.push(it.label || it.selector);
          await reduced.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 });
          await reduced.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 });
          await mouse(reduced, "mousePressed", 6, 6); await mouse(reduced, "mouseReleased", 6, 6);
          await sleep(400);
        }
      }
      if (plan) {
        for (const item of plan.items) {
          const before = reduced.animations.length;
          try { await runAction(reduced, parseAction(item.trigger), { ...ctx, slow: 1, noSheet: true }); } catch { continue; }
          await resolvePending(reduced);
          const slice = reduced.animations.slice(before);
          const moved = slice.filter((a) => !a.inIframe && isMoving(a));
          const iframeMoved = slice.filter((a) => a.inIframe && isMoving(a));
          if (iframeMoved.length) addIframeNote(`减少动态效果检查：计划「${item.name}」关联的 iframe 内有 ${iframeMoved.length} 处位移/缩放动画，未计入宿主报错`);
          if (moved.length) report.reduced.plan.push(`${item.name} → ${[...new Set(moved.map((a) => a.target || a.name))].slice(0, 2).join("、")}`);
        }
      }
      await reduced.dispose();
    }
  } finally { await browser.close(); }
  report.issues = judge(report);
  writeFileSync(join(out, "report.json"), JSON.stringify(report, null, 2));
  return report;
}

function print(report) {
  const icon = { error: "✗", warn: "!" };
  const lines = [`动效检查 · ${report.url} · ${report.viewport}`, `首屏：${report.load.count} 个动画，出场共 ${report.load.totalMs}ms；循环动画 ${report.loops.length} 个`];
  if (report.scroll) lines.push(`滚动：触发 ${report.scroll.total} 个动画（淡入类 ${report.scroll.revealed.length} 处${report.scroll.flashReplays?.length ? `，闪灭重播 ${report.scroll.flashReplays.length} 处` : ""}）`);
  for (const a of report.actions) lines.push(`操作「${a.action}」：${a.animations.length} 个动画${a.pressFeedback === false ? "，按下无反馈" : ""}`);
  if (report.audit) {
    const d = report.audit.discovered;
    lines.push(`体检：找到弹层触发器 ${d.overlays} 个（实际打开 ${report.audit.items.filter((x) => x.kind === "overlay").length} 个）、标签页 ${d.tabs} 组、折叠面板 ${d.accordions} 个、首屏按钮 ${d.buttons} 个`);
    for (const x of report.audit.items.filter((i) => i.kind === "overlay")) lines.push(`  · ${x.label || x.selector} → ${x.open.name}：进场 ${x.open.animations ? x.open.maxMs + "ms" : scripted(x.open.js) ? `脚本驱动约 ${x.open.js.ms}ms` : "无动画"}，离场 ${x.close?.animations ? `${x.close.maxMs}ms${x.timerDesync ? "（定时器提前截断）" : ""}` : !x.closed ? "未能关闭" : scripted(x.close?.js ?? x.closeJs) ? `脚本驱动约 ${(x.close?.js ?? x.closeJs).ms}ms` : "无动画"}`);
    lines.push(`  可选验收草稿：${report.audit.draft}`);
  }
  if (report.plan) lines.push(`动效计划：${report.plan.length} 条，其中 ${report.plan.filter((p) => p.animations > 0).length} 条已触发动画`);
  for (const f of report.films) lines.push(`${f.type === "scroll" ? "滚动录制" : "时间线录制"} ${f.target || "整屏"}：${f.frames} 帧，${f.distinct} 种不同画面`);
  lines.push("");
  if (!report.issues.length) lines.push("✓ 没有发现工程硬伤。仍建议打开逐帧图亲眼看一遍手感。");
  for (const issue of report.issues) {
    lines.push(`${icon[issue.level]} ${issue.message}`);
    for (const item of issue.items) lines.push(`    · ${item}`);
    if (issue.count > issue.items.length) lines.push(`    · 另有 ${issue.count - issue.items.length} 处`);
  }
  if (report.iframeNotes?.length) {
    lines.push("", "同源 iframe 隔离说明（不计入宿主报错）：", ...report.iframeNotes.map((n) => `  · ${n}`));
  }
  lines.push("", "逐帧图（用看图工具打开检查手感）：", ...report.sheets.map((s) => `  ${s}`), `完整数据：${join(report.out, "report.json")}`);
  console.log(lines.join("\n"));
}

if (import.meta.url === pathToFileURL(process.argv[1] || "").href) {
  let opts;
  try { opts = parseArgs(process.argv.slice(2)); } catch (error) { console.error(error.message + "\n用法见文件开头注释：node scripts/motion_check.mjs <页面> [--action click:选择器] [--json]"); process.exit(2); }
  check(opts).then((report) => {
    if (opts.json) console.log(JSON.stringify(report, null, 2)); else print(report);
    process.exit(report.issues.some((i) => i.level === "error") ? 1 : 0);
  }).catch((error) => { console.error(error.message); process.exit(2); });
}
