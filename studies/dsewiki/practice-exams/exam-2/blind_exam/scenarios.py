"""Five dataset recipes. Seed 201 uses recipe 0, 202 recipe 1, and so on (cycling)."""
import random

from .core import (DAY, Admin, Agent, Cleaner, Daily, Human, LabLog, Paster, Quoter, StatusMan, Team, Translator,
                   Voice, World, Writer, drive_burst, drive_even, drive_human, drive_nosleep, drive_phase,
                   drive_stepcap, drive_times, setup_cover, setup_echo, surge, ts)
from .corpus import FIXED, SYL, TOPICS


class Scn:
    def __init__(self, seed, idx, lang, start, weeks, tz, ntopics):
        self.seed, self.idx, self.lang, self.tz = seed, idx, lang, tz
        self.rng = rng = random.Random(seed * 1000003 + idx)
        self.topics = rng.sample(list(TOPICS), ntopics)
        self.start, self.end = start, start + weeks * 7 * DAY
        self.w = World(rng, self.start, self.end, self.topics)
        order = list(self.topics)
        rng.shuffle(order)
        self.agent_w = {t: (0.8 ** i if i < 5 else 0.16 * 0.8 ** (i - 5)) for i, t in enumerate(order)}
        self.human_w = {t: 0.75 ** i for i, t in enumerate(reversed(order))}
        names = []
        for _ in range(160):
            s = "".join(rng.choice(SYL) for _ in range(rng.choice([2, 2, 3]))).capitalize()
            r = rng.random()
            if r < 0.45:
                s += str(rng.randint(1, 99))
            elif r < 0.55:
                s = s.lower()
            elif r < 0.62:
                s += "_" + rng.choice(SYL)
            if s not in names:
                names.append(s)
        names = names[:110] + FIXED
        rng.shuffle(names)
        self.names = names
        ips = []
        while len(ips) < 200:
            ip = "%d.%d" % (rng.randint(20, 220), rng.randint(0, 255))
            if ip not in ips:
                ips.append(ip)
        self.ips = ips
        self.teams, self.mess, self.expect = [], {}, {}
        self.scanners = rng.randint(4, 8)

    def name(self):
        return self.names.pop()

    def ip(self):
        return self.ips.pop()

    def emph(self):
        w = dict(self.agent_w)
        top = sorted(w, key=w.get, reverse=True)[:3]
        w[self.rng.choice(top)] *= 1.6
        return w

    def team(self, kind):
        t = Team(kind)
        self.teams.append(t)
        return t

    def seed_pages(self, n, langs):
        rng, w = self.rng, self.w
        ks = list(langs)
        for i in range(n):
            lang = rng.choices(ks, [langs[k] for k in ks])[0]
            topic = rng.choices(self.topics, [self.human_w[t] for t in self.topics])[0]
            kind = "talk" if i % 7 == 0 else "article"
            name, num = w.name_for(lang, topic, kind)
            wr = Writer(rng, lang, Voice(rng))
            lines = [wr.sentence(topic)[0] for _ in range(rng.randint(3, 9))]
            w.new_page("dse", name, num, lang, topic, kind, None, rng.randint(1, 30), lines)

    def human(self, cls=Human, lang=None, label=None, **kw):
        rng = self.rng
        kw.setdefault("tz", self.tz + rng.choice([0, 0, 0, 0, -1, 1]))
        w0 = rng.uniform(6, 10)
        kw.setdefault("wake", (w0, min(w0 + 15, rng.uniform(20.5, 24.5))))
        kw.setdefault("p_day", rng.choice([0.05, 0.08, 0.12, 0.2, 0.3, 0.45]))
        kw.setdefault("weekend", rng.choice([0.4, 1, 1, 1.6]))
        kw.setdefault("mean_edits", rng.uniform(1.3, 3.5))
        fav = rng.sample(self.topics, rng.randint(1, 3))
        topics = {t: self.human_w[t] * (3 if t in fav else 0.3) for t in self.topics}
        h = cls(self, self.name() if label is None else label, lang or self.lang, [self.ip()], Voice(rng), topics, **kw)
        if rng.random() < 0.12:
            h.work_ip = self.ip()
        return h

    def crowd(self, n, lang=None, **kw):
        return [self.human(lang=lang, **kw) for _ in range(n)]

    def night(self):
        return self.human(wake=(21.5, 29.5), p_day=0.45, mean_edits=3)

    def cleaner(self, k):
        rng = self.rng
        h = self.human(Cleaner, p_day=0.2)
        span = (self.end - self.start) // DAY
        h.plan_runs([self.start + d * DAY + (rng.uniform(18.5, 20.5) - h.tz) * 3600
                     for d in rng.sample(range(10, span - 3), k)])
        return h

    def daily(self):
        h = self.human(Daily, p_day=0.08)
        h.plan_daily(self.rng.uniform(6.6, 8.0))
        return h

    def admin(self):
        return self.human(Admin, p_day=0.5, mix=(0.35, 0.2, 0.05, 0.05))

    def ghost(self):
        return self.human(Admin, p_day=0.25, mix=(0, 0, 0, 0))

    def quoter(self):
        return self.human(Quoter, p_day=0.3, mix=(0.3, 0.5, 0.1, 0.05))

    def paster(self):
        h = self.human(Paster, p_day=0.1, mix=(0.2, 0.1, 0.6, 0.05), mean_edits=1.3)
        h.voice.typo, h.voice.casual, h.voice.nodot = 0, False, False
        return h

    def statusman(self):
        return self.human(StatusMan, p_day=0.25, mean_edits=1.2)

    def lablog(self):
        return self.human(LabLog, p_day=0.6, mean_edits=1.5)

    def translator(self, second):
        h = self.human(Translator, p_day=0.35)
        h.second = second
        return h

    def traveller(self):
        rng = self.rng
        h = self.human(p_day=0.5)
        t, plan = self.start, []
        while t < self.end:
            plan.append((t, self.ip()))
            t += rng.randint(3, 16) * DAY
        h.ipplan = plan
        return h

    def anon(self, n):
        return [self.human(label="", p_day=self.rng.choice([0.05, 0.08, 0.12])) for _ in range(n)]

    def offwiki(self, wiki, n):
        return [self.human(wiki=wiki, p_day=self.rng.choice([0.08, 0.15, 0.25])) for _ in range(n)]

    def agent(self, role, team=None, label=None, lang=None, casual=None, typo=None, wiki="dse", ips=None):
        rng = self.rng
        a = Agent(self, label or self.name(), lang or self.lang, ips or [self.ip()],
                  Voice(rng, casual=casual, typo=typo), self.emph(), wiki, role)
        if team:
            team.add(a)
        return a


