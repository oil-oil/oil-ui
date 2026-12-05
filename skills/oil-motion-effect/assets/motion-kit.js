// motion-kit：界面动效里最常重复的六件事，零依赖、框架无关，基于浏览器原生 Web Animations。
// 复制到项目里直接 import；React、Vue、Svelte 里在挂载后的回调中调用即可。
//
//   import { feel, press, enter, exit, stagger, flip, morphClip, countTo, scrub, drag } from "./motion-kit.js";
//
// 所有函数都遵守三条：开了「减少动态效果」时只保留透明度、不做位移和缩放；
// 新动画打断旧动画时从当前样子接着走，不跳回起点；返回的 Promise 在动画结束（或被打断）时完成。

// ---------- 手感 ----------

const SETTLE = 0.005;

/**
 * 由 response（秒）和 bounce（0–0.9）算出 CSS linear() 曲线和时长，算法与 scripts/spring.mjs 一致。
 * velocity 是起步时的相对速度（每秒走完几个全程，朝目标为正）：松手时把手指的速度交给动画，不从静止起步。
 */
export function spring(response, bounce = 0, velocity = 0) {
  const omega = (2 * Math.PI) / response;
  const zeta = 1 - bounce;
  const x = (t) => {
    if (zeta >= 1) return 1 - Math.exp(-omega * t) * (1 + (omega - velocity) * t);
    const wd = omega * Math.sqrt(1 - zeta * zeta);
    return 1 - Math.exp(-zeta * omega * t) * (Math.cos(wd * t) + ((zeta * omega - velocity) / wd) * Math.sin(wd * t));
  };
  let duration = 0;
  for (let t = 4; t >= 0; t -= 0.001) if (Math.abs(1 - x(t)) > SETTLE) { duration = t + 0.001; break; }
  const n = Math.min(40, Math.max(12, Math.round((duration * 1000) / 16)));
  const pts = [];
  for (let i = 0; i <= n; i++) pts.push(i === n ? 1 : Number(x((duration * i) / n).toFixed(4)));
  return { easing: `linear(${pts.join(", ")})`, duration: Math.round(duration * 1000) };
}

// 四种手感的 response 与 bounce；drag() 松手时按同一根弹簧带上初速度重算曲线
const SPRINGS = { snap: [0.28, 0.12], glide: [0.42, 0], flow: [0.5, 0], pop: [0.32, 0.32] };

/** 四种手感，和 spring.mjs --tokens 的预设相同；另有两条普通曲线。 */
export const feel = {
  snap: spring(...SPRINGS.snap),
  glide: spring(...SPRINGS.glide),
  flow: spring(...SPRINGS.flow),
  pop: spring(...SPRINGS.pop),
  out: { easing: "cubic-bezier(0.23, 1, 0.32, 1)", duration: 200 },
  exit: { easing: "cubic-bezier(0.55, 0, 1, 0.45)", duration: 140 },
};

const pick = (f) => (typeof f === "string" ? feel[f] : f) || feel.glide;

export const reduced = () => typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;

// 只保留透明度的关键帧：给「减少动态效果」用
const opacityOnly = (frames) => frames.map((f) => ("opacity" in f ? { opacity: f.opacity, offset: f.offset } : { offset: f.offset }));

/** 在元素上播放一段动画。打断同一元素上由 motion-kit 发起的动画，并从当前样子起步。 */
export function play(el, frames, { feel: f = "glide", duration, delay = 0, fill = "both" } = {}) {
  const k = pick(f);
  let keyframes = frames;
  if (reduced()) keyframes = opacityOnly(frames);
  const previous = el.getAnimations().filter((a) => a.id === "motion-kit");
  const running = previous.filter((a) => a.playState === "running");
  if (running.length) {
    // 真正的打断：旧动画还在播。只接管旧动画正在动的属性，用当前画面作起点，避免跳回；
    // 旧动画不碰的属性保留新动画自己的起点（例如按下缩放不应改掉裁切形变的起点）
    const busy = new Set(running.flatMap((a) => a.effect.getKeyframes().flatMap((k) => Object.keys(k))));
    const cs = getComputedStyle(el);
    const first = { ...keyframes[0] };
    for (const key of Object.keys(keyframes[keyframes.length - 1])) if (key !== "offset" && key !== "easing" && busy.has(key)) first[key] = cs[key];
    keyframes = [first, ...keyframes.slice(1)];
  }
  // 已经播完、停在最后一帧的旧动画一并清掉，不让它们叠在元素上
  previous.forEach((a) => a.cancel());
  const anim = el.animate(keyframes, { duration: duration ?? k.duration, easing: k.easing, delay, fill });
  anim.id = "motion-kit";
  return anim.finished.catch(() => {}).then(() => anim);
}

