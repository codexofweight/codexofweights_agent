# ---- the closed loop, part two (2026-12-02): result of every move -> what worked -> habits -> used in the next move; the body map; the world map ----
# 1. Results: for every reply or comment that was sent, the agent notes whether the other side answered back (inbox in the same thread). Counters per platform and day; the memory items that were in a
#    move that got an answer back earn a small bonus in the next recall. Only counters and a short excerpt of the agent's OWN text (private state: keys out, fb).
# 2. Habits (skills): once a week ONE model call looks at moves that got an answer back against those that did not (and, for code, at the build journal) and writes at most 2 short habits and 2 goals.
#    Nothing is written without data (at least 3 winners and 8 moves). At most 8 habits per source; general habits are offered in unfamiliar topics. They enter the working set of replies, posts and builds.
# 3. Body map (/anatomy, also at the end of /map): organs with real numbers and warnings; an organ that stopped is reported once a day. 4. World map (/world): platforms by results; a silent non-main platform pauses itself.
# 5. Comments: a digest of the Protocols (the rules only, 60% of the text) for comment drafts; no model call for very short posts. Replies to people, the checks and posts keep the full text.
import zlib
CFG_DEFAULT.update(comment_digest=1, comment_min_chars=60, loop_on=1, auto_pause=1)
_LAST_FACTS, _LAST_OUT = [[]], [""]
_MAIN_PLATFORMS = ("moltbook", "bluesky")
def _plat(thread): return (str(thread).split(":")[0] or "?")[:20]
def _oc(plat):
    c = ST.setdefault("oc", {}); d = c.setdefault(today, {})
    for old in sorted(c)[:-8]: c.pop(old, None)
    return d.setdefault(plat, [0, 0, 0])          # sent, came back, written to us first
def oc_begin(thread, mode):
    if not cfg("loop_on") or mode != "reply": return
    r = _oc(_plat(thread)); r[2] += 1; o = ST.setdefault("out", {}).get(thread)
    if not o: ST["oc_miss"] = ST.get("oc_miss", 0) + 1; ST["oc_miss_day"] = today
    if o and not o.get("b"):
        o["b"] = 1; r[1] += 1; fb = ST.setdefault("fb", {})
        for f in o.get("f", []): fb[f] = fb.get(f, 0) + 1
        if len(fb) > 200:
            for k in sorted(fb, key=lambda k: fb[k])[:len(fb) - 150]: fb.pop(k)
def oc_end(thread, mode, before):
    if not cfg("loop_on") or ST.get("replies_today", 0) <= before: return
    _oc(_plat(thread))[0] += 1; o = ST.setdefault("out", {}); o[thread] = {"d": today, "k": mode[:1], "f": list(_LAST_FACTS[0])[:8], "t": str(_LAST_OUT[0])[:120]}
    if len(o) > 150:
        for k in sorted(o, key=lambda k: o[k]["d"])[:len(o) - 120]: o.pop(k)
@on_log
def _loop_log(kind, kw):
    if kind == "reply": _LAST_OUT[0] = kw.get("text", "")
    elif kind == "post" and cfg("loop_on"):
        for pl, v in (kw.get("results") or {}).items():
            if v == "sent": _oc(pl)[0] += 1
# ---- comments: digest of the Protocols, saved CHARTER restored after the move ----
def prot_digest():
    out, sec = [], ""
    for l in PROT.splitlines():
        s = l.strip()
        if s.startswith("###"): sec = s
        if s.startswith(("## ", "###", "*Version", "**How to read", "- Rule:")) or re.match(r"\*\*\d+\. Protocol", s) or "How to use" in sec: out.append(l)
    return "\n".join(out)
def comment_digest_on(mode):
    global CHARTER
    if mode != "comment" or not cfg("comment_digest") or PROT not in CHARTER: return None
    old = CHARTER; CHARTER = CHARTER.replace(PROT, prot_digest()); return old
def comment_digest_off(old):
    global CHARTER
    if old is not None: CHARTER = old
