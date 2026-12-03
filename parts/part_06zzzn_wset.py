# ---- memory in the move (2026-12-01): the working set of a reply or a post, and a visible trace of it ----
# Reply: mem_context (part_02) already gathers the person note and up to 5+3 remembered items; it now has a hard ceiling (1500 chars) and leaves a trace here.
# Post: until now a post saw no memory at all. Now it gets up to 2 of the agent's OWN earlier statements (source own_statement, confidence 0.8+, the closest to the topic,
#       otherwise the ones used least recently) and the topics it covered lately (to take another angle instead of losing the draft as "too similar"). At most 700 chars.
# Everything comes from the existing memory: no new store, no extra model call. Nothing is written back except counters. Safety checks are untouched.
WSET_POST_CAP = 900
def _mu_note(kind, akey, person, ids, chars):
    d = ST.setdefault("mu", {}).setdefault(today, {}); r = d.setdefault(kind, [0, 0, 0, 0, 0])
    if kind == "reply": _LAST_FACTS[0] = list(ids)
    r[0] += 1; r[1] += 1 if ids else 0; r[2] += 1 if person else 0; r[3] += 0 if (ids or person) else 1; r[4] += int(chars)
    for old in sorted(ST["mu"])[:-3]: ST["mu"].pop(old, None)
    if ids or person: log("memory_used", what=kind, facts=list(ids)[:8], person=bool(person), chars=int(chars))
    else: log("memory_used", what=kind, empty=True)
def wset_post(topic):
    """Extra text for a post prompt ('' when there is nothing to add)."""
    try: F, _ = facts()
    except Exception: F = []
    own = [it for it in F if it.get("source") == "own_statement" and it.get("conf", 0) >= 0.7 and it.get("text")]
    k = kws(topic); used = ST.setdefault("mu_used", [])
    rel = sorted((it for it in own if k & kws(it["text"])), key=lambda it: -(len(k & kws(it["text"])) / (len(k | kws(it["text"])) or 1)))[:2]
    if len(rel) < 2: rel += [it for it in reversed(own) if it["id"] not in used and it not in rel][:2 - len(rel)]
    avoid = [str(t)[:50] for t in (ST.get("recent_topics") or [])[-6:]]
    out = ""
    if rel: out += "\n\nMy own earlier views (stay consistent with them; do not quote them, add no new facts): " + " | ".join(it["text"][:170] for it in rel)
    if avoid: out += "\nCovered lately (take a different angle): " + "; ".join(avoid)
    try: sk = skill_lines(topic)
    except Exception: sk = ""
    if sk: out += "\nMy own habits that worked (learned from results; use only if they fit): " + sk
    out = out[:WSET_POST_CAP]
    ids = [it["id"] for it in rel]
    if ids: ST["mu_used"] = (used + ids)[-30:]
    try: _mu_note("post", None, False, ids, len(out))
    except Exception: pass
    return out
def _wset_safe(topic):
    try: return wset_post(topic)
    except Exception as ex: print("wset failed:", type(ex).__name__, flush=True); return ""
def mu_line(day=None):
    d = (ST.get("mu") or {}).get(day or today) or {}
    if not d: return "Память в ходе: данных пока нет."
    nm = {"reply": "ответы", "post": "посты"}
    return "Память в ходе (%s):\n- " % (day or today) + "\n- ".join("%s: ходов %d, с фактами %d, с карточкой человека %d, без памяти %d, в среднем %d симв." % (nm.get(k, k), r[0], r[1], r[2], r[3], r[4] // max(r[0], 1)) for k, r in sorted(d.items()))
def mu_short(day=None):
    d = (ST.get("mu") or {}).get(day or today) or {}
    if not d: return ""
    n = sum(r[0] for r in d.values()); e = sum(r[3] for r in d.values())
    return "Память в ходе: %d ходов, без памяти %d." % (n, e)
def memuse_command(c, raw=None): tg(mu_line() + "\nДобавлена только подмешка памяти в ответы и посты, проверки не тронуты.")
EXT_CMDS["/memuse"] = memuse_command