// ---------- 1. 按下反馈 ----------

/**
 * 按下立刻缩到 scale，松开用 snap 弹回。键盘空格与回车同样生效。返回解除函数。
 * 动的是独立的 scale 属性，不占用 transform：元素自己的悬停位移、旋转照常生效；
 * 弹回播完就撤掉动画，把样式还给 CSS。没按下时移出指针不会播弹回。
 */
export function press(el, { scale = 0.97 } = {}) {
  let held = false;
  const down = () => {
    if (held) return;
    held = true;
    play(el, [{ scale: "1" }, { scale: String(scale) }], { feel: "out", duration: 90 });
  };
  const up = () => {
    if (!held) return;
    held = false;
    play(el, [{ scale: String(scale) }, { scale: "1" }], { feel: "snap" }).then((anim) => { if (anim.playState === "finished") anim.cancel(); });
  };
  const key = (e) => { if (e.key !== " " && e.key !== "Enter") return; if (e.type === "keyup") up(); else if (!e.repeat) down(); };
  const events = [["pointerdown", down], ["pointerup", up], ["pointerleave", up], ["pointercancel", up], ["blur", up], ["keydown", key], ["keyup", key]];
  events.forEach(([type, fn]) => el.addEventListener(type, fn));
  return () => events.forEach(([type, fn]) => el.removeEventListener(type, fn));
}

// ---------- 2. 进场与离场 ----------

const offsetFrom = (from, distance) => ({ up: `0 ${distance}px`, down: `0 ${-distance}px`, left: `${distance}px 0`, right: `${-distance}px 0` })[from] || "0 0";

/** 进场：从 from 方向 distance 像素、scale 倍、透明，到位。弹层用 origin 指向触发它的位置。 */
export function enter(el, { from = "up", distance = 10, scale = 1, feel: f = "glide", delay = 0, origin } = {}) {
  if (origin) el.style.transformOrigin = origin;
  el.hidden = false;
  return play(el, [
    { opacity: 0, translate: offsetFrom(from, distance), scale: String(scale) },
    { opacity: 1, translate: "0 0", scale: "1" },
  ], { feel: f, delay });
}

/** 离场：时长约为进场的 65%，用加速曲线；结束后设 hidden（remove: true 时直接移除）。 */
export async function exit(el, { to = "down", distance = 6, scale = 1, feel: f = "glide", remove = false } = {}) {
  const d = Math.round(pick(f).duration * 0.65);
  const anim = await play(el, [
    { opacity: 1, translate: "0 0", scale: "1" },
    { opacity: 0, translate: offsetFrom(to === "down" ? "down" : to, -distance), scale: String(scale) },
  ], { feel: "exit", duration: Math.min(d, 260) });
  if (anim.playState === "finished") remove ? el.remove() : (el.hidden = true);
  return anim;
}

// ---------- 3. 错峰出场 ----------

/** 一组元素依次进场；总时长不超过 maxTotal（默认 800ms），超出时自动压缩间隔。 */
export function stagger(els, { gap = 60, maxTotal = 800, ...opts } = {}) {
  const list = [...els];
  const dur = pick(opts.feel || "glide").duration;
  const step = list.length > 1 ? Math.min(gap, Math.max(0, (maxTotal - dur) / (list.length - 1))) : 0;
  return Promise.all(list.map((el, i) => enter(el, { ...opts, delay: (opts.delay || 0) + Math.round(i * step) })));
}

// ---------- 4. 共享元素（一镜到底的最小单位） ----------

const rectOf = (el) => { const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; };

/**
 * 让 el 从 first 的位置和大小，变到它现在的位置和大小（FLIP）。
 * 用法：const first = measure(el); 改变布局（换容器、展开、换页内视图）；await flip(el, first);
 * first 也可以是另一个元素（例如列表里的缩略图），用来做「缩略图长成详情」。
 * 当大容器跨纵横比变形（ratio > 1.25）且未显式允许畸变时，自动改用等比微缩 + clip-path 裁切，防止文字/图片/iframe 被压扁拉宽。
 */
