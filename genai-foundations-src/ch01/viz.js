/* ---------- hero: cost calculator ---------- */
{
  const models = [["Small model", 0.15, 0.60], ["Medium model", 2.5, 10], ["Large model", 15, 60]];
  const fmt = v => v >= 1000 ? "$" + Math.round(v).toLocaleString("en-US") : "$" + v.toFixed(2);
  function draw(){
    const req = +$("cReq").value, tin = +$("cIn").value, tout = +$("cOut").value, cache = +$("cCache").value / 100;
    $("cReqV").textContent = req.toLocaleString("en-US"); $("cInV").textContent = tin.toLocaleString("en-US");
    $("cOutV").textContent = tout.toLocaleString("en-US"); $("cCacheV").textContent = Math.round(cache * 100) + "%";
    const rows = models.map(([n, pi, po]) => {
      const inCost = req * 30 * tin * ((1 - cache) * pi + cache * pi / 4) / 1e6;
      const outCost = req * 30 * tout * po / 1e6;
      return [n, inCost, outCost];
    });
    const max = Math.max(...rows.map(r => r[1] + r[2]));
    $("cBars").innerHTML = rows.map(([n, a, b]) => `<div class="meter"><span>${n}</span><span style="display:flex;gap:2px"><i style="width:${a / max * 100}%"></i><i class="hot" style="width:${b / max * 100}%"></i></span><span>${fmt(a + b)}</span></div>`).join("");
    const [, a, b] = rows[0];
    $("cRead").innerHTML = `Monthly, small model: input <b>${fmt(a)}</b> (black) + output <b>${fmt(b)}</b> (red) = <b>${fmt(a + b)}</b>. ` +
      `That's ${(req * 30).toLocaleString("en-US")} requests × (${tin.toLocaleString("en-US")} in + ${tout.toLocaleString("en-US")} out) tokens. ` +
      (a > b ? "Input dominates: shorten prompts or cache the fixed prefix." : "Output dominates: cap max_tokens or ask for shorter answers.");
  }
  for (const id of ["cReq", "cIn", "cOut", "cCache"]) $(id).addEventListener("input", draw);
  draw();
}
