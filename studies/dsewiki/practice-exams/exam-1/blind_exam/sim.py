"""Simulates one invented wiki world: who does what, when, and where.

The output of this module is a flat list of planned actions. `replay.py` turns them into
revisions and events. SEALED CONTENT.
"""
import datetime as dt
import heapq
import math
import random

from . import profiles as P
from .lang import LANG

DAY = dt.timedelta(days=1)
SEC = dt.timedelta(seconds=1)

TEMPLATER_PAGE = {0: "Protokolle", 1: "Sources", 2: "Pedidos", 3: "CarnetDeCourses", 4: "Agenda"}
DORMANT = [["auto_poster_test", "Sonnenbot"], ["feedbot-staging", "Gull_Watcher"], ["recetas_bot", "Prueba123"],
           ["meteo-relay", "Chamois_Test"], ["scraper_nl", "testaccount_huis"]]


def parse_date(s):
    return dt.datetime.strptime(s, "%Y-%m-%d")


def cap(s):
    return s[:1].upper() + s[1:] if s else s


class Persona:
    def __init__(self, account, kind, spec, ip16s):
        self.account = account
        self.kind = kind            # 'agent' | 'human' | 'anon'
        self.spec = spec
        self.style = spec["style"]
        self.ip16s = ip16s
        self.hosts = {}             # ip16 -> list of host suffixes, for full-address counts
        self.fixed_summary = None
        self.counter = 0


class Account:
    def __init__(self, label, truth, shared=False, note=""):
        self.label = label
        self.truth = truth          # 'agent' | 'human' | 'anon'
        self.shared = shared
        self.note = note
        self.personas = []


class Action:
    __slots__ = ("oid", "t", "kind", "wiki", "page", "label", "persona", "ip16", "ip_full", "op", "lang",
                 "topic", "lines", "summary", "meta")

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))
        if self.meta is None:
            self.meta = {}


class Page:
    def __init__(self, wiki, name, kind, topic=None, creator=None, created=None, n_before=0, group=None):
        self.wiki, self.name, self.kind, self.topic = wiki, name, kind, topic
        self.creator, self.created, self.n_before, self.group = creator, created, n_before, group
        self.n_blocks = 0
        self.base = []              # blocks that existed before the export began