export function measure(el) { return { ...rectOf(el), radius: getComputedStyle(el).borderRadius }; }

export function flip(el, first, { feel: f = "glide", radius = true, scale = true, allowDistort = false } = {}) {
  const a = first instanceof Element ? measure(first) : first;
  const b = measure(el);
  if (!b.w || !b.h) return Promise.resolve();
  const fx = a.x ?? a.left ?? b.x, fy = a.y ?? a.top ?? b.y;
  const fw = a.w ?? a.width ?? b.w, fh = a.h ?? a.height ?? b.h;
  const dx = fx - b.x, dy = fy - b.y;
  const sx = fw > 0 ? fw / b.w : 1, sy = fh > 0 ? fh / b.h : 1;
  const ratio = sx > 0 && sy > 0 ? Math.max(sx / sy, sy / sx) : 1;
  const hasContent = Boolean(el.childElementCount > 0 || (el.textContent || "").trim() || /^(IMG|VIDEO|CANVAS|SVG|IFRAME)$/.test(el.tagName));
  const isSmallDecor = Math.max(b.w, b.h) < 80 || (Math.min(b.w, b.h) < 44 && !hasContent);
  // 终点就是元素自己的样子：播完撤掉动画，不让它留在元素上盖住之后设的 transform、transform-origin
  const release = (anim) => { if (anim.playState === "finished") anim.cancel(); return anim; };
  if (reduced()) return play(el, [{ opacity: 0 }, { opacity: 1 }], { feel: "out" }).then(release);

  let frames;
  if (scale && !allowDistort && ratio > 1.25 && !isSmallDecor) {
    const cx = (fx + fw / 2) - (b.x + b.w / 2);
    const cy = (fy + fh / 2) - (b.y + b.h / 2);
    const insetX = Math.max(0, Math.min(b.w * 0.45, (b.w - fw) / 2));
    const insetY = Math.max(0, Math.min(b.h * 0.45, (b.h - fh) / 2));
    const rStart = (radius && a.radius) || b.radius || "0px";
    const rEnd = (radius && b.radius) || "0px";
    const useClip = insetX > 0.5 || insetY > 0.5;
    frames = [
      {
        transformOrigin: "50% 50%",
        transform: `translate(${cx}px, ${cy}px) scale(0.96)`,
        ...(useClip ? { clipPath: `inset(${insetY.toFixed(1)}px ${insetX.toFixed(1)}px round ${rStart})` } : {}),
        ...(radius && !useClip ? { borderRadius: rStart } : {}),
      },
      {
        transformOrigin: "50% 50%",
        transform: "none",
        ...(useClip ? { clipPath: `inset(0px 0px round ${rEnd})` } : {}),
        ...(radius && !useClip ? { borderRadius: rEnd } : {}),
      },
    ];
  } else {
    const fromTransform = scale ? `translate(${dx}px, ${dy}px) scale(${sx}, ${sy})` : `translate(${dx}px, ${dy}px)`;
    frames = [
      { transformOrigin: "0 0", transform: fromTransform, ...(radius ? { borderRadius: a.radius } : {}) },
      { transformOrigin: "0 0", transform: "none", ...(radius ? { borderRadius: b.radius } : {}) },
    ];
  }
  return play(el, frames, { feel: f }).then(release);
}

// ---------- 连续形变：用裁切把一块区域变成另一个形状 ----------

/**
 * 让 el 的可见区域从 from（一个元素或 {x,y,w,h} 的屏幕矩形）的位置和形状，长成 el 自己（reverse: true 时反过来收回去）。
 * 用 clip-path 而不是缩放，圆角和文字不会被拉变形：按钮长成面板、进度条收成右端的圆、卡片收回列表槽位都用它。
 */
