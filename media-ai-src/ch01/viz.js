/* ---------- hero: sampling, aliasing and bit depth ---------- */
{
  function alias(f, sr){ const r = f % sr; return r > sr / 2 ? sr - r : r; }
  function draw(){
    const f = +$("smF").value, sr = +$("smS").value, bits = +$("smB").value;
    $("smFv").textContent = f.toLocaleString() + " Hz";
    const W = 640, H = 220, pad = 20, span = 0.004;            // show 4 ms
    const X = t => pad + t / span * (W - 2 * pad), Y = v => H / 2 - v * (H / 2 - 16);
    const lev = 2 ** (bits - 1) - 1, q = v => Math.round(v * lev) / lev;
    const fa = alias(f, sr), n = Math.floor(span * sr);
    let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;display:block;margin:auto" role="img" aria-label="true wave, samples and the wave you would hear">`;
    s += `<line x1="${pad}" x2="${W - pad}" y1="${Y(0)}" y2="${Y(0)}" stroke="var(--line)"/>`;
    if (bits <= 4) for (let k = -lev; k <= lev; k++) s += `<line x1="${pad}" x2="${W - pad}" y1="${Y(k / lev)}" y2="${Y(k / lev)}" stroke="var(--line)" stroke-dasharray="2 4"/>`;
    let p = "";
    for (let i = 0; i <= 800; i++) { const t = i / 800 * span; p += (i ? "L" : "M") + X(t).toFixed(1) + " " + Y(Math.sin(2 * Math.PI * f * t)).toFixed(1); }
    s += `<path d="${p}" fill="none" stroke="var(--blue)" stroke-width="1.4" opacity=".7"/>`;
    if (fa !== f) {
      // the slower wave that passes through the same samples
      const sign = (f % sr) > sr / 2 ? -1 : 1;
      let a = "";
      for (let i = 0; i <= 800; i++) { const t = i / 800 * span; a += (i ? "L" : "M") + X(t).toFixed(1) + " " + Y(sign * Math.sin(2 * Math.PI * fa * t)).toFixed(1); }
      s += `<path d="${a}" fill="none" stroke="var(--bad)" stroke-width="2.4"/>`;
    }
    for (let i = 0; i <= n; i++) { const t = i / sr, v = q(Math.sin(2 * Math.PI * f * t)); s += `<circle cx="${X(t)}" cy="${Y(v)}" r="4" fill="var(--ink)"/>`; }
    s += "</svg>";
    $("smSvg").innerHTML = s;
    const spc = sr / f, snr = 6.02 * bits + 1.76, mb = sr * bits / 8 * 60 / 1e6;
    $("smOut").innerHTML =
      `<div><b>${(sr / 2).toLocaleString()} Hz</b><small>Nyquist limit = ${sr.toLocaleString()} ÷ 2</small></div>` +
      `<div class="${spc < 2 ? "bad" : "good"}"><b>${spc.toFixed(2)}</b><small>samples per cycle (need at least 2)</small></div>` +
      `<div class="${fa !== f ? "bad" : ""}"><b>${Math.round(fa).toLocaleString()} Hz</b><small>what you hear${fa !== f ? ": a false tone" : ""}</small></div>` +
      `<div><b>${snr.toFixed(0)} dB</b><small>best SNR at ${bits} bits ≈ 6.02 × ${bits} + 1.76</small></div>` +
      `<div><b>${mb.toFixed(2)} MB</b><small>one minute of mono at ${sr / 1000} kHz, ${bits}-bit</small></div>`;
    $("smRead").innerHTML = fa !== f
      ? `<b>Aliasing.</b> ${f.toLocaleString()} Hz is above the ${(sr / 2).toLocaleString()} Hz limit, so the black dots also fit the slower red wave. Fold: ${f.toLocaleString()} mod ${sr.toLocaleString()} = ${(f % sr).toLocaleString()}` + ((f % sr) > sr / 2 ? `, above half the rate, so ${sr.toLocaleString()} − ${(f % sr).toLocaleString()} = ${fa.toLocaleString()} Hz.` : ` Hz.`) + " After sampling, nothing can tell the two apart. That's why resamplers filter first."
      : `<b>Safe.</b> ${spc.toFixed(1)} samples per cycle is enough to rebuild this tone. ` + (bits <= 4 ? `But at ${bits} bits each dot must snap to one of ${2 * lev + 1} levels (dashed lines): that rounding is the hiss of quantization noise.` : `Lower the bit depth to watch the dots snap to coarse levels.`);
  }
  ["smF", "smS", "smB"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