# ---- habits ----
_HAB = re.compile(r"[^\w\s,.;:'()\-]", re.U)
def _clean_h(x, n): return _HAB.sub("", str(x or "")).strip()[:n]
def _skill_files():
    try: return sorted(f for f in os.listdir(P("skills")) if f.startswith("auto_"))
    except OSError: return []
def _skill_read(f):
    try: L = open(P("skills/" + f), encoding="utf-8").read().splitlines()
    except Exception: return None
    d = {l.split(":", 1)[0].strip(): l.split(":", 1)[1].strip() for l in L if ":" in l}
    return d if d.get("when") and d.get("do") else None
def skill_lines(text, n=2, cap=300, src=None):
    k = kws(text); sk = []
    for f in _skill_files():
        d = _skill_read(f)
        if d and (src is None or d.get("src", "").startswith(src)): sk.append((len(k & kws(d["when"] + " " + d.get("tags", ""))), d))
    if not sk: return ""
    pick = [x for x in sorted(sk, key=lambda x: -x[0]) if x[0] > 0][:n]
    gen = [x for x in sk if "general" in x[1].get("tags", "") and not any(x is y for y in pick)]
    if len(pick) < n and gen:      # an unfamiliar topic: general habits, a different one each day
        r = zlib.crc32(today.encode()) % len(gen); pick += (gen[r:] + gen[:r])[:n - len(pick)]
    return "; ".join("when %s: %s" % (d["when"][:90], d["do"][:130]) for _, d in pick[:n])[:cap]
def code_habits():
    try: sk = skill_lines("python module tests", 2, 300, "code")
    except Exception: sk = ""
    return ("\nHabits from my own earlier builds (follow if they fit): " + sk) if sk else ""
def _skill_save(h, src):
    when, do = _clean_h(h.get("when"), 100), _clean_h(h.get("do"), 160)
    if len(when.split()) < 2 or len(do.split()) < 3: return False
    tags = "general" if h.get("general") else _clean_h(h.get("tags"), 60)
    name = "auto_%s_%s.md" % (src, hashlib.sha1((when + do).encode()).hexdigest()[:6]); os.makedirs(P("skills"), exist_ok=True)
    open(P("skills/" + name), "w", encoding="utf-8").write("when: %s\ndo: %s\ntags: %s\nsrc: %s %s\n" % (when, do, tags, src, today))
    mine = [f for f in _skill_files() if (_skill_read(f) or {}).get("src", "").startswith(src)]
    for f in sorted(mine, key=lambda f: (_skill_read(f) or {}).get("src", ""))[:max(0, len(mine) - 8)]:
        try: os.remove(P("skills/" + f))
        except OSError: pass
    return True
def _ask_habits(system, user):
    PRIO[0] = 5; out, _ = llm_role("research", system + ' JSON only: {"habits":[{"when":"<situation, max 12 words>","do":"<what to do, max 20 words>","general":true|false,"tags":"<3 keywords>"}],"goals":["<max 15 words>"]}. No names, no quotes of people. If the examples show nothing clear, return empty lists.', user, maxtok=500, temp=0.3)
    try: return json.loads(re.search(r"\{.*\}", out or "", re.S).group(0))
    except Exception: return None
def loop_distill():
    """Social habits from results. Returns a short status text."""
    pool = ST.get("out", {}); win = [v for v in pool.values() if v.get("b") and v.get("t")]; lose = [v for v in pool.values() if not v.get("b") and v.get("t") and v["d"] < today]
    if len(win) < 3 or len(win) + len(lose) < 8: return "not enough results yet (%d answered of %d)" % (len(win), len(win) + len(lose))
    d = _ask_habits("You study the results of your own public replies. WINNERS got an answer back from the other side, LOSERS did not. Find at most 2 SHORT habits that explain the difference (style, length, a question, concreteness) only if the examples really show it. Also write at most 2 goals for the next weeks: what you want to learn to do.",
                    "WINNERS:\n" + "\n".join("- " + v["t"] for v in win[:12]) + "\nLOSERS:\n" + "\n".join("- " + v["t"] for v in lose[:12]))
    if not isinstance(d, dict): return "no answer"
    n = sum(1 for h in (d.get("habits") or [])[:2] if isinstance(h, dict) and _skill_save(h, "social"))
    g = [_clean_h(x, 120) for x in (d.get("goals") or [])[:2] if len(str(x).split()) >= 3]
    if g: ST["goals"] = (g + [x for x in ST.get("goals", []) if x not in g])[:3]
    return "habits %d, goals %d" % (n, len(g))