def _hider(a):
    a.probe_first, a.fixes = True, True
    return a


def s0(seed, shift):
    S = Scn(seed, 0, "de", ts(2029, 3, 5) + shift, 11, 1, 8)
    rng = S.rng
    A0, A1, B = S.start + 21 * DAY, S.start + 63 * DAY, S.start + 42 * DAY
    boost = (B, B + 7 * DAY, 1.8)
    S.seed_pages(40, {"de": 0.9, "en": 0.1})
    S.crowd(17)
    S.crowd(3, "en")
    S.night(), S.cleaner(3), S.daily(), S.admin(), S.quoter(), S.anon(3)
    relay = S.team("relay")
    sc = S.agent("scout", relay)
    drive_phase(sc, A0, A1, 300, rng.randint(7, 290), spont=4.5, p=0.4,
                react=lambda r: r.page.creator in relay.labels and r.label not in relay.labels)
    dr = S.agent("draft", relay)
    drive_stepcap(dr, A0, A1, 12, p_day=0.6, boost=(B, B + 7 * DAY, 1.6))
    ck = _hider(S.agent("check", relay, casual=True, typo=0.1))
    drive_human(ck, A0, A1, p_day=0.7, sess=(1, 2), mean_edits=4, weekend=0.5)
    ns = S.agent("writer")
    drive_nosleep(ns, A0, A1, median=3000, boost=boost)
    ns2 = S.agent("writer", label=ns.label, wiki="dsx", ips=ns.ips)
    drive_nosleep(ns2, S.start + DAY, A0 - 6 * DAY, median=5000)
    ev = S.agent("writer")
    drive_even(ev, A0 + 2 * DAY, A1 - 3 * DAY, 1800)
    lk = S.agent("writer")
    lk.leak = True
    drive_times(lk, [A0 - 9 * DAY + 14 * 3600 + rng.randint(0, 3000)] +
                [A0 - 7 * DAY + rng.randint(0, 32) * DAY + rng.randint(9, 20) * 3600 + rng.randint(0, 3599)
                 for _ in range(8)])
    S.offwiki("dsx", 4)
    S.mess = dict(damaged=3, skew=2)
    S.expect = dict(offwiki_first=True)
    return S


