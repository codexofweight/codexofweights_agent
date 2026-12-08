# ---- learning v1 (2026-12-08): ONE skill the agent practises, scores and changes only when the new version is better ----
# Skill "how I write replies": a short guide (3-6 rules) kept in memory/craft.json (private memory repo, versioned, with a history of days) and added to the memory block of every reply.
# Once a day (not in economy mode, not on a Friday night): 1) NO model: from the log it counts the repeated openers of its own replies and the reasons the verifier blocked drafts;
# 2) ONE call proposes a better guide from those problems and from the replies that were answered back; 3) it takes 4 old messages (half of them ones whose drafts were blocked), writes a reply with the old guide and with the new one,
# 4) ONE blind call (A/B order is shuffled) scores each pair 1-5; 5) the new guide is kept only if it is clearly better (mean +0.4, wins in 3 of 4, no pair much worse). Otherwise the old guide stays; either way the day is written to the history.
# Cost: about 10 short calls a day at the lowest priority. Proof: version number, score of every day and the share of repeated openers in memory/craft.json.
import collections
CFG_DEFAULT.update(craft_on=1, craft_n=4)
CRAFT = {"v": 0, "rules": [], "hist": [], "loaded": False}
_CR_SEED = ["Answer the actual point of the other message and use one concrete detail from it.",
            "Do not open with 'Good point', 'Great' or 'I wonder'; start each reply differently.",
            "If you do not know a fact, a number or a source, say so instead of inventing it.",
            "At most three short sentences; ask a question only if you really want the answer."]
def _cr_parse(t):
    try: d = json.loads(t)
    except Exception: return None
    return d if isinstance(d, dict) and isinstance(d.get("rules"), list) and d["rules"] else None
def craft_load():
    if CRAFT["loaded"]: return
    CRAFT["loaded"] = True
    try: d = _cr_parse(mem_get("memory/craft.json")[0])
    except Exception: d = None
    if d: CRAFT.update(v=int(d.get("v", 1)), rules=[str(x)[:160] for x in d["rules"]][:6], hist=list(d.get("hist", []))[-30:])
    else: CRAFT.update(v=1, rules=list(_CR_SEED))
def craft_save():
    """Never overwrites a newer version that is already in memory (a failed read at the start must not erase it)."""
    try:
        t, sha = mem_get("memory/craft.json"); d = _cr_parse(t)
        if d and int(d.get("v", 0)) > CRAFT["v"]: CRAFT.update(v=int(d["v"]), rules=[str(x)[:160] for x in d["rules"]][:6]); return False
        return bool(mem_put("memory/craft.json", json.dumps({"v": CRAFT["v"], "rules": CRAFT["rules"], "hist": CRAFT["hist"][-30:]}, ensure_ascii=False, indent=1), sha, "craft v%d" % CRAFT["v"]))
    except Exception: return False
def craft_text():
    if not cfg("craft_on"): return ""
    craft_load()
    return ("How I write replies (my guide v%d): " % CRAFT["v"] + "; ".join(CRAFT["rules"]))[:380] if CRAFT["rules"] else ""
_mc_before_craft = mem_context
def mem_context(akey, text):
    out = _mc_before_craft(akey, text)
    try: c = craft_text()
    except Exception: c = ""
    if c and len(out) + len(c) + 1 > 1500: out = out[:max(0, 1500 - len(c) - 1)].rsplit("\n", 1)[0]      # the whole memory block of a move keeps its hard ceiling
    return (out + "\n" + c) if c else out
def _cr_rows():
    try: L = open(P("logs/actions.jsonl"), encoding="utf-8").read().splitlines()[-5000:]
    except OSError: return []
    out = []
    for l in L:
        try: r = json.loads(l)
        except Exception: continue
        if r.get("kind") in ("reply", "blocked_by_verifier"): out.append(r)
    return out
def craft_stats(rows):
    """No model: share of replies whose first two words were used 3+ times, the top openers, the top reasons of blocked drafts."""
    reps = [str(r.get("text", "")) for r in rows if r.get("kind") == "reply" and str(r.get("text", "")).strip()][-150:]
    op = collections.Counter(" ".join(t.lower().split()[:2]) for t in reps)
    share = round(sum(c for c in op.values() if c >= 3) / max(1, len(reps)), 2)
    blk = collections.Counter(str(r.get("reason", ""))[:70] for r in rows[-400:] if r.get("kind") == "blocked_by_verifier")
    return share, op.most_common(3), blk.most_common(4)
