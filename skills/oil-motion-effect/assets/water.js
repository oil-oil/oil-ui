// 水波：把一张图画进 canvas，在指定点"戳"一下，图片像水面一样被一圈圈涟漪折射、泛光，再慢慢平复。
// 用法：const water = createWater(canvas, imageUrl, { posX: .5, posY: .55, squash: 1 }); await water.ready; water.poke(x, y);
// squash：斜看水面时涟漪是压扁的椭圆，填纵向比例（池塘远景约 0.4，正对着看的照片用 1）。
// 坐标是 canvas 的 CSS 像素。开了「减少动态效果」时 poke 不做任何事。
// 参数：poke(x, y, { amp = 9, wavelength = 22, speed = 0.19, duration = 1500, delay = 0 })；reset() 立即停止并恢复原图。

const reduceMotion = () => typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;

export function createWater(canvas, src, { posX = 0.5, posY = 0.5, dpr = Math.min(2, globalThis.devicePixelRatio || 1), squash = 1 } = {}) {
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  let base = null, out = null, w = 0, h = 0, raf = 0;
  const waves = [];

  function draw(img) {
    const cw = canvas.clientWidth, ch = canvas.clientHeight;
    w = canvas.width = Math.round(cw * dpr);
    h = canvas.height = Math.round(ch * dpr);
    // 与 CSS background-size: cover + background-position 一致的裁切
    const s = Math.max(w / img.naturalWidth, h / img.naturalHeight);
    const sw = w / s, sh = h / s;
    ctx.drawImage(img, (img.naturalWidth - sw) * posX, (img.naturalHeight - sh) * posY, sw, sh, 0, 0, w, h);
    base = ctx.getImageData(0, 0, w, h);
    out = ctx.createImageData(w, h);
  }

  const ready = new Promise((resolve) => {
    const img = new Image();
    img.decoding = "async";
    img.onload = () => { draw(img); resolve(); };
    img.src = src;
  });

  function frame(now) {
    const dst = out.data;
    const srcB = base.data;
    dst.set(srcB);
    let alive = false;
    for (const wv of waves) {
      const t = now - wv.start;
      if (t < 0 || t > wv.duration) continue;
      alive = true;
      const k = t / wv.duration;
      const env = (1 - k) * (1 - k) * Math.min(1, t / 140); // 能量随时间衰减；开头 140ms 渐入，不会"啪"地出现
      const front = wv.speed * t * dpr;              // 波前半径（横向）
      const lambda = wv.wavelength * dpr;
      const amp = wv.amp * dpr * env;
      const reach = front + lambda;                  // 波前外侧只延伸一个波长，省计算
      const x0 = Math.max(0, Math.floor(wv.x - reach)), x1 = Math.min(w - 1, Math.ceil(wv.x + reach));
      const y0 = Math.max(0, Math.floor(wv.y - reach * squash)), y1 = Math.min(h - 2, Math.ceil(wv.y + reach * squash));
      for (let y = y0; y <= y1; y++) {
        const dy = (y - wv.y) / squash;
        for (let x = x0; x < x1; x++) {
          const dx = x - wv.x;
          const r = Math.sqrt(dx * dx + dy * dy) || 1;
          const u = (r - front) / lambda;            // 相对波前的位置，单位：波长
          if (u < -3 || u > 1) continue;
          // 高斯包络两端已接近 0，没有硬边；波前后面拖着两三圈渐弱的波纹
          const shape = Math.exp(-(u + 1) * (u + 1));
          const phase = u * Math.PI * 2;
          // 圆心附近方向不稳定，位移逐渐收到 0，不出现星芒
          const d = amp * Math.sin(phase) * shape * Math.min(1, r / (lambda * 1.2));
          // 双线性取样，折射边缘不出锯齿
          const fx = Math.min(w - 1.001, Math.max(0, x - (dx / r) * d));
          const fy = Math.min(h - 1.001, Math.max(0, y - (dy / r) * d * squash));
          const ix = fx | 0, iy = fy | 0, ax = fx - ix, ay = fy - iy;
          const i00 = (iy * w + ix) * 4, i10 = i00 + 4, i01 = i00 + w * 4, i11 = i01 + 4;
          const di = (y * w + x) * 4;
          // 迎光的波峰轻轻提亮，像水面反光；太亮会变成一圈白晕
          const light = 1 + Math.cos(phase) * shape * env * 0.1;
          for (let c = 0; c < 3; c++) {
            const top = srcB[i00 + c] + (srcB[i10 + c] - srcB[i00 + c]) * ax;
            const bot = srcB[i01 + c] + (srcB[i11 + c] - srcB[i01 + c]) * ax;
            dst[di + c] = Math.min(255, (top + (bot - top) * ay) * light);
          }
        }
      }
    }
    ctx.putImageData(out, 0, 0);
    for (let i = waves.length - 1; i >= 0; i--) if (now - waves[i].start > waves[i].duration) waves.splice(i, 1);
    raf = alive || waves.length ? requestAnimationFrame(frame) : 0;
  }

  return {
    ready,
    // 戳一下：x、y 是 CSS 像素
    poke(x, y, { amp = 9, wavelength = 22, speed = 0.19, duration = 1500, delay = 0 } = {}) {
      if (!base || reduceMotion()) return;
      waves.push({ x: x * dpr, y: y * dpr, amp, wavelength, speed, duration, start: performance.now() + delay });
      if (!raf) raf = requestAnimationFrame(frame);
    },
    reset() {
      waves.length = 0;
      if (raf) cancelAnimationFrame(raf);
      raf = 0;
      if (base) ctx.putImageData(base, 0, 0);
    },
  };
}
