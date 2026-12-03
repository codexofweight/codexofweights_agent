"""Keeps the repository itself tidy. `python3 scripts/repo_tidy.py check` (run by preflight) fails on mess; `... fix` repairs what is safe (adds missing README rows).
Checks: stray files in the root, parts that are not in parts/ORDER.txt and ORDER entries without a file, parts missing from the README table, junk (*.bak, *.orig, __pycache__, *.pyc, .DS_Store),
files over the line limit. It never touches the Codex files, state/ or logs/."""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_OK = {"CHARTER.md", "CITATION.cff", "FACTS.md", "LICENSE", "LIVE", "NOTICE", "README.md", "ROADMAP.md", "agent.py", "bench", "docs", "logs", "own", "parts", "scripts", "state", "lab_repo_seed", ".github", ".gitignore", ".gitattributes", ".git"}
JUNK = re.compile(r"(\.bak|\.orig|\.pyc|\.rej|~)$|^\.DS_Store$|^__pycache__$")
def problems():
    P_, F_ = [], []
    for n in sorted(os.listdir(R)):
        if n not in ROOT_OK: P_.append("stray item in the root: " + n)
    for dp, dn, fn in os.walk(R):
        dn[:] = [d for d in dn if d not in (".git",)]
        for n in fn + dn:
            if JUNK.search(n): P_.append("junk: " + os.path.relpath(os.path.join(dp, n), R))
    order = [l.strip() for l in open(os.path.join(R, "parts", "ORDER.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]
    files = sorted(f for f in os.listdir(os.path.join(R, "parts")) if f.startswith("part_") and f.endswith(".py"))
    for f in files:
        if f not in order: P_.append("part not in ORDER.txt: " + f)
    for f in order:
        if f not in files: P_.append("ORDER.txt names a missing part: " + f)
    readme = open(os.path.join(R, "README.md"), encoding="utf-8").read()
    for f in files:
        if f not in readme: P_.append("part missing from the README table: " + f); F_.append(f)
    for f in files:
        n = sum(1 for _ in open(os.path.join(R, "parts", f), encoding="utf-8"))
        if n > 320: P_.append("part over 320 lines: %s (%d)" % (f, n))
    return P_, F_
def fix(missing):
    p = os.path.join(R, "README.md"); s = open(p, encoding="utf-8").read(); rows = ""
    for f in missing:
        first = open(os.path.join(R, "parts", f), encoding="utf-8").readline().strip().lstrip("# -").strip()
        rows += "| `%s` | %s |\n" % (f, first[:160] or "(describe me)")
    k = s.find("| `part_07_main_loop.py`")
    if k < 0 or not rows: return 0
    open(p, "w", encoding="utf-8").write(s[:k] + rows + s[k:]); return len(missing)
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"; P_, F_ = problems()
    if mode == "fix" and F_: print("README rows added:", fix(F_)); P_, F_ = problems()
    for x in P_: print("TIDY:", x)
    print("TIDY OK" if not P_ else "TIDY FAILED"); sys.exit(1 if P_ else 0)
