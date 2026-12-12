"""박람회 배정 3작품 만들기.

규칙(2026-12-13 교사 결정, 질문 1의 1번)
- 1개: 내 작품과 같은 중단원, 다른 반 친구 작품(없으면 같은 대단원의 가장 가까운 소주제)
- 2개: 내 대단원이 아닌 대단원의 작품(가능하면 두 대단원에서 하나씩, 다른 반 우선)
- 작품마다 받는 배정 수가 3개 안팎으로 고르게

입력: 교사 폴더의 대응표(비공개). 출력: data/fair.json(학번은 해시로만), 교사 폴더에 배정표 xlsx.
"""
import hashlib, json, os, random, sys
from collections import Counter

import openpyxl

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_data import PRIVATE_OUT, ROOT, FAIR_SALT  # noqa: E402

TARGET = 3


def load_students():
    wb = openpyxl.load_workbook(os.path.join(PRIVATE_OUT, "작품 번호 대응표(비공개).xlsx"), read_only=True)
    rows = list(wb["작품 번호 대응표"].iter_rows(min_row=2, values_only=True))
    works = json.load(open(os.path.join(ROOT, "data", "works.json"), encoding="utf-8"))
    meta = {w["id"]: w for w in works}
    studs = []
    for sid, cls, name, wid, *_ in rows:
        w = meta[wid]
        studs.append({"sid": str(sid), "cls": str(cls), "name": name, "wid": wid,
                      "unit": w["unit"], "sub": w["sub"], "topic": w["topic"]})
    return studs


def attempt(studs, rng):
    load = Counter()
    owner_cls = {s["wid"]: s["cls"] for s in studs}
    info = {s["wid"]: s for s in studs}
    assign = {s["sid"]: [] for s in studs}

    def pick(cands, s, extra_cost):
        best, bc = None, None
        for w in cands:
            c = load[w] * 10 + extra_cost(w) + rng.random()
            if bc is None or c < bc:
                best, bc = w, c
        return best

    order = studs[:]
    rng.shuffle(order)
    # 1) 같은 중단원(다른 반)
    for s in sorted(order, key=lambda s: sum(1 for t in studs if t["sub"] == s["sub"] and t["cls"] != s["cls"])):
        cands = [t["wid"] for t in studs if t["sub"] == s["sub"] and t["cls"] != s["cls"]]
        if not cands:  # 같은 대단원, 가장 가까운 소주제, 다른 반
            cands0 = [t for t in studs if t["unit"] == s["unit"] and t["cls"] != s["cls"] and t["sub"] != s["sub"]]
            dmin = min(abs(t["topic"] - s["topic"]) for t in cands0)
            cands = [t["wid"] for t in cands0 if abs(t["topic"] - s["topic"]) == dmin]
        w = pick(cands, s, lambda w: 0)
        assign[s["sid"]].append(w)
        load[w] += 1
    # 2) 다른 대단원 2개
    for rnd in range(2):
        rng.shuffle(order)
        for s in order:
            got = assign[s["sid"]]
            got_units = {info[w]["unit"] for w in got[1:]}
            cands = [t["wid"] for t in studs if t["unit"] != s["unit"] and t["wid"] not in got]
            w = pick(cands, s, lambda w: (4 if owner_cls[w] == s["cls"] else 0) + (3 if info[w]["unit"] in got_units else 0))
            got.append(w)
            load[w] += 1
    return assign, load


def score(studs, assign, load):
    info = {s["wid"]: s for s in studs}
    spread = sum((load[s["wid"]] - TARGET) ** 2 for s in studs)
    same_unit_pair = sum(1 for s in studs if info[assign[s["sid"]][1]]["unit"] == info[assign[s["sid"]][2]]["unit"])
    same_cls = sum(1 for s in studs for w in assign[s["sid"]][1:] if info[w]["cls"] == s["cls"])
    return spread * 100 + same_cls * 3 + same_unit_pair


def main():
    studs = load_students()
    best = None
    for seed in range(3000):
        rng = random.Random(seed)
        a, l = attempt(studs, rng)
        sc = score(studs, a, l)
        if best is None or sc < best[0]:
            best = (sc, seed, a, l)
    sc, seed, assign, load = best
    info = {s["wid"]: s for s in studs}
    print("seed", seed, "score", sc)
    print("load dist", sorted(Counter(load[s["wid"]] for s in studs).items()))
    print("pairs same other-unit", sum(1 for s in studs if info[assign[s["sid"]][1]]["unit"] == info[assign[s["sid"]][2]]["unit"]))
    print("same class in cross slots", sum(1 for s in studs for w in assign[s["sid"]][1:] if info[w]["cls"] == s["cls"]))
    print("slot1 same sub", sum(1 for s in studs if info[assign[s["sid"]][0]]["sub"] == s["sub"]))
    for s in studs:
        a = assign[s["sid"]]
        assert s["wid"] not in a and len(set(a)) == 3

    fair = {hashlib.sha256((FAIR_SALT + s["sid"]).encode()).hexdigest()[:16]: assign[s["sid"]] for s in studs}
    with open(os.path.join(ROOT, "data", "fair.json"), "w", encoding="utf-8") as f:
        json.dump(fair, f, ensure_ascii=False, indent=0)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "박람회 배정"
    ws.append(["학번", "반", "이름", "내 작품", "내 중단원", "배정 1(같은 중단원)", "배정 2", "배정 3", "내 작품이 배정된 수"])
    for s in sorted(studs, key=lambda s: s["sid"]):
        a = assign[s["sid"]]
        ws.append([s["sid"], s["cls"], s["name"], s["wid"], s["sub"]] + [f'{w} ({info[w]["sub"]})' for w in a] + [load[s["wid"]]])
    out = os.path.join(PRIVATE_OUT, "박람회 배정표(비공개).xlsx")
    wb.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
