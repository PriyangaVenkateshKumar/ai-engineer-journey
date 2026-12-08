/* ---------- hero: the render bill ---------- */
{
  const MODELS = { sd15: [1.0, 512, "SD 1.5"], sdxl: [3.0, 1024, "SDXL"], "sd-turbo": [1.0, 512, "SD-Turbo"], "sdxl-turbo": [3.0, 512, "SDXL-Turbo"] };
  const units = (m, steps, g, side) => steps * (g > 1 ? 2 : 1) * MODELS[m][0] * (side / 512) ** 2;
  function draw() {
    const m = $("rbM").value, steps = +$("rbS").value, g = +$("rbG").value, side = +$("rbR").value, n = +$("rbN").value, price = +$("rbP").value, spu = 0.04;
    $("rbSv").textContent = steps; $("rbGv").textContent = g.toFixed(1); $("rbNv").textContent = n.toLocaleString();
    const u = units(m, steps, g, side), calls = steps * (g > 1 ? 2 : 1), secs = u * spu, monthly = n * secs / 3600 * price;
    $("rbOut").innerHTML =
      `<div><b>${calls}</b><small>UNet calls (${steps} steps × ${g > 1 ? "2 passes, CFG on" : "1 pass, CFG off"})</small></div>` +
      `<div><b>${u.toLocaleString(undefined, { maximumFractionDigits: 1 })}</b><small>cost units (× ${MODELS[m][0]} model × ${((side / 512) ** 2).toFixed(2)} area)</small></div>` +
      `<div><b>${secs.toFixed(2)} s</b><small>GPU time per image at 0.04 s per unit (illustrative)</small></div>` +
      `<div class="${monthly > 500 ? "bad" : "good"}"><b>$${monthly.toLocaleString(undefined, { maximumFractionDigits: 2 })}</b><small>per month for ${n.toLocaleString()} images at $${price}/GPU-hour</small></div>`;
    // bar chart: this setting vs the three Larkspur tiers on SD 1.5 and SDXL
    const rows = [["your setting", u, "var(--y)"], ["SD 1.5 thumbnail (12 steps)", units("sd15", 12, 7.5, 512), "var(--ok)"], ["SD 1.5 proof (25)", units("sd15", 25, 7.5, 512), "var(--ok)"], ["SDXL proof (25)", units("sdxl", 25, 7, 1024), "var(--bad)"], ["SDXL print (40)", units("sdxl", 40, 7, 1024), "var(--bad)"], ["SD-Turbo (1 step, g 0)", units("sd-turbo", 1, 0, 512), "var(--ok)"]];
    const mx = Math.max(...rows.map(r => r[1])), W = 640, H = 28 * rows.length + 10;
    let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;display:block;margin:auto" role="img" aria-label="render cost comparison">`;
    rows.forEach(([lab, v, c], i) => { const y = 6 + i * 28, w = Math.max(2, 380 * v / mx); s += `<text x="190" y="${y + 15}" font-size="12" text-anchor="end" fill="var(--ink)">${lab}</text><rect x="198" y="${y}" width="${w}" height="20" rx="3" fill="${c}" stroke="var(--ink)" stroke-width="${i ? 0 : 1.5}"/><text x="${204 + w}" y="${y + 15}" font-size="11" fill="var(--mut)">${v.toLocaleString(undefined, { maximumFractionDigits: 1 })}</text>`; });
    $("rbSvg").innerHTML = s + "</svg>";
    const tips = [];
    if (g > 1 && (m === "sd-turbo" || m === "sdxl-turbo")) tips.push("Turbo models are distilled to work with guidance 0: CFG here doubles the bill and usually makes the image worse.");
    if (side % 8) tips.push(`${side} is not a multiple of 8: the VAE can't make a latent from it.`);
    if (m === "sdxl" && side < 1024) tips.push("SDXL was trained at 1024²; much smaller sizes tend to look worse, not just cheaper.");
    if (steps > 30 && !(m.includes("turbo"))) tips.push("Past about 30 steps with DPM++ 2M Karras you pay more for a rounding-error improvement.");
    $("rbRead").innerHTML = tips.length ? tips.join(" ") : `Halve the steps and the bill halves. Turn guidance to 1 or below and it halves again (one UNet pass). Double the side and it goes up 4× (area).`;
  }
  ["rbM", "rbS", "rbG", "rbR", "rbN", "rbP"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
