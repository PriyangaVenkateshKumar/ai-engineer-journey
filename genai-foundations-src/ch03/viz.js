/* ---------- hero: sampling playground ---------- */
{
  const toks = [["tired",3.2],["exhausted",2.6],["relieved",2.3],["drained",2.0],["hungry",1.4],["happy",1.0],["sleepy",0.9],["inspired",0.5],["nothing",0.1],["purple",-0.8],["seven",-1.5],["banana",-2.0]];
  let seed = 12345;
  const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  function dist(){
    const T = +$("sT").value / 100, k = +$("sK").value, p = +$("sP").value / 100;
    let probs;
    if (T === 0) probs = toks.map((t, i) => i === 0 ? 1 : 0);
    else { const z = toks.map(t => t[1] / T), m = Math.max(...z), e = z.map(v => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0); probs = e.map(v => v / s); }
    const order = probs.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]);
    const keep = new Set(); let cum = 0;
    for (const [v, i] of order) { if (keep.size >= k) break; if (keep.size > 0 && cum >= p) break; keep.add(i); cum += v; }
    const tot = [...keep].reduce((a, i) => a + probs[i], 0);
    return { probs, keep, tot, T, k, p };
  }
  function draw(samples){
    const { probs, keep, tot, T, k, p } = dist();
    $("sTV").textContent = T.toFixed(2) + (T === 0 ? " (greedy)" : ""); $("sKV").textContent = k === 12 ? "off (all 12)" : k; $("sPV").textContent = p >= 1 ? "off (1.0)" : p.toFixed(2);
    $("sBars").innerHTML = '<div class="bars">' + toks.map(([t], i) => {
      const on = keep.has(i), v = on ? probs[i] / tot : 0;
      return `<div class="bar${on ? "" : " off"}"><span>${t}</span><i style="width:${(on ? v : probs[i]) * 100}%"></i><span>${(v * 100).toFixed(1)}%</span></div>`;
    }).join("") + "</div>";
    if (samples) $("sOut").innerHTML = `<b>20 samples</b><p style="font-family:'JetBrains Mono',monospace;font-size:14px">${samples.map(esc).join(" · ")}</p><p class="mut">${new Set(samples).size} different words. Kept ${keep.size} of 12 tokens holding ${(tot * 100).toFixed(1)}% of the original probability.</p>`;
    else $("sOut").innerHTML = `<b>Kept ${keep.size} of 12 tokens</b><p class="mut">They held ${(tot * 100).toFixed(1)}% of the probability, so each kept share is divided by ${tot.toFixed(3)} to add back up to 100%. Press Sample to draw words.</p>`;
  }
  function sample(){
    const { probs, keep, tot } = dist();
    const out = [];
    for (let n = 0; n < 20; n++) { let r = rnd() * tot, pick = [...keep][0]; for (const i of keep) { r -= probs[i]; if (r <= 0) { pick = i; break; } } out.push(toks[pick][0]); }
    draw(out);
  }
  for (const id of ["sT", "sK", "sP"]) $(id).addEventListener("input", () => draw());
  $("sGo").addEventListener("click", sample);
  draw();
}
