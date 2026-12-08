/* ---------- hero: embedding map ---------- */
{
  const docs = [["Refund policy",[4.2,0.5]],["Return a damaged item",[3,2.5]],["Shipping times",[0.8,4.4]],["Track my parcel",[-2,3.4]],["Careers at our company",[-4.5,-1]],["Holiday calendar",[-2.2,-3.6]],["SALE!!! 70% off everything",[8,6.2]]];
  let q = [3, 1.1], drag = false;
  const W = 420, H = 340, S = 26, ox = 170, oy = 200;
  const toS = p => [ox + p[0] * S, oy - p[1] * S];
  const nrm = v => { const l = Math.hypot(...v); return l ? v.map(x => x / l) : v; };
  function score(a, b, m){
    if (m === "cos") return (a[0]*b[0]+a[1]*b[1]) / (Math.hypot(...a) * Math.hypot(...b) || 1);
    if (m === "dot") return a[0]*b[0]+a[1]*b[1];
    return Math.hypot(a[0]-b[0], a[1]-b[1]);
  }
  function draw(){
    const m = $("emMetric").value, norm = $("emNorm").checked;
    const P = docs.map(([n, v]) => [n, norm ? nrm(v) : v]), Q = norm ? nrm(q) : q;
    const sc = P.map(([n, v]) => [n, score(Q, v, m)]);
    sc.sort((a, b) => m === "l2" ? a[1] - b[1] : b[1] - a[1]);
    const top = new Set(sc.slice(0, 3).map(s => s[0]));
    let s = `<line class="grid" x1="0" x2="${W}" y1="${oy}" y2="${oy}"/><line class="grid" y1="0" y2="${H}" x1="${ox}" x2="${ox}"/>`;
    if (norm) s += `<circle cx="${ox}" cy="${oy}" r="${S}" fill="none" stroke="var(--mut)" stroke-dasharray="3 3"/>`;
    const [qx, qy] = toS(Q);
    s += `<line x1="${ox}" y1="${oy}" x2="${qx}" y2="${qy}" stroke="var(--yi)" stroke-width="1.5" stroke-dasharray="4 3"/>`;
    for (const [n, v] of P) {
      const [x, y] = toS(v), on = top.has(n);
      s += `<line x1="${ox}" y1="${oy}" x2="${x}" y2="${y}" stroke="var(--line)"/><circle cx="${x}" cy="${y}" r="${on ? 7 : 5}" fill="${on ? "var(--ink)" : "var(--pl)"}" stroke="var(--ink)"/>`;
      const lx = Math.min(W - 4, Math.max(4, x + (x > W - 100 ? -11 : 11)));
      s += `<text x="${lx}" y="${y + 4}" font-size="12" text-anchor="${x > W - 100 ? "end" : "start"}" font-weight="${on ? 700 : 400}">${esc(n)}</text>`;
    }
    s += `<circle cx="${qx}" cy="${qy}" r="10" fill="var(--y)" stroke="var(--yi)" stroke-width="2" style="cursor:grab" id="emQ"/><text x="${qx}" y="${qy - 16}" font-size="12" font-weight="700" text-anchor="middle">query</text>`;
    $("emSvg").innerHTML = s;
    $("emRank").innerHTML = `<b>Top results by ${m === "cos" ? "cosine (higher = closer)" : m === "dot" ? "dot product (higher = closer)" : "L2 distance (lower = closer)"}</b><ol style="font-size:15px">` +
      sc.map(([n, v], i) => `<li style="${i < 3 ? "font-weight:700" : "color:var(--mut)"}">${esc(n)} <span class="mono" style="font-size:13px">${v.toFixed(2)}</span></li>`).join("") + "</ol>";
  }
  const svg = $("emSvg");
  const pt = e => { const r = svg.getBoundingClientRect(); return [((e.clientX - r.left) / r.width * W - ox) / S, -((e.clientY - r.top) / r.height * H - oy) / S].map(v => Math.max(-7.5, Math.min(7.5, v))); };
  svg.addEventListener("pointerdown", e => { drag = true; svg.setPointerCapture(e.pointerId); q = pt(e); draw(); e.preventDefault(); });
  svg.addEventListener("pointermove", e => { if (drag) { q = pt(e); draw(); } });
  svg.addEventListener("pointerup", () => drag = false);
  svg.style.touchAction = "none"; svg.style.cursor = "crosshair";
  $("emMetric").addEventListener("change", draw); $("emNorm").addEventListener("change", draw);
  draw();
}
