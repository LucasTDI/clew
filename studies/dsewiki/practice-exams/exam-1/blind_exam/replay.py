"""Replays planned actions in time order and produces revisions and events (internal form)."""
import random

MAX_BLOCKS = 14


class PageState:
    def __init__(self, page):
        self.page = page
        self.blocks = tuple(page.base)
        self.exists = bool(page.base) or page.n_before > 0
        self.deleted = False
        self.revs = []              # internal revision dicts
        self.deletions = 0
        self.recreations = 0
        self.live_differs = False


def body_of(blocks):
    return "\n\n".join("\n".join(b[3]) for b in blocks)


def replay(world):
    rng = random.Random(f"replay:{world.seed}:{world.rng.random()}")
    acts = sorted(world.actions, key=lambda a: (a.t, a.oid))
    states = {}
    revisions, events = [], []
    used = dict(revert=0, restore=0)
    oid_to_rev = {}

    def st_of(a):
        key = (a.wiki, a.page)
        if key not in states:
            states[key] = PageState(world.pages[key])
        return states[key]

    for a in acts:
        a.t = a.t.replace(microsecond=0)
        if a.kind == "probe":
            events.append(dict(type="probe", t=a.t, ip16=a.ip16, action=a))
            continue
        st = st_of(a)
        if a.kind == "save":
            live_before = st.blocks
            blocks = list(st.blocks)
            restore_of = None
            if a.op in ("block", "note"):
                if st.deleted:
                    blocks = []
                    st.deleted = False
                    st.recreations += 1
                blocks.append((a.label, a.op, a.topic, tuple(a.lines)))
                while len(blocks) > MAX_BLOCKS:
                    blocks.pop(0)
            elif a.op == "typo":
                if st.deleted:
                    continue
                cand = [(i, j) for i, b in enumerate(blocks) for j, ln in enumerate(b[3]) if len(ln) > 12]
                if not cand:
                    continue
                i, j = rng.choice(cand)
                b = blocks[i]
                lines = list(b[3])
                new = world.typo(lines[j])
                if new == lines[j]:
                    new = lines[j] + "."
                lines[j] = new
                blocks[i] = (b[0], b[1], b[2], tuple(lines))
            elif a.op == "cleanup":
                if st.deleted:
                    continue
                idx = [i for i, b in enumerate(blocks) if b[0] == a.meta["target_label"] and b[1] == "block"]
                if not idx:
                    continue
                blocks.pop(idx[-1])
            elif a.op == "restore":
                if st.deleted or used["restore"] >= world.quota["restore"]:
                    continue
                if len(st.revs) < 2 or st.revs[-1]["oid"] != a.meta["target"] or st.live_differs:
                    continue
                blocks = list(st.revs[-2]["blocks"])
                restore_of = st.revs[-2]
                used["restore"] += 1
            else:
                raise ValueError(a.op)
            blocks = tuple(blocks)
            if body_of(blocks) == body_of(live_before) and a.op != "restore":
                continue
            seq = len(st.revs) + 1
            rev = dict(wiki=a.wiki, page=a.page, seq=seq, t=a.t, label=a.label, ip16=a.ip16, ip_full=a.ip_full,
                       summary=a.summary, oid=a.oid, op=a.op, topic=a.topic if a.op == "block" else None,
                       persona_kind=a.persona.kind, blocks=blocks, body=body_of(blocks),
                       live_before=body_of(live_before), head_before=st.revs[-1]["body"] if st.revs else None,
                       first_of_page=(seq == 1), recreated=False, restore_of=restore_of, action=a,
                       base_existed=st.page.n_before > 0)
            if a.op in ("block", "note") and live_before == () and st.recreations and seq > 1:
                rev["recreated"] = True
            st.blocks = blocks
            st.exists = True
            st.live_differs = False
            st.revs.append(rev)
            revisions.append(rev)
            oid_to_rev[a.oid] = rev
        elif a.kind == "delete":
            if not st.exists or st.deleted:
                continue
            st.deleted = True
            st.deletions += 1
            st.blocks = ()
            events.append(dict(type="delete", t=a.t, wiki=a.wiki, page=a.page, label=a.label, ip16=a.ip16,
                               action=a, summary=a.meta["summary"], target=None))
        elif a.kind == "revert":
            q = a.meta.get("quota")
            if q and used[q] >= world.quota[q]:
                continue
            if st.deleted or not st.revs or st.revs[-1]["oid"] != a.meta["target"] or st.live_differs:
                continue
            target = st.revs[-1]
            if len(st.revs) >= 2:
                prev_blocks = st.revs[-2]["blocks"]
            elif st.page.base:
                prev_blocks = tuple(st.page.base)
            else:
                continue
            if target["label"] == a.label:
                continue
            st.blocks = prev_blocks
            st.live_differs = True
            if q:
                used[q] += 1
            events.append(dict(type="revert", t=a.t, wiki=a.wiki, page=a.page, label=a.label, ip16=a.ip16,
                               action=a, summary=a.meta["summary"], target=target))
    for rev in revisions:
        rev["page_state"] = states[(rev["wiki"], rev["page"])]
    return dict(revisions=revisions, events=events, states=states, oid_to_rev=oid_to_rev)