export function morphClip(el, from, { feel: f = "glide", radius = 12, fromRadius = 999, reverse = false } = {}) {
  const a = from instanceof Element ? from.getBoundingClientRect() : { left: from.x, top: from.y, right: from.x + from.w, bottom: from.y + from.h };
  const b = el.getBoundingClientRect();
  const small = `inset(${a.top - b.top}px ${b.right - a.right}px ${b.bottom - a.bottom}px ${a.left - b.left}px round ${fromRadius}px)`;
  const full = `inset(0px 0px 0px 0px round ${radius}px)`;
  if (reduced()) return play(el, reverse ? [{ opacity: 1 }, { opacity: 0 }] : [{ opacity: 0 }, { opacity: 1 }], { feel: "out" });
  const frames = reverse ? [{ clipPath: full }, { clipPath: small }] : [{ clipPath: small }, { clipPath: full }];
  // 收回用加速曲线、更快；展开用手感曲线
  return reverse ? play(el, frames, { feel: "exit", duration: Math.round(pick(f).duration * 0.5) }) : play(el, frames, { feel: f });
}

/** 数字从 from 滚到 to（三次减速）；format 决定显示格式。减少动态效果时直接显示结果。 */
export function countTo(el, from, to, { duration = 480, format = (v) => Math.round(v).toLocaleString() } = {}) {
  if (reduced()) { el.textContent = format(to); return Promise.resolve(); }
  return new Promise((done) => {
    // 起点取第一帧自己的时间戳，不和 performance.now() 混用：两个时钟不保证同步（调试工具放慢动画时会脱节）
    let t0;
    const tick = (now) => {
      t0 ??= now;
      const k = Math.min(1, (now - t0) / duration);
      el.textContent = format(from + (to - from) * (1 - Math.pow(1 - k, 3)));
      k < 1 ? requestAnimationFrame(tick) : done();
    };
    requestAnimationFrame(tick);
  });
}

// ---------- 5. 滚动推进（一镜到底） ----------

/**
 * 粘性滚动区：section 很高，里面一屏 sticky。滚动进度 p（0–1）带惯性跟随，每帧调用 render(p)。
 * 开了「减少动态效果」时不跟随滚动，只调用一次 render(still)。返回解除函数。
 */
export function scrub(section, render, { follow = 0.16, still = 0.45 } = {}) {
  if (reduced()) { render(still); return () => {}; }
  let target = 0, current = 0, raf = 0;
  const progress = () => { const r = section.getBoundingClientRect(); const span = r.height - innerHeight; return span > 0 ? Math.min(1, Math.max(0, -r.top / span)) : 0; };
  const loop = () => {
    current += (target - current) * follow;
    if (Math.abs(target - current) < 0.0005) current = target;
    render(current);
    raf = current === target ? 0 : requestAnimationFrame(loop);
  };
  const onScroll = () => { target = progress(); if (!raf) raf = requestAnimationFrame(loop); };
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll);
  onScroll();
  render(current);
  return () => { removeEventListener("scroll", onScroll); removeEventListener("resize", onScroll); cancelAnimationFrame(raf); };
}

/** 一镜到底的插值工具：把 p 映射到某一段的 0–1，再在两个矩形之间插值。 */
export const segment = (p, a, b) => Math.min(1, Math.max(0, (p - a) / (b - a)));
export const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const lerp = (a, b, t) => a + (b - a) * t;
export const lerpRect = (a, b, t) => ({ x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), w: lerp(a.w, b.w, t), h: lerp(a.h, b.h, t) });

// ---------- 6. 跟手拖拽 ----------

/** 越界后的橡皮筋：拉得越远阻力越大，最多多走约 limit 像素 */
export const rubber = (over, limit = 120) => (over * limit * 0.55) / (limit + 0.55 * Math.abs(over));

/**
 * 让 el 沿一个方向跟手拖动：按下即跟（不等动画播完，正在回弹时按住就从当前位置接手），
 * 超出 [min, max] 带橡皮筋阻力，松手时用最近 100ms 的轨迹算出速度，把落点往前投射 project 毫秒，
 * 吸附到 snaps 里离投射落点最近的一档（不给 snaps 就停在投射落点，夹在范围内），并把松手速度交给弹簧。
 * 位移写在 el 的 translate 上。返回 { get, set(value, animate), destroy }。
 */
