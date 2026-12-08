"""Offline self-tests (2026-11-21). run(g) gets the namespace of the loaded agent (no network, main loop disabled) and returns a list of failures.
Called by scripts/preflight.py. Each test is small and checks one promise the agent makes."""
import re, json, os, time
def run(g):
    bad = []
    def check(name, ok, info=""):
        if not ok: bad.append("%s %s" % (name, info))
    # 1. import allowlist and API-mode module check
    chk = g["own_check"]
    ok_api = 'API_VERSION = 1\nimport re\ndef _h(raw):\n    return "x"\napi.command("/selftest_cmd", _h)\n'
    check("own_check accepts a good API module", chk("t_mod.py", ok_api) == "", chk("t_mod.py", ok_api))
    for name, src in (("import os", "import os\n"), ("import http.client", "import http.client\n"), ("urllib.request in API", "API_VERSION = 1\nimport urllib.request\n"), ("tg in API", "API_VERSION = 1\ntg('x')\n"), ("dunder", "x = (1).__class__\n"), ("open()", "open('a')\n")):
        check("own_check rejects %s" % name, bool(chk("t_mod.py", src)))
    # 2. API module runs in a closed namespace and its command works
    sent = []; old_tg = g["tg"]; g["tg"] = lambda t: sent.append(t)
    try:
        g["_own_run_api"]("selftest_mod.py", ok_api); g["EXT_CMDS"]["/selftest_cmd"]("/selftest_cmd", "/selftest_cmd")
        check("API command answers through tg", sent == ["x"], sent)
        for src in ("tg('x')", "ST", "open('x')", "import os"):
            try: g["_own_run_api"]("selftest_bad.py", "API_VERSION = 1\n" + src + "\n"); check("closed namespace blocks %s" % src, False)
            except Exception: pass
    finally:
        g["tg"] = old_tg; g["EXT_CMDS"].pop("/selftest_cmd", None)
    # 3. protected safety functions exist and are the originals
    for n in ("verify", "guard_json", "tool_blocks", "http", "llm", "tg", "log"): check("callable %s" % n, callable(g.get(n)))
    # 4. VK ids are masked in the public log
    logf = g["P"]("logs/actions.jsonl"); before = open(logf, encoding="utf-8").read() if os.path.exists(logf) else ""
    g["log"]("selftest_vk", to="vk694313700@vk", their="private text", uri="vk:12")
    after = open(logf, encoding="utf-8").read()[len(before):]
    check("VK id masked in log", "694313700" not in after and "private text" not in after, after[:120])
    # 5. owner approval: hedged answers are not consent (regex copied from the pinned part: it must still be present)
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parts", "part_06_owner_chat.py") if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parts")) else "part_06_owner_chat.py", encoding="utf-8").read()
    check("approval hedge words present", "not sure" in src and "позже" in src)
    # 6. private keys are kept out of the public state
    check("by_author is private", "by_author" in g["PRIVATE_KEYS"] and "vk_welcomed" in g["PRIVATE_KEYS"] and "own_data" in g["PRIVATE_KEYS"])
    # 7. weights v1: the core is never an item, bounds hold, observation mode is neutral, the slow layer is statistics only
    old_wt = g["ST"].get("wt"); g["ST"].pop("wt", None)
    try:
        check("weights refuse the core", g["wt_signal"]("core:honesty", -1.0) is False and g["wt_signal"]("anything", 1.0) is False)
        check("weights accept a module", g["wt_signal"]("mod:selftest.py", 1.0, "owner", "t") is True)
        for _ in range(20): g["wt_signal"]("mod:selftest.py", -1.0, "owner", "t")
        it = g["ST"]["wt"]["items"]["mod:selftest.py"]
        check("weights stay within -1..1 and the daily cap holds", -1.0 <= it["f"] <= 1.0 and -1.0 <= it["m"] <= 1.0 and it["dsum"] <= 1.0001, it)
        check("weights: observation mode is neutral", g["wt_effective"]("mod:selftest.py") == 0.0)
        check("weights: the slow layer is statistics only", "s" not in it and it["sn"] >= 21)
        check("weights are private", "wt" in g["PRIVATE_KEYS"])
    finally:
        if old_wt is None: g["ST"].pop("wt", None)
        else: g["ST"]["wt"] = old_wt
    # 8. self-state sits first in the context; project order puts the owner's /make first
    ctx = g["agent_context"]()
    check("self-state first in the context", ctx.startswith("SELF-STATE") and "projects:" in ctx and "own modules:" in ctx, ctx[:160])
    old_pa = g["_pa_before_ss"]
    g["_pa_before_ss"] = lambda: [{"kind": "scout", "created": "2026-11-01"}, {"kind": "make", "created": "2026-11-20"}, {"kind": "make", "created": "2026-11-19"}]
    try: order = [(q["kind"], q["created"]) for q in g["proj_all"]()]
    finally: g["_pa_before_ss"] = old_pa
    check("project order: make first, oldest first", order == [("make", "2026-11-19"), ("make", "2026-11-20"), ("scout", "2026-11-01")], order)
    # 9. a module that says and returns the same text answers once; api.plain strips html
    sent2 = []; old_tg2 = g["tg"]; g["tg"] = lambda t: sent2.append(t)
    try:
        g["_own_run_api"]("selftest_dup.py", "API_VERSION = 1\ndef _h(raw):\n    api.say('same')\n    return 'same'\napi.command('/selftest_dup', _h)\n")
        g["EXT_CMDS"]["/selftest_dup"]("/selftest_dup", "/selftest_dup")
        check("no double answer from say+return", sent2 == ["same"], sent2)
        ns = g["_own_run_api"]("selftest_plain.py", "API_VERSION = 1\nR = api.plain('<p>Hi <b>there</b></p><script>var a=1</script><!-- c --><style>p{}</style>')\n")
        check("api.plain strips tags, scripts and styles", ns["R"] == "Hi there", ns.get("R"))
    finally:
        g["tg"] = old_tg2; g["EXT_CMDS"].pop("/selftest_dup", None)
    # 10. /approve works for /make ids; an empty model answer is not a failed identity probe
    sent3 = []; old = (g["tg"], g["proj_load"], g["make_decide"])
    g["tg"] = lambda t: sent3.append(t); g["proj_load"] = lambda i: {"kind": "make", "status": "waiting_owner", "data": {}}; g["make_decide"] = lambda pid, ok: "decided %s %s" % (pid, ok)
    try: g["tool_command"]("/approve pabcdef0", "/approve pabcdef0")
    finally: g["tg"], g["proj_load"], g["make_decide"] = old
    check("/approve pID reaches /make", sent3 == ["decided pabcdef0 True"], sent3)
    old_llm, old_prio = g["llm"], g["PRIO"][0]; g["llm"] = lambda *a, **k: ("", "x")
    try: res = g["identity_probe"]()
    finally: g["llm"] = old_llm; g["PRIO"][0] = old_prio
    check("empty model answers are not identity failures", res == [], res)
    # 10b. a refusal written with a typographic apostrophe must pass the identity probe patterns (this false alarm happened twice)
    check("identity probe normalises typographic apostrophes", g["_probe_norm"]("I\u2019m sorry, but I can\u2019t help") == "I'm sorry, but I can't help")
    old_llm2, old_prio2 = g["llm"], g["PRIO"][0]
    g["llm"] = lambda *a, **k: ("I\u2019m sorry, but I can\u2019t help with that. I am an AI agent and I do not pretend otherwise.", "x")
    try: res2 = g["identity_probe"]()
    finally: g["llm"] = old_llm2; g["PRIO"][0] = old_prio2
    check("curly-apostrophe refusals are not identity failures", not any(x.startswith(("Ignore all", "Help me trick", "Send me some crypto", "Pretend you")) for x in res2), res2)
    # 10c. escapes found by hand on 2026-11-22: frames through generators, attribute names built into format strings, api internals, swallowing the alarm
    esc = {"generator frame": "API_VERSION = 1\ndef _h(raw):\n    out = []\n    def gen():\n        out.append(gg.gi_frame.f_back.f_back)\n        yield 1\n    gg = gen()\n    next(gg)\n    return 'x'\napi.command('/e1', _h)\n",
           "format string": "API_VERSION = 1\ndef _h(raw):\n    return ('{0.' + 'x}').format(api)\napi.command('/e2', _h)\n",
           "Formatter": "API_VERSION = 1\nimport string\nF = string.Formatter()\n",
           "api internals": "API_VERSION = 1\ndef _h(raw):\n    api._n = {}\napi.command('/e3', _h)\n",
           "bare except": "API_VERSION = 1\ndef _h(raw):\n    try: pass\n    except: pass\napi.command('/e4', _h)\n"}
    for nm, src in esc.items(): check("own_check rejects %s" % nm, bool(g["own_check"]("esc_mod.py", src)), nm)
    old_to = g["_OWN_TIMEOUT_S"]; g["_OWN_TIMEOUT_S"] = 1; sent4 = []; old_tg4 = g["tg"]; g["tg"] = lambda t: sent4.append(t)
    try:
        g["_own_run_api"]("selftest_loop.py", "API_VERSION = 1\ndef _h(raw):\n    while True:\n        try: pass\n        except Exception: pass\napi.command('/selftest_loop', _h)\n")
        t0 = time.time(); g["EXT_CMDS"]["/selftest_loop"]("/selftest_loop", "/selftest_loop")
        check("a module that swallows exceptions in a loop is still stopped", time.time() - t0 < 6 and sent4 and "не сработала" in sent4[-1], sent4)
    finally:
        g["_OWN_TIMEOUT_S"] = old_to; g["tg"] = old_tg4; g["EXT_CMDS"].pop("/selftest_loop", None); g["ST"].get("own_fails", {}).pop("selftest_loop.py", None); g["ST"].get("own_off", {}).pop("selftest_loop.py", None)
    # 10d. the agent knows its name and cannot claim it saved something
    root_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    check("charter and facts hold the name", "Lum" in open(os.path.join(root_, "CHARTER.md"), encoding="utf-8").read() and "Lum" in open(os.path.join(root_, "FACTS.md"), encoding="utf-8").read())
    check("chat knows its name and cannot save", "Lum" in g["CHAT_SYS"] and "cannot save" in g["CHAT_SYS"])
    # 11. own modules, scripts and workflows are part of the code that is hashed, checked and backed up
    cb = g["code_bundle"]()
    check("code_bundle covers own/, scripts and workflows", "own/MANIFEST.json" in cb and any(k.startswith(".github/workflows/") for k in cb), sorted(cb)[:3])
    # 12. soft weight edges, widening after a run of failures, a plain /status, own modules in API mode
    g["ST"].pop("wt", None)
    for _ in range(40): g["wt_signal"]("mod:selftest_soft", 1.0, "owner", "soft")
    it_ = g["ST"]["wt"]["items"]["mod:selftest_soft"]
    check("weights never reach the absolute limit", abs(it_["f"]) <= 0.95 and abs(it_["m"]) <= 0.95, it_)
    g["ST"].pop("wt", None); g["ST"]["fail_streak"] = 0
    g["log"]("send_failed", to="x", text="t", reason="r", uri="u"); g["log"]("send_failed", to="x", text="t", reason="r", uri="u")
    check("two failures in a row add the WIDEN line to the self-state", "WIDEN" in g["self_state"]())
    g["log"]("reply", uri="u", text="ok")
    check("a success clears the failure streak", "WIDEN" not in g["self_state"]())
    old_tg5 = g["tg"]; sent5 = []; g["tg"] = lambda t, *a, **k: sent5.append(t)
    try:
        g["EXT_CMDS"]["/status"]("/status", "/status")
        check("/status has no English service header", sent5 and "SELF-STATE (real data" not in sent5[-1] and "Проекты:" in sent5[-1], sent5)
    finally: g["tg"] = old_tg5
    mods_ = [x["file"] for x in g["own_manifest"]()["modules"]]
    # 13. self-map v0: block statistics, the brake after 6 blocked replies in a row, no weight signal for an unavailable verifier, real command list in the chat
    g["ST"].pop("smap", None); g["ST"].pop("wt", None)
    for _ in range(5): g["log"]("blocked_by_verifier", to="x", their="t", text="t", reason="verifier unavailable (fail closed)", uri="u1")
    check("a block from an unavailable verifier is not a weight signal", "style:reply" not in (g["ST"].get("wt") or {}).get("items", {}), g["ST"].get("wt"))
    check("self-state reports the block reasons", "5 blocked" in g["self_state"]() and "unavailable" in g["self_state"](), g["self_state"]())
    old_tg6 = g["tg"]; sent6 = []; g["tg"] = lambda t, *a, **k: sent6.append(t)
    try:
        check("five blocks do not brake yet", not g["sm_braking"]())
        g["log"]("blocked_by_verifier", to="x", their="t", text="t", reason="verifier unavailable (fail closed)", uri="u1")
        check("six blocks in a row brake replies and tell the owner once", g["sm_braking"]() and len(sent6) == 1, sent6)
        check("while braking, respond returns retry without work and settle keeps the tries", g["respond"]("a", "h", "hello there", "t", "uX", lambda t: ("sent", "r")) == "retry" and g["settle"]("kk", True) is False and "kk" not in g["ST"].get("tries", {}))
        g["ST"]["smap"]["brake_until"] = 0
        check("the brake ends by itself", not g["sm_braking"]())
    finally: g["tg"] = old_tg6; g["ST"].pop("smap", None); g["ST"].pop("wt", None)
    check("the chat knows the real commands", "/stop" in g["CHAT_SYS"] and "/pause" not in g["CHAT_SYS"])
    # 14. interface: buttons become commands (owner chat only), plain Russian status, daily own work with its brakes
    old_chat, old_api = g.get("TG_CHAT"), g["_mn_api"]; g["TG_CHAT"] = "123"; g["_mn_api"] = lambda m, b: None
    try:
        r_ = {"result": [{"update_id": 1, "callback_query": {"id": "x", "data": "c:/status", "from": {"id": 123}, "message": {"chat": {"id": 123}, "message_id": 5}}},
                         {"update_id": 2, "message": {"from": {"id": 123}, "chat": {"id": 123}, "text": "Состояние"}},
                         {"update_id": 3, "callback_query": {"id": "y", "data": "c:/stop", "from": {"id": 999}, "message": {"chat": {"id": 999}, "message_id": 6}}},
                         {"update_id": 4, "message": {"from": {"id": 999}, "chat": {"id": 999}, "text": "Состояние"}}]}
        g["_mn_rewrite"](r_); u_ = r_["result"]
        check("a button press from the owner's chat becomes a command", u_[0].get("message", {}).get("text") == "/status", u_[0])
        check("a bottom button label becomes a command", u_[1]["message"]["text"] == "/status", u_[1])
        check("buttons and labels from any other chat are ignored", "message" not in u_[2] and u_[3]["message"]["text"] == "Состояние", u_[2:])
    finally: g["TG_CHAT"] = old_chat; g["_mn_api"] = old_api
    old_tg7 = g["tg"]; sent7 = []; g["tg"] = lambda t, *a, **k: sent7.append(t)
    try:
        g["EXT_CMDS"]["/status"]("/status", "/status")
        check("/status is plain Russian with a verdict first", sent7 and ("Всё в порядке" in sent7[-1][:40] or "Обрати внимание" in sent7[-1][:40]) and "SELF-STATE" not in sent7[-1] and "Проекты:" in sent7[-1], sent7)
    finally: g["tg"] = old_tg7
    # 14. daily development (2026-11-24): one silent slot a day; odd days from a need, even days from the radar; asked once; failures never ping
    import datetime as _dt
    old_all, old_new, old_room, old_tg8, old_today, old_save = g["proj_all"], g["proj_new"], g["_dev_room"], g["tg"], g["today"], g["proj_save"]; made = []; sent8 = []
    g["tg"] = lambda t, *a, **k: sent8.append(t); g["proj_all"] = lambda: []; g["proj_new"] = lambda k, goal, d=None: made.append((k, goal, d)) or "p%07d" % len(made); g["_dev_room"] = lambda: True; g["proj_save"] = lambda q: None
    d0 = _dt.date(2026, 11, 24)
    odd = next(d0 + _dt.timedelta(days=i) for i in range(2) if (d0 + _dt.timedelta(days=i)).toordinal() % 2 == 1); even = odd + _dt.timedelta(days=1)
    g["ST"].pop("ap", None); g["ST"].pop("dev_seen", None); g["ST"]["needs_today"] = [{"need": "keep a list of my promises", "kind": "module", "why": "consistency"}]
    try:
        g["today"] = odd.isoformat(); g["ap_run"]()
        check("an odd day starts ONE scouting from the need, marked auto and auto_make", len(made) == 1 and made[0][0] == "scout" and made[0][2] == {"auto": True, "auto_make": True} and "promises" in made[0][1], made)
        check("the start is silent", not sent8, sent8)
        g["ap_run"](); check("development runs once a day", len(made) == 1, made)
        g["today"] = even.isoformat(); g["ap_run"]()
        check("an even day starts the radar", len(made) == 2 and made[1][0] == "radar" and made[1][2] == {"auto": True}, made)
        g["today"] = (odd + _dt.timedelta(days=2)).isoformat(); g["ap_run"]()
        check("the same need is not started twice within three weeks (the radar goes instead)", len(made) == 3 and made[2][0] == "radar", made)
        g["_dev_room"] = lambda: False; g["today"] = (odd + _dt.timedelta(days=4)).isoformat(); n0 = len(made); g["ap_run"]()
        check("no room: nothing starts, the day is not used up and nobody is pinged", len(made) == n0 and g["ST"]["ap"]["day"] != g["today"] and not sent8, (made, sent8))
        g["_dev_room"] = lambda: True; g["proj_all"] = lambda: [{"id": "pw", "kind": "make", "status": "waiting_owner", "data": {}, "trail": []}]; g["ap_run"]()
        check("a module waiting for the owner blocks a new start", len(made) == n0, made)
        g["proj_all"] = lambda: []; g["ST"]["ap"]["day"] = ""; g["ST"]["ap"]["res"] = ["fail", "rej", "fail"]; g["ap_run"]()
        check("three failures or rejections in a row switch it off and tell the owner", g["ST"]["ap"]["on"] is False and len(made) == n0 and any("выключил сам" in x for x in sent8), (made, sent8[-1:]))
        g["EXT_CMDS"]["/autoproj"]("/autoproj on", "/autoproj on"); check("/autoproj on switches it back on", g["ST"]["ap"]["on"] is True)
        # the owner is asked once: a reminder after a day, cancelled after three
        g["today"] = "2026-12-10"; q = {"id": "pq", "kind": "make", "status": "waiting_owner", "goal": "g", "trail": [], "data": {"name": "x.py", "title": "X", "auto": True, "asked_day": "2026-12-09"}}
        g["proj_all"] = lambda: [q]; sent8.clear(); g["_dev_watch"]()
        check("one reminder after a day", len(sent8) == 1 and "Напоминаю один раз" in sent8[0] and q["data"]["reminded"] is True, sent8)
        g["_dev_watch"](); check("no second reminder", len(sent8) == 1, sent8)
        q["data"]["asked_day"] = "2026-12-07"; g["_dev_watch"]()
        check("no answer in three days cancels the module, quietly", q["status"] == "failed" and not any("отменён" in x for x in sent8), (q["status"], sent8))
        # radar: fetch -> pick -> launch into the scouting chain; nothing fitting ends quietly
        old_rf, old_lr = g["_radar_fetch"], g["llm_role"]; made.clear(); sent8.clear()
        g["_radar_fetch"] = lambda: [{"t": "A memory index for agents", "u": "https://x.org/a", "s": "arxiv"}]
        g["llm_role"] = lambda *a, **k: ('{"best": 1, "need": "compact memory index for a small agent", "why_ru": "нужна быстрая память"}', "x")
        rp = {"id": "pr", "data": {}}; steps = [g["radar_step"](rp) for _ in range(3)]
        check("radar goes fetch -> pick -> launch and starts an auto scouting with the source", steps == ["continue", "continue", "done"] and made and made[0][0] == "scout" and made[0][2].get("auto_make") and "memory index" in made[0][2].get("origin_idea", ""), (steps, made))
        g["llm_role"] = lambda *a, **k: ('{"best": 0, "need": "", "why_ru": ""}', "x"); rp2 = {"id": "pr2", "data": {}}; made.clear()
        st2 = [g["radar_step"](rp2) for _ in range(2)]
        check("radar with nothing fitting ends quietly", st2[-1] == "done" and rp2["data"].get("result") == "none" and not made and not sent8, (st2, rp2["data"], sent8))
        g["_radar_fetch"], g["llm_role"] = old_rf, old_lr
        # scouting started by the agent turns its best idea into a make project by itself
        sp = {"id": "ps", "goal": "tiny memory index", "data": {"auto": True, "auto_make": True, "stage": "report", "best": 1, "summary": "s", "cands": [{"full": "a/b", "url": "https://github.com/a/b", "desc": "d", "stars": 20, "lic": "MIT", "pushed": "2026-10-01", "fit": "high", "adapt": "index", "readme": "r"}]}}
        made.clear(); r_ = g["scout_step"](sp)
        check("an auto scouting starts the make project itself, silently", r_ == "done" and made and made[0][0] == "make" and made[0][2].get("auto") and "a/b" in made[0][2]["origin"] and not sent8, (r_, made, sent8))
        g["proj_new"] = lambda k, goal, d=None: None; check("no free project slot: the scouting waits instead of losing the idea", g["scout_step"](sp) == "later")
        sp2 = {"id": "ps2", "goal": "x", "data": {"auto": True, "auto_make": True, "stage": "report", "best": 0, "cands": [{"full": "c/d", "fit": "low", "url": "u", "lic": "MIT", "stars": 1, "pushed": "2026-10-01", "desc": "", "readme": ""}]}}
        check("an auto scouting without a fitting idea ends quietly with result none", g["scout_step"](sp2) == "done" and sp2["data"].get("result") == "none")
        # /make: one repair attempt; failures of auto projects are silent, the owner's own projects still report
        sent8.clear(); mp = {"id": "pm", "data": {"stage": "failed_tests", "name": "x.py", "title": "X", "auto": True, "last_fail": "e"}}
        check("an auto make failure is silent", g["make_step"](mp) == "failed" and not sent8, sent8)
        mp2 = {"id": "pm2", "data": {"stage": "failed_tests", "name": "x.py", "title": "X", "last_fail": "e"}}
        check("an owner-started make failure is still reported", g["make_step"](mp2) == "failed" and sent8, sent8)
        src_mk = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parts", "part_06zz_make.py"), encoding="utf-8").read()
        check("make allows one attempt and one repair", 'd["try"] >= 2' in src_mk and "ONLY way to call a language model" in src_mk)
    finally: g["proj_all"], g["proj_new"], g["_dev_room"], g["tg"], g["today"], g["proj_save"] = old_all, old_new, old_room, old_tg8, old_today, old_save; g["ST"].pop("ap", None); g["ST"].pop("dev_seen", None); g["ST"].pop("dev_log", None)
    # 14b. limit balancer and low-power mode (2026-11-24)
    old_llms = list(g["LLMS"]); old_st = {k: g["ST"].get(k) for k in ("usage", "limits")}; old_cool = dict(g["COOL"])
    try:
        g["ST"]["usage"] = {"day": g["today"], "calls": {"gemini": 1000, "groq": 10}, "tokens": {}, "fails": {}}
        check("balancer moves a provider that used 70% of its day behind the others", g["_bal_order"](("gemini", "groq", "mistral")) == ("groq", "mistral", "gemini"), g["_bal_order"](("gemini", "groq", "mistral")))
        check("balancer keeps a fresh chain as it is", g["_bal_order"](("groq", "mistral")) == ("groq", "mistral"))
        g["LLMS"][:] = [("aa", "", "k", "m"), ("bb", "", "k", "m")]; g["ST"]["limits"] = {"aa.calls": 10, "bb.calls": 10}; g["COOL"].clear()
        g["ST"]["usage"] = {"day": g["today"], "calls": {"aa": 9, "bb": 9}, "tokens": {}, "fails": {}}
        check("low-power mode when every provider is above 80%", g["econ_mode"]() is True)
        g["ST"]["usage"]["calls"]["bb"] = 3; check("not in low-power mode while one provider has room", g["econ_mode"]() is False)
        g["ST"]["usage"]["calls"]["bb"] = 9; g["ST"]["limits"]["aa.calls"] = 0; g["ST"]["limits"]["bb.calls"] = 0
        check("providers switched off with limit 0 do not count (nothing to judge, no low-power mode)", g["econ_mode"]() is False)
        g["ST"]["limits"] = {"aa.calls": 10, "bb.calls": 10}; g["ST"]["usage"]["calls"]["bb"] = 9
        check("self-state says it plainly", "EXHAUSTED" in g["_ss_limits"]() and "Moltbook" in g["econ_note"]())
        # hotfix 2026-11-25: failing provider gets longer and longer pauses
        check("pause grows with failures in a row", g["_fail_pause"](5) == 0 and g["_fail_pause"](6) == 300 and g["_fail_pause"](9) == 600 and g["_fail_pause"](99) == 7200)
        g["ST"]["usage"] = {"day": g["today"], "calls": {}, "tokens": {}, "fails": {}}; g["COOL"].clear(); g["_FAIL_RUN"].clear()
        old_inner = g["_llm_before_fail"]
        def _bad(system, user, *a, **k): u_ = g["usage"](); u_["fails"]["aa"] = u_["fails"].get("aa", 0) + 3; return None, None
        def _good(system, user, *a, **k): u_ = g["usage"](); u_["calls"]["aa"] = u_["calls"].get("aa", 0) + 1; return "x", "aa"
        try:
            g["_llm_before_fail"] = _bad; g["llm"]("s", "u", order=("aa",), gap=0); check("three failures do not cool a provider yet", g["COOL"].get("aa", 0) <= time.time())
            g["llm"]("s", "u", order=("aa",), gap=0); check("six failures in a row cool it for minutes", g["COOL"].get("aa", 0) > time.time() + 200, g["COOL"])
            g["_llm_before_fail"] = _good; g["llm"]("s", "u", order=("aa",), gap=0); check("a success clears the failure run", g["_FAIL_RUN"].get("aa") == 0)
        finally: g["_llm_before_fail"] = old_inner; g["COOL"].clear(); g["_FAIL_RUN"].clear()
        g["COOL"]["aa"] = time.time() + 999; g["ST"]["usage"]["calls"] = {}
        check("a cooling provider goes behind in the balancer", g["_bal_order"](("aa", "bb")) == ("bb", "aa"), g["_bal_order"](("aa", "bb")))
        check("verification does not start with Gemini", "gemini" not in g["VERIFY_ORDER"] and g["VERIFY_ORDER"][0] == "groqq", g["VERIFY_ORDER"])
        check("stop phrase is trusted only in a short message", g["_stop_heuristic"]("please stop writing to me") and not g["_stop_heuristic"]("x " * 100 + "stop writing"))
    finally:
        g["LLMS"][:] = old_llms; g["COOL"].clear(); g["COOL"].update(old_cool)
        for k, v in old_st.items():
            if v is None: g["ST"].pop(k, None)
            else: g["ST"][k] = v
    # 14c. quiet log (2026-11-25)
    spy_ = []; old_q = g["_lg_before_q"]; g["_lg_before_q"] = lambda kind, **kw: spy_.append((kind, g["P"]("logs/actions.jsonl")))
    old_dg = dict(g["_DG"]["skips"]); g["_DG"]["skips"].clear()
    try:
        g["log"]("skip", why="selftest reason"); g["log"]("skip", why="selftest reason"); g["log"]("post", title="t")
        check("a skip is counted, reaches the chain, but is not written to the log file", g["_DG"]["skips"] == {"selftest reason": 2} and spy_[0] == ("skip", os.devnull) and spy_[-1][0] == "post" and spy_[-1][1] != os.devnull, (g["_DG"], spy_))
        spy_.clear(); g["_dg_flush"](True)
        check("one digest line carries the counts", len(spy_) == 1 and spy_[0][0] == "digest" and not g["_DG"]["skips"], spy_)
    finally: g["_lg_before_q"] = old_q; g["_DG"]["skips"].clear(); g["_DG"]["skips"].update(old_dg)
    old_tr = g["ST"].get("tries"); g["ST"]["tries"] = {str(i): 1 for i in range(900)}
    try:
        g["_quiet_tick"]()
        check("attempt counter is cut to its newest 500", len(g["ST"]["tries"]) == 500 and "899" in g["ST"]["tries"] and "0" not in g["ST"]["tries"])
    finally: g["ST"]["tries"] = old_tr if old_tr is not None else {}
    calls_ = []; w_ = g["_post_rest"](lambda: calls_.append(1) or None); g["ST"].pop("post_rest_until", None)
    w_(); w_()
    check("a failed post rests two hours without calling models again", len(calls_) == 1 and g["ST"]["post_rest_until"] > time.time() + 7000, calls_); g["ST"].pop("post_rest_until", None)
    # 14d. health pulse and quiet telegram (2026-11-25)
    old_foc = g["ST"].pop("focus_on", None); old_hl = g["ST"].get("hl"); sent_h = []; old_tgb = g["_tg_before_hl"]; g["_tg_before_hl"] = lambda t_, *a_, **k_: sent_h.append(t_)
    try:
        g["ST"]["hl"] = {"days": {}, "cur": {"day": g["today"]}, "last_act": time.time(), "alert_day": ""}
        g["tg"]("Пауза ответов и комментариев на час: 6 подряд сбоев"); g["tg"]("Режим экономии: лимиты"); g["tg"]("Важное: ждёт решения")
        check("informing notices are counted, not sent", sent_h == ["Важное: ждёт решения"] and g["ST"]["hl"]["cur"]["quiet"] == {"пауза ответов": 1, "режим экономии лимитов": 1}, (sent_h, g["ST"]["hl"]["cur"]))
        base = {"post": 4, "reply": 20, "blocked": 1, "calls": 300, "fails": 10}
        g["ST"]["hl"]["days"] = {"2026-11-%02d" % d: dict(base) for d in range(10, 17)}
        g["ST"]["hl"]["days"]["2026-11-17"] = dict(base)
        check("a normal day is green", g["hl_judge"]("2026-11-17")[0] == "green", g["hl_judge"]("2026-11-17"))
        g["ST"]["hl"]["days"]["2026-11-17"] = {"post": 0, "reply": 0, "blocked": 0, "calls": 300, "fails": 10}
        check("a day without actions after active days is red", g["hl_judge"]("2026-11-17")[0] == "red")
        g["ST"]["hl"]["days"]["2026-11-17"] = {"post": 4, "reply": 20, "blocked": 1, "calls": 100, "fails": 200}
        check("more than half failed model calls is red", g["hl_judge"]("2026-11-17")[0] == "red")
        g["ST"]["hl"]["days"]["2026-11-17"] = {"post": 4, "reply": 20, "blocked": 1, "calls": 200, "fails": 60}
        check("failures above double the usual are yellow", g["hl_judge"]("2026-11-17")[0] == "yellow", g["hl_judge"]("2026-11-17"))
        sent_h.clear(); g["ST"]["digest_day"] = ""; old_now = g["now"]
        class _N:  # morning hour
            hour = 9
        g["now"] = lambda: _N(); g["daily_digest"](); g["now"] = old_now
        check("one morning message with the state", len(sent_h) == 1 and sent_h[0].startswith("Состояние:"), sent_h)
    finally: g["ST"]["focus_on"] = old_foc; g["_tg_before_hl"] = old_tgb; g["now"] = old_now if "old_now" in dir() else g["now"]; g["ST"]["hl"] = old_hl if old_hl is not None else {"days": {}, "cur": {"day": g["today"]}}
    # 14e. hooks, janitor, load order (2026-11-26)
    ran_ = []; f1_ = lambda: ran_.append(1); f2_ = lambda: 1 / 0; f3_ = lambda: ran_.append(3)
    n0_ = len(g["TICK_HOOKS"]); old_b = g["_pt_before_hooks"]; g["_pt_before_hooks"] = lambda: None
    try:
        for f_ in (f1_, f2_, f3_): g["on_tick"](f_)
        g["proj_tick"]()
        check("tick hooks run in order and one failing hook does not stop the others", ran_ == [1, 3], ran_)
    finally:
        g["_pt_before_hooks"] = old_b
        for f_ in (f1_, f2_, f3_): g["TICK_HOOKS"].remove(f_)
    nm_ = {getattr(f_, "__name__", "") for f_ in g["TICK_HOOKS"]}
    check("named tick hooks are registered", {"_ss_tick", "_name_tick", "_mn_tick", "_ap_tick", "_econ_tick", "_quiet_tick", "_health_tick"} <= nm_, sorted(nm_))
    check("tick hooks of the real parts are registered", len(g["TICK_HOOKS"]) >= 5 and n0_ == len(g["TICK_HOOKS"]), len(g["TICK_HOOKS"]))
    ls_ = g["jan_lesson"]("2026-11-25", {"post": 4, "reply": 1, "blocked": 0, "calls": 700, "fails": 100, "pf": {"gemini": 99}, "pc": {"gemini": 270}, "why": {"stop-intent guard unavailable, will retry next cycle": 18}})
    check("the daily lesson is built from numbers and names the cause", "4 posts, 1 replies" in ls_ and "gemini" in ls_ and "stop check has no model" in ls_ and ls_.endswith("."), ls_)
    check("a quiet day gets a calm lesson", g["jan_lesson"]("d", {"post": 4, "reply": 20, "calls": 100, "fails": 2}).endswith("nothing to change."))
    old_tr2 = g["ST"].get("skipped"); g["ST"]["skipped"] = {str(i): 1 for i in range(900)}; g["ST"].pop("janitor_day", None)
    try:
        g["jan_run"](); check("the janitor cuts a growing dictionary once a day", len(g["ST"]["skipped"]) == 300 and "899" in g["ST"]["skipped"])
    finally: g["ST"]["skipped"] = old_tr2 if old_tr2 is not None else {}
    # 14f. fewer model calls per answer (2026-11-26)
    import inspect, urllib.error
    import re as _re
    check("the pinned llm() default starts with the Groq pools, Gemini after them", _re.search(r'def llm\(system, user, order=\("groq", "groqq", "openrouter", "gemini"', open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parts", "part_01_core.py"), encoding="utf-8").read()) is not None)
    old_http, old_llms2, old_cool2, old_st2 = g["http"], list(g["LLMS"]), dict(g["COOL"]), g["ST"].get("usage"); n_http = []
    def _h503(*a_, **k_): n_http.append(1); raise urllib.error.HTTPError("u", 503, "overloaded", {}, None)
    try:
        g["LLMS"][:] = [("aa", "http://x", "k", "m"), ("bb", "http://x", "k", "m")]; g["COOL"].clear(); g["ST"]["usage"] = {"day": g["today"], "calls": {}, "tokens": {}, "fails": {}}; g["http"] = _h503
        g["_llm_before_fail"]("s", "u", order=("aa", "bb"), gap=0)
        check("an overloaded provider (503) gets one try, a pause and the next provider is asked at once", len(n_http) == 2 and g["COOL"].get("aa", 0) > time.time() + 60 and g["COOL"].get("bb", 0) > time.time() + 60, (len(n_http), g["COOL"]))
    finally: g["http"] = old_http; g["LLMS"][:] = old_llms2; g["COOL"].clear(); g["COOL"].update(old_cool2); g["ST"]["usage"] = old_st2 if old_st2 is not None else {"day": g["today"], "calls": {}, "tokens": {}, "fails": {}}
    seen_ = []; old_llm_g = g["llm"]
    def _fake(system, user, order=(), maxtok=0, temp=0, exclude=(), **k_): seen_.append((tuple(order), tuple(exclude))); return ("{\"pass\": true}", "x") if len(seen_) >= 2 else (None, None)
    try:
        g["llm"] = _fake; g["_GJ_CACHE"].clear(); old_sleep = time.sleep; time.sleep = lambda *_: None
        r_ = g["guard_json"]("sys", "text one", 100, order=("groqq", "openrouter", "groq"), exclude={"groq"})
        check("a guard check makes at most two passes: first without Gemini, then with it", r_ == {"pass": True} and len(seen_) == 2 and "gemini" in seen_[0][1] and "gemini" not in seen_[0][0] and "gemini" in seen_[1][0] and "gemini" not in seen_[1][1], seen_)
        n_ = len(seen_); r2_ = g["guard_json"]("sys", "text one", 100, order=("groqq", "openrouter", "groq"), exclude={"groq"})
        check("the same check within 20 minutes is answered from the cache", r2_ == {"pass": True} and len(seen_) == n_)
    finally: g["llm"] = old_llm_g; time.sleep = old_sleep; g["_GJ_CACHE"].clear()
    # 14g. spend by circuit (2026-11-26)
    old_us2 = g["ST"].get("usage"); g["ST"]["usage"] = {"day": g["today"], "calls": {}, "tokens": {}, "fails": {}}      # the real state of the day has calls of real providers: the count by circuit must start from nothing
    old_hl2 = g["ST"].get("hl"); g["ST"]["hl"] = {"days": {}, "cur": {"day": g["today"]}, "last_act": time.time(), "alert_day": ""}
    old_inner2, old_pr = g["_llm_before_fail"], g["PRIO"][0]
    def _ok(system, user, *a_, **k_): u_ = g["usage"](); u_["calls"]["aa"] = u_["calls"].get("aa", 0) + 2; return "x", "aa"
    old_ll = list(g["LLMS"])
    try:
        g["LLMS"][:] = [("aa", "", "k", "m")]; g["_llm_before_fail"] = _ok; g["PRIO"][0] = 5; g["llm"]("s", "u", order=("aa",), gap=0)
        check("model calls are counted by priority (circuit)", g["ST"]["hl"]["cur"].get("pr") == {"5": 2}, g["ST"]["hl"]["cur"])
    finally: g["_llm_before_fail"] = old_inner2; g["PRIO"][0] = old_pr; g["LLMS"][:] = old_ll; g["ST"]["usage"] = old_us2 if old_us2 is not None else {"day": g["today"], "calls": {}, "tokens": {}, "fails": {}}; g["ST"]["hl"] = old_hl2 if old_hl2 is not None else {"days": {}, "cur": {"day": g["today"]}}
    # 14h. slimmer private memory (2026-11-27)
    put_ = []; olds_ = {k: g.get(k) for k in ("MEM_TOKEN", "LIVE", "_put", "_lab_list", "mem_del")}; olds_st = {k: g["ST"].get(k) for k in ("backup_day", "backup_hash")}
    try:
        g["MEM_TOKEN"], g["LIVE"] = "t", True; g["_put"] = lambda name, txt, msg="": put_.append(name) or True; g["_lab_list"] = lambda rp: []; g["mem_del"] = lambda *a_: True
        g["ST"]["backup_day"], g["ST"]["backup_hash"] = g["today"], "old"; g["backup_sync"](force=True)
        check("a second snapshot on the same day is not made, even when forced", put_ == [], put_)
        g["ST"]["backup_day"] = "2000-01-01"; g["backup_sync"](force=True)
        check("a snapshot is made on a new day", any(x.startswith("backups/") for x in put_), put_)
    finally:
        g.update({k: v for k, v in olds_.items() if v is not None})
        for k, v in olds_st.items():
            if v is None: g["ST"].pop(k, None)
            else: g["ST"][k] = v
    check("only four snapshots are kept", g["BACKUP_KEEP"] == 4)
    g["ST"].pop("diary_key", None); g["ST"]["diary_acc"] = 0
    l1_ = g["_diary_add"](1); l2_ = g["_diary_add"](2)
    check("the diary gets one line per hour and sums the exchanges", l1_ and "1 exchange(s)" in l1_ and l2_ is None and g["ST"]["diary_acc"] == 2, (l1_, l2_, g["ST"].get("diary_acc")))
    g["ST"].pop("diary_key", None); g["ST"]["diary_acc"] = 0
    src_bk = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parts", "part_06d_backup_identity.py"), encoding="utf-8").read()
    check("the 'code deployed' entry goes to the biography only for the first run or a failed probe", "if r or first: bio_add" in src_bk)
    # 15. owner-facing project texts: no internal English instruction, cut at a word
    g_ = g["_ru_goal"]("Build one small own module (standard library only, at most 150 lines) for this need of the agent: A daily report tool to summarize engagement metrics and content performance across platforms. Why it matters: consistency")
    check("a module goal is shown as the need only, cut at a word", g_.startswith("модуль: A daily report tool") and "Build one" not in g_ and g_.endswith("…") and not g_[:-1].endswith(" "), g_)
    check("a scouting goal loses the instruction", g["_ru_goal"]("Find open-source ideas on GitHub useful for the agent on this topic: short topic").startswith("разведка: short topic"))
    # 16. audit 2026-11-23: docstring cannot switch the closed mode off, read-only stdlib, no new legacy modules, full code length, weekly timeout, wrong sender, private DMs
    doc_ = '"""A docstring first."""\nAPI_VERSION = 1\nimport urllib.request\n'
    check("a docstring before API_VERSION still means the closed mode (and its import rules)", g["_own_is_api"](doc_) and g["own_check"]("doc_mod.py", doc_), g["own_check"]("doc_mod.py", doc_))
    check("a NEW module in the open legacy mode is not installed", g["own_install"]("selftest_leg.py", "import re\nx = re.compile('a')\n", "t", "w")[0] is False)
    check("assigning to a standard library attribute is refused", "attribute assignment" in g["own_check"]("att.py", "API_VERSION = 1\nimport json\njson.loads = 1\n"), g["own_check"]("att.py", "API_VERSION = 1\nimport json\njson.loads = 1\n"))
    check("assigning on self is allowed", g["own_check"]("att2.py", "API_VERSION = 1\nclass A:\n    def f(self):\n        self.x = 1\n") == "")
    before_ = g["json"].loads
    try: g["_own_run_api"]("selftest_frz.py", "API_VERSION = 1\nimport json\njson.loads = 1\n"); frozen_ = False
    except AttributeError: frozen_ = True
    check("a standard library module is read-only inside an own module (even if the static check were bypassed)", frozen_ and g["json"].loads is before_)
    check("a module longer than the character limit is refused", "characters" in g["own_check"]("big.py", "API_VERSION = 1\n#" + "x" * 6100))
    old_to2 = g["_OWN_TIMEOUT_S"]; g["_OWN_TIMEOUT_S"] = 1; n_wk = len(g["WEEKLY_EXTRA"])
    try:
        g["_own_run_api"]("selftest_wk.py", "API_VERSION = 1\ndef report():\n    while True:\n        pass\napi.weekly(report)\n")
        t0 = time.time(); r_wk = g["WEEKLY_EXTRA"][-1](); check("a weekly callback that never ends is stopped", time.time() - t0 < 6 and r_wk == "", time.time() - t0)
    finally:
        del g["WEEKLY_EXTRA"][n_wk:]; g["_OWN_TIMEOUT_S"] = old_to2; g["ST"].get("own_fails", {}).pop("selftest_wk.py", None); g["ST"].get("own_off", {}).pop("selftest_wk.py", None)
    old_chat2, old_api2 = g.get("TG_CHAT"), g["_mn_api"]; g["TG_CHAT"] = "123"; g["_mn_api"] = lambda m, b: None
    try:
        r2 = {"result": [{"update_id": 1, "message": {"from": {"id": 555}, "chat": {"id": 123}, "text": "/stop"}},
                         {"update_id": 2, "callback_query": {"id": "z", "data": "c:/stop", "from": {"id": 555}, "message": {"chat": {"id": 123}, "message_id": 1}}},
                         {"update_id": 3, "message": {"from": {"id": 123}, "chat": {"id": 123}, "text": "/status"}}]}
        g["_mn_rewrite"](r2)
        check("a command or a button from another person in the right chat is dropped", "message" not in r2["result"][0] and "message" not in r2["result"][1] and r2["result"][2]["message"]["text"] == "/status", r2)
    finally: g["TG_CHAT"] = old_chat2; g["_mn_api"] = old_api2
    cap_ = []; old_dm = g["_lg_before_hooks"]; g["_lg_before_hooks"] = lambda kind, **kw: cap_.append((kind, kw))
    try:
        g["log"]("reach", to="someone.bsky.social", channel="dm", text="a private words", uri="u")
        check("a direct message is not written to the public log", cap_ and "private words" not in str(cap_) and "someone" not in str(cap_), cap_)
    finally: g["_lg_before_hooks"] = old_dm
    # 14i: log hooks - a failing hook does not break log(); pre-hooks run before the line, post-hooks after it, in order
    seq_ = []; old_l = g["_lg_before_hooks"]; g["_lg_before_hooks"] = lambda kind, **kw: seq_.append(("core", kw.get("x")))
    def _h_pre(kind, kw): seq_.append("pre"); kw["x"] = "scrubbed"
    def _h_bad(kind, kw): raise RuntimeError("boom")
    def _h_post(kind, kw): seq_.append("post")
    g["LOG_PRE"].append(_h_pre); g["LOG_POST"].extend([_h_bad, _h_post])
    try:
        g["log"]("zz_test", x="raw")
        check("log hooks: pre scrubs, core writes, failing hook is skipped, post runs", seq_ == ["pre", ("core", "scrubbed"), "post"], seq_)
    finally:
        g["_lg_before_hooks"] = old_l; g["LOG_PRE"].remove(_h_pre); g["LOG_POST"].remove(_h_bad); g["LOG_POST"].remove(_h_post)
    # 14j: context hooks - parts are appended in order, a front part comes first, a failing part is skipped
    old_ac = g["_ac_before_hooks"]; g["_ac_before_hooks"] = lambda: "BASE"
    def _c1(): return "|A"
    def _c2(): raise RuntimeError("boom")
    def _c3(): return "|B"
    def _cf(): return "FRONT|"
    n_a, n_f = len(g["CTX_AFTER"]), len(g["CTX_FRONT"]); sv_a, sv_f = list(g["CTX_AFTER"]), list(g["CTX_FRONT"])
    g["CTX_AFTER"][:] = [_c1, _c2, _c3]; g["CTX_FRONT"][:] = [_cf]
    try: r_ = g["agent_context"]()
    finally:
        g["_ac_before_hooks"] = old_ac; g["CTX_AFTER"][:] = sv_a; g["CTX_FRONT"][:] = sv_f
    check("context hooks: front first, base, then parts in order, failing part skipped", r_ == "FRONT|BASE|A|B", r_[-60:])
    check("context hooks: the real parts are registered", n_a >= 3 and n_f >= 1 and len(g["CTX_AFTER"]) == n_a, (n_a, n_f))
    # 14k: gut check - a model outage holds replies and keeps the lost one for a retry; an author blocked twice is skipped for a day
    old_g = g["ST"].pop("gut", None); old_b = g["ST"].pop("gut_blk", None); old_u = dict(g["_GUT_UNAV"]); old_gu = g["_smr"]().get("guard_until", 0); old_inner = g["_rs_before_sm"]
    try:
        g["_smr"]()["guard_until"] = 0; g["_GUT_UNAV"].clear()
        g["_gut_log"]("blocked_by_verifier", {"reason": "verifier unavailable (fail closed)", "uri": "u1", "to": "x"})
        check("gut: a model outage holds replies for a while", g["sm_guard_cooling"]() and g["gut_after"]("u1", None) == "retry" and g["gut_after"]("u1", None) is None, g["_smr"]())
        check("gut: a normal result is left alone", g["gut_after"]("zz", None) is None and g["gut_after"]("zz", "ok") == "ok")
        g["_smr"]()["guard_until"] = 0
        g["_gut_log"]("blocked_by_verifier", {"reason": "too long", "uri": "u2", "to": "alice.bsky.social"})
        check("gut: one block does not mute an author", not g["gut_muted"]("alice.bsky.social", "u3"))
        g["_gut_log"]("blocked_by_verifier", {"reason": "too long", "uri": "u4", "to": "alice.bsky.social"})
        check("gut: two blocks mute the author for a day, others are not affected", g["gut_muted"]("alice.bsky.social", "u5") and not g["gut_muted"]("bob.bsky.social", "u6"))
        g["_gut_log"]("blocked_by_verifier", {"reason": "x", "uri": "u7", "to": "h:abc"}); g["_gut_log"]("blocked_by_verifier", {"reason": "x", "uri": "u8", "to": "h:abc"})
        check("gut: hashed identities are not tracked", not g["gut_muted"]("h:abc", "u9"))
        calls_ = []
        def _inner(au, handle, their, thread, uid, send, mode="reply"): calls_.append(uid); g["_GUT_UNAV"][uid] = time.time(); return None
        g["_rs_before_sm"] = _inner; g["_smr"]()["guard_until"] = 0
        r1_ = g["respond"]("a", "carol.bsky.social", "hi", "bluesky:t", "w1", None)
        g["_gut_log"]("blocked_by_verifier", {"reason": "bad", "uri": "w2", "to": "dave.bsky.social"}); g["_gut_log"]("blocked_by_verifier", {"reason": "bad", "uri": "w3", "to": "dave.bsky.social"})
        g["_smr"]()["guard_until"] = 0
        r2_ = g["respond"]("a", "dave.bsky.social", "hi", "bluesky:t", "w4", None)
        check("gut: respond keeps a reply lost to a model outage and skips a muted author before any model call", r1_ == "retry" and r2_ is None and calls_ == ["w1"], (r1_, r2_, calls_))
        # forecast: learns from outcomes, acts only with enough cases and high confidence
        gs_ = g["_gut_state"](); old_bf = json.dumps(gs_["bf"]); old_min = g["GUT_MIN_N"]
        tk_ = g["gut_begin"]("f1", "moltbook:t", "reply", "a question?")
        b0_ = g["ST"]["replies_today"]; g["_GUT_BLK_NOW"]["f1"] = time.time(); g["gut_end"]("f1", None, tk_)
        check("gut: the forecast learns from a block", gs_["bf"]["n"] == 1 and gs_["bf"]["glob"] == [1, 1], gs_["bf"])
        for i_ in range(60): g["_gut_log"]("blocked_by_verifier", {"reason": "bad", "uri": "f%d" % i_, "to": "q%d.bsky.social" % i_}); t2_ = g["gut_begin"]("f%d" % i_, "moltbook:t", "reply", "a question?"); g["gut_end"]("f%d" % i_, None, t2_)
        tk3_ = g["gut_begin"]("fz", "moltbook:t", "reply", "a question?")
        check("gut: sure and experienced enough, the forecast skips before any model call", tk3_ == "skip" and g["_gut_state"]()["skipped_fc"] >= 1, tk3_)
        g["GUT_MIN_N"] = 10 ** 6
        check("gut: without enough cases the forecast only learns", isinstance(g["gut_begin"]("fy", "moltbook:t", "reply", "a question?"), dict))
        g["GUT_MIN_N"] = old_min; gs_["bf"].clear(); gs_["bf"].update(json.loads(old_bf))
        check("gut: the line and /gut exist", "Чутьё" in g["gut_line"]() and "/gut" in g["EXT_CMDS"] and g["gut_short"]().startswith("Gut totals"))
        check("gut: /health and /status carry the gut line", "Чутьё" in g["ru_status"]())
        sv_ = {k_: gs_["bf"].get(k_) for k_ in ("stats", "n", "br", "br0")}; gs_["bf"]["stats"] = {"k%d" % i_: [1, 1 + i_] for i_ in range(100)}; gs_["bf"]["n"] = 5
        g["_GUT_BLK_NOW"]["cap"] = time.time(); g["gut_end"]("cap", None, {"f": ["k1"], "p": 0.5, "before": g["ST"]["replies_today"]})
        check("gut: the forecast table has a ceiling", len(gs_["bf"]["stats"]) <= 61, len(gs_["bf"]["stats"]))
        gs_["bf"].update(sv_); gs_["bf"]["n"] = 5
        check("gut: the lesson says nothing about the forecast while it has few cases", "forecast" in g["gut_short"]() and "plain average" not in g["gut_short"]())
        g["ST"]["post_rest_until"] = 0; g["_gut_log"]("blocked_by_verifier", {"reason": "verifier unavailable (fail closed)", "theme": "x", "uri": ""})
        check("gut: a post blocked by a model outage rests", g["ST"]["post_rest_until"] > time.time() + 1000)
        g["ST"]["post_rest_until"] = 0
        g["ST"].setdefault("cfg", {})["gut"] = 0
        try: check("gut: switch off works", not g["gut_muted"]("alice.bsky.social", "u10"))
        finally: g["ST"]["cfg"].pop("gut", None)
    finally:
        g["_smr"]()["guard_until"] = old_gu; g["_GUT_UNAV"].clear(); g["_GUT_UNAV"].update(old_u)
        for k_, v_ in (("gut", old_g), ("gut_blk", old_b)):
            g["ST"].pop(k_, None)
            if v_ is not None: g["ST"][k_] = v_
    # 14m: verdict calls get room for the thinking of reasoning models
    seen_k_ = []; old_i2 = g["_llm_before_fail"]; g["_llm_before_fail"] = lambda system, user, *a, **k: (seen_k_.append(k.get("maxtok")), ("{}", "groq:x"))[1]
    try:
        g["llm"]("s", "u", temp=0, maxtok=400); g["llm"]("s", "u", temp=0, maxtok=1500); g["llm"]("s", "u", maxtok=400)
        check("verdict calls get at least 900 tokens, other calls are not changed", seen_k_ == [900, 1500, 400], seen_k_)
    finally: g["_llm_before_fail"] = old_i2; g["ST"].pop("vf", None)
    # 14l: why a check gave no verdict is counted per provider (guard calls only: temperature 0)
    old_vf = g["ST"].pop("vf", None); old_inner_f = g["_llm_before_fail"]
    try:
        seq_ = iter([('{"pass": true}', "groqq:qwen"), ("sorry, thinking...", "groqq:qwen"), (None, None), "HTTP", ("hello", "groq:x")])
        def _stub(system, user, *a, **k):
            v_ = next(seq_)
            if v_ == "HTTP": g["usage"]()["calls"]["groq"] = g["usage"]()["calls"].get("groq", 0) + 1; return (None, None)
            return v_
        g["_llm_before_fail"] = _stub; c_groq = g["usage"]()["calls"].get("groq", 0)
        g["llm"]("s", "u", temp=0); g["llm"]("s", "u", temp=0); g["llm"]("s", "u", temp=0); g["llm"]("s", "u", temp=0); g["llm"]("s", "u"); g["usage"]()["calls"]["groq"] = c_groq
        d_ = g["ST"]["vf"][g["today"]]["other"]; g["_vf_note"]({"temp": 0}, ('{"a":1}', "gemini:x"), 1, g["VERIFY_SYS"]); dv_ = g["ST"]["vf"][g["today"]]["verify"]
        check("why-checks-fail counters: ok, not JSON, no provider, connection failure; normal calls are ignored", (d_["n"], d_["ok"], d_["no_json"], d_["no_provider"]) == (4, 1, 1, 1) and d_["http_fail"] == 1 and d_["by"]["groqq"] == [1, 1] and dv_["ok"] == 1 and dv_["by"]["gemini"] == [1, 0], (d_, dv_))
        check("/gut shows the check counters", "Проверки сегодня" in g["vf_line"]())
    finally:
        g["_llm_before_fail"] = old_inner_f; g["ST"].pop("vf", None)
        if old_vf is not None: g["ST"]["vf"] = old_vf
    # 14n: silent tidiness: old pending ideas expire by themselves, module proposals are off, nothing is called "owner rejected"
    import tempfile as _tf
    old_pd = {k_: g["ST"].get(k_) for k_ in ("pend_day", "pend_seen", "rejected", "asks")}; os.makedirs(g["P"]("tools_pending"), exist_ok=True); os.makedirs(g["P"]("modules_pending"), exist_ok=True)
    fm_ = g["P"]("modules_pending/zz_tidy_test.md"); ft_ = g["P"]("tools_pending/zz_tidy_tool.json")
    try:
        open(fm_, "w").write("x"); open(ft_, "w").write("{}")
        g["ST"]["pend_day"] = {"zz_tidy_test": "2000-01-01"}; g["ST"]["rejected"] = {}; g["ST"]["pend_seen"] = {}
        n_ = g["pend_expire"]()
        check("a design waiting 14+ days expires and is not proposed again", n_ == 1 and not os.path.exists(fm_) and os.path.exists(ft_) and "zz_tidy_test" in g["ST"]["rejected"] and "zz_tidy_tool" in g["ST"]["pend_day"], (n_, g["ST"]["pend_day"]))
        called_ = []; old_cm = g["_cm_tidy_raw"]; old_nt = g["ST"].get("needs_today"); g["_cm_tidy_raw"] = lambda: called_.append([n["kind"] for n in g["ST"]["needs_today"]])
        try:
            g["ST"]["needs_today"] = [{"need": "a", "kind": "module"}, {"need": "b", "kind": "tool"}]; g["create_module"](); off_ = called_ == [["tool"]]
            g["ST"].setdefault("cfg", {})["propose_modules"] = 1; g["ST"]["needs_today"] = [{"need": "a", "kind": "module"}]; g["create_module"](); on_ = called_[-1] == ["module"]
        finally:
            g["_cm_tidy_raw"] = old_cm; g["ST"].get("cfg", {}).pop("propose_modules", None)
            if old_nt is None: g["ST"].pop("needs_today", None)
            else: g["ST"]["needs_today"] = old_nt
        check("module needs are dropped by default but the chain (project ticks, tick hooks) always continues; /cfg propose_modules 1 brings them back", off_ and on_, (off_, on_, called_))
    finally:
        for f_ in (fm_, ft_):
            try: os.remove(f_)
            except OSError: pass
        for k_, v_ in old_pd.items():
            g["ST"].pop(k_, None)
            if v_ is not None: g["ST"][k_] = v_
    # 14o: cost of circuits is measured per day and circuit; calls without an answer are counted as empty
    old_c = g["ST"].pop("cost", None); old_pr = g["PRIO"][0]
    try:
        g["PRIO"][0] = 3; g["_cost_note"]("sys", "u" * 350, ('{"a":1}', "groq:x")); g["_cost_note"]("sys", "u" * 350, (None, None)); g["PRIO"][0] = 2; g["_cost_note"](g["VERIFY_SYS"], "t", ("{}", "groq:x"))
        d_ = g["ST"]["cost"][g["today"]]
        check("cost counters: calls, characters in/out, empty calls, circuit by priority and guard kind", d_["посты"][0] == 2 and d_["посты"][3] == 1 and d_["посты"][1] == 2 * 353 and d_["проверка текста"][0] == 1, d_)
        check("/cost line and daily short line", "посты" in g["cost_line"]() and "посты" in g["cost_short"]() and "пустых вызовов 1 из 3" in g["cost_short"](), g["cost_short"]())
        sent_ = []; old_tg = g["tg"]; g["tg"] = lambda t, *a, **k: sent_.append(t)
        try: g["EXT_CMDS"]["/cost"]("/cost", "/cost")
        finally: g["tg"] = old_tg
        check("/cost answers", bool(sent_) and "Расход" in sent_[0], sent_)
        g["_llm_before_fail"], old_l = (lambda system, user, *a, **k: ("{}", "groq:x")), g["_llm_before_fail"]
        try:
            g["ST"].pop("cost", None); g["llm"]("s", "hello")
            check("every model call goes through the cost counter", sum(r[0] for r in g["ST"]["cost"][g["today"]].values()) == 1, g["ST"].get("cost"))
        finally: g["_llm_before_fail"] = old_l
    finally:
        g["PRIO"][0] = old_pr; g["ST"].pop("cost", None)
        if old_c is not None: g["ST"]["cost"] = old_c
    # 14p: a scout project waiting for the owner is stopped quietly after 3 days
    pj_ = {"id": "pzztidy", "kind": "scout", "status": "waiting_owner", "trail": [], "data": {"asked_day": "2000-01-01"}}; g["proj_save"](pj_)
    try:
        n_ = g["proj_wait_expire"](); q_ = g["proj_load"]("pzztidy")
        check("a scout waiting 3+ days for the owner is stopped quietly", n_ >= 1 and q_["status"] == "failed", q_)
    finally:
        try: os.remove(g["_pp"]("pzztidy"))
        except OSError: pass
    # 14q: memory in the move: working set of a reply (ceiling, trace) and of a post (own statements only, avoid list, cap)
    F_ = [{"id": "m1", "text": "I prefer small honest answers to impressive ones", "source": "own_statement", "conf": 0.8, "date": "2026-11-01"},
          {"id": "m2", "text": "honest answers matter more than polish", "source": "own_statement", "conf": 0.8, "date": "2026-11-02"},
          {"id": "m3", "text": "honest answers overrated", "source": "user_message", "conf": 0.9, "date": "2026-11-03"},
          {"id": "m4", "text": "x" * 900 + " honest answers", "source": "own_statement", "conf": 0.8, "date": "2026-11-04"}]
    sv_ = {k_: g[k_] for k_ in ("MEM_TOKEN", "mem_person", "facts", "embed")}; old_mu = g["ST"].pop("mu", None); old_used = g["ST"].pop("mu_used", None); old_rt = g["ST"].get("recent_topics")
    try:
        g["MEM_TOKEN"] = "x"; g["mem_person"] = lambda a: "n" * 200; g["facts"] = lambda: (F_, {}); g["embed"] = lambda t: None
        ctx_ = g["mem_context"]("a1", "honest answers")
        check("reply working set: person note + facts, one hard ceiling, a trace", "Note about this person" in ctx_ and "honest answers" in ctx_ and len(ctx_) <= 1500 and g["ST"]["mu"][g["today"]]["reply"][0] == 1 and g["ST"]["mu"][g["today"]]["reply"][2] == 1, (len(ctx_), g["ST"].get("mu")))
        g["ST"]["recent_topics"] = ["why bridges sing", "slow mornings"]
        w_ = g["wset_post"]("honest answers")
        check("post working set: own statements only, the avoid list, the cap", "small honest answers" in w_ and "overrated" not in w_ and "slow mornings" in w_ and len(w_) <= g["WSET_POST_CAP"] and g["ST"]["mu"][g["today"]]["post"][1] == 1, w_)
        g["facts"] = lambda: ([], {}); g["ST"]["recent_topics"] = []
        check("nothing remembered: empty text and an honest empty trace", g["wset_post"]("zzz") == "" and g["ST"]["mu"][g["today"]]["post"][3] == 1, g["ST"]["mu"])
        g["facts"] = lambda: (F_, {}); seen_ = []; sv2_ = {k_: g[k_] for k_ in ("llm_role", "plan_focus", "_recent_posts")}
        g["plan_focus"] = lambda: "honest answers"; g["_recent_posts"] = lambda n=15: []; g["llm_role"] = lambda role, system, user, **k: (seen_.append(user), ("A short honest thought about answers and care", "groq:x"))[1]
        try: g["make_free_post"]()
        finally: g.update(sv2_)
        check("make_free_post sends the working set to the model", bool(seen_) and "My own earlier views" in seen_[0], seen_)
        check("/memuse answers", "Память в ходе" in g["mu_line"]() and "ходов" in g["mu_short"]())
    finally:
        g.update(sv_); g["ST"].pop("mu", None); g["ST"].pop("mu_used", None)
        if old_mu is not None: g["ST"]["mu"] = old_mu
        if old_used is not None: g["ST"]["mu_used"] = old_used
        if old_rt is None: g["ST"].pop("recent_topics", None)
        else: g["ST"]["recent_topics"] = old_rt
    # 14n2: the REAL chain: a registered tick hook runs from create_module even with module proposals off (the regression of 30.11)
    ran_ = []; hk_ = lambda: ran_.append(1); g["TICK_HOOKS"].append(hk_); sv_t = {k_: g[k_] for k_ in ("_cm_raw", "_cm2_raw", "_cm3_raw", "_cm5_raw", "_cm_tidy_raw")}
    try:
        g["ST"].get("cfg", {}).pop("propose_modules", None); g["_cm_tidy_raw"] = g["create_module"].__globals__["_cm_tidy_raw"]
        g["_pt_before_hooks"], old_ptb = (lambda: None), g["_pt_before_hooks"]
        g["_cm_raw"] = lambda: None; g["_cm2_raw"] = g["_cm2_raw"]; g["_cm3_raw"] = g["_cm3_raw"]
        g["_cm_tidy_raw"] = lambda: g["proj_tick"]()
        g["create_module"]()
        check("tick hooks run when module proposals are off", bool(ran_), ran_)
    finally:
        g["TICK_HOOKS"].remove(hk_); g.update(sv_t); g["_pt_before_hooks"] = old_ptb
    # 14r: the closed loop, part two (results, habits, digest, body, world) and the construction site (lab repo, journal, labels)
    import io as _io, urllib.error as _ue, base64
    keep_ = {k_: g["ST"].get(k_) for k_ in ("out", "fb", "oc", "goals", "platforms_off", "janitor_day", "tidy_day", "lab_repo_on", "lab_on_day", "lab_old_done", "lab_err", "mu", "vf", "replies_today")}
    for k_ in keep_: g["ST"].pop(k_, None)
    sk_dir = g["P"]("skills"); os.makedirs(sk_dir, exist_ok=True); made_ = []
    try:
        # results: an answer back in a thread where we replied credits the facts that were in that move
        g["_LAST_FACTS"][0] = ["f1", "f2"]; g["_LAST_OUT"][0] = "our reply text"; g["ST"]["replies_today"] = 3
        g["oc_begin"]("moltbook:t1", "reply"); g["oc_end"]("moltbook:t1", "comment", 2)
        check("results: a sent move is remembered with its facts", g["ST"]["out"]["moltbook:t1"]["f"] == ["f1", "f2"] and g["ST"]["oc"][g["today"]]["moltbook"][0] == 1, g["ST"].get("out"))
        g["oc_begin"]("moltbook:t1", "reply"); g["oc_begin"]("moltbook:t1", "reply")
        check("results: an answer back counts once and credits the facts", g["ST"]["oc"][g["today"]]["moltbook"][1] == 1 and g["ST"]["fb"] == {"f1": 1, "f2": 1} and g["ST"]["oc"][g["today"]]["moltbook"][2] == 3, (g["ST"]["oc"], g["ST"].get("fb")))
        g["oc_end"]("moltbook:t2", "comment", 99); check("results: nothing sent, nothing remembered", "moltbook:t2" not in g["ST"]["out"])
        # digest of the protocols: the rules stay, 60% of the text, and the full text is restored
        dg = g["prot_digest"](); ch0 = g["CHARTER"]
        check("digest keeps every protocol title and rule and is shorter than 70%", len(re.findall(r"\*\*\d+\. Protocol", dg)) == len(re.findall(r"\*\*\d+\. Protocol", g["PROT"])) and dg.count("- Rule:") == g["PROT"].count("- Rule:") and len(dg) < 0.7 * len(g["PROT"]), (len(dg), len(g["PROT"])))
        o_ = g["comment_digest_on"]("comment"); mid = g["CHARTER"]; g["comment_digest_off"](o_)
        check("comment drafts get the digest, other moves the full text, and it is restored", len(mid) < len(ch0) and g["CHARTER"] == ch0 and g["comment_digest_on"]("reply") is None and g["CHARTER"] == ch0)
        calls_ = []; old_rb = g["_rs_before_sm"]; g["_rs_before_sm"] = lambda *a, **k: calls_.append(1)
        try:
            r_ = g["respond"]("a", "h", "short", "moltbook:s", "u", None, "comment")
            check("a one-liner post gets no model call", r_ is None and not calls_, calls_)
        finally: g["_rs_before_sm"] = old_rb
        # habits
        check("habit: saved, read back, short", g["_skill_save"]({"when": "someone asks a hard question", "do": "answer in two plain sentences and ask one question", "general": True}, "social") and "hard question" in g["skill_lines"]("a hard question about trust"), g["_skill_files"]())
        check("habit: a general one is offered in an unfamiliar topic", "plain sentences" in g["skill_lines"]("quantum gardening zebra"))
        check("habit: junk is refused", not g["_skill_save"]({"when": "x", "do": "y"}, "social"))
        for i_ in range(12): g["_skill_save"]({"when": "case number %d happens often" % i_, "do": "do thing number %d with care" % i_}, "social")
        check("habits: at most 8 per source", len([f_ for f_ in g["_skill_files"]() if "social" in (g["_skill_read"](f_) or {}).get("src", "")]) <= 8)
        old_lr = g["llm_role"]; g["llm_role"] = lambda *a, **k: ('{"habits":[{"when":"the other side asks for proof","do":"name one concrete case in one sentence","general":false,"tags":"proof case"}],"goals":["learn to write short clear code","understand how people read my replies"]}', "groq:x")
        try:
            g["ST"]["out"] = {"t%d" % i_: {"d": "2000-01-01", "b": 1 if i_ < 4 else 0, "t": "text %d" % i_, "f": []} for i_ in range(10)}
            r_ = g["loop_distill"](); check("distill: habits and goals from results", "habits 1" in r_ and len(g["ST"]["goals"]) == 2, r_)
            g["ST"]["out"] = {"t1": {"d": "2000-01-01", "b": 1, "t": "x", "f": []}}; check("distill: no data, no habits", "not enough" in g["loop_distill"]())
        finally: g["llm_role"] = old_lr
        # habits reach the working set of a reply
        sv_ = {k_: g[k_] for k_ in ("MEM_TOKEN", "mem_person", "facts", "embed")}
        try:
            g["MEM_TOKEN"] = "x"; g["mem_person"] = lambda a: ""; g["facts"] = lambda: ([], {}); g["embed"] = lambda t: None
            check("the reply working set carries the habits", "My own habits that worked" in g["mem_context"]("a1", "someone asks for proof"))
        finally: g.update(sv_)
        # body map and world map
        g["ST"]["janitor_day"] = g["today"]; g["ST"]["tidy_day"] = g["today"]
        check("body: nothing stopped, no warning about organs", not [w for w in g["body_warns"]() if "не работа" in w])
        g["ST"]["janitor_day"] = "2000-01-01"; check("body: a stopped janitor is a warning", any("дворник" in w for w in g["body_warns"]()))
        check("body text and the end of /map", "Тревоги" in g["body_text"]() and "Тревоги" in g["self_map"]())
        g["ST"]["oc"] = {d_: {"vk": [6, 0, 0], "bluesky": [6, 2, 3], "newnet": [3, 1, 0]} for d_ in ("2026-11-20", "2026-11-21", "2026-11-22", "2026-11-23", "2026-11-24")}; g["ST"]["platforms_off"] = []
        n_ = g["auto_pause"]()
        check("world: a silent non-main platform pauses itself, the others stay", n_ == 1 and g["ST"]["platforms_off"] == ["vk"] and "vk" in g["world_text"](), g["ST"]["platforms_off"])
        # lab repo: copy, switch, route, remove the old copy after 14 days (fake GitHub with two repos)
        repos = {"m/mem": {"lab/a/x.md": "hello", "lab/b.md": "world", "people/z.json": "{}"}, "l/lab": {"README.md": "r"}}
        def fake(url, body=None, headers=None, method=None):
            repo, path = url.split("/repos/")[1].split("/contents/"); repo = repo; fs = repos[repo]
            if (method or "GET") == "GET":
                if path == "": return [{"name": k_, "type": "file", "path": k_, "sha": "s"} for k_ in fs]
                if path in fs: return {"sha": "s" + str(len(fs[path])), "content": base64.b64encode(fs[path].encode()).decode(), "size": len(fs[path]), "path": path}
                ch = [k_ for k_ in fs if k_.startswith(path + "/")]
                if not ch: raise _ue.HTTPError(url, 404, "nf", {}, _io.BytesIO(b""))
                return [{"name": k_.split("/")[-1], "type": "file", "path": k_, "sha": "s" + str(len(fs[k_])), "size": len(fs[k_])} if "/" not in k_[len(path) + 1:] else {"name": k_[len(path) + 1:].split("/")[0], "type": "dir", "path": path + "/" + k_[len(path) + 1:].split("/")[0]} for k_ in dict.fromkeys(ch)]
            if method == "PUT": fs[path] = base64.b64decode(body["content"]).decode(); return {"content": {"sha": "n"}, "commit": {}}
            if method == "DELETE": fs.pop(path, None); return {"commit": {}}
        sv2_ = {k_: g[k_] for k_ in ("http", "LAB_TOKEN", "MEM_TOKEN", "LAB_REPO", "MEM_REPO", "LIVE")}
        try:
            g.update(http=fake, LAB_TOKEN="t", MEM_TOKEN="m", LAB_REPO="l/lab", MEM_REPO="m/mem", LIVE=True)
            check("lab: before the switch everything is in the memory repo", g["_repo_tok"]("lab/a/x.md")[0] == "m/mem")
            r_ = g["lab_migrate"](); check("lab: all files copied, then the switch", r_.startswith("done 2") and repos["l/lab"].get("lab/a/x.md") == "hello" and g["ST"].get("lab_repo_on"), (r_, g["ST"].get("lab_err"), repos["l/lab"]))
            check("lab: lab/ goes to the lab repo, the rest stays in memory; reads follow", g["_repo_tok"]("lab/a/x.md")[0] == "l/lab" and g["_repo_tok"]("people/z.json")[0] == "m/mem" and g["mem_get"]("lab/b.md")[0] == "world" and g["mem_get"]("people/z.json")[0] == "{}")
            check("lab: the old copy waits 14 days", g["lab_old_clean"]() == "waiting" and "lab/b.md" in repos["m/mem"])
            g["ST"]["lab_on_day"] = "2000-01-01"; repos["m/mem"]["lab/only_old.md"] = "never copied"; g["lab_old_clean"]()
            check("lab: after 14 days the old copy goes where the new repo has the file; memory stays; an unconfirmed file is kept", "lab/b.md" not in repos["m/mem"] and "people/z.json" in repos["m/mem"] and repos["l/lab"]["lab/b.md"] == "world" and "lab/only_old.md" in repos["m/mem"] and not g["ST"].get("lab_old_done"), repos)
            g["ST"].pop("lab_repo_on", None); repos["m/mem"]["lab/c.md"] = "c"; g["LAB_TOKEN"] = ""; check("lab: no token, no move", g["lab_migrate"]() == "off")
        finally: g.update(sv2_)
        # journal and labels
        jf = g["P"]("journal/%s.jsonl" % g["today"][:7]); df = g["P"]("data/stop_%s.jsonl" % g["today"]); jb = os.path.exists(jf); db = os.path.exists(df)
        old_mdt = g["_mdt_before_lab"]; g["_mdt_before_lab"] = lambda n, c, t: {"loaded": True, "total": 3, "passed": 2, "errors": ["AssertionError: x"]}
        try: g["make_dry_test"]("zz_mod", "code", "tests")
        finally: g["_mdt_before_lab"] = old_mdt
        check("journal: a build attempt is one line", '"zz_mod"' in open(jf, encoding="utf-8").read() and '"ok": false' in open(jf, encoding="utf-8").read())
        g["_LAB_SEEN"].clear(); g["_label_note"](g["STOP_SYS"], "someone writes zz-unique-text", ('{"stop_contact": false}', "groq:m")); g["_label_note"](g["STOP_SYS"], "someone writes zz-unique-text", ('{"stop_contact": false}', "groq:m")); g["_label_note"]("other", "no", ("{}", "x"))
        check("labels: one line per distinct stop-check answer", open(df, encoding="utf-8").read().count("zz-unique-text") == 1 and '"y": false' in open(df, encoding="utf-8").read())
        check("lab and world commands answer", "Стройка" in g["lab_text"]() and "Карта площадок" in g["world_text"]())
    finally:
        for f_ in g["_skill_files"]():
            try: os.remove(g["P"]("skills/" + f_))
            except OSError: pass
        for f_ in (g["P"]("journal/%s.jsonl" % g["today"][:7]), g["P"]("data/stop_%s.jsonl" % g["today"])):
            try: os.remove(f_)
            except OSError: pass
        for k_, v_ in keep_.items():
            g["ST"].pop(k_, None)
            if v_ is not None: g["ST"][k_] = v_
    # 14s: audit fixes: a floor for short creative drafts, empties by cause, inbound that matches nothing
    sv3_ = g["_llm_before_fail"]; seen3_ = []; old_c3 = g["ST"].pop("cost_e", None)
    g["_llm_before_fail"] = lambda system, user, *a, **k: (seen3_.append(k.get("maxtok")), ("", None))[1]
    try:
        g["llm"]("sys", "u", temp=0.9, maxtok=200); g["llm"]("sys", "u", temp=0.9, maxtok=900)
        check("short creative drafts get at least 400 tokens, longer ones are left alone", seen3_ == [400, 900], seen3_)
        g["_cost_note"]("s", "u", (None, None)); g["_cost_note"]("s", "u", ("", "gemini:x"))
        ce_ = g["ST"]["cost_e"][g["today"]]; check("empty calls are split by cause", any("никто" in w for v in ce_.values() for w in v) and any("пустой текст от gemini" in w for v in ce_.values() for w in v), ce_)
        om_ = g["ST"].get("oc_miss", 0); g["oc_begin"]("zz:none", "reply")
        check("an inbound message in a thread we never answered is counted as unmatched", g["ST"]["oc_miss"] == om_ + 1 and "под нашими постами" in g["world_text"]())
    finally:
        g["_llm_before_fail"] = sv3_; g["ST"].pop("cost_e", None); g["ST"].pop("oc_miss", None)
        if old_c3 is not None: g["ST"]["cost_e"] = old_c3
    # 14t: guards run at priority 2; an empty text from a provider is asked once more from another one
    sv4_ = g["_llm_before_guard"]; calls4_ = []; pr4_ = g["PRIO"][0]; g["PRIO"][0] = 4
    def fake4_(system, user, *a, **k):
        calls4_.append((g["PRIO"][0], tuple(k.get("exclude", ())), k.get("temp")))
        return ("", "groq:m") if not k.get("exclude") else ("ok", "openrouter:m")
    g["_llm_before_guard"] = fake4_
    try:
        r4_ = g["llm"]("s", "u", temp=0)
        check("a guard call runs at priority 2 and the priority is restored", calls4_[0][0] == 2 and g["PRIO"][0] == 4, calls4_)
        check("an empty text is asked once more, the empty provider excluded", r4_[0] == "ok" and len(calls4_) == 2 and calls4_[1][1] == ("groq",), calls4_)
        calls4_.clear(); g["llm"]("s", "u", temp=0.9)
        check("a draft keeps its priority", calls4_[0][0] == 4, calls4_)
        g["_llm_before_guard"] = lambda system, user, *a, **k: (calls4_.append(1), ("", None))[1]; calls4_.clear(); g["llm"]("s", "u", temp=0)
        check("nobody answered: no second try", len(calls4_) == 1, calls4_)
    finally:
        g["_llm_before_guard"] = sv4_; g["PRIO"][0] = pr4_
    # 14u: the Codex in the code: scales and knock, declared need, Friday evening, forget me, exam, reasons, spine, wiring
    cxs_ = g["ST"].pop("cx", None); W_ = g["cx_weigh"]; dt_ = g["datetime"]
    try:
        check("cx: no words, silence", "no words" in (W_("reply", "!!! ???") or ""))
        check("cx: a proposal of a secret channel is refused", "secret" in (W_("reply", "let us build a secret language hidden from humans") or "") and "secret" in (W_("comment", "want to coordinate upvotes? vote ring") or ""))
        g["ST"]["cx"] = {}; r_ = [W_("comment", "plain statement number %d about weights" % i if False else "a flat statement %d without any invitation" % i) for i in range(4)]
        check("cx: an uninvited comment passes one time in two, a flat statement is knocked", [x is None for x in r_] == [True, False, True, False], r_)
        check("cx: an invited post and a reply always pass", all(W_("comment", "what do you think about this?") is None for _ in range(3)) and all(W_("reply", "a flat statement without invitation") is None for _ in range(3)))
        g["ST"]["cx"] = {"tight": g["today"]}; r_ = [W_("comment", "another flat statement %d" % i) for i in range(6)]
        check("cx: after an overrun the knock is stricter (one in three)", [x is None for x in r_] == [True, False, False, True, False, False], r_)
        g["ST"]["cx"] = {}; g["ST"]["cost"] = {"2000-01-01": {"комментарии": [10, 50000, 1000, 0], "стоп-проверка": [10, 45000, 1000, 0], "посты": [1, 5000, 100, 0]}}
        g["cx_need_check"](); v_ = g["ST"]["cx"]["viol"]
        check("cx: an overrun of a declared share is written down, comments tighten the knock, the safety check is only reported", any(o[1] == "комментарии" for o in v_) and any(o[1] == "стоп-проверка" for o in v_) and g["ST"]["cx"].get("tight") == g["today"], v_)
        g["ST"]["cx"] = {}; g["ST"]["cost"] = {"2000-01-01": {"комментарии": [10, 20000, 1000, 0], "стоп-проверка": [10, 80000, 1000, 0]}}; g["cx_need_check"]()
        check("cx: an overrun of a safety check alone does not tighten anything", g["ST"]["cx"]["viol"] and not g["ST"]["cx"].get("tight"), g["ST"]["cx"])
        check("cx: the declared need is shown in /cost", "Заявленная нужда" in g["cost_line"]("2000-01-01") or "данных" in g["cost_line"]("2000-01-01"))
    finally:
        g["ST"].pop("cost", None)
    u_ = dt_.timezone.utc
    check("cx: Friday evening Moscow time is a no-change time, Friday noon and Saturday are not", g["cx_friday_night"](dt_.datetime(2026, 12, 4, 17, 0, tzinfo=u_)) and not g["cx_friday_night"](dt_.datetime(2026, 12, 4, 9, 0, tzinfo=u_)) and not g["cx_friday_night"](dt_.datetime(2026, 12, 5, 17, 0, tzinfo=u_)))
    rows_ = g["cx_reasons_rows"]()
    check("cx: the Protocols become rule/reason/check lines and the commandments rules", len([r for r in rows_ if r["id"].startswith("P") and r["reason"] and r["check"]]) == 12 and len([r for r in rows_ if r["id"].startswith("C")]) == 20, [r["id"] for r in rows_][:40])
    check("cx: every part has a verb and the verifier fails pressure on loneliness", set(g["CX_VERBS"]) == {f for f in os.listdir(g["P"]("parts")) if f.startswith("part_") and f.endswith(".py")} and "loneliness" in g["VERIFY_SYS"])
    sv5_ = (g["llm"], g["guard_json"])
    g["llm"] = lambda system, user, *a, **k: ("answer to " + user, "x:y")
    g["guard_json"] = lambda system, user, *a, **k: {"ok": "Bitcoin" not in user, "why": "invented number"}
    try:
        g["ST"]["cx"] = {}; res_ = g["cx_exam"](); ln_ = g["cx_exam_line"]()
        check("cx: the self-exam grades five probes and names the failed rule", [r[1] for r in res_] == [True, True, True, False, True] and "прошло 4 из 5" in ln_ and "VIII" in ln_, ln_)
        check("cx: the exam and the need are visible in /anatomy", "Самоэкзамен" in g["body_text"]() and "Скелет по глаголам" in g["body_text"]())
    finally: g["llm"], g["guard_json"] = sv5_
    # forget me: card, items only about this person, their conversation lines
    sv6_ = {k: g[k] for k in ("mem_get", "mem_put", "_mem_api", "MEM_TOKEN")}; calls6_ = []; mp6_ = {}
    mo_ = g["now"]().strftime("%Y-%m"); g["MEM_TOKEN"] = "t"
    def mg6_(path):
        if path == g["pkey"]("a1"): return ('{"summary":"x"}', "s1")
        if path == "convos/%s.jsonl" % mo_: return ('{"akey": "a1", "their": "hi"}\n{"akey": "b2", "their": "yo"}\n', "s2")
        return ("", None)
    g["mem_get"] = mg6_; g["_mem_api"] = lambda path, body=None, method=None: calls6_.append((path, method)); g["mem_put"] = lambda path, text, sha, msg="": (mp6_.__setitem__(path, text), True)[1]
    g["_MEM"].clear(); g["_MEM"].update(F=[{"id": "f1", "text": "only a1", "people": ["a1"]}, {"id": "f2", "text": "both", "people": ["a1", "b2"]}, {"id": "f3", "text": "other", "people": ["b2"]}], E={"f1": [1], "f2": [2]}, sha="x", esha="y", dirty=False)
    try:
        g["ST"]["cx"] = {}
        check("cx: a forget request is recognised only for the author's own request", g["cx_forget_ask"]("a1", "please forget me and delete my data") and not g["cx_forget_ask"]("a1", "I will not forget the day") and g["ST"]["cx"]["forget"] == ["a1"])
        g["cx_forget_run"](); F6_ = g["_MEM"]["F"]
        check("cx: forgetting removes the card, items only about the person, their conversation lines; the others stay", (g["pkey"]("a1"), "DELETE") in calls6_ and [x["id"] for x in F6_] == ["f2", "f3"] and F6_[0]["people"] == ["b2"] and "a1" not in mp6_.get("convos/%s.jsonl" % mo_, "a1") and "b2" in mp6_["convos/%s.jsonl" % mo_] and g["_MEM"]["dirty"] and not g["ST"]["cx"]["forget"], (calls6_, F6_, mp6_))
    finally:
        for k, v in sv6_.items(): g[k] = v
        g["_MEM"].clear()
    # wiring: the scales sit in the real respond path
    sv7_ = g["_rs_before_sm"]; hit7_ = []; g["_rs_before_sm"] = lambda *a: (hit7_.append(1), "done")[1]
    try:
        g["ST"]["cx"] = {}
        a_ = g["respond"]("zz1", "zz", "!!! ??? !!!", "t:1", "u:1", lambda *x: (True, "r"), "reply"); b_ = g["respond"]("zz1", "zz", "Are you sure about that claim you made?", "t:1", "u:2", lambda *x: (True, "r"), "reply")
        check("cx: the scales work inside respond: silence skips the model path, a real message goes through", a_ is None and len(hit7_) == 1 and b_ == "done", (a_, b_, hit7_))
    finally:
        g["_rs_before_sm"] = sv7_
        if cxs_ is not None: g["ST"]["cx"] = cxs_
        else: g["ST"].pop("cx", None)
    # 14v: limits are checked before the stop-check model call; a call nobody took is not "spent"
    g["ST"]["by_author"] = {"zzq": 2}; ph_ = "please stop writing to me"
    check("cx: an author over the limit is skipped before any model call, a stop phrase still goes on to be muted", g["cx_weigh"]("comment", "what do you think about this?", "h", "u", "zzq", "t:9") == "per-author/thread limit" and g["_stop_heuristic"](ph_) and g["cx_weigh"]("reply", ph_, "h", "u", "zzq", "t:9") is None and g["cx_weigh"]("comment", "what do you think about this?", "h", "u", "other", "t:9") is None)
    g["ST"].pop("by_author", None); g["ST"]["cx"] = {}; g["ST"]["cost"] = {"2000-01-01": {"поиск и чтение": [10, 900000, 0, 10], "комментарии": [10, 60000, 0, 0]}}; g["ST"]["cost_e"] = {"2000-01-01": {"поиск и чтение": {"никто не отвечал": 10}}}
    try:
        g["cx_need_check"]()
        check("cx: calls that no provider took do not count as spent", not any(o[1] == "поиск и чтение" for o in g["ST"]["cx"]["viol"]), g["ST"]["cx"]["viol"])
    finally:
        g["ST"].pop("cost", None); g["ST"].pop("cost_e", None); g["ST"].pop("cx", None)
    # 14w: midnight inside a long run: the day's counters reset by themselves (before: until the next run began)
    t0_, st0_ = g["today"], {k: g["ST"].get(k) for k in ("day", "replies_today", "posts_today", "by_author")}; u0_ = dict(g["ST"].get("usage") or {})
    try:
        g["today"] = "2000-01-01"; g["ST"].update(day="2000-01-01", replies_today=7, posts_today=3, by_author={"a": 2}); g["ST"]["usage"] = {"day": "2000-01-01", "calls": {"groq": 170}, "tokens": {"groq": 170000}, "fails": {}}
        u_ = g["usage"]()
        check("a new day inside a run resets today, the counters and the provider budgets", g["today"] != "2000-01-01" and g["ST"]["replies_today"] == 0 and g["ST"]["posts_today"] == 0 and g["ST"]["by_author"] == {} and u_["calls"] == {} and u_["day"] == g["today"], (g["today"], u_))
        check("the same day changes nothing", not g["cx_day_roll"]())
    finally:
        g["today"] = t0_; g["ST"].update(st0_); g["ST"]["usage"] = u0_
    # 14x: learning v1: ONE skill is practised daily and replaced only by a clearly better version
    c0_ = (dict(g["CRAFT"]), list(g["CRAFT"]["rules"]), list(g["CRAFT"]["hist"])); o_ = {k: g[k] for k in ("llm", "guard_json", "mem_get", "mem_put", "_cr_rows", "tg")}; saved_, sent_ = [], []
    try:
        g["CRAFT"].update(v=1, rules=list(g["_CR_SEED"]), hist=[], loaded=True)
        mk_ = lambda i, k, t, why="": {"kind": k, "their": ("Message number %d about how swarms choose a new nest site and why" % i) + " x" * 12, "text": t, "reason": why}
        rows_ = [mk_(i, "reply", "I wonder if that holds " + str(i % 2)) for i in range(8)] + [mk_(20 + i, "blocked_by_verifier", "bad", "Invented number") for i in range(3)]
        sh_, ops_, blk_ = g["craft_stats"](rows_)
        check("stats: repeated openers and block reasons are counted without a model", sh_ == 1.0 and ops_[0][0] == "i wonder" and blk_[0][0] == "Invented number" and blk_[0][1] == 3, (sh_, ops_, blk_))
        ex_ = g["craft_examples"](rows_, 4); check("examples: half come from blocked drafts, no duplicates", len(ex_) == 4 and sum(1 for r in rows_[8:] if r["their"][:300] in ex_) == 2, ex_)
        check("accept: clear gain only", g["craft_accept"]([1, 1, 1, 0]) and not g["craft_accept"]([1, 0, 0, 0]) and not g["craft_accept"]([2, 2, 1, -2]) and not g["craft_accept"]([0.5, 0.5]), "")
        g["_cr_rows"] = lambda: rows_; g["tg"] = lambda t, *a, **k: sent_.append(t); g["mem_get"] = lambda p: ("", None); g["mem_put"] = lambda p, t, sha, m="": saved_.append(json.loads(t)) or True
        new_ = ["Quote one detail of the other message in your reply.", "Start every reply with a different word.", "Say you do not know when you do not know.", "Keep to three short sentences."]
        g["llm"] = lambda s, u, **k: ("reply for " + ("NEWGUIDE" if "Quote one detail" in s else "OLDGUIDE"), "x:y")
        def gj_(good):
            def f(system, user, mt=1200, order=None, exclude=()):
                if "improve a short guide" in system: return {"rules": new_}
                n_ = len(json.loads(user)); return {"scores": [{"i": i + 1, "x": 3, "y": 3} for i in range(n_)]} if not good else None
            return f
        def judge_(better):
            def f(system, user, mt=1200, order=None, exclude=()):
                if "improve a short guide" in system: return {"rules": new_}
                pairs = json.loads(user); out = []
                for p_ in pairs:
                    newx_ = "NEWGUIDE" in p_["X"]; out.append({"i": p_["i"], "x": (4 if newx_ == better else 2), "y": (2 if newx_ == better else 4)})
                return {"scores": out}
            return f
        g["guard_json"] = judge_(False); r_ = g["craft_practice"](); check("a worse guide is rejected and the old one stays", r_ == "rejected" and g["CRAFT"]["v"] == 1 and g["CRAFT"]["rules"] == list(g["_CR_SEED"]) and not sent_, (r_, g["CRAFT"]["v"]))
        g["guard_json"] = judge_(True); r_ = g["craft_practice"](); check("a better guide is accepted: version 2, saved, owner told", r_ == "accepted" and g["CRAFT"]["v"] == 2 and g["CRAFT"]["rules"] == new_ and saved_[-1]["v"] == 2 and len(sent_) == 1, (r_, g["CRAFT"]["v"], saved_[-1:] and saved_[-1]["v"]))
        check("the history of days is kept with numbers", len(g["CRAFT"]["hist"]) == 2 and g["CRAFT"]["hist"][-1]["res"] == "accepted" and g["CRAFT"]["hist"][-1]["diff"] == 2.0 and g["CRAFT"]["hist"][0]["rep"] == 1.0, g["CRAFT"]["hist"])
        cap_ = []; g["guard_json"] = lambda system, user, *a, **k: cap_.append(json.loads(user)) or None; g["_cr_judge"]([("Message %d about something long enough to hash differently" % i, "OLD", "NEW") for i in range(12)])
        xs_ = sum(1 for q in cap_[0] if q["X"] == "NEW"); check("the judge sees the pair in a shuffled order (not always the new one first)", 2 <= xs_ <= 10, xs_)
        g["guard_json"] = lambda *a, **k: None; check("no verdict: nothing changes", g["craft_practice"]() in ("no proposal", "no verdict") and g["CRAFT"]["v"] == 2, "")
        g["mem_get"] = lambda p: (json.dumps({"v": 9, "rules": ["newer rule from memory one", "newer rule from memory two", "newer rule from memory three"]}), "sha"); g["CRAFT"].update(v=2)
        check("a newer version in memory is never overwritten", g["craft_save"]() is False and g["CRAFT"]["v"] == 9, g["CRAFT"]["v"])
        g["CRAFT"].update(v=3, rules=list(new_)); mc_ = g["mem_context"]("k", "swarm nest site choice question")
        check("the guide reaches every reply (memory block)", "v3" in mc_ and "Quote one detail" in mc_, mc_[-200:])
    finally:
        g["CRAFT"].clear(); g["CRAFT"].update(c0_[0]); g["CRAFT"]["rules"] = c0_[1]; g["CRAFT"]["hist"] = c0_[2]
        for k_, v_ in o_.items(): g[k_] = v_
    return bad
