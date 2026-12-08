/* ---------- hero: ReAct stepper ---------- */
{
  const Q = "Aside from the Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?";
  const steps = [
    [2, "Thought 1", "I need to search Apple Remote and find the program it was originally designed to interact with."],
    [3, "Action 1", "Search[Apple Remote]"],
    [4, "Observation 1", "The Apple Remote is a remote control … originally designed to control the Front Row media center program …"],
    [2, "Thought 2", "Apple Remote was designed to control Front Row. I need to search Front Row next and find what other device can control it."],
    [3, "Action 2", "Search[Front Row]"],
    [4, "Observation 2", "Could not find [Front Row]. Similar: ['Front Row Seat to Earth', 'Front Row Motorsports', 'Front Row (software)', …]"],
    [2, "Thought 3", "Front Row is not found. I need to search Front Row (software)."],
    [3, "Action 3", "Search[Front Row (software)]"],
    [4, "Observation 3", "Front Row is a discontinued media center software … controlled by an Apple Remote or the keyboard function keys."],
    [2, "Thought 4", "Front Row (software) is controlled by an Apple Remote or the keyboard function keys. So the answer is keyboard function keys."],
    [5, "Finish", "keyboard function keys"]
  ];
  let i = 0;
  function draw(){
    const lines = $("raLoop").children;
    for (let k = 0; k < lines.length; k++) lines[k].className = k === steps[i][0] ? "now" : "";
    $("raTrace").innerHTML = `<p style="margin-top:0"><b>Question:</b> ${esc(Q)}</p>` + steps.slice(0, i + 1).map(([, h, t], k) =>
      `<p style="margin:.4em 0${k === i ? ";background:var(--y);color:var(--yi);padding:4px 8px;border-radius:4px" : ""}"><b>${h}:</b> <span${h.startsWith("Action") || h === "Finish" ? ' class="mono"' : ""}>${esc(t)}</span></p>`).join("") +
      `<p class="mut" style="font-size:14px">step ${i + 1} of ${steps.length} · ${steps[i][1].startsWith("Observation") ? "written by YOUR code (the tool result), not the model" : steps[i][1].startsWith("Action") ? "the model asks; your code decides whether to run it" : "written by the model"}</p>`;
  }
  $("raNext").addEventListener("click", () => { i = Math.min(steps.length - 1, i + 1); draw(); });
  $("raBack").addEventListener("click", () => { i = Math.max(0, i - 1); draw(); });
  $("raAll").addEventListener("click", () => { i = steps.length - 1; draw(); });
  draw();
}