export function drag(el, { axis = "y", min = 0, max = 0, snaps = null, feel: f = "glide", handle = el, project = 140, onMove, onRelease, onSettle } = {}) {
  const key = axis === "x" ? "clientX" : "clientY";
  const css = (v) => (axis === "x" ? `${v}px 0px` : `0px ${v}px`);
  const read = () => { const t = getComputedStyle(el).translate; if (!t || t === "none") return 0; const parts = t.split(" "); return parseFloat(parts[axis === "x" ? 0 : 1] ?? "0") || 0; };
  const write = (v) => { el.style.translate = css(v); };
  const stop = () => el.getAnimations().filter((a) => a.id === "motion-kit-drag").forEach((a) => a.cancel());
  const nearest = (v) => snaps.reduce((a, b) => (Math.abs(b - v) < Math.abs(a - v) ? b : a));
  let pos = read(), pointer = null, grabAt = 0, grabPos = 0, moved = false, samples = [];
  // 样式表或内联已经设过 touch-action 就不动；没设过（auto）才把另一个方向留给页面滚动
  if (getComputedStyle(handle).touchAction === "auto") handle.style.touchAction = axis === "x" ? "pan-y" : "pan-x";

  const settle = (to, velocity = 0, animate = true) => {
    const from = read();
    stop();
    pos = to;
    write(to);
    const distance = to - from;
    if (!animate || reduced() || Math.abs(distance) < 0.5) { onMove?.(to); onSettle?.(to); return Promise.resolve(); }
    const [response, bounce] = SPRINGS[typeof f === "string" && SPRINGS[f] ? f : "glide"];
    const k = spring(response, bounce, Math.max(-20, Math.min(40, (velocity * 1000) / distance)));
    const anim = el.animate([{ translate: css(from) }, { translate: css(to) }], { duration: k.duration, easing: k.easing });
    anim.id = "motion-kit-drag";
    // 回弹期间逐帧把当前位置报给 onMove，跟着它走的东西（遮罩、指示器、底下那一页）才不会和面板脱节
    const follow = () => { if (anim.playState !== "running") return; onMove(read()); requestAnimationFrame(follow); };
    if (onMove) requestAnimationFrame(follow);
    return anim.finished.then(() => { onMove?.(to); onSettle?.(to); }, () => {});
  };

  const down = (e) => {
    if (pointer !== null || (e.pointerType === "mouse" && e.button !== 0)) return;
    pointer = e.pointerId;
    try { handle.setPointerCapture(pointer); } catch { /* 指针已经抬起，或环境不支持捕获 */ }
    pos = read(); stop(); write(pos); // 回弹途中按住：从当前画面接手，不跳
    grabAt = e[key]; grabPos = pos; moved = false;
    samples = [{ t: e.timeStamp, v: e[key] }];
  };
  const move = (e) => {
    if (e.pointerId !== pointer) return;
    const raw = grabPos + e[key] - grabAt;
    if (Math.abs(e[key] - grabAt) > 4) moved = true;
    pos = raw < min ? min - rubber(min - raw) : raw > max ? max + rubber(raw - max) : raw;
    write(pos);
    samples.push({ t: e.timeStamp, v: e[key] });
    while (samples.length > 2 && e.timeStamp - samples[0].t > 100) samples.shift();
    onMove?.(pos);
  };
  const up = (e) => {
    if (e.pointerId !== pointer) return;
    try { handle.releasePointerCapture(pointer); } catch { /* 同上 */ }
    pointer = null;
    const first = samples[0], last = samples[samples.length - 1];
    // 手指停住超过 80ms 再松开，算没有速度
    const velocity = last.t - first.t > 0 && e.timeStamp - last.t < 80 ? (last.v - first.v) / (last.t - first.t) : 0;
    const projected = pos + velocity * project;
    let target = snaps?.length ? nearest(projected) : Math.min(max, Math.max(min, projected));
    const chosen = onRelease?.({ pos, velocity, projected, target });
    if (typeof chosen === "number") target = chosen;
    if (moved) { const eat = (ev) => { ev.stopPropagation(); ev.preventDefault(); }; handle.addEventListener("click", eat, { capture: true, once: true }); setTimeout(() => handle.removeEventListener("click", eat, { capture: true }), 0); }
    settle(target, velocity);
  };
  const events = [["pointerdown", down], ["pointermove", move], ["pointerup", up], ["pointercancel", up]];
  events.forEach(([type, fn]) => handle.addEventListener(type, fn));
  return { get: () => pos, set: (value, animate = true) => settle(value, 0, animate), destroy: () => { stop(); events.forEach(([type, fn]) => handle.removeEventListener(type, fn)); } };
}
