/* ---------- hero: IoU with a draggable predicted box ---------- */
{
  const svg = $("iouSvg"), W = 400, H = 300;
  const gt = { x: 110, y: 90, w: 160, h: 110 };
  let pb = { x: 150, y: 120, w: 150, h: 110 }, mode = null, off = [0, 0];
  const iou = (a, b) => {
    const ix = Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x));
    const iy = Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
    const inter = ix * iy, uni = a.w * a.h + b.w * b.h - inter;
    return { inter, uni, v: uni ? inter / uni : 0, ix, iy };
  };
  function draw(){
    const r = iou(gt, pb), T = +$("iouT").value / 100;
    $("iouTV").textContent = T.toFixed(2);
    const ix0 = Math.max(gt.x, pb.x), iy0 = Math.max(gt.y, pb.y);
    let s = `<rect x="0" y="0" width="${W}" height="${H}" fill="var(--pl2)"/>`;
    s += `<rect x="${gt.x}" y="${gt.y}" width="${gt.w}" height="${gt.h}" fill="none" stroke="var(--ok)" stroke-width="3" stroke-dasharray="7 4"/><text x="${gt.x + 4}" y="${gt.y - 6}" font-size="13" font-weight="700">truth: car</text>`;
    if (r.inter > 0) s += `<rect x="${ix0}" y="${iy0}" width="${r.ix}" height="${r.iy}" fill="color-mix(in srgb,var(--ink) 30%,transparent)"/>`;
    s += `<rect id="pbBox" x="${pb.x}" y="${pb.y}" width="${pb.w}" height="${pb.h}" fill="color-mix(in srgb,var(--y) 35%,transparent)" stroke="var(--yi)" stroke-width="2.5" style="cursor:move"/>`;
    s += `<text x="${pb.x + 4}" y="${pb.y + pb.h + 16}" font-size="13" font-weight="700">prediction 0.88</text>`;
    s += `<rect id="pbHandle" x="${pb.x + pb.w - 9}" y="${pb.y + pb.h - 9}" width="18" height="18" fill="var(--y)" stroke="var(--yi)" style="cursor:nwse-resize"/>`;
    svg.innerHTML = s;
    const ok = r.v >= T;
    $("iouRes").innerHTML = `IoU = ${Math.round(r.inter).toLocaleString("en-US")} ÷ ${Math.round(r.uni).toLocaleString("en-US")} = <b>${r.v.toFixed(3)}</b>`;
    $("iouRead").innerHTML = `<p>Overlap (grey) = ${Math.round(r.ix)} × ${Math.round(r.iy)} px. Union = truth area ${gt.w * gt.h} + prediction area ${Math.round(pb.w * pb.h)} − overlap.</p><p style="font-weight:700;color:${ok ? "var(--ok)" : "var(--bad)"}">${ok ? "Counts as a correct detection (true positive)" : "Does not count: a false positive, and the car is a missed detection"} at threshold ${T.toFixed(2)}.</p>`;
  }
  const pt = e => { const b = svg.getBoundingClientRect(); return [(e.clientX - b.left) / b.width * W, (e.clientY - b.top) / b.height * H]; };
  svg.addEventListener("pointerdown", e => {
    const [x, y] = pt(e);
    if (e.target.id === "pbHandle") mode = "size";
    else if (e.target.id === "pbBox") { mode = "move"; off = [x - pb.x, y - pb.y]; }
    else return;
    svg.setPointerCapture(e.pointerId); e.preventDefault();
  });
  svg.addEventListener("pointermove", e => {
    if (!mode) return;
    const [x, y] = pt(e);
    if (mode === "move") { pb.x = Math.max(0, Math.min(W - pb.w, x - off[0])); pb.y = Math.max(0, Math.min(H - pb.h, y - off[1])); }
    else { pb.w = Math.max(20, Math.min(W - pb.x, x - pb.x)); pb.h = Math.max(20, Math.min(H - pb.y, y - pb.y)); }
    draw();
  });
  svg.addEventListener("pointerup", () => mode = null);
  svg.style.touchAction = "none";
  $("iouT").addEventListener("input", draw);
  draw();
}