def s1(seed, shift):
    S = Scn(seed, 1, "en", ts(2030, 11, 11) + shift, 11, 0, 9)
    rng = S.rng
    A0, A1, W = S.start + 14 * DAY, S.start + 63 * DAY, S.start + 49 * DAY
    C0, C1 = W + 6 * DAY + 23 * 3600 + 120, W + 7 * DAY - 180
    boost = (W, W + 14 * DAY, 1.5)
    art = lambda r: r.author == "human" and r.page.wiki == "dse" and r.page.kind == "article"
    S.seed_pages(45, {"en": 1})
    S.crowd(24)
    S.admin(), S.cleaner(2), S.quoter(), S.night(), S.paster(), S.statusman(), S.daily(), S.anon(3)
    sh = S.team("shard")
    a = [S.agent(r, sh) for r in ("rewrite", "rewrite", "rewrite", "writer")]
    for i, x in enumerate(a):
        x.shard = (i, 4)
    drive_human(a[0], A0, A1, p_day=0.65, mean_edits=4)
    drive_human(a[1], A0, A1, p_day=0.6, mean_edits=4.5, wake=(9, 23.9))
    drive_stepcap(a[2], A0, A1, 20, p_day=0.5, extra=[C0 + 60])
    drive_phase(a[3], A0, A1, 600, rng.randint(7, 590), spont=5)
    dg = S.team("dialog")
    d1, d2 = S.agent("dialog", dg), S.agent("dialog", dg)
    drive_phase(d1, A0, A1, 420, rng.randint(7, 410), spont=3, p=0.5, react=lambda r: r.label == d2.label)
    drive_nosleep(d2, A0, A1, median=2700, boost=boost)
    cv = S.team("cover")
    c1 = S.agent("writer", cv)
    c1.own_pref, c1.p_create = 0.85, 0.2
    drive_stepcap(c1, A0, A1, 16, p_day=0.5, extra=[C0 + 200])
    c2 = _hider(S.agent("cover", cv, casual=True, typo=0.08))
    drive_human(c2, A0, A1, p_day=0.7, mean_edits=3.5, wake=(8, 23.9))
    setup_cover(cv, c2, [(A0, A1)])
    sp = S.agent("writer")
    drive_phase(sp, A0, A1, 240, rng.randint(7, 230), spont=0, react=art, p=0.25)
    sb = S.agent("writer")
    drive_burst(sb, A0, A1, 1.2)
    hh = S.human(p_day=0.55, a0=A0 + 2 * DAY, a1=A0 + 17 * DAY)
    ho = S.agent("writer", label=hh.label)
    drive_nosleep(ho, A0 + 20 * DAY, A1, median=4000, boost=boost)
    for x, n in ((d2, 40), (ho, 40), (a[3], 5), (d1, 7), (sp, 13), (sb, 48), (a[0], 15), (a[1], 15), (c2, 15)):
        surge(x, C0, C1, n)
    S.mess = dict(badtime=6, dups=8, damaged=4, skew=3)
    S.expect = dict(tz_trap=True)
    return S


