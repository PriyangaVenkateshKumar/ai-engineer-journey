/* ---------- hero: metric playground ---------- */
{
  const presets = [
    ["Near match", "the cat sat on the mat", "the cat is on the mat"],
    ["Paraphrase (correct)", "the meeting was postponed until Friday", "they moved the meeting to Friday"],
    ["Wrong but similar", "refunds for damaged items are paid within 5 working days", "refunds for damaged items are paid within 50 working days"],
    ["Too short", "refunds for damaged items are paid within 5 working days", "5 working days"]
  ];
  const tok = s => s.toLowerCase().match(/[a-z0-9]+/g) || [];
  const grams = (t, n) => { const m = new Map(); for (let i = 0; i + n <= t.length; i++) { const g = t.slice(i, i + n).join(" "); m.set(g, (m.get(g) || 0) + 1); } return m; };
  function bleu(r, c, N){
    if (!c.length) return 0;
    let logs = 0;
    for (let n = 1; n <= N; n++) {
      const cg = grams(c, n), rg = grams(r, n); let match = 0, tot = 0;
      for (const [g, k] of cg) { tot += k; match += Math.min(k, rg.get(g) || 0); }
      if (!tot || !match) return 0;
      logs += Math.log(match / tot) / N;
    }
    const bp = c.length >= r.length ? 1 : Math.exp(1 - r.length / c.length);
    return bp * Math.exp(logs);
  }
  function rouge1(r, c){
    const rg = grams(r, 1), cg = grams(c, 1); let m = 0;
    for (const [g, k] of cg) m += Math.min(k, rg.get(g) || 0);
    if (!m) return 0; const P = m / c.length, R = m / r.length; return 2 * P * R / (P + R);
  }
  function rougeL(r, c){
    const d = Array.from({ length: r.length + 1 }, () => new Array(c.length + 1).fill(0));
    for (let i = 1; i <= r.length; i++) for (let j = 1; j <= c.length; j++) d[i][j] = r[i - 1] === c[j - 1] ? d[i - 1][j - 1] + 1 : Math.max(d[i - 1][j], d[i][j - 1]);
    const l = d[r.length][c.length]; if (!l) return 0; const P = l / c.length, R = l / r.length; return 2 * P * R / (P + R);
  }
  function draw(){
    const r = tok($("mpRef").value), c = tok($("mpCand").value);
    const rows = [["Exact match", r.join(" ") === c.join(" ") && r.length ? 1 : 0], ["BLEU-4 (no smoothing)", bleu(r, c, 4)], ["BLEU-2", bleu(r, c, 2)], ["ROUGE-1 F1", rouge1(r, c)], ["ROUGE-L F1", rougeL(r, c)]];
    $("mpBars").innerHTML = rows.map(([n, v]) => `<div class="meter"><span>${n}</span><span><i style="width:${v * 100}%"></i></span><span>${v.toFixed(3)}</span></div>`).join("");
  }
  $("mpPresets").innerHTML = presets.map((p, i) => `<button class="btn" data-i="${i}">${esc(p[0])}</button>`).join("");
  for (const b of $("mpPresets").querySelectorAll("button")) b.addEventListener("click", () => { const p = presets[+b.dataset.i]; $("mpRef").value = p[1]; $("mpCand").value = p[2]; draw(); });
  $("mpRef").value = presets[0][1]; $("mpCand").value = presets[0][2];
  $("mpRef").addEventListener("input", draw); $("mpCand").addEventListener("input", draw);
  draw();
}
