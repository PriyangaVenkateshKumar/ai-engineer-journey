/* ---------- hero: spectrogram explorer ---------- */
{
  const SR = 8000, N = SR;                     // 1 s at 8 kHz keeps the in-page DFT fast
  const sig = new Float32Array(N);
  let ph = 0;
  for (let i = 0; i < N; i++) {
    const t = i / SR;
    const f0 = 140 + 100 * t;                   // a voice whose pitch rises 140 → 240 Hz
    ph += 2 * Math.PI * f0 / SR;
    let v = 0;
    if (t > 0.05 && t < 0.45 || t > 0.55 && t < 0.95) for (let h = 1; h <= 8; h++) v += Math.sin(h * ph) / h * (h === 4 || h === 5 ? 1.6 : 1);
    if (t > 0.70 && t < 0.80) v += 0.8 * Math.sin(2 * Math.PI * 3000 * t);  // a 3 kHz beep
    if (Math.abs(t - 0.5) < 0.0015) v += 4 * (Math.random() - 0.5);          // a click
    sig[i] = v * 0.25;
  }
  const mel = f => 2595 * Math.log10(1 + f / 700);
  function draw(){
    const winMs = +$("spW").value, hopMs = +$("spH").value, useMel = $("spM").checked;
    $("spWv").textContent = winMs + " ms"; $("spHv").textContent = hopMs + " ms";
    const win = Math.round(winMs * SR / 1000), hop = Math.round(hopMs * SR / 1000);
    const nF = 1 + Math.floor((N - win) / hop), nB = Math.floor(win / 2) + 1;
    const hann = Float32Array.from({length: win}, (_, n) => 0.5 - 0.5 * Math.cos(2 * Math.PI * n / (win - 1)));
    const cosT = [], sinT = [];
    for (let k = 0; k < nB; k++) { cosT.push(new Float32Array(win)); sinT.push(new Float32Array(win)); for (let n = 0; n < win; n++) { cosT[k][n] = Math.cos(2 * Math.PI * k * n / win); sinT[k][n] = Math.sin(2 * Math.PI * k * n / win); } }
    const S = [];
    let mx = -1e9;
    for (let f = 0; f < nF; f++) {
      const col = new Float32Array(nB), off = f * hop;
      for (let k = 0; k < nB; k++) { let re = 0, im = 0; for (let n = 0; n < win; n++) { const x = sig[off + n] * hann[n]; re += x * cosT[k][n]; im -= x * sinT[k][n]; } col[k] = Math.log10(re * re + im * im + 1e-6); if (col[k] > mx) mx = col[k]; }
      S.push(col);
    }
    const cv = $("spC"), ctx = cv.getContext("2d"), W = cv.width, H = cv.height;
    const img = ctx.createImageData(W, H), top = useMel ? mel(4000) : 4000;
    for (let y = 0; y < H; y++) {
      const yv = (H - 1 - y) / (H - 1) * top, hz = useMel ? 700 * (10 ** (yv / 2595) - 1) : yv;
      const k = Math.min(nB - 1, Math.round(hz / (SR / win)));
      for (let x = 0; x < W; x++) {
        const f = Math.min(nF - 1, Math.floor(x / W * nF));
        const v = Math.max(0, Math.min(1, (S[f][k] - (mx - 5)) / 5));
        const i = (y * W + x) * 4;
        img.data[i] = 255 - v * 255; img.data[i + 1] = 255 - v * 200; img.data[i + 2] = 255 - v * 60; img.data[i + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    const binHz = SR / win;
    $("spOut").innerHTML =
      `<div><b>${win} samples</b><small>window = ${winMs} ms × ${SR / 1000} kHz</small></div>` +
      `<div><b>${binHz.toFixed(1)} Hz</b><small>frequency step = ${SR} ÷ ${win}</small></div>` +
      `<div><b>${(1000 / hopMs).toFixed(0)} columns/s</b><small>one column every ${hopMs} ms</small></div>` +
      `<div><b>${nF} × ${nB}</b><small>frames × frequency bins</small></div>`;
    $("spRead").innerHTML = winMs <= 8
      ? `<b>Short window.</b> The click at 0.5 s is a sharp vertical line and the beep starts crisply, but each harmonic of the voice smears into a thick band: ${binHz.toFixed(0)} Hz bins can't separate harmonics ${140}–${240} Hz apart.`
      : winMs >= 48
      ? `<b>Long window.</b> The voice's harmonics are thin, clean lines (${binHz.toFixed(1)} Hz bins), but the click is smeared across ${winMs} ms and the beep's edges blur. You can't sharpen both axes at once.`
      : `<b>The speech compromise.</b> Around 25 ms the harmonics are visible and events stay sharp enough. Whisper uses 25 ms windows with a 10 ms hop at 16 kHz: 100 columns per second.` + (useMel ? " The mel axis gives the low frequencies, where voices live, most of the picture." : "");
  }
  ["spW", "spH", "spM"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