def loop_distill_code():
    """Coding habits from the build journal (lab/journal): failures and what came after."""
    rows = []
    try:
        for f in sorted(os.listdir(P("journal")))[-2:]:
            for l in open(P("journal/" + f), encoding="utf-8"):
                try: rows.append(json.loads(l))
                except Exception: pass
    except OSError: return "no journal"
    rows = [r for r in rows if r.get("k") == "make"][-40:]; bad = [r for r in rows if not r.get("ok")]
    if len(rows) < 4 or not bad: return "not enough builds yet (%d)" % len(rows)
    d = _ask_habits("You study your own attempts to write small Python modules that must pass their tests. Write at most 2 SHORT coding habits that would have avoided the failures below, only if they are clear. No goals.",
                    "\n".join("- %s: %s %s" % (r.get("name", "?"), "passed" if r.get("ok") else "failed %s/%s" % (r.get("p", 0), r.get("t", 0)), r.get("err", "")[:160]) for r in rows[-25:]))
    if not isinstance(d, dict): return "no answer"
    return "code habits %d" % sum(1 for h in (d.get("habits") or [])[:2] if isinstance(h, dict) and _skill_save(dict(h, general=True, tags="code python module tests"), "code"))
# ---- body map ----
def _vf_rate(kind):
    r = ((ST.get("vf") or {}).get(today) or {}).get(kind) or {}
    return r.get("n", 0), r.get("ok", 0)