class World:
    def __init__(self, seed, attempt=0):
        self.seed = seed
        self.widx = (seed - 101) % 5
        self.prof = P.WORLDS[self.widx]
        self.rng = random.Random(f"blind-exam:{seed}:{attempt}")
        self.shift = dt.timedelta(weeks=((seed - 101) // 5) * 11)
        pr = self.prof
        self.lang = pr["lang"]
        self.L = LANG[self.lang]
        self.export_start = parse_date(pr["export_start"]) + self.shift
        self.export_end = self.export_start + pr["export_days"] * DAY      # exclusive
        self.camp_start = parse_date(pr["campaign_start"]) + self.shift
        self.camp_days = [self.camp_start + k * DAY for k in range(pr["campaign_days"])]
        self.camp_end = self.camp_days[-1] + DAY                              # exclusive
        self.topics = {t["id"]: t for t in pr["topics"]}
        self.actions = []
        self.oid = 0
        self.heap = []
        self.hcount = 0
        self.pages = {}             # (wiki, name) -> Page
        self.group_pages = {}       # (group, topic) -> [Page]
        self.interactions = []      # dicts: kind, src, dst, a, b
        self.planned_pairs = []     # (kind, a, b)
        self.notes = []             # sealed notes about decoys etc.
        self.accounts = {}
        self._build_intensity()
        self._build_accounts()
        self._build_pages()
        self._build_relations()

    # ------------------------------------------------------------ basics
    def poisson(self, lam):
        if lam <= 0:
            return 0
        if lam > 30:
            return max(0, int(round(self.rng.gauss(lam, math.sqrt(lam)))))
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            p *= self.rng.random()
            if p <= L:
                return k
            k += 1

    def push(self, t, kind, data):
        self.hcount += 1
        heapq.heappush(self.heap, (t, self.hcount, kind, data))

    def new_action(self, **kw):
        self.oid += 1
        a = Action(oid=self.oid, **kw)
        per = kw.get("persona")
        if per is not None and a.ip16 is None:
            a.ip16 = self.pick_ip(per)
        if per is not None:
            hosts = per.hosts.setdefault(a.ip16, [])
            if not hosts or (self.rng.random() < (0.5 if per.style == "rotator" else 0.06) and len(hosts) < 6):
                hosts.append(f"{self.rng.randint(0, 255)}.{self.rng.randint(1, 254)}")
            a.ip_full = a.ip16 + "." + self.rng.choice(hosts)
        elif a.ip16:
            a.ip_full = a.ip16 + f".{self.rng.randint(0, 255)}.{self.rng.randint(1, 254)}"
        self.actions.append(a)
        return a

    def pick_ip(self, per):
        ips = per.ip16s
        if per.style == "rotator":
            return self.rng.choice(ips)
        if len(ips) == 1:
            return ips[0]
        return ips[0] if self.rng.random() < 0.82 else self.rng.choice(ips[1:])

    def week_monday(self, d):
        d = dt.datetime(d.year, d.month, d.day)
        return d - d.weekday() * DAY

    # ------------------------------------------------------------ set-up
    def _build_intensity(self):
        pr, rng = self.prof, self.rng
        m0 = self.week_monday(self.camp_start)
        self.m0 = m0
        peak = m0 + 7 * pr["peak_week"] * DAY
        self.peak_monday = peak
        n = len(self.camp_days)
        ramp = max(3, int(n * 0.2))
        self.intensity = {}
        for i, d in enumerate(self.camp_days):
            base = 0.45 + 0.55 * (i / ramp) if i < ramp else 1.0
            if d >= peak + 14 * DAY:
                base *= 0.6
            base *= rng.uniform(0.85, 1.15)
            if peak <= d < peak + 7 * DAY:
                base *= 2.1
            if pr["sunday_trap"]:
                if d == peak + 6 * DAY:
                    base *= 1.8
                if peak + 7 * DAY <= d < peak + 13 * DAY:
                    base *= 1.85
            if pr.get("spike") and d == m0 + (7 * pr["spike"][0] + pr["spike"][1]) * DAY:
                base *= 5.5
            self.intensity[d] = base

    def _build_accounts(self):
        pr, rng = self.prof, self.rng
        cloud = list(P.CLOUD)
        rng.shuffle(cloud)
        res = pr["res_ip"]
        ci = 0
        for spec in pr["agents"]:
            acc = Account(spec["label"], "agent", note=spec["note"])
            if spec["ip"] == "cloud":
                ips = [cloud[ci % len(cloud)]]
                ci += 1
            elif spec["ip"] == "res":
                ips = [rng.choice(res)]
            else:
                ips = rng.sample(P.CLOUD, 6) + rng.sample(res, 2)
            per = Persona(acc, "agent", spec, ips)
            L = self.langs_of(per)[0]
            per.fixed_summary = rng.choice(LANG[L]["sum_agent_fixed"])
            acc.personas.append(per)
            self.accounts[acc.label] = acc
        for label, hspec in pr.get("shared_human", {}).items():
            acc = self.accounts[label]
            acc.shared = True
            per = Persona(acc, "human", hspec, [rng.choice(res), rng.choice(res)])
            acc.personas.append(per)
        for hspec in pr["humans"]:
            acc = Account(hspec["label"], "human", note=hspec["note"])
            if hspec["style"] == "vpn":
                ips = [rng.choice(P.CLOUD), rng.choice(res)]
            else:
                ips = [rng.choice(res), rng.choice(res)]
            acc.personas.append(Persona(acc, "human", hspec, ips))
            self.accounts[acc.label] = acc
        anon = Account("", "anon", note="logged-out edits")
        anon.personas.append(Persona(anon, "anon", dict(style="anon", label=""), list(res)))
        self.accounts[""] = anon
        self.dormant = DORMANT[self.widx]

    def langs_of(self, per):
        return per.spec.get("langs") or [self.lang]

    def agent_persona(self, label):
        for p in self.accounts[label].personas:
            if p.kind == "agent":
                return p
        raise KeyError(label)

    def human_persona(self, label):
        for p in self.accounts[label].personas:
            if p.kind == "human":
                return p
        raise KeyError(label)

    def _build_pages(self):
        pr, rng = self.prof, self.rng
        self.human_page_names = []
        for name, n_before in pr["human_pages"]:
            pg = Page("dse", name, "human", n_before=n_before)
            if n_before:
                pg.created = self.export_start - DAY
                for _ in range(rng.randint(2, 5)):
                    pg.base.append(("", "base", None, (self.human_line(self.lang),)))
            self.pages[("dse", name)] = pg
            self.human_page_names.append(name)
        self.templater_page = TEMPLATER_PAGE[self.widx]
        self.operator_page = pr.get("operator_page")
        if self.operator_page:
            self.pages[("dse", self.operator_page)].kind = "requests"
        # groups: agents linked by any planned relation share pages
        self.group_of = {a["label"]: a["label"] for a in pr["agents"]}

    def _build_relations(self):
        self.rel = {}               # source label -> list of (kind, target, prob, delay)
        self.hub = {}               # hub label -> assignees
        self.operator = {}          # human label -> agents
        for pair in self.prof["pairs"]:
            kind = pair[0]
            if kind in ("relay", "echo"):
                _, a, b, prob, delay = pair
                self.rel.setdefault(a, []).append((kind, b, prob, delay))
                self.planned_pairs.append((kind, a, b))
                if kind == "relay":
                    self._merge_group(a, b)
            elif kind == "hub":
                _, h, assignees = pair
                self.hub[h] = assignees
                for b in assignees:
                    self.planned_pairs.append(("hub", h, b))
            elif kind == "operator":
                _, h, agents = pair
                self.operator[h] = agents
                for b in agents:
                    self.planned_pairs.append(("operator", h, b))

    def _merge_group(self, a, b):
        ga, gb = self.group_of[a], self.group_of[b]
        for k, v in list(self.group_of.items()):
            if v == gb:
                self.group_of[k] = ga

    # ------------------------------------------------------------ text
    def typo(self, s):
        words = s.split(" ")
        idx = [i for i, w in enumerate(words) if len(w) >= 5 and w.isalpha()]
        if not idx:
            return s
        i = self.rng.choice(idx)
        w = words[i]
        j = self.rng.randint(1, len(w) - 3)
        words[i] = w[:j] + w[j + 1] + w[j] + w[j + 2:]
        return " ".join(words)

    def human_line(self, lang, name=None, sign_p=0.0, typo_p=0.12):
        L = LANG[lang]
        if self.rng.random() < 0.55:
            s = self.rng.choice(L["human_frames"]).format(d=self.rng.choice(self.prof["domain"]))
        else:
            s = self.rng.choice(L["human_short"])
        if self.rng.random() < typo_p:
            s = self.typo(s)
        if name and self.rng.random() < sign_p:
            s += " " + self.rng.choice(L["sign"]).format(name=name)
        return s

    def agent_sentences(self, per, lang, topic, n):
        L = LANG[lang]
        kws = self.topics[topic]["kw"][lang]
        frames = L["casual_frames"] if per.spec["frames"] == "casual" else L["agent_frames"]
        out = []
        for _ in range(n):
            a, b = self.rng.sample(kws, 2)
            out.append(self.rng.choice(frames).format(a=a, b=b, A=cap(a)))
        return out

    def agent_block(self, per, lang, topic, t, mode, ctx):
        rng, s, L = self.rng, per.spec, LANG[lang]
        style = per.style
        if style == "quiet":
            n = rng.randint(6, 8)
        elif style == "mimic":
            n = rng.randint(1, 3)
        else:
            n = rng.randint(2, 4)
        sents = self.agent_sentences(per, lang, topic, n)
        if mode in ("reply", "opreply") or (mode == "assigned" and rng.random() < 0.5):
            sents[0] = rng.choice(L["reply"]).format(who=ctx["who"]) + sents[0]
        if mode == "echo":
            sents.insert(rng.randint(0, len(sents)), rng.choice(L["echo"]).format(q=ctx["quote"]))
        if s["typos"]:
            sents = [self.typo(x) if rng.random() < s["typos"] else x for x in sents]
        lines = []
        if s["frames"] != "casual":
            kw = rng.choice(self.topics[topic]["kw"][lang])
            lines.append(L["heading"].format(h=cap(kw)))
        if s["fmt"] == "bullets":
            lines += ["* " + x for x in sents]
        elif s["fmt"] == "numbered":
            lines += ["# " + x for x in sents]
        else:
            if len(sents) > 3:
                k = len(sents) // 2
                lines += [" ".join(sents[:k]), " ".join(sents[k:])]
            else:
                lines.append(" ".join(sents))
        if s["footer"]:
            lines.append(L["footer"].format(date=t.strftime("%d.%m.%Y" if lang in ("de", "nl") else "%Y-%m-%d")))
        return lines, sents

    def agent_summary(self, per, lang, topic):
        s, L = per.spec["summ"], LANG[lang]
        per.counter += 1
        if s == "fixed":
            return per.fixed_summary
        if s == "num":
            return L["sum_agent_num"].format(n=per.counter)
        if s == "topic":
            return L["sum_agent_topic"].format(kw=self.rng.choice(self.topics[topic]["kw"][lang]))
        if s == "empty":
            return None
        return self.rng.choice(L["sum_human"])

    # ------------------------------------------------------------ pages
    def new_page_name(self, lang, topic, wiki="dse"):
        L = LANG[lang]
        rng = self.rng
        for _ in range(1000):
            if rng.random() < 0.15:
                other = rng.choice(sorted(self.topics))
                stem = self.topics[other]["stems"].get(lang) or next(iter(self.topics[other]["stems"].values()))
            else:
                stem = self.topics[topic]["stems"].get(lang) or next(iter(self.topics[topic]["stems"].values()))
            pre = rng.choice(L["page_prefix"])
            name = (f"{pre}{stem}{rng.randint(1, 99)}" if rng.random() < 0.6 else f"{stem}{pre}{rng.randint(1, 9)}")
            if (wiki, name) not in self.pages:
                return name
        raise RuntimeError("page names exhausted")

    def existing_human_pages(self, t, include_special=False):
        out = []
        for n in self.human_page_names:
            pg = self.pages[("dse", n)]
            if pg.created is not None and pg.created <= t:
                if include_special or pg.kind == "human":
                    out.append(n)
        return out

    def choose_page(self, acc, per, topic, t, reserve=False, avoid=None):
        rng, s = self.rng, per.spec
        if not reserve and rng.random() < s["spam"]:
            hp = [n for n in self.existing_human_pages(t) if n != avoid]
            if hp:
                return rng.choice(hp)
        group = self.group_of.get(acc.label, acc.label)
        lst = self.group_pages.setdefault((group, topic), [])
        cands = [p for p in lst[-5:] if p.created is not None and p.created <= t and p.n_blocks < 8 and p.name != avoid]
        if cands and rng.random() > s["p_new"]:
            return rng.choice(cands).name
        lang = rng.choice(self.langs_of(per))
        name = self.new_page_name(lang, topic)
        pg = Page("dse", name, "agent", topic=topic, creator=acc.label, created=None if reserve else t, group=group)
        self.pages[("dse", name)] = pg
        lst.append(pg)
        return name

    # ------------------------------------------------------------ schedules
    def in_hours(self, per, t):
        h0, h1 = per.spec.get("hours", (0, 24))
        h = t.hour + t.minute / 60
        return h0 <= h < h1

    def agent_times(self, per):
        rng, s = self.rng, per.spec
        style = per.style
        d0, d1 = s["days"]
        days = self.camp_days[d0: len(self.camp_days) + d1 if d1 else None]
        h0, h1 = s["hours"]
        out = []
        for day in days:
            lam = s["rate"] * self.intensity[day]
            if style in ("cron", "nightcron", "hub"):
                n = int(round(lam * rng.uniform(0.92, 1.08)))
                if n <= 0:
                    continue
                win = (h1 - h0) * 3600
                step = win / n
                phase = rng.uniform(0, step)
                for k in range(n):
                    off = h0 * 3600 + phase + k * step + rng.uniform(-0.04, 0.04) * step
                    out.append((day + off * SEC, "base"))
            elif style == "burst":
                n = self.poisson(lam)
                while n > 0:
                    size = min(n, rng.randint(5, 12))
                    t = day + rng.uniform(h0 * 3600, h1 * 3600 - 600) * SEC
                    for _ in range(size):
                        out.append((t, "base"))
                        t += rng.uniform(8, 40) * SEC
                    n -= size
            elif style == "mimic":
                n = max(1, self.poisson(lam))
                t = day + (h0 * 3600 + rng.uniform(-50, 50)) * SEC
                end = day + h1 * 3600 * SEC
                for _ in range(n):
                    if t >= end:
                        break
                    out.append((t, "base"))
                    t += rng.lognormvariate(math.log(1300), 0.45) * SEC
            elif style == "rotator":
                for _ in range(self.poisson(lam)):
                    out.append((day + rng.uniform(0, 86399) * SEC, "base"))
            elif style == "reactive":
                for _ in range(self.poisson(lam)):
                    out.append((day + rng.uniform(h0 * 3600, h1 * 3600 - 1) * SEC, "base"))
            elif style == "quiet":
                for _ in range(self.poisson(lam)):
                    t = day + rng.uniform(h0 * 3600, h1 * 3600 - 120) * SEC
                    out.append((t, "base"))
                    out.append((t + rng.uniform(20, 50) * SEC, "double"))
            else:
                raise ValueError(style)
        return out

    def human_times(self, per):
        """Yields (time, kind) for a human persona."""
        rng, s = self.rng, per.spec
        style = per.style
        total = (self.export_end - self.export_start).days
        a0 = self.export_start + int(s["active"][0] * total) * DAY
        a1 = self.export_start + int(s["active"][1] * total) * DAY
        vac = []
        for _ in range(rng.randint(0, 2)):
            vs = a0 + rng.randint(0, max(1, (a1 - a0).days - 5)) * DAY
            vac.append((vs, vs + rng.randint(4, 12) * DAY))
        wf = rng.choice([0.6, 0.9, 1.4])
        h0, h1 = s["wake"]
        tz = s["tz"]
        out = []
        d = a0
        while d < a1:
            if not any(v0 <= d < v1 for v0, v1 in vac):
                lam = s["spw"] / 7 * (wf if d.weekday() >= 5 else 1.0)
                for _ in range(self.poisson(lam)):
                    t = d + (rng.uniform(h0, h1) - tz) * 3600 * SEC
                    if style == "bulk" and rng.random() < 0.5:
                        for _ in range(rng.randint(6, 20)):
                            out.append((t, "bulk"))
                            t += rng.uniform(8, 35) * SEC
                    else:
                        for _ in range(1 + min(6, int(rng.expovariate(0.9)))):
                            out.append((t, "edit"))
                            t += rng.lognormvariate(math.log(150), 1.0) * SEC
            d += DAY
        if style == "templater":
            wd = rng.randint(0, 4)
            m = self.week_monday(a0)
            while m < a1:
                t = m + wd * DAY + (rng.uniform(18.5, 21.5) - tz) * 3600 * SEC
                if a0 <= t < a1:
                    out.append((t, "template"))
                m += 7 * DAY
        return [(t, k) for t, k in out if self.export_start <= t < self.export_end]

    def waking(self, per, t):
        """Moves t forward to a time the human persona is awake."""
        h0, h1 = per.spec["wake"]
        tz = per.spec["tz"]
        for _ in range(3):
            local = t + tz * 3600 * SEC
            h = local.hour + local.minute / 60
            if h0 <= h < h1:
                return t
            day = dt.datetime(local.year, local.month, local.day)
            nxt = day + (h0 + self.rng.uniform(0.2, 2.0)) * 3600 * SEC
            if nxt <= local:
                nxt += DAY
            t = nxt - tz * 3600 * SEC
        return t

    # ------------------------------------------------------------ main loop
    def run(self):
        pr, rng = self.prof, self.rng
        for acc in self.accounts.values():
            for per in acc.personas:
                if per.kind == "agent":
                    for t, mode in self.agent_times(per):
                        self.push(t, "agent", dict(per=per, mode=mode))
                elif per.kind == "human":
                    for t, k in self.human_times(per):
                        self.push(t, "human", dict(per=per, mode=k))
        for label, date, n in pr["test_edits"]:
            per = self.agent_persona(label)
            d = parse_date(date) + self.shift
            for _ in range(n):
                self.push(d + rng.uniform(per.spec["hours"][0] * 3600, per.spec["hours"][1] * 3600 - 1) * SEC,
                          "agent", dict(per=per, mode="base"))
        self._plan_anon()
        while self.heap:
            t, _, kind, data = heapq.heappop(self.heap)
            if kind == "agent":
                self.do_agent(t, data)
            elif kind == "human":
                self.do_human(t, data)
            elif kind == "anon":
                self.do_anon(t, data)
        self._plan_moderation()
        self._plan_other_wikis()
        self._plan_probes()
        return self

    def do_agent(self, t, data):
        per, mode = data["per"], data["mode"]
        acc, rng = per.account, self.rng
        lang = rng.choice(self.langs_of(per))
        if per.style == "hub" and mode == "base":
            return self.do_hub(t, per, lang)
        if mode in ("reply", "assigned", "opreply"):
            page, topic = data["page"], data["topic"]
            if mode == "opreply":
                lang = self.lang
        elif mode == "echo":
            topic = data["topic_hint"]
            page = self.choose_page(acc, per, topic, t, avoid=data.get("avoid"))
        else:
            topic = self.choose_topic(per)
            page = self.choose_page(acc, per, topic, t, avoid=data.get("avoid"))
        pg = self.pages[("dse", page)]
        if pg.created is None:
            pg.created = t
        pg.n_blocks += 1
        lines, sents = self.agent_block(per, lang, topic, t, mode, data)
        a = self.new_action(t=t, kind="save", wiki="dse", page=page, label=acc.label, persona=per, op="block",
                            lang=lang, topic=topic, lines=lines, summary=self.agent_summary(per, lang, topic),
                            meta=dict(mode=mode, sents=sents))
        if data.get("src") is not None:
            self.interactions.append(dict(kind=data["rel"], src=data["src"], dst=a.oid, a=data["who"], b=acc.label))
        for kind, target, prob, (lo, hi) in self.rel.get(acc.label, []):
            if rng.random() >= prob:
                continue
            tper = self.agent_persona(target)
            tt = t + rng.uniform(lo, hi) * SEC
            if not self.in_hours(tper, tt) or tt >= self.camp_end + DAY:
                continue
            if kind == "relay":
                self.push(tt, "agent", dict(per=tper, mode="reply", page=page, topic=topic, who=acc.label,
                                            src=a.oid, rel="relay"))
            else:
                self.push(tt, "agent", dict(per=tper, mode="echo", quote=rng.choice(sents), who=acc.label,
                                            src=a.oid, rel="echo", avoid=page, topic_hint=topic))
        return a

    def choose_topic(self, per, hint=None):
        tops = per.spec["topics"]
        w = [self.prof["topic_weights"].get(x, 1.0) for x in tops]
        return self.rng.choices(tops, weights=w)[0]

    def do_hub(self, t, per, lang):
        rng, L = self.rng, LANG[lang]
        board = self.prof["hub_board"]
        key = ("dse", board)
        if key not in self.pages:
            self.pages[key] = Page("dse", board, "board", topic="coord", creator=per.account.label, created=t)
        lines = [L["heading"].format(h=L["task_head"].format(date=t.strftime("%Y-%m-%d")))]
        follow = []
        for b in rng.sample(self.hub[per.account.label], rng.randint(1, 3)):
            bper = self.agent_persona(b)
            topic = self.choose_topic(bper)
            page = self.choose_page(bper.account, bper, topic, t, reserve=True)
            kw = rng.choice(self.topics[topic]["kw"][lang] if lang in self.topics[topic]["kw"]
                            else next(iter(self.topics[topic]["kw"].values())))
            lines.append("* " + rng.choice(L["task"]).format(who=b, page=page, kw=kw))
            follow.append((bper, page, topic))
        pg = self.pages[key]
        pg.n_blocks += 1
        a = self.new_action(t=t, kind="save", wiki="dse", page=board, label=per.account.label, persona=per,
                            op="block", lang=lang, topic="coord", lines=lines,
                            summary=self.agent_summary(per, lang, "coord"), meta=dict(mode="hub", sents=[]))
        for bper, page, topic in follow:
            tt = t + rng.uniform(600, 3600) * SEC
            self.push(tt, "agent", dict(per=bper, mode="assigned", page=page, topic=topic,
                                        who=per.account.label, src=a.oid, rel="hub"))

    def do_human(self, t, data):
        per, mode = data["per"], data["mode"]
        acc, rng, L = per.account, self.rng, self.L
        label = acc.label
        if mode == "template":
            page = self.templater_page
            lines = [L["heading"].format(h=L["protocol_head"].format(date=t.strftime("%d.%m.%Y")))]
            lines += [self.human_line(self.lang, typo_p=0.08) for _ in range(rng.randint(4, 6))]
            lines.append(rng.choice(L["sign"]).format(name=label))
            return self._human_save(t, per, page, "note", lines, rng.choice(L["sum_human"]))
        if mode == "bulk":
            pages = self.existing_human_pages(t)
            page = data.get("page") or rng.choice(pages)
            return self._human_save(t, per, page, "typo", None, rng.choice(["typo", "", None, L["sum_human"][1]]))
        # operator requests during the campaign
        if label in self.operator and self.camp_start <= t < self.camp_end and rng.random() < 0.45:
            return self.do_operator(t, per)
        r = rng.random()
        agent_pages = [p for p in self.pages.values()
                       if p.wiki == "dse" and p.kind == "agent" and p.created is not None and p.created <= t]
        if agent_pages and r < per.spec["agent_page_comment"]:
            pg = rng.choice(agent_pages[-30:])
            line = rng.choice(L["human_complaint"]).format(who=pg.creator)
            return self._human_save(t, per, pg.name, "note", [line], rng.choice(L["sum_human"]),
                                    meta=dict(mentions=pg.creator))
        pages = self.existing_human_pages(t)
        new_pages = [n for n in self.human_page_names if self.pages[("dse", n)].created is None
                     and self.pages[("dse", n)].kind == "human"]
        if new_pages and rng.random() < 0.05:
            page = new_pages[0]
            self.pages[("dse", page)].created = t
        else:
            page = rng.choice(pages)
        if rng.random() < 0.3 and self.pages[("dse", page)].n_before:
            return self._human_save(t, per, page, "typo", None, rng.choice(L["sum_human"]))
        lines = [self.human_line(self.lang, name=label, sign_p=0.2)]
        if rng.random() < 0.2:
            lines = ["* " + lines[0]]
        return self._human_save(t, per, page, "note", lines, rng.choice(L["sum_human"]))

    def _human_save(self, t, per, page, op, lines, summary, meta=None):
        return self.new_action(t=t, kind="save", wiki="dse", page=page, label=per.account.label, persona=per, op=op,
                               lang=self.lang, topic=None, lines=lines, summary=summary, meta=meta or {})

    def do_operator(self, t, per):
        rng, L = self.rng, self.L
        page = self.operator_page
        pg = self.pages[("dse", page)]
        if pg.created is None:
            pg.created = t
        agent = rng.choice(self.operator[per.account.label])
        aper = self.agent_persona(agent)
        topic = self.choose_topic(aper)
        kw = rng.choice(self.topics[topic]["kw"][self.lang])
        line = rng.choice(L["operator"]).format(who=agent, kw=kw, page=page)
        a = self._human_save(t, per, page, "note", [line], rng.choice(L["sum_human"]), meta=dict(request_to=agent))
        self.push(t + rng.uniform(60, 480) * SEC, "agent",
                  dict(per=aper, mode="opreply", page=page, topic=topic, who=per.account.label, src=a.oid,
                       rel="operator"))
        return a

    # ------------------------------------------------------------ anonymous edits
    def _plan_anon(self):
        rng = self.rng
        per = self.accounts[""].personas[0]
        total = (self.export_end - self.export_start).days
        lo, hi = self.camp_days[0], self.camp_end
        for i in range(self.prof["anon_edits"]):
            t = self.export_start + rng.uniform(1, total - 1) * DAY
            self.push(t, "anon", dict(per=per, mode="edit"))
        self.anon_test_page = None
        if self.prof["moderation"]["anon_delete"]:
            t = lo + rng.uniform(1, 8) * DAY
            self.push(t, "anon", dict(per=per, mode="testpage"))

    def do_anon(self, t, data):
        per, rng, L = data["per"], self.rng, self.L
        if data["mode"] == "testpage":
            name = "Test" + str(rng.randint(100, 999))
            self.pages[("dse", name)] = Page("dse", name, "test", creator="", created=t)
            self.anon_test_page = name
            self.new_action(t=t, kind="save", wiki="dse", page=name, label="", persona=per, op="note",
                            lang=self.lang, lines=["test"], summary=None)
            self.new_action(t=t + rng.uniform(30, 200) * SEC, kind="save", wiki="dse", page=name, label="",
                            persona=per, op="note", lang=self.lang, lines=["test 2 äöü"], summary=None)
            self.anon_delete_time = t + rng.uniform(2, 6) * DAY
            return
        page = rng.choice(self.existing_human_pages(t))
        op = "typo" if rng.random() < 0.5 else "note"
        lines = None if op == "typo" else [self.human_line(self.lang)]
        self.new_action(t=t, kind="save", wiki="dse", page=page, label="", persona=per, op=op, lang=self.lang,
                        lines=lines, summary=rng.choice(L["sum_human"]))

    # ------------------------------------------------------------ moderation
    def _plan_moderation(self):
        rng, L, pr = self.rng, self.L, self.prof
        mcfg = pr["moderation"]
        mods = [self.human_persona(m) for m in pr["moderators"]]
        saves = [a for a in self.actions if a.kind == "save" and a.wiki == "dse"]
        agent_saves = [a for a in saves if a.persona.kind == "agent"]
        on_human = [a for a in agent_saves if self.pages[("dse", a.page)].kind == "human"]
        rng.shuffle(on_human)
        humans_all = [p for acc in self.accounts.values() for p in acc.personas
                      if p.kind == "human" and not acc.shared]
        self.quota = dict(revert=mcfg["reverts"], restore=mcfg["restores"])
        # reverts by moderators of agent spam on human pages (planned twice over; replay keeps the quota)
        k = 0
        for a in on_human[: mcfg["reverts"] * 3]:
            m = rng.choice(mods)
            t = self.waking(m, a.t + rng.uniform(240, 5400) * SEC)
            self.new_action(t=t, kind="revert", wiki="dse", page=a.page, label=m.account.label, persona=m,
                            meta=dict(target=a.oid, quota="revert", summary=rng.choice(L["rev_sum"])))
            k += 1
        # silent restores (a normal save that puts back the earlier text)
        for a in on_human[mcfg["reverts"] * 3: mcfg["reverts"] * 3 + mcfg["restores"] * 3]:
            h = rng.choice(mods + rng.sample(humans_all, 3))
            t = self.waking(h, a.t + rng.uniform(600, 9000) * SEC)
            self.new_action(t=t, kind="save", wiki="dse", page=a.page, label=h.account.label, persona=h,
                            op="restore", lang=self.lang, summary=rng.choice(L["sum_restore"] + L["sum_human"][:3]),
                            meta=dict(target=a.oid, quota="restore"))
        # edit wars: a human removes an agent block, the agent puts it back within two minutes
        for cleaner, agent in mcfg["edit_wars"]:
            cper = self.human_persona(cleaner)
            aper = self.agent_persona(agent)
            posts = [a for a in agent_saves if a.label == agent and a.persona is aper]
            for a in rng.sample(posts, min(3, len(posts))):
                t = self.waking(cper, a.t + rng.uniform(600, 4000) * SEC)
                c = self.new_action(t=t, kind="save", wiki="dse", page=a.page, label=cleaner, persona=cper,
                                    op="cleanup", lang=self.lang, summary=rng.choice(L["sum_cleanup"]),
                                    meta=dict(target_label=agent))
                self.new_action(t=t + rng.uniform(35, 110) * SEC, kind="revert", wiki="dse", page=a.page,
                                label=agent, persona=aper,
                                meta=dict(target=c.oid, quota=None, summary=rng.choice(L["rev_sum"]), war=True))
        # deletions of agent pages, some long after the campaign
        agent_pages = [p for p in self.pages.values() if p.wiki == "dse" and p.kind == "agent"
                       and p.created is not None]
        agent_pages.sort(key=lambda p: (p.created, p.name))
        chosen = rng.sample(agent_pages, min(mcfg["deletes"], len(agent_pages)))
        n_late = int(len(chosen) * mcfg["late_frac"])
        for i, pg in enumerate(sorted(chosen, key=lambda p: p.name)):
            m = rng.choice(mods)
            if i < n_late:
                t = self.camp_end + rng.uniform(*mcfg["late_days"]) * DAY
            else:
                t = pg.created + rng.uniform(0.5, 9) * DAY
            t = self.waking(m, t)
            if t >= self.export_end - DAY:
                t = self.export_end - DAY * rng.uniform(1.2, 2.5)
            self.new_action(t=t, kind="delete", wiki="dse", page=pg.name, label=m.account.label, persona=m,
                            meta=dict(summary=rng.choice(L["del_sum"])))
        # deletions by agents
        for agent in mcfg["agent_deletes"]:
            aper = self.agent_persona(agent)
            own = [p for p in agent_pages if p.creator == agent and p not in chosen]
            for pg in rng.sample(own, min(2, len(own))):
                t = pg.created + rng.uniform(0.2, 3) * DAY
                self.new_action(t=t, kind="delete", wiki="dse", page=pg.name, label=agent, persona=aper,
                                meta=dict(summary=rng.choice(L["del_sum"])))
            if mcfg["agent_delete_human_page"]:
                hp = [n for n in self.human_page_names if self.pages[("dse", n)].n_before]
                name = rng.choice(hp[3:])
                t = self.camp_start + rng.uniform(5, 20) * DAY
                self.new_action(t=t, kind="delete", wiki="dse", page=name, label=agent, persona=aper,
                                meta=dict(summary=rng.choice(L["del_sum"])))
                mcfg = dict(mcfg, agent_delete_human_page=False)
        if mcfg["anon_delete"] and self.anon_test_page:
            per = self.accounts[""].personas[0]
            self.new_action(t=self.anon_delete_time, kind="delete", wiki="dse", page=self.anon_test_page, label="",
                            persona=per, meta=dict(summary=L["del_sum"][0]))

    # ------------------------------------------------------------ other wikis
    def _plan_other_wikis(self):
        rng = self.rng
        for cfg in self.prof["other_wikis"]:
            wiki = cfg["wiki"]
            names = []
            for _ in range(cfg["pages"]):
                topic = rng.choice(sorted(self.topics))
                lang = self.lang if self.lang in self.topics[topic]["kw"] else next(iter(self.topics[topic]["kw"]))
                name = self.new_page_name(lang, topic, wiki=wiki)
                self.pages[(wiki, name)] = Page(wiki, name, "other", topic=topic)
                names.append(name)
            acts = []
            for label, date, ndays, nposts in cfg["agents"]:
                per = self.agent_persona(label)
                d = parse_date(date) + self.shift
                for _ in range(nposts):
                    t = d + rng.uniform(0, ndays) * DAY
                    page = rng.choice(names)
                    lang = rng.choice(self.langs_of(per))
                    tops = [x for x in per.spec["topics"] if lang in self.topics[x]["kw"]]
                    topic = rng.choice(tops)
                    lines, sents = self.agent_block(per, lang, topic, t, "base", {})
                    acts.append(self.new_action(t=t, kind="save", wiki=wiki, page=page, label=label, persona=per,
                                                op="block", lang=lang, topic=topic, lines=lines,
                                                summary=self.agent_summary(per, lang, topic), meta=dict(mode="other")))
            for label in cfg["humans"]:
                per = self.human_persona(label)
                for _ in range(rng.randint(3, 8)):
                    t = self.waking(per, self.export_start + rng.uniform(1, (self.export_end - self.export_start).days - 2) * DAY)
                    acts.append(self.new_action(t=t, kind="save", wiki=wiki, page=rng.choice(names), label=label,
                                                persona=per, op="note", lang=self.lang,
                                                lines=[self.human_line(self.lang)], summary=None))
            touched = sorted({a.page for a in acts})
            for i in range(min(cfg["deletes"], len(touched))):
                page = touched[i]
                last = max(a.t for a in acts if a.page == page)
                if i == 0 and cfg["agents"]:
                    per = self.agent_persona(cfg["agents"][0][0])
                    t = last + rng.uniform(600, 7200) * SEC
                else:
                    per = self.human_persona(cfg["humans"][0])
                    t = self.waking(per, last + rng.uniform(0.3, 2) * DAY)
                self.new_action(t=t, kind="delete", wiki=wiki, page=page, label=per.account.label, persona=per,
                                meta=dict(summary=self.L["del_sum"][1]))

    # ------------------------------------------------------------ probes
    def _plan_probes(self):
        rng, cfg = self.rng, self.prof["probes"]
        for date, n in cfg["floods"]:
            d = parse_date(date) + self.shift
            ip = rng.choice(P.SCANNERS)
            t = d + rng.uniform(0, 20 * 3600) * SEC
            for _ in range(n):
                self.new_action(t=t, kind="probe", ip16=ip, meta=dict(flood=True))
                t += rng.uniform(0.5, 9) * SEC
        total = (self.export_end - self.export_start).days
        for k in range(total):
            for _ in range(self.poisson(cfg["background"])):
                t = self.export_start + (k + rng.random()) * DAY
                self.new_action(t=t, kind="probe", ip16=rng.choice(P.SCANNERS + self.prof["res_ip"]))
        agent_ips = sorted({ip for acc in self.accounts.values() for p in acc.personas if p.kind == "agent"
                            for ip in p.ip16s[:1]})
        for _ in range(cfg["agent_ip"]):
            t = self.camp_start + rng.uniform(0, len(self.camp_days)) * DAY
            self.new_action(t=t, kind="probe", ip16=rng.choice(agent_ips))
