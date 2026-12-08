/* ---------- hero: the img2img strength ladder ---------- */
{
  const T = 1000, N = 64, ab = [];
  { let p = 1; const a = Math.sqrt(0.00085), b = Math.sqrt(0.012); for (let t = 0; t < T; t++) { const s = a + (b - a) * t / (T - 1); p *= 1 - s * s; ab.push(p); } } // SD's scaled_linear
  // a catalog shot: white sweep, a dark armchair with chrome legs
  const x0 = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    let v = 0.96;
    if (x > 18 && x < 46 && y > 14 && y < 44) v = -0.55;                    // seat + back
    if (((x > 14 && x < 20) || (x > 44 && x < 50)) && y > 26 && y < 44) v = -0.7; // arms
    if ((x === 21 || x === 22 || x === 42 || x === 43) && y >= 44 && y < 54) v = 0.55; // chrome legs
    if (y >= 54 && y < 56 && x > 16 && x < 48) v = 0.82;                    // shadow
    x0[y * N + x] = v;
  }
  let seed = 11; const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let r = Math.imul(seed ^ seed >>> 15, 1 | seed); r = r + Math.imul(r ^ r >>> 7, 61 | r) ^ r; return ((r ^ r >>> 14) >>> 0) / 4294967296; };
  const eps = new Float32Array(N * N); for (let i = 0; i < N * N; i++) { const u = Math.max(1e-12, rnd()), v = rnd(); eps[i] = Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  function draw() {
    const s = +$("slS").value / 100, n = +$("slN").value;
    $("slSv").textContent = s.toFixed(2); $("slNv").textContent = n;
    const t = Math.min(T - 1, Math.floor(T * s)), a = s === 0 ? 1 : ab[t], run = Math.min(Math.floor(n * s), n);
    const c = $("slImg"), g = c.getContext("2d"), im = g.createImageData(N, N), sa = Math.sqrt(a), sb = Math.sqrt(1 - a);
    for (let i = 0; i < N * N; i++) { const v = sa * x0[i] + sb * eps[i], p = Math.max(0, Math.min(255, (v + 1) * 127.5)); im.data[4 * i] = im.data[4 * i + 1] = im.data[4 * i + 2] = p; im.data[4 * i + 3] = 255; }
    g.putImageData(im, 0, 0);
    // ladder: steps executed out of n
    const W = 340, H = 60; let sv = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;display:block;margin:auto" role="img" aria-label="steps executed">`;
    const bw = (W - 20) / n; for (let i = 0; i < n; i++) { const on = i >= n - run; sv += `<rect x="${10 + i * bw}" y="14" width="${Math.max(1, bw - 1)}" height="22" fill="${on ? "var(--ok)" : "var(--pl2)"}" stroke="var(--line)" stroke-width=".5"/>`; }
    sv += `<text x="10" y="10" font-size="10" fill="var(--mut)">pure noise (t = 999)</text><text x="${W - 10}" y="10" font-size="10" text-anchor="end" fill="var(--mut)">clean (t = 0)</text><text x="${W / 2}" y="52" font-size="11" text-anchor="middle" fill="var(--ink)">green = the ${run} steps img2img actually runs</text></svg>`;
    $("slLad").innerHTML = sv;
    const band = s <= 0.4 ? "re-light / re-texture: geometry intact" : s <= 0.7 ? "same composition, new scene: the working range" : s < 1 ? "the photo is barely a suggestion: identity drifts" : "this is txt2img: the photo is ignored";
    $("slOut").innerHTML =
      `<div><b>t ≈ ${t}</b><small>jump-in point: ${(a * 100).toFixed(1)}% of the photo's signal survives</small></div>` +
      `<div><b>${run} of ${n}</b><small>steps executed = int(${n} × ${s.toFixed(2)})</small></div>` +
      `<div class="good"><b>${run ? (n / run).toFixed(1) + "×" : "∞"}</b><small>faster than txt2img at ${n} steps</small></div>` +
      `<div class="${s > 0.7 ? "bad" : ""}"><b>${s.toFixed(2)}</b><small>${band}</small></div>`;
    $("slRead").innerHTML = s > 0.7 && s < 1
      ? `In the notebook, at 0.75 the chair's <b>chrome legs turned wooden</b> while the white sweep was still mostly there: identity breaks before the background does. Use a mask (inpainting) or ControlNet instead of more strength.`
      : s <= 0.4 ? `Low strength keeps the white background and the product. Good for re-lighting a shot; useless for putting the chair in a new room, because the <b>white prior</b> dominates the starting latents.`
      : `The image is noised to t ≈ ${t} with Stable Diffusion's own schedule, then denoised with the new prompt. Strength is Chapter 6's forward process used as a product dial.`;
  }
  ["slS", "slN"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
