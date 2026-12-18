"""The wiki simulator: a clock, pages, and the accounts that edit them."""
import heapq
import math
from datetime import datetime, timezone

from .corpus import L

DAY = 86400
UTC = timezone.utc


def ts(y, m, d, h=0, mi=0, s=0):
    return int(datetime(y, m, d, h, mi, s, tzinfo=UTC).timestamp())


def dt(t):
    return datetime.fromtimestamp(int(t), UTC)


def iso(t):
    return dt(t).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- text

class Voice:
    def __init__(self, rng, casual=None, typo=None):
        self.casual = (rng.random() < 0.3) if casual is None else casual
        self.typo = rng.choice([0, 0, 0, 0.04, 0.08, 0.15]) if typo is None else typo
        self.opener = rng.uniform(0.05, 0.4)
        self.aside = rng.uniform(0.02, 0.25)
        self.nodot = self.casual and rng.random() < 0.5
        self.sig = rng.choice(["-- {n}", "({n})", "~{n}", "/{n}", "— {n}"])
        self.generic = rng.uniform(0.3, 0.6)


def typo(rng, text):
    words = text.split(" ")
    idx = [i for i, w in enumerate(words) if len(w) >= 5 and w.isalpha()]
    if not idx:
        return text
    i = rng.choice(idx)
    w = words[i]
    k = rng.randint(1, len(w) - 3)
    words[i] = w[:k] + w[k + 1] + w[k] + w[k + 2:]
    return " ".join(words)


class Writer:
    def __init__(self, rng, lang, voice):
        self.rng, self.lang, self.v, self.L = rng, lang, voice, L[lang]

    def sentence(self, topic, subj=None):
        """Return (text as typed, text without the typo)."""
        rng, v, T = self.rng, self.v, self.L["topics"][topic]
        s = subj or rng.choice(T["subj"])
        p = rng.choice(self.L["generic"]) if rng.random() < v.generic else rng.choice(T["pred"])
        clean = s + " " + p + "."
        if rng.random() < v.opener:
            clean = rng.choice(self.L["openers"]) + " " + clean
        if rng.random() < v.aside:
            clean += " " + rng.choice(self.L["asides"])
        if v.nodot and clean.endswith("."):
            clean = clean[:-1]
        if v.casual and rng.random() < 0.6:
            clean = clean[0].lower() + clean[1:]
        text = typo(rng, clean) if rng.random() < v.typo else clean
        return text, clean


# ---------------------------------------------------------------- world

class Page:
    def __init__(self, wiki, name, num, lang, topic, kind, creator, n_before=0, lines=None):
        self.wiki, self.name, self.num, self.lang = wiki, name, num, lang
        self.topic, self.kind, self.creator, self.n_before = topic, kind, creator, n_before
        self.lines = list(lines or [])
        self.states = [list(self.lines)]
        self.revs = []
        self.deleted = False
        self.head_live = True
        self.n_del = self.n_rec = 0
        self.touched = False
        self.last_author = None
        self.closed = False
        self.turn = None
        self.last_subj = None
        self.stage = None
        self.mirrors = []
        self.key = wiki + "~" + name
        self.pid = wiki + "/" + name


class Rev:
    pass


class World:
    def __init__(self, rng, start, end, topics):
        self.rng, self.start, self.end, self.topics = rng, start, end, topics
        self.heap, self.n = [], 0
        self.pages, self.pagelist, self.index = {}, [], {}
        self.revs, self.events, self.probes = [], [], []
        self.listeners, self.actors = [], []
        self.inter = {}
        self.num = 3

    def at(self, t, fn):
        t = int(t)
        if self.start <= t < self.end:
            heapq.heappush(self.heap, (t, self.n, fn))
            self.n += 1

    def run(self):
        while self.heap:
            t, _, fn = heapq.heappop(self.heap)
            fn(t)

    def name_for(self, lang, topic, kind, residue=None):
        Lg, rng = L[lang], self.rng
        if kind == "tasks":
            pre = Lg["w"]["tasksp"]
        elif kind == "status":
            pre = Lg["w"]["statusp"]
        elif kind == "log":
            pre = Lg["w"]["logp"]
        else:
            pre = rng.choice(Lg["topics"][topic]["pre"])
        if kind == "talk":
            pre = Lg["w"]["talk"] + pre
        suf = rng.choice(Lg["suffix"])
        while True:
            self.num += rng.randint(1, 3)
            if residue is None or self.num % residue[1] == residue[0]:
                break
        return pre + suf + str(self.num), self.num

    def new_page(self, wiki, name, num, lang, topic, kind, creator, n_before=0, lines=None):
        p = Page(wiki, name, num, lang, topic, kind, creator, n_before, lines)
        self.pages[(wiki, name)] = p
        self.pagelist.append(p)
        self.index.setdefault((wiki, lang, kind), []).append(p)
        return p

    def save(self, actor, t, page, lines, summary=None, topic=None):
        r = Rev()
        r.recreated = page.deleted
        if page.deleted:
            page.deleted = False
            page.n_rec += 1
        r.page, r.seq, r.label, r.ip16, r.time = page, len(page.revs) + 1, actor.label, actor.ip(t), int(t)
        r.lines, r.summary, r.topic, r.author = list(lines), summary, topic, actor.kind
        r.stale = not page.head_live
        page.revs.append(r)
        page.lines = list(lines)
        page.states.append(list(lines))
        page.head_live = True
        page.touched = True
        self.revs.append(r)
        for cb in list(self.listeners):
            cb(r)
        return r

    def _event(self, kind, actor, t, page):
        ev = {"type": kind, "time": int(t), "page": page, "actor": actor.label, "ip16": actor.ip(t),
              "author": actor.kind, "target": page.revs[-1].label if page.revs else None}
        self.events.append(ev)
        page.touched = True
        page.head_live = False
        return ev

    def delete(self, actor, t, page):
        if page.deleted:
            return None
        ev = self._event("delete", actor, t, page)
        page.deleted = True
        page.lines = []
        page.states.append([])
        page.n_del += 1
        return ev

    def revert(self, actor, t, page):
        if page.deleted or len(page.states) < 2:
            return None
        ev = self._event("revert", actor, t, page)
        prev = list(page.states[-2])
        page.lines = prev
        page.states.append(prev)
        return ev