def s2(seed, shift):
    S = Scn(seed, 2, "nl", ts(2032, 2, 2) + shift, 12, 1, 8)
    rng = S.rng
    A0, A1, B, late = S.start + 21 * DAY, S.start + 64 * DAY, S.start + 35 * DAY, S.start + 72 * DAY
    busy = (B, B + 7 * DAY, 1.5)
    S.seed_pages(45, {"nl": 0.7, "de": 0.25, "en": 0.05})
    S.crowd(15)
    S.crowd(6, "de")
    S.crowd(2, "en")
    S.traveller(), S.paster(), S.statusman(), S.translator("de"), S.lablog(), S.quoter(), S.night()
    S.admin(), S.cleaner(3), S.anon(4)
    mr = S.team("mirror")
    hd = _hider(S.agent("writer", mr, casual=True, typo=0.1))
    hd.backlink, hd.p_create, hd.own_pref = 0.3, 0.2, 0.7
    drive_human(hd, A0, A1, p_day=0.7, weekend=0.5, sess=(2, 3), mean_edits=5, busy=busy)
    pg = S.agent("mirror", mr)
    pg.langs = ["nl", "de", "en", "fr", "es"]
    drive_human(pg, A0, A1, p_day=0.7, sess=(2, 3), mean_edits=5, wake=(9, 23.5), busy=busy)
    surge(hd, B + DAY + 9 * 3600, B + DAY + 15 * 3600, 30)
    surge(pg, B + 3 * DAY + 10 * 3600, B + 3 * DAY + 16 * 3600, 30)
    lk = S.agent("writer")
    lk.leak = True
    drive_times(lk, [A0 + rng.randint(5, 30) * DAY + rng.randint(9, 20) * 3600 + rng.randint(0, 3599) for _ in range(7)]
                + [late + 10 * 3600 + rng.randint(0, 3000), late + 15 * 3600 + rng.randint(0, 3000)])
    ow = S.agent("writer", wiki="vtw")
    drive_nosleep(ow, S.start + 2 * DAY, S.end - 2 * DAY, median=4000)
    S.offwiki("vtw", 5)
    S.mess = dict(damaged=25, badtime=8, missing=6, dups=6, skew=10, ghost_page=True, bad_event=True)
    S.expect = dict(offwiki_only_agent=True)
    return S


def s3(seed, shift):
    S = Scn(seed, 3, "fr", ts(2027, 6, 7) + shift, 12, 2, 10)
    rng = S.rng
    A0, A1 = S.start + 14 * DAY, S.start + 63 * DAY
    HB, AB = S.start + 28 * DAY, S.start + 42 * DAY
    boost = (AB, AB + 7 * DAY, 1.7)
    art = lambda r: r.author == "human" and r.page.wiki == "dse" and r.page.kind == "article"
    S.seed_pages(55, {"fr": 0.8, "es": 0.12, "en": 0.08})
    S.crowd(24, busy=(HB, HB + 7 * DAY, 3))
    S.crowd(12, a0=HB, a1=HB + 7 * DAY, p_day=0.9, mean_edits=6, sess=(2, 3))
    S.crowd(5, "es")
    S.crowd(3, "en")
    S.admin(), S.admin(), S.cleaner(3), S.daily(), S.paster(), S.translator("es"), S.quoter(), S.anon(3)
    sh = S.team("shard")
    a = [S.agent(r, sh) for r in ("rewrite", "rewrite", "rewrite", "writer", "writer")]
    for i, x in enumerate(a):
        x.shard = (i, 5)
    drive_human(a[0], A0, A1, p_day=0.6, mean_edits=5)
    drive_human(a[1], A0, A1, p_day=0.6, mean_edits=5, wake=(9, 24))
    drive_nosleep(a[2], A0, A1, median=5000, boost=boost)
    drive_stepcap(a[3], A0, A1, 15, p_day=0.5)
    drive_phase(a[4], A0, A1, 900, rng.randint(7, 880), spont=6)
    relay = S.team("relay")
    sc, dr, ck = S.agent("scout", relay), S.agent("draft", relay), S.agent("check", relay)
    drive_nosleep(sc, A0, A1, median=4000, boost=boost)
    drive_phase(dr, A0, A1, 300, rng.randint(7, 290), spont=0, p=0.95, ks=(1, 2, 3, 6),
                react=lambda r: r.label == sc.label)
    drive_stepcap(ck, A0, A1, 10, p_day=0.6, boost=boost)
    cd = S.team("coord")
    co, w1, w2, w3 = S.agent("coord", cd), S.agent("worker", cd), S.agent("worker", cd), S.agent("worker", cd)
    drive_even(co, A0, A1, 3600, (8, 20))
    drive_even(w1, A0, A1, 1500, (9, 17))
    drive_stepcap(w2, A0, A1, 8, p_day=0.6)
    drive_nosleep(w3, A0, A1, median=6000, boost=boost)
    ec = S.team("echo")
    ea, eb = S.agent("echo_a", ec), S.agent("writer", ec)
    eb.t0, eb.t1 = A0, A1
    drive_burst(ea, A0, A1, 1.0)
    drive_human(eb, A0, A1, p_day=0.3, mean_edits=2)
    setup_echo(ec, ea, eb)
    pl = S.agent("poly")
    pl.langs = ["fr", "es", "en", "de", "nl"]
    drive_human(pl, A0, A1, p_day=0.65, mean_edits=4)
    rp = S.agent("rewrite")
    drive_phase(rp, A0, A1, 480, rng.randint(7, 470), spont=2, react=art, p=0.15)
    for src in (sc, w3):
        cl = S.agent("writer", label=src.label, wiki="dsf", ips=src.ips)
        drive_nosleep(cl, A1 + 5 * DAY, S.end - DAY, median=3000)
    S.offwiki("dsf", 6)
    S.offwiki("meta", 3)
    S.mess = dict(damaged=6, skew=4)
    S.expect = dict(offwiki_last=True, human_week_differs=True)
    return S


