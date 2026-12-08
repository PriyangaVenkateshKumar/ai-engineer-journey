/* ---------- exercises: editor + Pyodide runner ---------- */
const store = {
  get(k){ try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v){ try { localStorage.setItem(k, v); } catch {} },
  del(k){ try { localStorage.removeItem(k); } catch {} }
};
let pyPromise = null;
function loadPy(){
  if (!pyPromise) pyPromise = new Promise((res, rej) => {
    const base = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
    const s = document.createElement("script");
    s.src = base + "pyodide.js";
    s.onload = () => loadPyodide({ indexURL: base }).then(res, rej);
    s.onerror = () => rej(new Error("Could not download Python. Run the code on your machine instead (copy it into a .py file)."));
    document.head.appendChild(s);
  }).catch(e => { pyPromise = null; throw e; });
  return pyPromise;
}
let busy = false;
async function runLab(lab){
  if (busy) return;
  const ed = lab.querySelector(".ed"), out = lab.querySelector(".out"), st = lab.querySelector(".status");
  busy = true; out.className = "out show"; out.textContent = "";
  st.textContent = pyPromise ? "running…" : "loading Python (about 10 MB, first time only)…";
  let text = "", images = [];
  let figs = lab.querySelector(".figs");
  if (!figs) { figs = document.createElement("div"); figs.className = "figs"; out.after(figs); }
  figs.innerHTML = "";
  try {
    const py = await loadPy();
    st.textContent = "running…";
    await new Promise(r => setTimeout(r, 20));
    py.setStdout({ batched: s => { text += s + "\n"; } });
    py.setStderr({ batched: s => { text += s + "\n"; } });
    let code = ed.value;
    const usesAsync = /asyncio\.run\(/.test(code);
    if (usesAsync) code = code.replace(/^asyncio\.run\(/gm, "await (");
    if (/^\s*(from|import)\s+(numpy|pandas|pydantic|matplotlib|scipy)/m.test(code)) { st.textContent = "loading libraries (first time only)…"; await py.loadPackagesFromImports(code); st.textContent = "running…"; }
    py.runPython("import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)");
    const ns = py.globals.get("dict")();
    py.runPython(`import os, sys
os.environ.setdefault("MPLBACKEND", "Agg")
if "matplotlib.pyplot" in sys.modules:
    sys.modules["matplotlib.pyplot"].close("all")
__images__ = []
def show(fig):
    import io, base64
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100)
    __images__.append(base64.b64encode(buf.getvalue()).decode())
`, { globals: ns });
    try {
      if (usesAsync) await py.runPythonAsync(code, { globals: ns }); else py.runPython(code, { globals: ns });
      out.classList.add(text.includes("✅") ? "ok" : "show");
    } catch (e) {
      const lines = String(e.message).split("\n").filter(l => !l.includes("/lib/python3") || l.includes("<exec>"));
      const tb = lines.filter(l => !/_pyodide|pyodide\/|^\s+\^+$|\.run\(globals|coroutine = eval/.test(l)).slice(-14).join("\n");
      text += "\n" + tb.replace(/File "<exec>"/g, "your code");
      out.classList.add("err");
    } finally {
      const im = ns.get("__images__");
      if (im) { images = im.toJs(); im.destroy(); }
      ns.destroy();
    }
    st.textContent = out.classList.contains("err") ? "not yet: read the last line of the error" : (text.includes("✅") ? "passed" : "ran");
  } catch (e) {
    text = e.message; st.textContent = ""; out.classList.add("err");
  }
  out.textContent = text.trim() || "(no output)";
  for (const b64 of images) { const img = new Image(); img.src = "data:image/png;base64," + b64; img.alt = "Figure drawn by your code"; figs.appendChild(img); }
  busy = false;
}
async function copyText(btn, txt){
  try { await navigator.clipboard.writeText(txt); btn.textContent = "Copied"; }
  catch { btn.textContent = "Select and copy manually"; }
  setTimeout(() => btn.textContent = btn.dataset.l, 1500);
}
for (const lab of document.querySelectorAll(".lab[data-id]")) {
  const id = lab.dataset.id, ed = lab.querySelector(".ed"), key = KEYPREFIX + id;
  const orig = ed.value;
  const saved = store.get(key); if (saved) ed.value = saved;
  const fit = () => { ed.style.height = "auto"; ed.style.height = Math.min(ed.scrollHeight + 4, 640) + "px"; };
  fit();
  ed.addEventListener("input", () => { store.set(key, ed.value); fit(); });
  ed.addEventListener("keydown", e => {
    if (e.key === "Tab" && !e.shiftKey) { e.preventDefault(); ed.setRangeText("    ", ed.selectionStart, ed.selectionEnd, "end"); store.set(key, ed.value); }
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); runLab(lab); }
  });
  lab.querySelector(".run").addEventListener("click", () => runLab(lab));
  lab.querySelector(".reset").addEventListener("click", () => { ed.value = orig; store.del(key); fit(); lab.querySelector(".out").className = "out"; lab.querySelector(".status").textContent = ""; });
  const cb = lab.querySelector(".copy"); cb.addEventListener("click", () => copyText(cb, ed.value));
  const sb = lab.querySelector(".copysol"); sb.addEventListener("click", () => copyText(sb, lab.querySelector(".sol code").textContent));
}
