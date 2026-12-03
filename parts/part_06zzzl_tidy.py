# ---- silent tidiness (2026-11-30): the owner never cleans anything by hand and is not asked about leftovers ----
# 1) a tool or module design that waited 14 days without an answer expires by itself (files leave the pending folders; lab_sync archives them in lab/rejected/,
#    the 14-day bin empties for good). It counts as "not now", not as an owner decision, and is not proposed again.
# 2) lab folders of the old layout (tools, adapters, architecture, modules) are archived once into lab/rejected/ and removed.
# 3) module designs are no longer proposed (they only produced questions); /cfg propose_modules 1 brings them back.
CFG_DEFAULT.update(pending_days=14, propose_modules=0)
_LEGACY_LAB = ("lab/tools", "lab/adapters", "lab/architecture", "lab/modules")
def pend_expire():
    seen = ST.setdefault("pend_seen", {}); rj = ST.setdefault("rejected", {}); pd = ST.setdefault("pend_day", {}); cur = _pending_now(); n = 0
    for k in list(pd):
        if k not in cur: pd.pop(k)
    for k, v in cur.items():
        pd.setdefault(k, today)
        try: old = (now().date() - datetime.date.fromisoformat(pd[k])).days >= cfg("pending_days")
        except Exception: old = False
        if not old: continue
        for p in (P("tools_pending/%s.json" % k), P("tools_pending/%s.py" % k), P("modules_pending/%s.md" % k)):
            try: os.remove(p)
            except OSError: pass
        rj[k] = {"desc": v[1][:200], "day": today}; seen.pop(k, None); pd.pop(k, None); drop_asks_for(v[0], k); log("pending_expired", name=k); n += 1
    if len(rj) > 80:
        for k in sorted(rj, key=lambda k: rj[k]["day"])[:len(rj) - 80]: rj.pop(k)
    return n
def legacy_lab_purge():
    if not LAB_OK[0] or ST.get("legacy_lab_day") == today: return 0
    ST["legacy_lab_day"] = today; n = 0
    for d in _LEGACY_LAB:
        for it in (_lab_list(d) or []):
            if it.get("type") != "file": continue
            if it["name"] != "README.md":
                t, _ = mem_get(d + "/" + it["name"])
                if not t or not _put("lab/rejected/%s__legacy_%s_%s" % (today, d.split("/")[-1], it["name"]), t, "archive legacy"): continue
            if mem_del(d + "/" + it["name"], it["sha"]): n += 1
    return n
def proj_wait_expire():
    """A project (scout, radar...) waiting for the owner's decision for 3 days is stopped quietly: no question stays open. (Finished modules have their own watch.)"""
    n = 0
    for q in proj_all():
        if q.get("status") != "waiting_owner" or q.get("kind") == "make": continue
        d = q.setdefault("data", {}); ad = d.setdefault("asked_day", today)
        try: age = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(ad)).days
        except Exception: age = 0
        if age >= 3: q["status"] = "failed"; q["trail"].append("%s no answer in 3 days: stopped" % today); log("project_expired", id=q["id"]); n += 1
        proj_save(q)
    return n
@on_tick
def _tidy_tick():
    if ST.get("tidy_day") == today: return
    ST["tidy_day"] = today
    try: pend_expire()
    except Exception as ex: print("pend_expire failed:", type(ex).__name__, flush=True)
    try: proj_wait_expire()
    except Exception as ex: print("proj_wait_expire failed:", type(ex).__name__, flush=True)
    try:
        if legacy_lab_purge(): print("legacy lab purged", flush=True)
    except Exception as ex: print("legacy purge failed:", type(ex).__name__, flush=True)
_cm_tidy_raw = create_module
def create_module():
    # the chain must always continue: project ticks and every on_tick hook run from inside create_module. Only the module NEEDS are dropped, so nothing gets proposed.
    if not cfg("propose_modules"): ST["needs_today"] = [n for n in ST.get("needs_today", []) if n.get("kind") != "module"]
    return _cm_tidy_raw()