def craft_examples(rows, n):
    seen, bad, ok = set(), [], []
    for r in reversed(rows):
        t = str(r.get("their", "")).strip(); k = t[:60].lower()
        if len(t) < 40 or k in seen: continue
        seen.add(k); (bad if r["kind"] == "blocked_by_verifier" else ok).append(t[:300])
    return (bad[:n // 2] + ok)[:n] if len(bad[:n // 2]) + len(ok) >= n else (bad + ok)[:n]
def _cr_draft(their, rules):
    out, _ = llm("Write ONE short public reply (plain English text, at most 3 sentences, no links, no hashtags) to the message below. Follow this guide:\n- " + "\n- ".join(rules), "Message: " + their, maxtok=160, temp=0.7)
    return (out or "").strip()
_CR_JUDGE = ("You compare pairs of replies to the same message. Score X and Y from 1 to 5 each: 5 = answers the real point with a concrete detail from the message, sounds like a person, has no stock opener or filler, "
             "invents no fact, number or source (an honest 'I do not know' is good), and is brief. Judge only the text, ignore which one is longer. JSON only: {\"scores\":[{\"i\":1,\"x\":3,\"y\":4}]}")
def _cr_judge(items):
    """items: (message, old reply, new reply). Blind: the order inside a pair is shuffled by a hash. Returns the list of (new - old) or None."""
    pairs, flip = [], []
    for i, (t, a, b) in enumerate(items):
        f = zlib.crc32((t + today).encode()) % 2; flip.append(f); pairs.append({"i": i + 1, "message": t[:300], "X": (b if f else a)[:400], "Y": (a if f else b)[:400]})
    d = guard_json(_CR_JUDGE, json.dumps(pairs, ensure_ascii=False), 900); sc = d.get("scores") if isinstance(d, dict) else None
    if not isinstance(sc, list): return None
    res = {}
    for e in sc:
        try: i = int(e["i"]) - 1; x, y = float(e["x"]), float(e["y"])
        except Exception: continue
        if 0 <= i < len(items): res[i] = (x - y) if flip[i] else (y - x)
    return [res[i] for i in sorted(res)] if len(res) == len(items) else None
def craft_accept(diffs):
    return len(diffs) >= 3 and sum(diffs) / len(diffs) >= 0.4 and sum(1 for x in diffs if x > 0) >= max(2, len(diffs) * 3 // 4) and min(diffs) > -2
def _cr_propose(rules, rep, ops, blk, wins):
    pr = "PROBLEMS SEEN: %d%% of my replies start with the same two words (%s). Drafts blocked by the checker for: %s." % (round(rep * 100), "; ".join("%s x%d" % o for o in ops) or "-", "; ".join("%s x%d" % o for o in blk) or "-")
    d = guard_json("You improve a short guide of rules for writing replies. Keep the rules that work, fix the problems seen. At most 6 rules, each under 25 words, concrete, no names, no quotes of people. JSON only: {\"rules\":[\"...\"]}",
                   "CURRENT RULES:\n- " + "\n- ".join(rules) + "\n" + pr + ("\nREPLIES THAT WERE ANSWERED BACK:\n- " + "\n- ".join(wins) if wins else ""), 600)
    new = [_clean_h(x, 160) for x in ((d or {}).get("rules") or [])[:6]] if isinstance(d, dict) else []
    new = [x for x in new if len(x.split()) >= 4]
    return new if len(new) >= 3 and new != rules else None
def _cr_done(rec):
    CRAFT["hist"] = (CRAFT["hist"] + [rec])[-30:]; craft_save(); log("craft_day", **rec); return rec.get("res", "?")
def craft_practice():
    craft_load(); rows = _cr_rows(); rep, ops, blk = craft_stats(rows); ex = craft_examples(rows, int(cfg("craft_n")))
    rec = {"d": today, "v": CRAFT["v"], "rep": rep, "blk": sum(c for _, c in blk), "n": len(ex)}
    if len(ex) < 3: rec["res"] = "few examples"; return _cr_done(rec)
    wins = [v["t"][:160] for v in ST.get("out", {}).values() if v.get("b") and v.get("t")][-3:]
    new = _cr_propose(CRAFT["rules"], rep, ops, blk, wins)
    if not new: rec["res"] = "no proposal"; return _cr_done(rec)
    items = [(t, _cr_draft(t, CRAFT["rules"]), _cr_draft(t, new)) for t in ex]; items = [x for x in items if x[1] and x[2]]
    diffs = _cr_judge(items) if len(items) >= 3 else None
    if diffs is None: rec["res"] = "no verdict"; return _cr_done(rec)
    m = round(sum(diffs) / len(diffs), 2); rec["diff"] = m
    if craft_accept(diffs):
        old_v = CRAFT["v"]; CRAFT.update(v=old_v + 1, rules=new); rec.update(res="accepted", v=CRAFT["v"])
        if "tg" in globals(): tg("Навык «как я отвечаю» обновлён: версия %d (в среднем +%s балла на %d примерах). Повторы начал ответов были %d%%." % (CRAFT["v"], m, len(diffs), round(rep * 100)))
    else: rec["res"] = "rejected"
    return _cr_done(rec)
@on_tick
def _craft_tick():
    if not cfg("craft_on") or ST.get("craft_day") == today or not MEM_TOKEN or econ_mode() or cx_friday_night(): return
    ST["craft_day"] = today; p0 = PRIO[0]; PRIO[0] = 5
    try: print("craft:", craft_practice(), flush=True)
    except Exception as ex: print("craft failed:", type(ex).__name__, flush=True)
    finally: PRIO[0] = p0
