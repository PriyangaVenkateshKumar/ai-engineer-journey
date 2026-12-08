/* ---------- hero: video tokens and attention cost ---------- */
{
  function draw(){
    const T = +$("vtT").value, R = +$("vtR").value, P = +$("vtP").value, t = +$("vtU").value;
    $("vtTv").textContent = T + " frames";
    const side = Math.floor(R / P), S = side * side, N = Math.floor(T / t) * S, Tt = Math.floor(T / t);
    const joint = N * N, div = S * Tt * Tt + Tt * S * S, mb = N * N * 2 / 1e6;
    // drawing: a stack of frames with patch grids, tubelets shaded
    const W = 640, H = 200, fw = 92, gap = Math.min(26, 360 / T);
    let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;display:block;margin:auto" role="img" aria-label="frames cut into patches">`;
    const show = Math.min(T, 16);
    for (let i = show - 1; i >= 0; i--) {
      const x = 20 + i * gap, y = 30 + i * 6, tubeIdx = Math.floor(i / t);
      s += `<g><rect x="${x}" y="${y}" width="${fw}" height="${fw}" fill="${tubeIdx % 2 ? "var(--pl2)" : "var(--bg)"}" stroke="var(--ink)" stroke-width="1"/>`;
      const g = Math.min(side, 16);
      for (let k = 1; k < g; k++) { const d = k * fw / g; s += `<line x1="${x + d}" x2="${x + d}" y1="${y}" y2="${y + fw}" stroke="var(--line)"/><line x1="${x}" x2="${x + fw}" y1="${y + d}" y2="${y + d}" stroke="var(--line)"/>`; }
      if (i === 0) s += `<rect x="${x}" y="${y}" width="${fw / g}" height="${fw / g}" fill="var(--y)" stroke="var(--yi)"/>`;
      s += "</g>";
    }
    if (T > show) s += `<text x="${20 + show * gap + fw}" y="${40 + show * 6}" font-size="12" fill="var(--mut)">… ${T - show} more</text>`;
    // bars: joint vs divided on a log scale
    const bx = 400, bw = 220, lg = v => Math.log10(Math.max(1, v)), mx = lg(Math.max(joint, 1e10));
    [["joint attention", joint, "var(--bad)"], ["divided (TimeSformer)", div, "var(--ok)"]].forEach(([n, v, c], i) => {
      const y = 60 + i * 56;
      s += `<text x="${bx}" y="${y - 6}" font-size="12" fill="var(--ink)">${n}</text>`;
      s += `<rect x="${bx}" y="${y}" width="${bw * lg(v) / mx}" height="20" rx="4" fill="${c}"/>`;
      s += `<text x="${bx}" y="${y + 36}" font-size="11" fill="var(--mut)">${v.toExponential(2)} scores per head per layer</text>`;
    });
    s += `<text x="${bx}" y="182" font-size="10" fill="var(--mut)">bar length on a log scale</text></svg>`;
    $("vtSvg").innerHTML = s;
    $("vtOut").innerHTML =
      `<div><b>${side} × ${side} = ${S}</b><small>patches per frame (${R} ÷ ${P} per side)</small></div>` +
      `<div><b>${N.toLocaleString()}</b><small>tokens = ${Tt} ${t > 1 ? "tubelets deep" : "frames"} × ${S}</small></div>` +
      `<div class="${mb > 1000 ? "bad" : ""}"><b>${mb >= 1000 ? (mb / 1000).toFixed(1) + " GB" : mb.toFixed(1) + " MB"}</b><small>one fp16 N × N attention matrix (one head, one layer)</small></div>` +
      `<div class="good"><b>${(joint / div).toFixed(1)}×</b><small>fewer scores with divided attention</small></div>`;
    $("vtRead").innerHTML = `Double the frames and joint attention costs <b>4×</b> (N²). Double the resolution and tokens go up 4×, attention <b>16×</b>. ` +
      (t > 1 ? `Tubelets of ${t} frames cut the tokens by ${t}×, which is how VideoMAE and long-context video models afford more frames. ` : `Try tubelet depth 2: one token now covers a ${P} × ${P} × 2 cube. `) +
      `The yellow square is one ${P} × ${P} patch: one token.`;
  }
  ["vtT", "vtR", "vtP", "vtU"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
