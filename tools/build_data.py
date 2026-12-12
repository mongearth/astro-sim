"""작품 자료 정리 스크립트.

학생 원자료(학번, 이름 포함)는 교사 OneDrive 폴더에서 읽기만 하고,
사이트에는 작품 번호로만 된 공개 자료(data/works.json, docs/sims/*.html)를 쓴다.
학번과 작품 번호 대응표는 교사 폴더(PRIVATE_OUT)에만 저장한다.

실행: python -I tools/build_data.py
"""
import hashlib, json, os, random, re, shutil, sys
from collections import Counter, defaultdict

import docx
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL = r"C:\Users\user\OneDrive - 부산과학고등학교\1. 부산과학고\01. 수업 및 평가\1. 2026 수업 평가\천문 시뮬레이션 수행평가"
SRC = os.path.join(EVAL, "11_학생 산출물, 평가 및 채점, 교과세특 기록")
GUIDE = os.path.join(EVAL, "10_2학기 1학년 행성우주과학 수행평가 운영(2026.10)", "00_학기 공통 문서", "행성우주과학 수행평가 안내문(학생용).docx")
PUBLIC_HTML = os.path.join(SRC, "02_HTML 정리본_공개용(이름 삭제, 학번_제목)")
PRIVATE_OUT = os.path.join(SRC, "04_웹사이트(작품 번호 대응표와 검토)")
EXCLUDE = {"1208", "1411"}  # 전학생
FAIR_SALT = "astro-sim-fair-2026"

UNITS = {
    "Ⅰ": "우주 탐사와 행성계",
    "Ⅱ": "태양과 별의 관측",
    "Ⅲ": "은하와 우주",
}


def clean(v):
    if v is None:
        return ""
    s = str(v).replace("\r\n", "\n").replace("\r", "\n").strip()
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s


def read_topics():
    d = docx.Document(GUIDE)
    topics = {}
    for t in d.tables:
        head = [c.text.strip() for c in t.rows[0].cells]
        if head[:3] != ["번호", "중단원", "소주제"]:
            continue
        for r in t.rows[1:]:
            c = [x.text.strip() for x in r.cells]
            num = int(c[0])
            m = re.match(r"(Ⅰ|Ⅱ|Ⅲ)-(\d+)\s+(.*)", c[1])
            unit, sub, subname = m.group(1), int(m.group(2)), m.group(3)
            name = c[2]
            inc = ""
            mm = re.match(r"(.*?)\s*\((.*)\)\s*$", name)
            if mm:
                name, inc = mm.group(1).strip(), mm.group(2).strip()
            topics[num] = {
                "num": num, "code": f"{num:02d}", "unit": unit, "unitName": UNITS[unit],
                "sub": f"{unit}-{sub}", "subName": subname, "name": name, "includes": inc,
                "pages": c[3], "vars": c[4], "outputs": c[5],
            }
    assert len(topics) == 32, len(topics)
    return topics


