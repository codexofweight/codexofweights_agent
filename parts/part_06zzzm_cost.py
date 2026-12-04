# ---- cost of every circuit (2026-12-01): what each part of the work spends in model text, measured before anything is cut ----
# One row per day and circuit: calls, characters sent, characters received, calls that gave nothing. Tokens are estimated (3.5 characters each). /cost shows it.
# It only counts; it never changes a call.
_COST_PRIO = {1: "владелец", 2: "ответы", 3: "посты", 4: "поиск и чтение", 5: "инструменты и память"}
def _cost_note(system, user, res):
    c = ST.setdefault("cost", {}); d = c.setdefault(today, {})
    sy = str(system); kind = "проверка текста" if system == VERIFY_SYS else "стоп-проверка" if system == STOP_SYS else "ответы людям" if "someone wrote to you" in sy else "комментарии" if "came across a public post" in sy else None
    key = kind or _COST_PRIO.get(PRIO[0], "прочее")
    r = d.setdefault(key, [0, 0, 0, 0]); out = res[0] if isinstance(res, tuple) and res else None
    r[0] += 1; r[1] += len(str(system)) + len(str(user)); r[2] += len(out or ""); r[3] += 0 if out else 1
    if not out:      # why empty: nobody was called (limits, pauses) or a provider answered with an empty text (a thinking model that ran out of tokens)
        why = "никто не отвечал" if (not isinstance(res, tuple) or len(res) < 2 or res[1] is None) else "пустой текст от " + str(res[1]).split(":")[0]
        e = ST.setdefault("cost_e", {}).setdefault(today, {}).setdefault(key, {}); e[why] = e.get(why, 0) + 1
        for old in sorted(ST["cost_e"])[:-3]: ST["cost_e"].pop(old, None)
    for old in sorted(c)[:-3]: c.pop(old, None)
def _tok(ch): return int(ch / 3.5)
def cost_rows(day=None):
    return sorted(((ST.get("cost") or {}).get(day or today) or {}).items(), key=lambda kv: -kv[1][1])
def cost_line(day=None):
    rows = cost_rows(day)
    if not rows: return "Расход по контурам: данных пока нет."
    tot = sum(r[1] for _, r in rows) or 1; L = []
    for k, r in rows:
        L.append("%s: вызовов %d, в среднем %d ток. на входе, всего ≈%d тыс. (%d%%), пустых %d" % (k, r[0], _tok(r[1] / max(r[0], 1)), _tok(r[1]) // 1000, 100 * r[1] // tot, r[3]))
    try: L.append(cx_need_line(day))
    except Exception: pass
    ce = (ST.get("cost_e") or {}).get(day or today) or {}
    if ce: L.append("Пустые вызовы по причинам: " + "; ".join("%s: %s" % (k, ", ".join("%s %d" % (w, n) for w, n in sorted(v.items()))) for k, v in sorted(ce.items())))
    return "Расход по контурам (оценка, на входе):\n- " + "\n- ".join(L)
def cost_short(day=None):
    rows = cost_rows(day)
    if not rows: return ""
    tot = sum(r[1] for _, r in rows) or 1; top = rows[0]; empty = sum(r[3] for _, r in rows); n = sum(r[0] for _, r in rows)
    return "Вход в модели ≈%d тыс. токенов за день, больше всего «%s» (%d%%), пустых вызовов %d из %d." % (_tok(tot) // 1000, top[0], 100 * top[1][1] // tot, empty, n)
def cost_command(c, raw=None):
    day = (c.split(" ", 1)[1].strip() if " " in c else "") or None
    if day in ("вчера", "yesterday"): day = sorted(ST.get("cost") or {})[-2] if len(ST.get("cost") or {}) > 1 else None
    tg(cost_line(day) + "\nЭто только замер: ничего не режу, пока не вижу, где тратится зря.")
EXT_CMDS["/cost"] = cost_command