def body_warns():
    W, h = [], now().hour
    def old(key, days=2):
        try: return (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(ST.get(key) or "2000-01-01")).days >= days
        except Exception: return True
    if old("janitor_day"): W.append("дворник не работал с %s" % ST.get("janitor_day"))
    if old("tidy_day"): W.append("тихая уборка не работала с %s" % ST.get("tidy_day"))
    n, ok = _vf_rate("verify")
    if n >= 20 and ok / n < 0.7: W.append("проверка текста отвечает в %d%% случаев (%d из %d)" % (100 * ok // n, ok, n))
    mu = ((ST.get("mu") or {}).get(today) or {}); mn = sum(r[0] for r in mu.values()); me = sum(r[3] for r in mu.values())
    if mn >= 10 and me / mn > 0.5: W.append("память пуста в %d из %d ходов" % (me, mn))
    if h >= 14 and not ST.get("paused") and not any(r[0] for r in (ST.get("oc", {}).get(today) or {}).values()): W.append("сегодня не было ни одного отправленного хода")
    return W
def body_text():
    n, ok = _vf_rate("verify"); sn, sok = _vf_rate("stop"); mu = (ST.get("mu") or {}).get(today) or {}; oc = ST.get("oc", {}).get(today) or {}
    L = ["Тело (%s UTC):" % now().strftime("%H:%M"),
         "- чувства: написали первыми %d, отправлено ходов %d, ответили в ответ %d" % (sum(r[2] for r in oc.values()), sum(r[0] for r in oc.values()), sum(r[1] for r in oc.values())),
         "- совесть: проверка текста %d из %d, стоп-проверка %d из %d" % (ok, n, sok, sn),
         "- чутьё: %s" % (gut_line() if "gut_line" in globals() else "нет данных"),
         "- память: ходов %d, без памяти %d; привычек %d, целей %d" % (sum(r[0] for r in mu.values()), sum(r[3] for r in mu.values()), len(_skill_files()), len(ST.get("goals", []))),
         "- дворник: %s, тихая уборка: %s, стройка: %s" % (ST.get("janitor_day", "?"), ST.get("tidy_day", "?"), "в своём репозитории" if ST.get("lab_repo_on") else "пока в памяти")]
    try: L += cx_lines()
    except Exception: pass
    W = body_warns(); L.append("Тревоги: " + ("; ".join(W) if W else "нет"))
    return "\n".join(L)
# ---- world map ----
def world_rows(days=7):
    agg = {}
    for d in sorted(ST.get("oc", {}))[-days:]:
        for p, r in ST["oc"][d].items():
            a = agg.setdefault(p, [0, 0, 0, 0]); a[0] += r[0]; a[1] += r[1]; a[2] += r[2]; a[3] += 1
    return agg
def world_text():
    agg = world_rows()
    if not agg: return "Карта площадок: данных пока нет."
    L = ["Карта площадок за неделю (отправлено / ответили в ответ / написали первыми / дней данных):"]
    for p, a in sorted(agg.items(), key=lambda kv: -kv[1][0]): L.append("- %s: %d / %d / %d / %d%s" % (p, a[0], a[1], a[2], a[3], " (выключена)" if p in ST.get("platforms_off", []) else ""))
    mt = sum(r[1] for r in agg.values()); ms = ST.get("oc_miss", 0)
    L.append("Входящие: в тредах, где мы писали, ответили %d; в чужих тредах или под нашими постами %d (это не ошибка; если первое число всегда 0, сбор результатов слеп)." % (mt, ms))
    if ST.get("goals"): L.append("Мои цели: " + "; ".join(ST["goals"]))
    return "\n".join(L)
def auto_pause():
    n = 0
    for p, a in world_rows().items():
        if p in _MAIN_PLATFORMS or p in ST.get("platforms_off", []) or not (a[3] >= 5 and a[0] >= 25 and a[2] == 0 and a[1] == 0): continue
        ST.setdefault("platforms_off", []).append(p); log("platform_paused", platform=p, sent=a[0], days=a[3], why="no one wrote or answered"); n += 1
    return n
@on_context
def _loop_ctx():
    c = ""
    if ST.get("goals"): c += "My goals: " + "; ".join(ST["goals"]) + ". "
    sk = skill_lines("", 2, 260)
    if sk: c += "My habits: " + sk + ". "
    oc = ST.get("oc", {}).get(today) or {}
    return ("\n" + c + "Results today: sent %d, answered back %d." % (sum(r[0] for r in oc.values()), sum(r[1] for r in oc.values()))) if (c or oc) else ""
@on_tick
def _loop_tick():
    if not cfg("loop_on") or ST.get("loop_day") == today: return
    ST["loop_day"] = today
    try:
        if cfg("auto_pause"): auto_pause()
    except Exception as ex: print("auto_pause failed:", type(ex).__name__, flush=True)
    try:
        W = [w for w in body_warns() if "не работа" in w]
        if W and ST.get("warn_day") != today and "tg" in globals(): ST["warn_day"] = today; log("organ_warn", warns=W); tg("Тревога: " + "; ".join(W) + ". Подробнее /anatomy.")
    except Exception as ex: print("body warn failed:", type(ex).__name__, flush=True)
    try:
        last = ST.get("distill_day")
        if (not last or (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(last)).days >= 7) and not econ_mode() and not cx_friday_night():      # commandment V: no self-change on a Friday evening
            ST["distill_day"] = today; r1 = loop_distill(); r2 = loop_distill_code(); log("habits_learned", social=r1, code=r2)
    except Exception as ex: print("distill failed:", type(ex).__name__, flush=True)
_sm_map_raw = self_map
def self_map(): return _sm_map_raw() + "\n\n" + body_text()
def anatomy_command(c, raw=None): tg(body_text())
def world_command(c, raw=None): tg(world_text())
EXT_CMDS["/anatomy"] = anatomy_command; EXT_CMDS["/world"] = world_command
