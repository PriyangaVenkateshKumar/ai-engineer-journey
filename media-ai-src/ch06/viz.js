/* ---------- hero: the forward process, two schedules side by side ---------- */
{
  const T = 1000, N = 64;
  const lin = [], cos = [];
  { let p = 1; for (let t = 0; t < T; t++) { p *= 1 - (1e-4 + (0.02 - 1e-4) * t / (T - 1)); lin.push(p); } }
  { const s = 0.008, f = u => Math.cos(((u / T) + s) / (1 + s) * Math.PI / 2) ** 2, f0 = f(0);
    let p = 1, prev = 1; for (let t = 0; t < T; t++) { const ab = f(t + 1) / f0; const b = Math.min(0.999, Math.max(0, 1 - ab / prev)); prev = ab; p *= 1 - b; cos.push(p); } }
  // a tiny synthetic "bedroom": wall, floor, window, bed, pillow, lamp; values in [-1, 1]
  const x0 = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    let v = y < 40 ? 0.35 : -0.25;                                  // wall / floor
    if (x > 38 && x < 58 && y > 6 && y < 26) v = 0.95;               // window
    if ((x === 48) && y > 6 && y < 26) v = 0.2;                      // window bar
    if (x > 8 && x < 44 && y > 30 && y < 50) v = -0.75;              // bed
    if (x > 10 && x < 22 && y > 32 && y < 38) v = 0.8;               // pillow
    if (x > 50 && x < 56 && y > 34 && y < 50) v = -0.5;              // lamp stand
    if (x > 47 && x < 59 && y > 28 && y < 35) v = 0.7;               // lamp shade
    x0[y * N + x] = v;
  }
  let seed = 7;
  const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let r = Math.imul(seed ^ seed >>> 15, 1 | seed); r = r + Math.imul(r ^ r >>> 7, 61 | r) ^ r; return ((r ^ r >>> 14) >>> 0) / 4294967296; };
  let eps;
  const newNoise = () => { eps = new Float32Array(N * N); for (let i = 0; i < N * N; i++) { const u = Math.max(1e-12, rnd()), v = rnd(); eps[i] = Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); } };
  newNoise();
  function paint(id, ab) {
    const c = $(id), g = c.getContext("2d"), im = g.createImageData(N, N), a = Math.sqrt(ab), b = Math.sqrt(1 - ab);
    for (let i = 0; i < N * N; i++) { const v = a * x0[i] + b * eps[i], p = Math.max(0, Math.min(255, (v + 1) * 127.5)); im.data[4 * i] = im.data[4 * i + 1] = im.data[4 * i + 2] = p; im.data[4 * i + 3] = 255; }
    g.putImageData(im, 0, 0);
  }
  function curve(t) {
    const W = 360, H = 170, L = 34, R = 10, Tp = 10, B = 26, X = i => L + (W - L - R) * i / (T - 1), Y = v => Tp + (H - Tp - B) * (1 - v);
    const path = arr => arr.map((v, i) => (i ? "L" : "M") + X(i).toFixed(1) + " " + Y(v).toFixed(1)).filter((_, i) => i % 5 === 0 || i === T - 1).join(" ");
    let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;display:block;margin:auto" role="img" aria-label="alpha-bar curves">`;
    [0, 0.5, 1].forEach(v => s += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L - 4}" y="${Y(v) + 4}" font-size="10" text-anchor="end" fill="var(--mut)">${v}</text>`);
    [0, 250, 500, 750, 999].forEach(v => s += `<text x="${X(v)}" y="${H - 8}" font-size="10" text-anchor="middle" fill="var(--mut)">${v}</text>`);
    s += `<path d="${path(lin)}" fill="none" stroke="var(--bad)" stroke-width="2"/><path d="${path(cos)}" fill="none" stroke="var(--ok)" stroke-width="2" stroke-dasharray="6 3"/>`;
    s += `<line x1="${X(t)}" x2="${X(t)}" y1="${Tp}" y2="${H - B}" stroke="var(--ink)" stroke-width="1.5"/>`;
    s += `<circle cx="${X(t)}" cy="${Y(lin[t])}" r="4" fill="var(--bad)"/><circle cx="${X(t)}" cy="${Y(cos[t])}" r="4" fill="var(--ok)"/>`;
    s += `<text x="${W - R}" y="${Tp + 12}" font-size="11" text-anchor="end" fill="var(--bad)">linear (DDPM 2020)</text><text x="${W - R}" y="${Tp + 26}" font-size="11" text-anchor="end" fill="var(--ok)">cosine (squaredcos_cap_v2)</text>`;
    return s + `<text x="${(L + W) / 2}" y="${H}" font-size="10" text-anchor="middle" fill="var(--mut)">timestep t</text></svg>`;
  }
  const snr = ab => (10 * Math.log10(ab / (1 - ab))).toFixed(1);
  function draw() {
    const t = +$("fpT").value;
    $("fpTv").textContent = t;
    paint("fpLin", lin[t]); paint("fpCos", cos[t]);
    $("fpCurve").innerHTML = curve(t);
    const sl = Math.sqrt(lin[t]), sc = Math.sqrt(cos[t]);
    $("fpOut").innerHTML =
      `<div class="${lin[t] < 0.01 ? "bad" : ""}"><b>ᾱ = ${lin[t].toFixed(4)}</b><small>linear: x_t = ${sl.toFixed(3)}·x₀ + ${Math.sqrt(1 - lin[t]).toFixed(3)}·ε · SNR ${snr(lin[t])} dB</small></div>` +
      `<div class="${cos[t] < 0.01 ? "bad" : "good"}"><b>ᾱ = ${cos[t].toFixed(4)}</b><small>cosine: x_t = ${sc.toFixed(3)}·x₀ + ${Math.sqrt(1 - cos[t]).toFixed(3)}·ε · SNR ${snr(cos[t])} dB</small></div>` +
      `<div><b>259 vs 496</b><small>step where half the signal is gone (linear vs cosine)</small></div>` +
      `<div><b>32.7% vs 6.5%</b><small>steps that are basically static (ᾱ &lt; 0.01)</small></div>`;
    $("fpRead").innerHTML = lin[t] < 0.01 && cos[t] > 0.05
      ? `At t = ${t} the linear row is <b>pure static</b> (${(lin[t] * 100).toFixed(2)}% of the photo left) while cosine still keeps <b>${(cos[t] * 100).toFixed(1)}%</b>: there is still a room to recover. Training steps spent here on the linear schedule teach the model almost nothing.`
      : t < 60 ? `Early steps: both rows are nearly the photo. Undoing <b>one</b> of these small steps is an easy, learnable task, which is the whole trick of diffusion.`
      : `Each image was computed <b>directly from the clean photo in one line</b>, not by walking through the earlier steps. Drag t anywhere: it is a dial, not a place you walk to. Press "new noise" to draw a different ε.`;
  }
  $("fpT").addEventListener("input", draw);
  $("fpNew").addEventListener("click", () => { newNoise(); draw(); });
  draw();
}
