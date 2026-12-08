/* ---------- hero: voice-agent latency waterfall ---------- */
{
  function draw(){
    const ep = +$("lwE").value, llm = +$("lwL").value, stream = $("lwS").checked, nat = $("lwN").checked;
    $("lwEv").textContent = ep + " ms"; $("lwLv").textContent = llm + " ms";
    let rows;
    if (nat) {
      rows = [["endpointing (VAD)", 0, ep, "var(--y)"], ["audio-native model: first audio out", ep, 320, "#9333ea"]];
    } else {
      const asrFirst = 150, asrFull = 400, llmFull = 2200, ttsFirst = 120, ttsFull = 900;
      if (stream) rows = [["endpointing (VAD)", 0, ep, "var(--y)"], ["ASR final transcript", ep, asrFirst, "var(--blue)"],
                          ["LLM first sentence", ep + asrFirst, llm, "var(--ok)"], ["TTS first audio", ep + asrFirst + llm, ttsFirst, "var(--bad)"]];
      else rows = [["endpointing (VAD)", 0, ep, "var(--y)"], ["ASR whole utterance", ep, asrFull, "var(--blue)"],
                   ["LLM whole reply", ep + asrFull, llmFull + (llm - 350), "var(--ok)"], ["TTS whole reply", ep + asrFull + llmFull + (llm - 350), ttsFull, "var(--bad)"]];
    }
    const end = rows[rows.length - 1][1] + rows[rows.length - 1][2];
    const W = 640, H = 46 + rows.length * 34, L = 200, max = Math.max(1600, end * 1.05);
    const X = ms => L + ms / max * (W - L - 14);
    let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;display:block;margin:auto" role="img" aria-label="latency waterfall">`;
    for (let t = 0; t <= max; t += max > 4000 ? 1000 : 400) s += `<line x1="${X(t)}" x2="${X(t)}" y1="14" y2="${H - 18}" stroke="var(--line)"/><text x="${X(t)}" y="${H - 4}" font-size="10" text-anchor="middle" fill="var(--mut)">${t} ms</text>`;
    s += `<line x1="${X(800)}" x2="${X(800)}" y1="8" y2="${H - 18}" stroke="var(--ink)" stroke-width="2" stroke-dasharray="5 3"/><text x="${X(800) + 4}" y="12" font-size="11" fill="var(--ink)">800 ms: people notice</text>`;
    rows.forEach(([n, a, d, c], i) => {
      const y = 22 + i * 34;
      s += `<text x="${L - 8}" y="${y + 15}" font-size="12" text-anchor="end" fill="var(--ink)">${n}</text>`;
      s += `<rect x="${X(a)}" y="${y}" width="${Math.max(2, X(a + d) - X(a))}" height="22" rx="4" fill="${c}" opacity=".85"/>`;
      s += `<text x="${X(a + d) + 4}" y="${y + 15}" font-size="11" fill="var(--mut)">${d} ms</text>`;
    });
    s += "</svg>";
    $("lwSvg").innerHTML = s;
    const v = end <= 500 ? "natural" : end <= 800 ? "ok" : end <= 1500 ? "laggy" : "broken";
    $("lwOut").innerHTML = `<div class="${end <= 800 ? "good" : "bad"}"><b>${end.toLocaleString()} ms</b><small>time to first sound after the user stops</small></div>` +
      `<div><b>${v}</b><small>how it feels</small></div>` +
      `<div><b>${Math.round(ep / end * 100)}%</b><small>of the wait is just deciding the user stopped</small></div>`;
    $("lwRead").innerHTML = nat
      ? "<b>Audio-native.</b> One model hears audio and speaks back: no ASR or TTS hand-offs, and it can hear tone. You lose per-stage logs and the ability to swap one part."
      : stream
      ? `<b>Streamed and overlapped.</b> Each stage starts on the previous one's first output. The LLM's time to the first sentence${llm > 500 ? " is now the biggest slice: try a smaller model or a shorter prompt" : " is small"}; endpointing at ${ep} ms ${ep > 400 ? "is the next thing to trim, but go too low and you interrupt people mid-thought" : "is tight: check you aren't cutting people off during pauses"}.`
      : "<b>Sequential.</b> Every stage waits for the previous one to finish completely. Same models, same speeds, but the user waits for the entire reply to be written and synthesised before hearing a word. Tick streaming.";
  }
  ["lwE", "lwL", "lwS", "lwN"].forEach(k => $(k).addEventListener("input", draw));
  draw();
}
