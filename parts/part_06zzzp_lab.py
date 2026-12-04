# ---- the construction site (2026-12-02): the lab lives in its own private repo; a journal of builds; labelled data for a small model of its own ----
# 1. Everything under lab/ (tools, module designs, projects, skills, reports, journal, data) is copied ONCE from the memory repo to the lab repo (secret LAB_TOKEN, repo LAB_REPO). Only when the copy is complete
#    and confirmed, ST['lab_repo_on'] flips and _mem_api (part_02) sends lab/ paths to the new repo. The old copy stays 14 days as a way back, then the agent removes it by itself.
# 2. Build journal: every dry test of a module (/make) is one line in lab/journal/YYYY-MM.jsonl (what, passed/total, the first error). The coding habits are learned from it (part_06zzzo_loop).
# 3. Labelled data: every answer of the stop-intent check is kept as one line in lab/data/stop_YYYY-MM-DD.jsonl (the other side's text, the verdict, which model). It is the training set for a small model of
#    its own later (see lab_repo_seed/ in the agent repo). Private repo only. A day file stops growing at 150 KB.
LAB_MAP.update(journal="lab/journal", data="lab/data")
for _d in ("journal", "data"): os.makedirs(P(_d), exist_ok=True)
def _lgh(repo, tok, path, body=None, method=None):
    return http("https://api.github.com/repos/%s/contents/%s" % (repo, path), body, {"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json"}, method)
def _lgh_tree(repo, tok, path, depth=0):
    try: r = _lgh(repo, tok, path)
    except urllib.error.HTTPError as ex:
        if ex.code == 404: return []
        raise
    out = []
    for it in (r if isinstance(r, list) else []):
        if it.get("type") == "dir" and depth < 4: out += _lgh_tree(repo, tok, it["path"], depth + 1)
        elif it.get("type") == "file": out.append(it)
    return out
def _lgh_sha(repo, tok, path):
    try: return _lgh(repo, tok, path).get("sha")
    except urllib.error.HTTPError as ex:
        if ex.code == 404: return None
        raise
def lab_migrate():
    """Copies lab/ from the memory repo to the lab repo. 'done' flips the switch. Safe to repeat: identical files are skipped."""
    if not (LAB_TOKEN and MEM_TOKEN and LIVE) or ST.get("lab_repo_on"): return "off"
    try: _lgh(LAB_REPO, LAB_TOKEN, "")
    except Exception as ex: ST["lab_err"] = "%s %s" % (type(ex).__name__, getattr(ex, "code", "")); return "unreachable"
    try: files = _lgh_tree(MEM_REPO, MEM_TOKEN, "lab")
    except Exception as ex: ST["lab_err"] = "list " + type(ex).__name__; return "unreachable"
    n = bad = 0
    for it in files[:80]:
        try:
            r = _lgh(MEM_REPO, MEM_TOKEN, it["path"]); c = r.get("content") or ""
            if not c and it.get("size"): bad += 1; continue
            txt = base64.b64decode(c).decode("utf-8", "ignore"); sha = _lgh_sha(LAB_REPO, LAB_TOKEN, it["path"])
            if sha: same = base64.b64decode(_lgh(LAB_REPO, LAB_TOKEN, it["path"]).get("content") or "").decode("utf-8", "ignore") == txt
            else: same = False
            if not same:
                b = {"message": "copy from memory", "content": base64.b64encode(txt.encode("utf-8")).decode()}
                if sha: b["sha"] = sha
                if not (_lgh(LAB_REPO, LAB_TOKEN, it["path"], b, "PUT").get("content") or {}).get("sha"): bad += 1; continue
            n += 1
        except Exception as ex: bad += 1; ST["lab_err"] = "copy " + type(ex).__name__
    if bad or len(files) > 80: return "partial %d of %d" % (n, len(files))
    ST["lab_repo_on"] = True; ST["lab_on_day"] = today; ST.pop("lab_err", None); log("lab_repo_on", files=n); return "done %d" % n