def read_sheet(path):
    ws = openpyxl.load_workbook(path, read_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    head = [clean(h) for h in rows[0]]
    sid_col = next(i for i, h in enumerate(head) if "학번" in h)
    out = {}
    for r in rows[1:]:
        sid = clean(r[sid_col])
        if not re.fullmatch(r"1[1-5]\d\d", sid) or sid in EXCLUDE:
            continue
        out[sid] = r  # 같은 학번이 여러 번이면 마지막 응답
    return head, out


def main():
    topics = read_topics()

    # 채점표에서 학번별 소주제
    ws = openpyxl.load_workbook(os.path.join(SRC, "00_3단계 채점표(대화 확인 반영, 2026-12-12).xlsx"), read_only=True)["채점표"]
    topic_of = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] and str(r[0]) not in EXCLUDE:
            topic_of[str(r[0])] = int(re.match(r"\s*(\d+)", str(r[4])).group(1))
    assert len(topic_of) == 90, len(topic_of)

    h4, s4 = read_sheet(os.path.join(SRC, "수행4 개발노트 3(최종 설명서)과 오늘의 성찰(1-90).xlsx"))
    h3, s3 = read_sheet(os.path.join(SRC, "수행3 개발노트 2와 오늘의 성찰(1-90).xlsx"))
    assert set(s4) == set(topic_of), set(s4) ^ set(topic_of)

    # 공개용 HTML 파일
    files = {f[:4]: f for f in os.listdir(PUBLIC_HTML) if f.endswith(".html")}
    assert set(files) == set(topic_of)

    # 학생 이름 목록(실명 검사용, 저장하지 않음)
    names = {}
    for sid, r in s4.items():
        nm = re.sub(r"^\[.*?\]", "", clean(r[4])).strip()
        names[sid] = nm

    # 작품 번호: 소주제 번호 + 소주제 안 순번(학번 순서가 드러나지 않게 섞음)
    by_topic = defaultdict(list)
    for sid, t in topic_of.items():
        by_topic[t].append(sid)
    wid = {}
    for t, sids in by_topic.items():
        sids.sort(key=lambda s: hashlib.sha256(f"order-{s}".encode()).hexdigest())
        for i, s in enumerate(sids, 1):
            wid[s] = f"{t:02d}-{i}"

    works, private_rows, name_hits = [], [], []
    os.makedirs(os.path.join(ROOT, "docs", "sims"), exist_ok=True)
    for sid in sorted(topic_of, key=lambda s: (topic_of[s], wid[s])):
        r4 = s4[sid]
        r3 = s3.get(sid)
        t = topics[topic_of[sid]]
        title = files[sid][5:-5].strip()
        final_q = clean(r4[24])
        if r3 is not None and (not final_q or (len(final_q) < 25 and "같" in final_q)):
            quiz = [clean(r3[15]), clean(r3[16]), clean(r3[17])]
            quiz_src = "수행3"
        else:
            quiz = [final_q]
            quiz_src = "수행4"
        w = {
            "id": wid[sid], "topic": t["num"], "unit": t["unit"], "sub": t["sub"],
            "title": title,
            "purpose": clean(r4[10]), "principle": clean(r4[11]),
            "usage": clean(r4[12]), "limits": clean(r4[13]),
            "knownIssues": clean(r4[25]), "quiz": [q for q in quiz if q],
            "teacherNote": "", "reviewed": False,
        }
        # 실명 검사: 모든 학생 이름(성+이름, 이름 두 글자)
        blob = " ".join([w["title"], w["purpose"], w["principle"], w["usage"], w["limits"], w["knownIssues"]] + w["quiz"])
        for osid, nm in names.items():
            if len(nm) >= 2 and nm in blob:
                name_hits.append((wid[sid], "성명", nm, osid))
            elif len(nm) == 3 and re.search(rf"(?<![가-힣]){re.escape(nm[1:])}(?![가-힣])", blob):
                name_hits.append((wid[sid], "이름만", nm[1:], osid))
        if re.search(r"(?<!\d)1[1-5]\d\d(?!\d)", blob):
            for m in re.finditer(r"(?<![\d.])1[1-5](0[1-9]|1\d)(?![\d.])", blob):
                name_hits.append((wid[sid], "학번 모양 숫자", blob[max(0, m.start() - 15):m.end() + 15], ""))
        works.append(w)

        # 시뮬레이션 공개본: 학번 지우기
        html = open(os.path.join(PUBLIC_HTML, files[sid]), encoding="utf-8").read()
        n_sid = html.count(sid)
        html = re.sub(rf"{sid}\s*[_·]\s*", "", html)
        html = html.replace(sid, "")
        with open(os.path.join(ROOT, "docs", "sims", f"{wid[sid]}.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        private_rows.append([sid, sid[1], names[sid], wid[sid], t["code"], t["name"], title, quiz_src, n_sid])

    with open(os.path.join(ROOT, "data", "topics.json"), "w", encoding="utf-8") as f:
        json.dump({"units": UNITS, "topics": [topics[k] for k in sorted(topics)]}, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, "data", "works.json"), "w", encoding="utf-8") as f:
        json.dump(works, f, ensure_ascii=False, indent=1)

    # 대응표(비공개)
    os.makedirs(PRIVATE_OUT, exist_ok=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "작품 번호 대응표"
    ws.append(["학번", "반", "이름", "작품 번호", "소주제 번호", "소주제", "사이트 제목", "탐구 문제 출처", "화면 안 학번 지운 수"])
    for row in sorted(private_rows):
        ws.append(row)
    ws2 = wb.create_sheet("실명·학번 검사")
    ws2.append(["작품 번호", "구분", "찾은 글자", "해당 학번"])
    for row in name_hits:
        ws2.append(list(row))
    out = os.path.join(PRIVATE_OUT, "작품 번호 대응표(비공개).xlsx")
    wb.save(out)

    print("works", len(works), "topics", len(topics))
    print("unit counts", Counter(w["unit"] for w in works))
    print("quiz src", Counter(r[7] for r in private_rows))
    print("sid removed in", [(r[3], r[8]) for r in private_rows if r[8]])
    print("name/sid hits", len(name_hits))
    for h in name_hits[:40]:
        print("  ", h[0], h[1], h[2])
    print("saved", out)


if __name__ == "__main__":
    main()
