/* ---------- hero: API vs your own GPU, the break-even ---------- */
{
  function draw() {
    const n = +$("beN").value, api = +$("beA").value, sec = +$("beS").value, gpu = +$("beG").value, util = +$("beU").value / 100;
    $("beNv").textContent = n.toLocaleString(); $("beSv").textContent = sec.toFixed(1); $("beUv").textContent = Math.round(util * 100) + "%";
    const gpus = k => Math.max(1, Math.ceil(k * sec / (86400 * util)));
    const apiM = k => k * 30 * api, dedM = k => gpus(k) * 24 * 30 * gpu, srvM = k => k * 30 * sec / 3600 * gpu / util * 1.3; // serverless ≈ per-second billing + ~30% cold-start tax
    // chart over 0 .. 20,000 images/day
    const W = 640, H = 240, L = 60, R = 16, T = 14, B = 32, maxK = 20000;
    const ks = Array.from({ length: 201 }, (_, i) => i * maxK / 200);
    const ymax = Math.max(...ks.map(k => Math.max(apiM(k), dedM(k)))) * 1.05;
    const X = k => L + (W - L - R) * k / maxK, Y = v => T + (H - T - B) * (1 - v / ymax);
    const path = f => ks.map((k, i) => (i ? "L" : "M") + X(k).toFixed(1) + " " + Y(f(k)).toFixed(1)).join(" ");
    let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;display:block;margin:auto" role="img" aria-label="monthly cost versus images per day">`;
    [0, 0.25, 0.5, 0.75, 1].forEach(f => { const v = ymax * f; s += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L - 6}" y="${Y(v) + 4}" font-size="10" text-anchor="end" fill="var(--mut)">$${Math.round(v).toLocaleString()}</text>`; });
    [0, 5000, 10000, 15000, 20000].forEach(k => s += `<text x="${X(k)}" y="${H - 12}" font-size="10" text-anchor="middle" fill="var(--mut)">${k.toLocaleString()}</text>`);
    s += `<path d="${path(apiM)}" fill="none" stroke="var(--bad)" stroke-width="2"/><path d="${path(dedM)}" fill="none" stroke="var(--ok)" stroke-width="2"/><path d="${path(srvM)}" fill="none" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="5 4"/>`;
    s += `<line x1="${X(Math.min(n, maxK))}" x2="${X(Math.min(n, maxK))}" y1="${T}" y2="${H - B}" stroke="var(--yi)" stroke-width="2"/>`;
    s += `<text x="${L + 8}" y="${T + 12}" font-size="11" fill="var(--bad)">per-image API</text><text x="${L + 8}" y="${T + 26}" font-size="11" fill="var(--ok)">dedicated GPUs (always on)</text><text x="${L + 8}" y="${T + 40}" font-size="11" fill="var(--ink)">serverless GPU (est.)</text>`;
    s += `<text x="${(L + W) / 2}" y="${H - 1}" font-size="10" text-anchor="middle" fill="var(--mut)">images per day</text></svg>`;
    $("beSvg").innerHTML = s;
    let cross = null; for (let k = 50; k <= 100000; k += 50) if (dedM(k) < apiM(k)) { cross = k; break; }
    const a = apiM(n), d = dedM(n), v = srvM(n), best = Math.min(a, d, v), win = best === a ? "API" : best === d ? "dedicated" : "serverless";
    $("beOut").innerHTML =
      `<div class="${win === "API" ? "good" : ""}"><b>$${a.toLocaleString(undefined, { maximumFractionDigits: 0 })}</b><small>per month on a per-image API</small></div>` +
      `<div class="${win === "dedicated" ? "good" : ""}"><b>$${d.toLocaleString(undefined, { maximumFractionDigits: 0 })}</b><small>${gpus(n)} dedicated GPU${gpus(n) > 1 ? "s" : ""}, 24/7</small></div>` +
      `<div class="${win === "serverless" ? "good" : ""}"><b>$${v.toLocaleString(undefined, { maximumFractionDigits: 0 })}</b><small>serverless (per-second, +30% cold-start tax, illustrative)</small></div>` +
      `<div><b>${cross ? cross.toLocaleString() + "/day" : "beyond 100k/day"}</b><small>where one always-on GPU beats the API</small></div>`;
    $("beRead").innerHTML = `At ${n.toLocaleString()} images a day, the cheapest shape is <b>${win}</b>. ` +
      (n < 1000 ? "Under about 1k images a day, APIs usually win: no idle GPUs and no ops. " : "With steady load and custom weights (a DreamBooth chair, brand LoRAs), your own stack is often 5–20× cheaper per asset. ") +
      "The biggest lever isn't this chart, though: it's never rendering finals during exploration.";
  }
  ["beN", "beA", "beS", "beG", "beU"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