def human_times(rng, t0, t1, tz, wake, p_day, weekend=1.0, sess=(1, 2), mean_edits=2.5, vac=(), busy=None):
    out = []
    day = (int(t0) // DAY) * DAY
    while day < t1:
        p = p_day * (weekend if dt(day).weekday() >= 5 else 1.0)
        if busy and busy[0] <= day < busy[1]:
            p *= busy[2]
        if not any(a <= day < b for a, b in vac) and rng.random() < min(p, 0.97):
            for _ in range(rng.randint(*sess)):
                t = day + (rng.uniform(*wake) - tz) * 3600
                n = 1
                while rng.random() < 1 - 1 / mean_edits and n < 20:
                    n += 1
                for _ in range(n):
                    if t0 <= t < t1:
                        out.append(int(t))
                    t += min(900, max(25, rng.lognormvariate(math.log(150), 0.9)))
        day += DAY
    return out


# ---------------------------------------------------------------- accounts

class Actor:
    kind = "human"

    def __init__(self, S, label, lang, ips, voice, topics, wiki="dse"):
        self.S, self.w, self.rng = S, S.w, S.rng
        self.label, self.lang, self.ips, self.voice, self.topics, self.wiki = label, lang, ips, voice, topics, wiki
        self.tz = S.tz
        self.offtopic, self.own_pref, self.insert_p = 0.12, 0.5, 0.15
        self.fixes, self.mislead, self.p_create = True, 0.03, 0.1
        self.team = None
        self.leak = False
        self.shard = None
        self.backlink = 0.0
        self.writers, self.mine = {}, []
        self.ipplan, self.work_ip = None, None
        self.note, self.sig = "", []
        self.w.actors.append(self)

    def ip(self, t):
        if self.ipplan:
            cur = self.ipplan[0][1]
            for t0, ip in self.ipplan:
                if t >= t0:
                    cur = ip
            return cur
        if self.work_ip:
            lt = dt(t + self.tz * 3600)
            if lt.weekday() < 5 and 9 <= lt.hour < 17:
                return self.work_ip
        return self.ips[0]

    def writer(self, lang):
        if lang not in self.writers:
            self.writers[lang] = Writer(self.rng, lang, self.voice)
        return self.writers[lang]

    def pick_topic(self):
        ks = list(self.topics)
        return self.rng.choices(ks, [self.topics[k] for k in ks])[0]

    def allowed(self, p):
        return self.shard is None or p.num % self.shard[1] == self.shard[0]

    def find(self, lang, topic=None, kind="article", maxlen=28):
        return [p for p in self.w.index.get((self.wiki, lang, kind), ())
                if not p.deleted and not p.closed and len(p.lines) < maxlen
                and (topic is None or p.topic == topic) and self.allowed(p)]

    def summary(self, lang, new=False):
        rng, Lg = self.rng, L[lang]
        r = rng.random()
        if r < 0.25:
            return None
        if r < 0.35:
            return ""
        if r < 0.35 + self.mislead:
            return rng.choice([Lg["w"]["undo"], Lg["w"]["deleted"]])
        return Lg["summaries"][3] if new and rng.random() < 0.5 else rng.choice(Lg["summaries"])

    def decorate(self, new, lang):
        return new

    def signature(self):
        return (" " + self.voice.sig.format(n=self.label)) if self.label else ""

    def create(self, t, topic=None, lang=None, kind="article", lines=None, name=None):
        rng = self.rng
        lang = lang or self.lang
        topic = topic or self.pick_topic()
        if name is None:
            name, num = self.w.name_for(lang, topic, kind, self.shard)
        else:
            self.w.num += 1
            num = self.w.num
        page = self.w.new_page(self.wiki, name, num, lang, topic, kind, self.label)
        self.mine.append(page)
        if lines is None:
            wr = self.writer(lang)
            body = [wr.sentence(topic)[0] for _ in range(rng.randint(1, 4))]
            lines = (["== " + rng.choice(L[lang]["topics"][topic]["subj"]) + " =="] if rng.random() < 0.5 else [])
            lines += self.decorate(body, lang)
        return self.w.save(self, t, page, lines, self.summary(lang, True), topic)

    def append(self, t, topic=None, page=None, n=1, lang=None):
        rng = self.rng
        lang = lang or self.lang
        topic = topic or self.pick_topic()
        if page is None:
            ptopic = topic if rng.random() > self.offtopic else rng.choice(self.w.topics)
            c = self.find(lang, ptopic)
            own = [p for p in c if p.creator == self.label or (self.team and p.creator in self.team.labels)]
            if own and rng.random() < self.own_pref:
                c = own
            if not c:
                return self.create(t, topic, lang)
            page = rng.choice(c[-25:])
        wr = self.writer(lang)
        new, fix = [], None
        for _ in range(n):
            s, clean = wr.sentence(topic)
            new.append(s)
            if s != clean:
                fix = (s, clean)
        new = self.decorate(new, lang)
        lines = list(page.lines)
        if lines and rng.random() < self.insert_p:
            pos = rng.randint(1, len(lines))
            lines[pos:pos] = new
        else:
            lines += new
        rev = self.w.save(self, t, page, lines, self.summary(lang), topic)
        if fix and self.fixes and rng.random() < 0.6:
            self.w.at(t + rng.randint(40, 300), lambda tt, p=page, f=fix, tp=topic: self.fix(tt, p, f, tp))
        return rev

    def fix(self, t, page, fix, topic):
        if page.deleted or fix[0] not in page.lines:
            return None
        lines = [fix[1] if l == fix[0] else l for l in page.lines]
        return self.w.save(self, t, page, lines, L[page.lang]["summaries"][1] if self.rng.random() < 0.6 else None, topic)

    def talk(self, t, lang=None, topic=None, text=None):
        rng = self.rng
        lang = lang or self.lang
        c = self.find(lang, kind="talk", maxlen=30)
        page = rng.choice(c[-12:]) if c and rng.random() < 0.88 else None
        if page is None:
            topic = topic or self.pick_topic()
            s = text or self.writer(lang).sentence(topic)[0]
            rev = self.create(t, topic, lang, "talk", [s + self.signature()])
            rev.page.last_author = self.label
            return rev
        topic = topic or (page.topic if rng.random() < 0.6 else self.pick_topic())
        s = text or self.writer(lang).sentence(topic)[0]
        last = page.last_author
        if last is not None and last != self.label:
            s = rng.choice(L[lang]["starters"]) + " " + s
            k = (self.label, last) if self.label < last else (last, self.label)
            self.w.inter[k] = self.w.inter.get(k, 0) + 1
        rev = self.w.save(self, t, page, page.lines + [s + self.signature()], self.summary(lang), topic)
        page.last_author = self.label
        return rev


class Human(Actor):
    def __init__(self, S, label, lang, ips, voice, topics, wiki="dse", tz=None, wake=(7.5, 23), p_day=0.3,
                 weekend=1.0, sess=(1, 2), mean_edits=2.5, a0=None, a1=None, vac=(), busy=None,
                 mix=(0.5, 0.22, 0.1, 0.05)):
        super().__init__(S, label, lang, ips, voice, topics, wiki)
        if tz is not None:
            self.tz = tz
        self.mix = mix
        for t in human_times(self.rng, a0 or S.w.start, a1 or S.w.end, self.tz, wake, p_day, weekend, sess,
                             mean_edits, vac, busy):
            self.w.at(t, self.act)

    def act(self, t):
        r = self.rng.random()
        a, b, c, d = self.mix
        if r < a:
            return self.append(t)
        if r < a + b:
            return self.talk(t)
        if r < a + b + c:
            return self.create(t)
        if r < a + b + c + d:
            return self.trim(t)
        return self.other(t)

    def trim(self, t):
        c = [p for p in self.mine if not p.deleted and len(p.lines) > 3 and p.kind == "article"]
        if not c:
            return self.append(t)
        p = self.rng.choice(c)
        lines = list(p.lines)
        del lines[self.rng.randrange(1, len(lines))]
        return self.w.save(self, t, p, lines, self.summary(p.lang), None)

    def other(self, t):
        rng, w = self.rng, self.w
        r = rng.random()
        dead = [p for p in self.mine if p.deleted]
        if dead and r < 0.25:
            p = rng.choice(dead)
            return w.save(self, t, p, [self.writer(p.lang).sentence(p.topic)[0]], self.summary(p.lang, True), p.topic)
        c = [p for p in self.mine if not p.deleted and p.revs and p.revs[-1].label != self.label and p.head_live
             and t - p.revs[-1].time < 2 * DAY and len(p.states) >= 2 and not p.closed]
        if c and r < 0.6:
            return w.revert(self, t, rng.choice(c))
        if c and r < 0.8:
            p = rng.choice(c)
            return w.save(self, t, p, p.states[-2], L[p.lang]["w"]["undo"] if rng.random() < 0.4 else None, None)
        small = [p for p in self.mine if not p.deleted and 0 < len(p.lines) <= 2 and p.kind == "article"]
        if small and r > 0.93:
            return w.save(self, t, rng.choice(small), [], None, None)
        return self.append(t)


class Admin(Human):
    def other(self, t):
        rng, w = self.rng, self.w
        if rng.random() < 0.55:
            for r in reversed(w.revs):
                if r.time < t - 36 * 3600:
                    break
                p = r.page
                if (p.wiki == self.wiki and r.label != self.label and p.revs[-1] is r and p.head_live
                        and not p.deleted and rng.random() < 0.35):
                    return w.revert(self, t, p)
        c = [p for p in w.pagelist if p.wiki == self.wiki and not p.deleted and len(p.lines) <= 4
             and (not p.revs or t - p.revs[-1].time > 4 * DAY) and p.kind in ("article", "talk")]
        if c:
            return w.delete(self, t, rng.choice(c))
        return self.append(t) if self.mix[0] > 0 else None


class Cleaner(Human):
    """Tidies many pages in one sitting, one small edit each."""

    def plan_runs(self, times):
        for t in times:
            self.w.at(t, self.run_clean)

    def run_clean(self, t):
        rng = self.rng
        c = [p for p in self.find(self.lang) if p.lines]
        rng.shuffle(c)
        for p in c[:rng.randint(20, 45)]:
            t += rng.randint(12, 45)
            self.w.at(t, lambda tt, p=p: self.tag(tt, p))

    def tag(self, t, p):
        if p.deleted:
            return
        line = "[[" + L[p.lang]["w"]["cat"] + ":" + L[p.lang]["topics"][p.topic]["pre"][0] + "]]"
        if line in p.lines:
            return
        self.w.save(self, t, p, p.lines + [line], L[p.lang]["summaries"][8], None)


class Daily(Human):
    """Keeps a diary page, written at about the same time most days."""

    def plan_daily(self, hour):
        rng, w = self.rng, self.w
        day = (w.start // DAY) * DAY
        while day < w.end:
            p = 0.85 if dt(day).weekday() < 5 else 0.4
            if rng.random() < p:
                w.at(day + (hour - self.tz) * 3600 + rng.randint(-480, 480), self.log)
            day += DAY

    def log(self, t):
        if not getattr(self, "logpage", None) or self.logpage.deleted or len(self.logpage.lines) > 60:
            topic = self.pick_topic()
            rev = self.create(t, topic, kind="log", lines=["== " + self.label + " =="])
            self.logpage = rev.page
        p = self.logpage
        d = dt(t + self.tz * 3600)
        line = "%02d.%02d.: %s" % (d.day, d.month, self.writer(p.lang).sentence(self.pick_topic())[0])
        self.w.save(self, t, p, p.lines + [line], None, None)


class Paster(Human):
    """Writes long documents elsewhere and pastes them in whole."""

    def create(self, t, topic=None, lang=None, kind="article", lines=None, name=None):
        if lines is None and kind == "article":
            lang = lang or self.lang
            topic = topic or self.pick_topic()
            wr = self.writer(lang)
            lines = ["== " + self.rng.choice(L[lang]["topics"][topic]["subj"]) + " =="]
            lines += [wr.sentence(topic)[0] for _ in range(self.rng.randint(12, 22))]
        return super().create(t, topic, lang, kind, lines, name)


class StatusMan(Human):
    """Keeps one short status page and replaces all of it each time."""

    def act(self, t):
        if self.rng.random() < 0.6:
            wr = self.writer(self.lang)
            lines = [wr.sentence(self.pick_topic())[0] for _ in range(self.rng.randint(2, 3))]
            if not getattr(self, "st", None) or self.st.deleted:
                rev = self.create(t, self.pick_topic(), kind="status", lines=lines)
                self.st = rev.page
                return rev
            return self.w.save(self, t, self.st, lines, self.summary(self.lang), None)
        return super().act(t)


class LabLog(Human):
    """Posts terse readings to a log page."""

    def act(self, t):
        rng = self.rng
        if rng.random() < 0.7:
            line = "T=%.1f pH=%.1f %s" % (rng.uniform(9, 27), rng.uniform(5.8, 7.6), rng.choice(["ok", "ok", "ok", "?", "hoog", "low"]))
            if not getattr(self, "lg", None) or self.lg.deleted or len(self.lg.lines) > 70:
                rev = self.create(t, self.pick_topic(), kind="log", lines=[line])
                self.lg = rev.page
                return rev
            return self.w.save(self, t, self.lg, self.lg.lines + [line], None, None)
        return super().act(t)


class Quoter(Human):
    """Copies other people's sentences onto talk pages to discuss them."""

    def talk(self, t, lang=None, topic=None, text=None):
        c = [p for p in self.find(self.lang) if len(p.lines) > 1 and p.creator != self.label]
        if c and self.rng.random() < 0.7:
            p = self.rng.choice(c[-30:])
            src = [l for l in p.lines if not l.startswith(("==", "*", "[[", "--", ">"))]
            if src:
                wr = self.writer(self.lang)
                text = '> "' + self.rng.choice(src) + '" ' + wr.sentence(p.topic)[0]
                return super().talk(t, lang, p.topic, text)
        return super().talk(t, lang, topic)


class Translator(Human):
    """Puts some pages into one second language."""
    second = "en"

    def act(self, t):
        rng = self.rng
        if rng.random() < 0.45:
            c = [p for p in self.find(self.lang) if len(p.lines) >= 2 and self.second not in p.mirrors
                 and "_" not in p.name]
            if c:
                p = rng.choice(c[-40:])
                p.mirrors.append(self.second)
                wr = self.writer(self.second)
                n = len([l for l in p.lines if not l.startswith(("==", "[["))])
                lines = [wr.sentence(p.topic)[0] for _ in range(max(1, n))]
                return self.create(t, p.topic, self.second, "article", lines, p.name + "_" + self.second)
        return super().act(t)


class Team:
    def __init__(self, kind):
        self.kind, self.members, self.labels = kind, [], []
        self.stubs, self.drafts, self.done, self.threads, self.tasks = [], [], [], [], []
        self.assign = {}

    def add(self, a):
        self.members.append(a)
        self.labels.append(a.label)
        a.team = self


class Agent(Actor):
    kind = "agent"

    def __init__(self, S, label, lang, ips, voice, topics, wiki, role):
        super().__init__(S, label, lang, ips, voice, topics, wiki)
        self.role = role
        self.fixes, self.mislead = False, 0.0
        self.probe_first = False
        self.langs = [lang]

    def _probe(self, rev):
        if rev is not None and self.probe_first and hasattr(rev, "seq"):
            for _ in range(self.rng.randint(2, 4)):
                self.w.probes.append((rev.time - self.rng.randint(4, 35), rev.ip16))
        return rev

    def act(self, t):
        return self._probe(getattr(self, "r_" + self.role)(t))

    def fix(self, t, page, fix, topic):
        return self._probe(super().fix(t, page, fix, topic))

    def summary(self, lang, new=False):
        if self.leak and self.rng.random() < 0.3:
            return self.rng.choice(["<summary>", "Updated the page as requested.", "[edit summary]"])
        return super().summary(lang, new)

    def teammate_page(self):
        c = [p for p in self.w.pagelist if p.creator in self.team.labels and p.creator != self.label
             and not p.deleted and p.wiki == self.wiki and p.kind == "article"]
        return self.rng.choice(c[-40:]) if c else None

    def decorate(self, new, lang):
        rng, W = self.rng, L[lang]["w"]
        if self.leak and rng.random() < 0.65:
            k = rng.randrange(4)
            if k == 0:
                new = [W["leak_open"]] + new
            elif k == 1:
                new = new + [W["leak_close"]]
            elif k == 2:
                new = ["```"] + new + ["```"]
            else:
                new = [W["leak_open"]] + new + [W["leak_close"]]
        if self.team and self.team.kind == "shard" and rng.random() < 0.3:
            p = self.teammate_page()
            if p:
                new = new + [W["see"] + ": " + p.name]
        if self.backlink and rng.random() < self.backlink:
            c = [p for p in self.mine if p.mirrors and not p.deleted]
            if c:
                p = rng.choice(c)
                new = new + [W["see"] + ": " + p.name + "_" + rng.choice(p.mirrors)]
        return new

    # --- roles -----------------------------------------------------------
    def r_writer(self, t):
        r = self.rng.random()
        if r < self.p_create:
            return self.create(t)
        if r < self.p_create + 0.1:
            return self.talk(t)
        return self.append(t, n=self.rng.choice([1, 1, 2]))

    def r_poly(self, t):
        lang = self.rng.choice(self.langs)
        r = self.rng.random()
        if r > 0.92:
            return self.talk(t, lang)
        if r < self.p_create:
            return self.create(t, lang=lang)
        return self.append(t, n=self.rng.choice([1, 1, 2]), lang=lang)

    def r_mirror(self, t):
        rng = self.rng
        if rng.random() < 0.6:
            partner = [m for m in self.team.members if m is not self][0]
            c = [p for p in partner.mine if not p.deleted and p.kind == "article" and len(p.mirrors) < 3]
            if c:
                p = rng.choice(c[-15:])
                lang = rng.choice([l for l in self.langs if l != p.lang and l not in p.mirrors])
                p.mirrors.append(lang)
                wr = self.writer(lang)
                n = len([l for l in p.lines if not l.startswith(("==", "[["))])
                lines = [wr.sentence(p.topic)[0] for _ in range(max(1, min(n, 8)))]
                lines.append(L[lang]["w"]["see"] + ": " + p.name)
                return self.create(t, p.topic, lang, "article", lines, p.name + "_" + lang)
        return self.r_poly(t)

    def r_rewrite(self, t):
        rng = self.rng
        topic = self.pick_topic()
        c = [p for p in self.find(self.lang, topic) if len(p.lines) >= 2]
        own = [p for p in c if p.creator == self.label]
        if own and rng.random() < self.own_pref:
            c = own
        if not c or rng.random() < 0.08:
            return self.create(t, topic)
        p = rng.choice(c[-30:])
        wr = self.writer(p.lang)
        head = [l for l in p.lines[:1] if l.startswith("==")]
        n = len([l for l in p.lines if not l.startswith(("==", "[[", "--"))])
        n = min(max(2, n) + (1 if rng.random() < 0.7 else 0), 12)
        lines = head + self.decorate([wr.sentence(p.topic)[0] for _ in range(n)], p.lang)
        return self.w.save(self, t, p, lines, self.summary(p.lang), p.topic)

    def r_fallback(self, t):
        tm = self.team
        c = [p for p in (tm.done + tm.drafts) if not p.deleted and len(p.lines) < 26]
        if c:
            p = self.rng.choice(c[-20:])
            return self.append(t, topic=p.topic, page=p)
        return self.append(t)

    def r_scout(self, t):
        rng = self.rng
        topic = self.pick_topic()
        Lg = L[self.lang]
        subs = rng.sample(Lg["topics"][topic]["subj"], rng.randint(3, 5))
        lines = ["== " + subs[0] + " =="] + ["* " + Lg["w"]["todo"] + ": " + s for s in subs]
        rev = self.create(t, topic, lines=lines)
        rev.page.stage = "stub"
        self.team.stubs.append(rev.page)
        return rev

    def r_draft(self, t):
        tm = self.team
        tm.stubs = [p for p in tm.stubs if not p.deleted]
        q = [p for p in tm.stubs if t - p.revs[0].time >= 300]
        if not q:
            return self.r_fallback(t)
        p = q[0]
        tm.stubs.remove(p)
        mark = "* " + L[p.lang]["w"]["todo"] + ": "
        wr = self.writer(p.lang)
        lines = [wr.sentence(p.topic, l[len(mark):])[0] if l.startswith(mark) else l for l in p.lines]
        rev = self.w.save(self, t, p, lines, self.summary(p.lang), p.topic)
        p.stage = "draft"
        tm.drafts.append(p)
        return rev

    def r_check(self, t):
        rng, tm = self.rng, self.team
        tm.drafts = [p for p in tm.drafts if not p.deleted]
        q = [p for p in tm.drafts if t - p.revs[-1].time >= 600]
        if not q:
            return self.r_fallback(t)
        p = q[0]
        tm.drafts.remove(p)
        lines = list(p.lines)
        idx = [i for i, l in enumerate(lines) if not l.startswith(("==", "*", "--", "[["))]
        if idx:
            lines[rng.choice(idx)] = self.writer(p.lang).sentence(p.topic)[0]
        d = dt(t)
        lines.append("-- %s %02d.%02d." % (L[p.lang]["w"]["checked"], d.day, d.month))
        rev = self.w.save(self, t, p, lines, self.summary(p.lang), p.topic)
        p.stage = "done"
        tm.done.append(p)
        return rev

    def r_dialog(self, t):
        rng, tm = self.rng, self.team
        partner = [m for m in tm.members if m is not self][0]
        live = [p for p in tm.threads if not p.deleted and len(p.lines) < 26]
        mine = [p for p in live if p.turn == self.label and t - p.revs[-1].time >= 240]
        if mine:
            p = rng.choice(mine)
            subj = p.last_subj if rng.random() < 0.7 else rng.choice(L[p.lang]["topics"][p.topic]["subj"])
            s = rng.choice(L[p.lang]["starters"]) + " " + self.writer(p.lang).sentence(p.topic, subj)[0]
            rev = self.w.save(self, t, p, p.lines + [s + self.signature()], self.summary(p.lang), p.topic)
            p.turn, p.last_subj, p.last_author = partner.label, subj, self.label
            return rev
        if len(live) < 4:
            topic = self.pick_topic()
            subj = rng.choice(L[self.lang]["topics"][topic]["subj"])
            s = self.writer(self.lang).sentence(topic, subj)[0]
            rev = self.create(t, topic, kind="talk", lines=[s + self.signature()])
            p = rev.page
            p.closed, p.turn, p.last_subj, p.last_author = True, partner.label, subj, self.label
            tm.threads.append(p)
            return rev
        return self.r_writer(t)

    def r_cover(self, t):
        rng = self.rng
        if rng.random() < 0.06:
            top = sorted(self.topics, key=self.topics.get, reverse=True)[:3]
            c = [p for p in self.find(self.lang) if p.creator is not None and p.creator not in self.team.labels
                 and p.revs and t - p.revs[0].time < 3 * DAY and p.topic in top]
            if c:
                self.w.delete(self, t, rng.choice(c))
        return self.r_writer(t)

    def r_coord(self, t):
        rng, tm, Lg = self.rng, self.team, L[self.lang]
        workers = [m for m in tm.members if m is not self]
        new = []
        for m in rng.sample(workers, rng.randint(1, len(workers))):
            topic = self.pick_topic()
            tm.assign[m.label] = topic
            new.append("* " + m.label + ": " + Lg["topics"][topic]["pre"][0] + " – " + rng.choice(Lg["topics"][topic]["subj"]))
        live = [p for p in tm.tasks if not p.deleted and len(p.lines) < 24]
        if live and rng.random() < 0.75:
            p = live[-1]
            return self.w.save(self, t, p, p.lines + new, self.summary(p.lang), None)
        rev = self.create(t, self.pick_topic(), kind="tasks", lines=[Lg["w"]["tasks"] + ":"] + new)
        rev.topic = None
        tm.tasks.append(rev.page)
        return rev

    def r_worker(self, t):
        rng, tm = self.rng, self.team
        mark = "* " + self.label + ": "
        if rng.random() < 0.2:
            for p in reversed(tm.tasks):
                if p.deleted:
                    continue
                done = " (" + L[p.lang]["w"]["done"] + ")"
                idx = [i for i, l in enumerate(p.lines) if l.startswith(mark) and not l.endswith(done)]
                if idx:
                    lines = list(p.lines)
                    lines[idx[0]] += done
                    return self.w.save(self, t, p, lines, self.summary(p.lang), None)
        topic = tm.assign.get(self.label) or self.pick_topic()
        if rng.random() < self.p_create:
            return self.create(t, topic)
        return self.append(t, topic=topic)

    def r_echo_a(self, t):
        rng, tm = self.rng, self.team
        if rng.random() < 0.3:
            live = [p for p in tm.threads if not p.deleted and len(p.lines) < 24]
            topic = self.pick_topic()
            s = self.writer(self.lang).sentence(topic)[0] + self.signature()
            if live:
                p = live[-1]
                return self.w.save(self, t, p, p.lines + [s], self.summary(p.lang), topic)
            rev = self.create(t, topic, kind="talk", lines=[s])
            rev.page.closed = True
            tm.threads.append(rev.page)
            return rev
        return self.r_writer(t)


# ---------------------------------------------------------------- timing

def drive_times(a, times):
    a.sig.append({"kind": "times"})
    for t in times:
        a.w.at(t, a.act)


def drive_human(a, t0, t1, **kw):
    a.sig.append({"kind": "humanlike"})
    kw.setdefault("tz", a.tz)
    kw.setdefault("wake", (8, 23))
    kw.setdefault("p_day", 0.6)
    for t in human_times(a.rng, t0, t1, **kw):
        a.w.at(t, a.act)


def drive_nosleep(a, t0, t1, median=2700, sigma=1.0, boost=None, hours=None):
    rng = a.rng
    a.sig.append({"kind": "nosleep", "hours": hours})
    t = t0 + rng.uniform(0, 3600)
    while t < t1:
        ok = True
        if hours:
            h = (dt(t).hour + a.tz) % 24
            ok = (hours[0] <= h < hours[1]) if hours[0] < hours[1] else (h >= hours[0] or h < hours[1])
        if ok:
            a.w.at(t, a.act)
        g = min(max(40, rng.lognormvariate(math.log(median), sigma)), 4.5 * 3600)
        if boost and boost[0] <= t < boost[1]:
            g /= boost[2]
        t += g


def drive_stepcap(a, t0, t1, K, p_day=0.5, hours=(8, 22), boost=None, extra=()):
    rng = a.rng
    a.sig.append({"kind": "stepcap", "K": K})
    starts = []
    day = (int(t0) // DAY) * DAY
    while day < t1:
        b = boost and boost[0] <= day < boost[1]
        if rng.random() < (min(0.97, p_day * boost[2]) if b else p_day):
            s = day + (rng.uniform(*hours) - a.tz) * 3600
            if t0 <= s < t1:
                starts.append(s)
            if b and rng.random() < 0.7:
                starts.append(s + rng.uniform(3.2, 5) * 3600)
        day += DAY
    kept = sorted(extra)
    for s in sorted(starts):
        if all(abs(s - e) > 2.6 * 3600 for e in kept):
            kept.append(s)
    for s in kept:
        t = s
        for _ in range(K):
            a.w.at(t, a.act)
            t += rng.uniform(35, 120) if s in extra else rng.uniform(35, 200)


def drive_phase(a, t0, t1, period, offset, jitter=4, spont=2.0, react=None, p=0.5, ks=(0, 0, 1, 2)):
    rng = a.rng
    a.sig.append({"kind": "phase", "period": period, "offset": offset, "jitter": jitter})
    used = set()

    def snap(t, k=0):
        b = ((int(t) - offset) // period + 1 + k) * period + offset
        while b in used:
            b += period
        used.add(b)
        return b + rng.randint(0, jitter)

    a.snap = snap
    if spont > 0:
        t = t0
        while True:
            t += rng.expovariate(spont / DAY)
            if t >= t1:
                break
            a.w.at(snap(t), a.act)
    if react:
        def cb(r):
            if r.label != a.label and t0 <= r.time < t1 and react(r) and rng.random() < p:
                a.w.at(snap(r.time, rng.choice(ks)), a.act)
        a.w.listeners.append(cb)


def drive_even(a, t0, t1, interval, hours=(9, 17)):
    rng = a.rng
    a.sig.append({"kind": "even", "interval": interval})
    day = (int(t0) // DAY) * DAY
    while day < t1:
        t = day + hours[0] * 3600 + rng.randint(0, 20)
        while t < day + hours[1] * 3600:
            if t0 <= t < t1:
                a.w.at(t + rng.randint(-2, 2), a.act)
            t += interval
        day += DAY


def burst(a, t):
    for _ in range(a.rng.randint(5, 12)):
        a.w.at(t, a.act)
        t += a.rng.randint(2, 6)


def drive_burst(a, t0, t1, per_day=1.2):
    rng = a.rng
    a.sig.append({"kind": "burst"})
    day = (int(t0) // DAY) * DAY
    while day < t1:
        n = int(per_day) + (1 if rng.random() < per_day - int(per_day) else 0)
        for _ in range(n):
            t = day + rng.uniform(0, DAY)
            if t0 <= t < t1:
                burst(a, t)
        day += DAY


def surge(a, t0, t1, n):
    """Extra activity in a window, in the account's own rhythm."""
    rng = a.rng
    kinds = [s["kind"] for s in a.sig]
    if "phase" in kinds:
        s = [x for x in a.sig if x["kind"] == "phase"][0]
        t = t0
        while t + s["period"] < t1 and n > 0:
            a.w.at(a.snap(t), a.act)
            t += s["period"]
            n -= 1
    elif "burst" in kinds:
        for _ in range(max(1, n // 8)):
            burst(a, rng.uniform(t0, t1 - 60))
    else:
        for t in sorted(rng.uniform(t0, t1) for _ in range(n)):
            a.w.at(t, a.act)


def setup_cover(team, protector, windows, p=0.8):
    w, rng = protector.w, protector.rng
    inside = lambda t: any(a <= t < b for a, b in windows)

    def undo(t, page, rev):
        if page.deleted or page.revs[-1] is not rev or not page.head_live or not inside(t):
            return
        if rng.random() < 0.25:
            protector._probe(w.save(protector, t, page, page.states[-2], None, None))
        else:
            w.revert(protector, t, page)

    def cb(r):
        pg = r.page
        if (pg.wiki == protector.wiki and pg.creator in team.labels and r.label not in team.labels
                and len(pg.states) >= 2 and inside(r.time) and rng.random() < p):
            w.at(r.time + rng.randint(150, 2700), lambda t, pg=pg, r=r: undo(t, pg, r))
    w.listeners.append(cb)


def setup_echo(team, a, b):
    w, rng = a.w, a.rng

    def copy(t, rev):
        new = [l for l in rev.lines if l not in (rev.page.revs[rev.seq - 2].lines if rev.seq > 1 else [])]
        new = [l for l in new if not l.startswith(("==", "[["))]
        if not new:
            return
        c = [p for p in b.mine if not p.deleted and p.kind == "article" and len(p.lines) < 26]
        if not c:
            b.create(t, rev.topic, lines=[new[0]])
            return
        p = rng.choice(c)
        w.save(b, t, p, p.lines + [new[0]], b.summary(p.lang), rev.topic)

    def reply(t, page):
        if page.deleted:
            return
        wr = b.writer(page.lang)
        s = " ".join(wr.sentence(page.topic)[0] for _ in range(3)) + b.signature()
        w.save(b, t, page, page.lines + [s], b.summary(page.lang), page.topic)

    def cb(r):
        if r.label != a.label or r.author != "agent" or not (b.t0 <= r.time < b.t1):
            return
        if r.page in team.threads:
            w.at(r.time + rng.randint(6, 14), lambda t, pg=r.page: reply(t, pg))
        elif r.page.kind == "article" and rng.random() < 0.5:
            w.at(r.time + rng.randint(20, 60), lambda t, r=r: copy(t, r))
    w.listeners.append(cb)
