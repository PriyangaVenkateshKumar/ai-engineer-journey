/* ---------- hero: chunking visualiser ---------- */
{
  const text = "Refund policy, version 3. We want every customer to be happy with their order. If an item arrives damaged, contact support within 14 days with a photo. Refunds for damaged items are paid to the original card within 5 working days of approval. Refunds for change of mind take up to 10 working days and exclude shipping. Gift cards cannot be refunded. For orders over 500 pounds a manager must approve the refund. Questions? Chat with us any time.";
  const ANSWER = "Refunds for damaged items are paid to the original card within 5 working days of approval.";
  const words = text.split(" ");
  const sents = text.match(/[^.?!]+[.?!]/g).map(s => s.trim());
  const aStart = text.split(ANSWER)[0].trim().split(" ").filter(Boolean).length, aEnd = aStart + ANSWER.split(" ").length;
  function chunks(){
    const strat = $("chStrat").value, size = +$("chSize").value;
    const ov = strat === "overlap" ? Math.min(+$("chOv").value, size - 1) : 0;
    const out = [];
    if (strat === "sent") {
      let cur = [], start = 0, pos = 0;
      for (const s of sents) {
        const n = s.split(" ").length;
        if (cur.length && cur.length + n > size) { out.push([start, start + cur.length]); start = pos; cur = []; }
        cur.push(...s.split(" ")); pos += n;
      }
      if (cur.length) out.push([start, start + cur.length]);
    } else {
      const step = size - ov;
      for (let s = 0; s < words.length; s += step) { out.push([s, Math.min(words.length, s + size)]); if (s + size >= words.length) break; }
    }
    return { out, ov };
  }
  function draw(){
    const strat = $("chStrat").value;
    $("chSizeV").textContent = $("chSize").value; $("chOvV").textContent = strat === "overlap" ? $("chOv").value : "0 (not used)";
    $("chOv").disabled = strat !== "overlap";
    const { out } = chunks();
    const owner = words.map(() => []);
    out.forEach(([a, b], ci) => { for (let i = a; i < b; i++) owner[i].push(ci); });
    $("chView").innerHTML = words.map((w, i) => {
      const o = owner[i], c = o[0] ?? 0, isA = i >= aStart && i < aEnd;
      const inner = isA ? `<b>${esc(w)}</b>` : esc(w);
      return `<span class="k${c % 4}${o.length > 1 ? " ov" : ""}">${inner}</span>`;
    }).join(" ");
    const whole = out.findIndex(([a, b]) => a <= aStart && b >= aEnd);
    $("chRead").innerHTML = `<b>${out.length}</b> chunks · ` + (whole >= 0
      ? `answer sentence is <b>whole</b> inside chunk ${whole + 1}: retrieval can find it and the LLM sees the full fact.`
      : `<span style="color:var(--bad);font-weight:700">answer sentence is split across chunks</span>: neither half says "damaged items … 5 working days" on its own, so search and the LLM may miss it.`);
  }
  for (const id of ["chStrat", "chSize", "chOv"]) $(id).addEventListener("input", draw);
  draw();
}
