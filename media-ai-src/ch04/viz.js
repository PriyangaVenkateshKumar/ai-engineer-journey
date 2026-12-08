/* ---------- hero: video token and cost calculator ---------- */
{
  const tiles = (w, h) => Math.ceil(w / 512) * Math.ceil(h / 512);
  function tileTok(w, h, detail){
    if (detail === "low") return {tok: 85, how: "flat 85 tokens: one 512 × 512 overview"};
    let s = Math.min(1, 2048 / Math.max(w, h)), a = Math.round(w * s), b = Math.round(h * s);
    const s2 = 768 / Math.min(a, b), c = Math.round(a * s2), d = Math.round(b * s2), t = tiles(c, d);
    return {tok: 85 + 170 * t, how: `${w}×${h} → ${a}×${b} → ${c}×${d} → ${Math.ceil(c / 512)}×${Math.ceil(d / 512)} = ${t} tiles → 85 + 170 × ${t}`};
  }
  function patchTok(w, h, budget, maxd){
    const P = (x, y) => Math.ceil(x / 32) * Math.ceil(y / 32);
    const sa = P(w, h) > budget ? Math.sqrt(1024 * budget / (w * h)) : 1, sd = Math.max(w, h) > maxd ? maxd / Math.max(w, h) : 1;
    const s = Math.min(1, sa, sd);
    let a = Math.floor(w * s), b = Math.floor(h * s);
    while (P(a, b) > budget) { a = Math.floor(a * 0.99); b = Math.floor(b * 0.99); }
    return {tok: P(a, b), how: `${w}×${h} → ${a}×${b} → ${Math.ceil(a / 32)}×${Math.ceil(b / 32)} = ${P(a, b).toLocaleString()} patches (${s === 1 ? "no resize" : sa <= sd ? "patch budget limits" : "max dimension limits"})`};
  }
  function draw(){
    const [w, h] = $("vcR").value.split("x").map(Number), mode = $("vcM").value;
    const mins = +$("vcD").value, fps = +$("vcF").value, price = +$("vcP").value, audio = $("vcA").checked;
    $("vcDv").textContent = mins + " min"; $("vcFv").textContent = fps + " fps";
    const r = mode === "low" ? tileTok(w, h, "low") : mode === "high" ? tileTok(w, h, "high") : mode === "phigh" ? patchTok(w, h, 2500, 2048) : patchTok(w, h, 10000, 6000);
    const frames = Math.max(1, Math.round(mins * 60 * fps));
    const img = frames * r.tok, words = audio ? Math.round(mins * 150) : 0, txt = Math.round(words * 1.3);
    const total = img + txt + 200, usd = total / 1e6 * price;
    const rawGB = mins * 60 * 30 * w * h * 3 / 1e9;
    $("vcOut").innerHTML =
      `<div><b>${rawGB.toFixed(rawGB < 10 ? 1 : 0)} GB</b><small>raw RGB at 30 fps (never sent)</small></div>` +
      `<div><b>${r.tok.toLocaleString()}</b><small>tokens per frame</small></div>` +
      `<div><b>${frames.toLocaleString()}</b><small>frames sent at ${fps} fps</small></div>` +
      `<div class="${total > 128000 ? "bad" : ""}"><b>${total.toLocaleString()}</b><small>input tokens${total > 128000 ? ": over a 128k context" : ""}</small></div>` +
      `<div><b>$${usd < 0.01 ? usd.toFixed(4) : usd.toFixed(2)}</b><small>at $${price} per million input tokens</small></div>`;
    const txtShare = total ? txt / total : 0;
    $("vcRead").innerHTML = `<b>How one frame is counted:</b> ${r.how}.<br>` +
      (audio ? `The transcript (${words.toLocaleString()} words ≈ ${txt.toLocaleString()} tokens) is ${(txtShare * 100).toFixed(1)}% of the bill but usually carries most of the meaning in talking videos. ` : "Tick the transcript: for talks and meetings it's the cheaper, richer signal. ") +
      (total > 128000 ? "This won't fit one prompt: sample sparser, chunk by shot and map-reduce, or use a native-video model." : mode !== "low" ? "Try detail low: if you don't need to read small text, it's often 10× cheaper." : "");
  }
  ["vcR", "vcM", "vcD", "vcF", "vcP", "vcA"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
