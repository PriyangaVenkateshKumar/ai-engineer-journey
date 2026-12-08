/* ---------- hero: attention heatmap (hand-made toy logits) ---------- */
{
  const T = ["The","bank","raised","the","interest","rate","because","inflation","rose"];
  const n = T.length;
  // toy relevance logits (row = query word, col = key word), on a "raw dot product" scale
  const L = Array.from({length:n}, (_, i) => Array.from({length:n}, (_, j) => (i === j ? 10 : 2)));
  const set = (i, j, v) => { L[i][j] = v; };
  set(1,0,12); set(2,1,26); set(2,2,14); set(3,2,8); set(4,1,22); set(4,3,10);
  set(5,4,30); set(5,1,24); set(5,2,14); set(6,2,16); set(6,5,14);
  set(7,5,18); set(7,4,12); set(8,7,30); set(8,5,16); set(8,2,12);
  // non-causal extras: "bank" looking ahead at interest/rate
  set(1,4,28); set(1,5,26); set(0,1,12);
  let sel = 5;
  const sm = r => { const m = Math.max(...r.filter(isFinite)); const e = r.map(v => isFinite(v) ? Math.exp(v - m) : 0); const s = e.reduce((a, b) => a + b, 0); return e.map(v => v / s); };
  function W(){
    const causal = $("atCausal").checked, d = +$("atScale").value;
    return L.map((row, i) => sm(row.map((v, j) => (causal && j > i) ? -Infinity : v / d)));
  }
  function draw(){
    const d = +$("atScale").value; $("atScaleV").textContent = d === 1 ? "1 (no scaling)" : d + (d === 8 ? " (√64, GPT-2's head size)" : "");
    const w = W();
    $("atToks").innerHTML = T.map((t, i) => `<button class="tok${i === sel ? " sel" : ""}" data-i="${i}">${esc(t)}</button>`).join("");
    let g = `<div class="attgrid" style="grid-template-columns:5.5em repeat(${n},minmax(0,1fr))"><div class="lab2"></div>` + T.map(t => `<div class="top" title="${esc(t)}">${esc(t.slice(0, 4))}</div>`).join("");
    w.forEach((row, i) => {
      g += `<div class="lab2" style="${i === sel ? "font-weight:700" : ""}">${esc(T[i])}</div>` + row.map(v => `<div style="background:color-mix(in srgb,var(--ink) ${Math.round(v * 100)}%,transparent);color:${v > .5 ? "var(--bg)" : "var(--ink)"}">${v >= .05 ? Math.round(v * 100) : ""}</div>`).join("");
    });
    $("atGrid").innerHTML = g + "</div>";
    const r = w[sel].map((v, j) => [T[j], v]).filter(x => x[1] > 0);
    r.sort((a, b) => b[1] - a[1]);
    $("atBars").innerHTML = `<b>${esc(T[sel])}</b> spreads its attention like this:<div class="bars">` + r.slice(0, 6).map(([t, v]) => `<div class="bar"><span>${esc(t)}</span><i style="width:${v * 100}%"></i><span>${(v * 100).toFixed(1)}%</span></div>`).join("") + `</div><p class="mut" style="font-size:14px">Its new vector = these percentages × each word's value vector, added up.</p>`;
    for (const b of $("atToks").querySelectorAll(".tok")) b.addEventListener("click", () => { sel = +b.dataset.i; draw(); });
  }
  $("atCausal").addEventListener("change", draw); $("atScale").addEventListener("input", draw);
  draw();
}