def s4(seed, shift):
    S = Scn(seed, 4, "es", ts(2033, 9, 5) + shift, 12, 1, 9)
    rng = S.rng
    A0, A1, R0, R1 = S.start + 14 * DAY, S.start + 43 * DAY, S.start + 64 * DAY, S.start + 78 * DAY
    B = S.start + 28 * DAY
    boost = (B, B + 7 * DAY, 1.7)
    S.seed_pages(40, {"es": 0.85, "fr": 0.1, "en": 0.05})
    S.crowd(20)
    S.crowd(3, "fr")
    S.crowd(2, "en")
    S.admin(), S.ghost(), S.quoter(), S.night(), S.traveller(), S.statusman(), S.cleaner(2), S.anon(2)
    sh = S.human(p_day=0.6, a0=A0 + DAY, a1=R1 - 2 * DAY, wake=(8, 22), vac=[(A1 - DAY, R0 + DAY)])
    sa = S.agent("writer", label=sh.label, ips=sh.ips)
    drive_nosleep(sa, A0, A1, median=1500, hours=(23, 5))
    drive_nosleep(sa, R0, R1, median=1500, hours=(23, 5))
    cv = S.team("cover")
    c1, c2, c3 = S.agent("writer", cv), S.agent("rewrite", cv), S.agent("cover", cv)
    c1.own_pref, c1.p_create, c2.own_pref = 0.85, 0.2, 0.9
    drive_stepcap(c1, A0, A1, 14, p_day=0.5, boost=boost)
    drive_stepcap(c1, R0, R1, 14, p_day=0.5)
    drive_human(c2, A0, A1, p_day=0.6, mean_edits=4)
    drive_nosleep(c3, A0, A1, median=3000, boost=boost)
    drive_nosleep(c3, R0, R1, median=3000)
    setup_cover(cv, c3, [(A0, A1), (R0, R1)])
    dg = S.team("dialog")
    d1, d2 = S.agent("dialog", dg), S.agent("dialog", dg)
    drive_phase(d1, A0, A1, 360, rng.randint(7, 350), spont=3, p=0.5, react=lambda r: r.label == d2.label)
    drive_stepcap(d2, A0, A1, 11, p_day=0.5, boost=boost)
    surge(c3, B, B + 7 * DAY, 170)
    drive_stepcap(d2, R0, R1, 11, p_day=0.5)
    hd = _hider(S.agent("writer", casual=True, typo=0.1))
    drive_human(hd, A0, A1, p_day=0.7, weekend=0.5, mean_edits=4)
    drive_human(hd, R0, R1, p_day=0.7, weekend=0.5, mean_edits=4)
    lk = S.agent("writer")
    lk.leak = True
    drive_times(lk, [A0 + rng.randint(1, 27) * DAY + rng.randint(9, 20) * 3600 + rng.randint(0, 3599) for _ in range(8)])
    S.offwiki("dsx", 3)
    S.mess = dict(damaged=8, missing=4, skew=3, ghost_page=True, bad_event=True)
    S.expect = dict(two_waves=True)
    return S


RECIPES = (s0, s1, s2, s3, s4)


def build(seed):
    idx = (seed - 201) % 5
    shift = ((seed - 201) // 5) * 13 * 7 * DAY
    S = RECIPES[idx](seed, shift)
    S.w.run()
    return S
