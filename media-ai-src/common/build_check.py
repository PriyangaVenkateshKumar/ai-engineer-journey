"""Parse exercise files and run each SOLUTION+TESTS (must pass) and STARTER+TESTS (must fail)."""
import re, sys, pathlib, subprocess, tempfile

def parse(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    exs = []
    for block in re.split(r"^### EX ", text, flags=re.M)[1:]:
        head, rest = block.split("\n", 1)
        eid, level, title, mins = [x.strip() for x in head.split("|")]
        parts = dict(re.findall(r"^### (PROMPT|STARTER|SOLUTION|TESTS)\n(.*?)(?=^### |\Z)", rest, flags=re.S | re.M))
        exs.append(dict(id=eid, level=level, title=title, mins=mins, **{k.lower(): v.rstrip() + "\n" for k, v in parts.items()}))
    return exs

def run(code):
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "x.py"
        f.write_text(code, encoding="utf-8")
        r = subprocess.run([sys.executable, str(f)], capture_output=True, text=True, timeout=120, cwd=d)
        return r.returncode, r.stdout + r.stderr

if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        for e in parse(p):
            rc, out = run(e["solution"] + "\n" + e["tests"])
            rc2, _ = run(e["starter"] + "\n" + e["tests"])
            ok = rc == 0 and rc2 != 0
            bad += not ok
            print(("OK  " if ok else "FAIL"), e["id"], "" if rc == 0 else out[-800:], "" if rc2 != 0 else "(starter passes tests!)")
    print("failures:", bad)