def lab_old_clean():
    """14 days after the switch the old copy in the memory repo goes (by itself, in small steps)."""
    if not (ST.get("lab_repo_on") and LAB_TOKEN and MEM_TOKEN and LIVE) or ST.get("lab_old_done"): return "off"
    try: age = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(ST.get("lab_on_day") or today)).days
    except Exception: return "off"
    if age < 14: return "waiting"
    try: old = _lgh_tree(MEM_REPO, MEM_TOKEN, "lab"); new = _lgh_tree(LAB_REPO, LAB_TOKEN, "lab")
    except Exception: return "unreachable"
    if old and not new: return "lab repo empty: nothing removed"
    have = {it["path"]: it.get("size") for it in new}; keep = [it for it in old if have.get(it["path"]) != it.get("size")]; gone = [it for it in old if it not in keep]
    for it in gone[:60]:
        try: _lgh(MEM_REPO, MEM_TOKEN, it["path"], {"message": "lab moved to its own repo", "sha": it["sha"]}, "DELETE")
        except Exception: pass
    if keep: ST["lab_old_kept"] = [it["path"] for it in keep][:10]; log("lab_old_kept", files=len(keep))      # not confirmed in the new repo: never deleted
    if len(gone) <= 60 and not keep: ST["lab_old_done"] = today; log("lab_old_removed", files=len(gone))
    return "removed %d, kept %d" % (min(len(gone), 60), len(keep))
# ---- journal and labels ----
def journal(kind, **kw):
    f = P("journal/%s.jsonl" % today[:7])
    try:
        if os.path.exists(f) and os.path.getsize(f) > 200000: return
        open(f, "a", encoding="utf-8").write(json.dumps(dict(kw, d=today, k=kind), ensure_ascii=False) + "\n")
    except OSError: pass
_mdt_before_lab = make_dry_test
def make_dry_test(name, code, tests):
    res = _mdt_before_lab(name, code, tests)
    try: journal("make", name=name, ok=bool(res.get("loaded") and res.get("total") and res.get("passed") == res.get("total")), p=res.get("passed", 0), t=res.get("total", 0), err=("; ".join(res.get("errors", []))[:200]), n=len(code))
    except Exception: pass
    return res
_LAB_SEEN = set()
def _label_note(system, user, res):
    if system != STOP_SYS or not isinstance(res, tuple) or not res or not res[0]: return
    try: v = json.loads(re.search(r"\{.*\}", res[0], re.S).group(0)).get("stop_contact")
    except Exception: return
    if v not in (True, False): return
    h = hashlib.sha1(str(user).encode()).hexdigest()[:12]
    if h in _LAB_SEEN: return
    _LAB_SEEN.add(h); f = P("data/stop_%s.jsonl" % today)
    try:
        if os.path.exists(f) and os.path.getsize(f) > 150000: return
        open(f, "a", encoding="utf-8").write(json.dumps({"t": str(user)[:600], "y": v, "m": str(res[1] or "?").split(":")[0], "d": today}, ensure_ascii=False) + "\n")
    except OSError: pass
def lab_text():
    nj = sum(1 for f in os.listdir(P("journal")) for _ in open(P("journal/" + f), encoding="utf-8")) if os.path.isdir(P("journal")) else 0
    nd = sum(1 for f in os.listdir(P("data")) for _ in open(P("data/" + f), encoding="utf-8")) if os.path.isdir(P("data")) else 0
    st = "в своём репозитории с %s" % ST.get("lab_on_day") if ST.get("lab_repo_on") else ("токен есть, переезд: %s" % (ST.get("lab_err") or "ещё не завершён") if LAB_TOKEN else "токена LAB_TOKEN нет, всё в памяти")
    return "Стройка: %s. Журнал построек: %d строк. Данные для своей модели (стоп-проверка): %d строк. Привычек: %d, целей: %d." % (st, nj, nd, len(_skill_files()), len(ST.get("goals", [])))
@on_tick
def _lab_tick():
    h = now().strftime("%Y%m%d%H")
    if ST.get("lab_try") == h: return
    ST["lab_try"] = h
    if cx_friday_night(): return      # commandment V
    try:
        r = lab_migrate()
        if r not in ("off",): print("lab migrate:", r, flush=True)
        r = lab_old_clean()
        if r not in ("off", "waiting"): print("lab old clean:", r, flush=True)
    except Exception as ex: print("lab tick failed:", type(ex).__name__, flush=True)
def lab_command(c, raw=None): tg(lab_text())
EXT_CMDS["/lab"] = lab_command
