"""정적 사이트 생성기: data/*.json -> docs/ (GitHub Pages가 docs 폴더를 그대로 공개)

실행: python -I tools/build_site.py
설정은 아래 SITE 사전에서 바꾼다.
- base_url: 실제 공개 주소(검색 등록, sitemap, 공유 미리보기에 쓰임)
- indexable: False이면 모든 페이지에 noindex(교사 검토 전). 검토가 끝나면 True로 바꾸고 다시 빌드.
"""
import html, json, os, re, sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")

SITE = {
    "name": "행성우주과학 탐구 시뮬레이션",
    "tagline": "고등학생이 생성형 AI와 함께 만들고 직접 검증한 천문 시뮬레이션 90편",
    "base_url": "https://mongearth.github.io/astro-sim",
    "indexable": False,
    "school": "부산과학고등학교",
    "year": 2026,
    "license": "CC BY-NC 4.0",
    "license_url": "https://creativecommons.org/licenses/by-nc/4.0/deed.ko",
    "fair_until": "2026-12-18",
}
from datetime import datetime
ASSET_VER = datetime.now().strftime("%Y%m%d%H%M")

data = json.load(open(os.path.join(ROOT, "data", "topics.json"), encoding="utf-8"))
UNITS, TOPICS = data["units"], {t["num"]: t for t in data["topics"]}
WORKS = json.load(open(os.path.join(ROOT, "data", "works.json"), encoding="utf-8"))
OVR_PATH = os.path.join(ROOT, "data", "review.json")  # 교사 검토 반영(선택)
OVR = json.load(open(OVR_PATH, encoding="utf-8")) if os.path.exists(OVR_PATH) else {}
QUIZ_PATH = os.path.join(ROOT, "data", "quiz_sim.json")  # 시뮬레이션 안 탐구 문제(최종본에서 뽑음)
QUIZ_SIM = json.load(open(QUIZ_PATH, encoding="utf-8")) if os.path.exists(QUIZ_PATH) else {}
for w in WORKS:
    w["quizSim"] = QUIZ_SIM.get(w["id"], [])
    # review.json에 적힌 칸은 빈 글자도 그대로 반영한다(지운 칸, 지운 탐구 문제).
    w.update({k: v for k, v in OVR.get(w["id"], {}).items() if v is not None})
    w["quiz"] = [q for q in w["quiz"] if q.strip()]

KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist"
KATEX_HEAD = f"""<link rel="stylesheet" href="{KATEX}/katex.min.css">
<script defer src="{KATEX}/katex.min.js"></script>
<script defer src="{KATEX}/contrib/auto-render.min.js" onload="renderMathInElement(document.querySelector('.wmain'),{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}},{{left:'\\\\(',right:'\\\\)',display:false}},{{left:'\\\\[',right:'\\\\]',display:true}}],throwOnError:false}})"></script>"""
MATH_RE = re.compile(r"\$[^$\n]+\$|\\\(|\\\[")

UNIT_NUM = {"Ⅰ": "1", "Ⅱ": "2", "Ⅲ": "3"}
SUBS = {}
for t in TOPICS.values():
    SUBS.setdefault(t["sub"], {"sub": t["sub"], "name": t["subName"], "unit": t["unit"], "topics": []})["topics"].append(t["num"])
works_by_topic = {}
for w in WORKS:
    works_by_topic.setdefault(w["topic"], []).append(w)

e = lambda s: html.escape(str(s), quote=True)


def paras(text):
    text = (text or "").strip()
    if not text:
        return ""
    blocks = re.split(r"\n\s*\n", text)
    return "".join("<p>" + "<br>".join(e(l) for l in b.split("\n")) + "</p>" for b in blocks)


def first_sentence(text, n=120):
    t = re.sub(r"\s+", " ", text or "").strip()
    return (t[: n - 1] + "…") if len(t) > n else t


def page(path, title, desc, body, depth, extra_head="", canonical=None, jsonld=None, og_image=None):
    up = "../" * depth
    url = SITE["base_url"].rstrip("/") + "/" + (canonical if canonical is not None else path.replace("index.html", ""))
    robots = "" if SITE["indexable"] else '<meta name="robots" content="noindex, nofollow">'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    og = og_image or f"{SITE['base_url']}/assets/og.png"
    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(og)}">
<meta property="og:locale" content="ko_KR">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{up}assets/site.css?v={ASSET_VER}">
{extra_head}
{ld}
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{up}index.html"><span class="brand-mark" aria-hidden="true"></span><span>{e(SITE['name'])}</span></a>
    <nav class="nav" aria-label="주 메뉴">
      <a class="hide-sm" href="{up}index.html#units">단원별 보기</a>
      <a href="{up}fair/index.html">박람회</a>
      <a href="{up}about/index.html">만든 과정</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <p><strong>{e(SITE['school'])} 1학년 학생 작품</strong> · {SITE['year']}학년도 2학기 행성우주과학 수행평가 산출물</p>
    <p>시뮬레이션과 설명은 학생이 만들었으며, 단순화한 가정과 오류가 있을 수 있습니다. 작품마다 적힌 한계를 함께 읽어 주세요.</p>
    <p>이용 조건: <a href="{SITE['license_url']}" rel="license">{SITE['license']}</a> (출처 표시, 비영리). 작품은 이름 없이 작품 번호로만 공개합니다.</p>
  </div>
</footer>
</body>
</html>
"""
    out = os.path.join(DOCS, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    return url


def work_card(w, up):
    t = TOPICS[w["topic"]]
    thumb = f"{up}thumbs/{w['id']}.webp"
    has_thumb = os.path.exists(os.path.join(DOCS, "thumbs", f"{w['id']}.webp"))
    img = f'<img src="{thumb}" alt="" loading="lazy" width="320" height="180">' if has_thumb else '<span class="ph" aria-hidden="true"></span>'
    return f"""<a class="card u{UNIT_NUM[w['unit']]}" href="{up}works/{w['id']}/index.html" data-q="{e((w['title'] + ' ' + t['name'] + ' ' + t['subName'] + ' ' + w['id']).lower())}">
  <span class="thumb u{UNIT_NUM[w['unit']]}">{img}</span>
  <span class="card-b"><span class="card-id">작품 {e(w['id'])}</span><span class="card-t">{e(w['title'])}</span><span class="card-s">{e(t['code'])} {e(t['name'])}</span></span>
</a>"""


def build_home():
    up = ""
    units_html = []
    for u, uname in UNITS.items():
        subs_html = []
        for s in [s for s in SUBS.values() if s["unit"] == u]:
            topics_html = []
            for tn in s["topics"]:
                t = TOPICS[tn]
                ws = works_by_topic.get(tn, [])
                cards = "".join(work_card(w, up) for w in ws)
                topics_html.append(f"""<div class="topic" id="t{t['code']}">
  <h4><a href="topics/{t['code']}/index.html"><span class="tnum">{t['code']}</span>{e(t['name'])}</a> <span class="cnt">{len(ws)}편</span></h4>
  <div class="cards">{cards}</div>
</div>""")
            subs_html.append(f"""<section class="sub"><h3><span class="subcode">{e(s['sub'])}</span>{e(s['name'])}</h3>{''.join(topics_html)}</section>""")
        n = sum(len(works_by_topic.get(t["num"], [])) for t in TOPICS.values() if t["unit"] == u)
        units_html.append(f"""<section class="unit u{UNIT_NUM[u]}" id="unit{UNIT_NUM[u]}">
  <h2><span class="unum">{u}</span>{e(uname)} <span class="cnt">{n}편</span></h2>
  {''.join(subs_html)}
</section>""")

    unit_nav = "".join(
        f'<a class="unav u{UNIT_NUM[u]}" href="#unit{UNIT_NUM[u]}"><span class="unum">{u}</span><span>{e(n)}</span><small>{sum(1 for w in WORKS if w["unit"] == u)}편 · 중단원 {sum(1 for s in SUBS.values() if s["unit"] == u)}개</small></a>'
        for u, n in UNITS.items())
    body = f"""
<section class="hero">
  <div class="wrap hero-in">
    <p class="eyebrow">2022 개정 교육과정 · 고등학교 행성우주과학</p>
    <h1>교과서 단원 순서로 찾아 쓰는<br>천문 시뮬레이션 90편</h1>
    <p class="lede">{SITE['school']} 1학년 학생들이 생성형 AI와 대화하며 시뮬레이션을 만들고, 확인용 값과 극단값으로 결과를 직접 검증했습니다. 수업 시간에 바로 열어 보고, 탐구 문제로 써 보세요.</p>
    <div class="stats"><span><b>{len(WORKS)}</b>편</span><span><b>{len(TOPICS)}</b>개 소주제</span><span><b>{len(SUBS)}</b>개 중단원</span></div>
    <div class="unav-row">{unit_nav}</div>
  </div>
</section>
<div class="wrap">
  <div class="finder" role="search">
    <label for="q">작품 찾기</label>
    <input id="q" type="search" placeholder="예: 케플러, 연주 시차, 허블, 05-1" autocomplete="off">
    <span id="qn" class="qn" aria-live="polite"></span>
  </div>
  <div id="units">{''.join(units_html)}</div>
</div>
<script src="assets/home.js?v={ASSET_VER}" defer></script>
"""
    jsonld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "url": SITE["base_url"],
              "inLanguage": "ko", "description": SITE["tagline"]}
    page("index.html", f"{SITE['name']} | 행성우주과학 탐구활동 천문 시뮬레이션 모음",
         "고등학교 행성우주과학 교과의 32개 소주제별 천문 시뮬레이션 90편. 케플러 법칙, 외계 행성 탐사, 연주 시차, 변광성, 성단, 암흑 물질, 허블 법칙까지 교과서 단원 순서로 정리했습니다.",
         body, 0, jsonld=jsonld)


def build_topics():
    urls = []
    for t in TOPICS.values():
        ws = works_by_topic.get(t["num"], [])
        up = "../../"
        cards = "".join(work_card(w, up) for w in ws)
        inc = f"<p class='inc'>포함 범위: {e(t['includes'])}</p>" if t["includes"] else ""
        body = f"""
<div class="wrap narrow-top">
  <nav class="crumbs" aria-label="위치"><a href="{up}index.html#unit{UNIT_NUM[t['unit']]}">{t['unit']}. {e(t['unitName'])}</a><span>›</span><a href="{up}index.html#t{t['code']}">{e(t['sub'])} {e(t['subName'])}</a></nav>
  <h1 class="ptitle"><span class="tnum">{t['code']}</span>{e(t['name'])} 시뮬레이션</h1>
  {inc}
  <dl class="meta">
    <div><dt>바꿔 볼 수 있는 값(예)</dt><dd>{e(t['vars'])}</dd></div>
    <div><dt>관찰할 결과(예)</dt><dd>{e(t['outputs'])}</dd></div>
  </dl>
  <h2 class="h2">이 소주제의 작품 {len(ws)}편</h2>
  <div class="cards">{cards}</div>
</div>"""
        urls.append(page(f"topics/{t['code']}/index.html", f"{t['name']} 시뮬레이션 {len(ws)}편 | {t['sub']} {t['subName']} | {SITE['name']}",
                         f"행성우주과학 {t['sub']} {t['subName']} 단원의 '{t['name']}' 탐구 시뮬레이션 {len(ws)}편. 바꿔 볼 값: {t['vars']}. 관찰할 결과: {t['outputs']}.",
                         body, 2))
    return urls


SECTIONS = [("purpose", "목적", "무엇을 알아보는 시뮬레이션인가요?"),
            ("principle", "원리와 수식", "쓴 수식과 변수의 뜻, 단위"),
            ("usage", "사용 방법", "무엇을 바꾸고 무엇을 관찰하나요?"),
            ("limits", "한계점", "단순화한 가정, 실제와 다른 점, 결과에 주는 영향")]


def build_works():
    urls = []
    for w in WORKS:
        t = TOPICS[w["topic"]]
        up = "../../"
        siblings = [x for x in works_by_topic[w["topic"]] if x["id"] != w["id"]]
        secs = "".join(
            f'<section class="sec" id="{k}"><h2>{lab}</h2><p class="hint">{hint}</p>{paras(w[k]) or "<p class=muted>작성하지 않았습니다.</p>"}</section>'
            for k, lab, hint in SECTIONS)
        issues = w["knownIssues"].strip()
        if not issues or re.fullmatch(r"(없음|없습니다|없다|x|X|-)\.?", issues):
            issues_html = "<p class='muted'>제작자가 적은 알려진 오류는 없습니다. 사용하다 발견한 점은 아래 댓글로 알려 주세요.</p>"
        else:
            issues_html = paras(issues)
        teacher = f'<section class="sec teacher"><h2>교사 검토 의견</h2>{paras(w["teacherNote"])}</section>' if w.get("teacherNote") else ""
        status = ("<span class='badge ok'>교사 검토 완료</span>" if w.get("reviewed")
                  else "<span class='badge'>교사 검토 중</span>")
        # 탐구 문제는 최종 시뮬레이션 안의 문제(quizSim)만 보여 준다(선생님 결정 2026-12-13).
        # 수행 기록에 적은 글(quiz)은 최종본과 다를 수 있어 페이지에 싣지 않는다.
        qs = w.get("quizSim") or []
        if qs:
            items = "".join(
                f"<div class='q'><h3>탐구 문제 {i}" + (f" · {e(q['stage'])}" if q.get("stage") else "") + f"</h3>{paras(q.get('question', ''))}"
                + (f"<ul class='qopts'>{''.join(f'<li>{e(o)}</li>' for o in q['options'])}</ul>" if q.get("options") else "")
                + f"<details class='qans'><summary>정답 보기</summary>"
                + (f"<p><b>정답</b> {e(q['answer'])}</p>" if q.get("answer") else "")
                + paras(q.get("explanation", "")) + "</details></div>"
                for i, q in enumerate(qs, 1))
            quiz = f'<section class="sec" id="quiz"><h2>탐구 문제</h2><p class="hint">시뮬레이션 화면 안의 탐구 문제 창에 있는 문제와 같습니다. 값을 바꿔 가며 먼저 풀어 본 뒤 정답을 펼쳐 보세요. 정답과 해설도 학생이 만든 것이라 틀릴 수 있으니, 시뮬레이션으로 직접 확인해 보세요.</p>{items}</section>'
        else:
            quiz = '<section class="sec" id="quiz"><h2>탐구 문제</h2><p>이 작품의 탐구 문제는 <strong>시뮬레이션 화면 안의 탐구 문제 창</strong>에 있습니다. 값을 바꿔 가며 직접 풀어 보세요.</p></section>'
        sib = "".join(work_card(x, up) for x in siblings)
        sib_html = f'<section class="more"><h2 class="h2">같은 소주제의 다른 작품</h2><div class="cards">{sib}</div></section>' if siblings else ""
        desc = f"{t['name']} 시뮬레이션: " + first_sentence(w["purpose"], 110)
        og = f"{SITE['base_url']}/thumbs/{w['id']}.webp" if os.path.exists(os.path.join(DOCS, "thumbs", f"{w['id']}.webp")) else None
        body = f"""
<div class="wrap narrow-top">
  <nav class="crumbs" aria-label="위치"><a href="{up}index.html#unit{UNIT_NUM[t['unit']]}">{t['unit']}. {e(t['unitName'])}</a><span>›</span><a href="{up}index.html#t{t['code']}">{e(t['sub'])} {e(t['subName'])}</a><span>›</span><a href="{up}topics/{t['code']}/index.html">{t['code']} {e(t['name'])}</a></nav>
  <div class="whead">
    <p class="wid">작품 {e(w['id'])} {status}</p>
    <h1 class="ptitle">{e(w['title'])}</h1>
  </div>
</div>
<div class="stage-wrap">
  <div class="stage" id="stage" data-src="{up}sims/{w['id']}.html">
    <iframe id="sim" title="{e(w['title'])} 시뮬레이션" src="{up}sims/{w['id']}.html" allow="fullscreen" width="1280" height="720"></iframe>
  </div>
  <div class="wrap stage-bar">
    <button type="button" class="btn" id="fs">전체 화면</button>
    <a class="btn ghost" href="{up}sims/{w['id']}.html" target="_blank" rel="noopener">새 창에서 열기</a>
    <span class="tip">1280×720 화면에 맞춰 만든 작품입니다. 휴대폰에서는 가로로 돌리거나 새 창에서 여세요.</span>
  </div>
</div>
<div class="wrap wgrid">
  <article class="wmain">
    <p class="note">아래 설명은 <strong>학생 제작자가 직접 쓴 글</strong>입니다. 과학적으로 단순화한 부분이 있으니 한계점을 함께 읽어 주세요.</p>
    {teacher}
    {secs}
    <section class="sec warn" id="issues"><h2>알려진 한계와 오류</h2>{issues_html}</section>
    {quiz}
  </article>
  <aside class="wside" id="social" data-work="{e(w['id'])}">
    <div class="like-box">
      <button type="button" class="like" id="like" aria-pressed="false" disabled><span class="heart" aria-hidden="true">♥</span><span>좋아요</span><b id="likeN">·</b></button>
    </div>
    <div class="cbox">
      <h2>피드백 남기기</h2>
      <form id="cform" class="cform" autocomplete="off">
        <label>종류
          <select name="kind">
            <option>잘한 점</option><option>과학 내용 확인</option><option>개선 제안</option><option>질문</option>
          </select>
        </label>
        <label>내용 <textarea name="text" maxlength="500" rows="4" required placeholder="무엇을 어떤 값으로 해 보았고, 결과가 어땠는지 구체적으로 적어 주세요."></textarea></label>
        <label class="sid">학번 <small>박람회 참여 학생만, 화면에 보이지 않습니다</small><input name="sid" inputmode="numeric" pattern="1[1-5][0-9][0-9]" maxlength="4" placeholder="네 자리 숫자"></label>
        <p class="hint">오류나 이상한 점을 찾으면 어떤 값을 넣었을 때 무엇이 나왔는지 함께 적어 주세요.</p>
        <button class="btn" type="submit">남기기</button>
        <p class="cmsg" id="cmsg" aria-live="polite"></p>
      </form>
      <ul class="clist" id="clist"><li class="muted">불러오는 중…</li></ul>
    </div>
  </aside>
</div>
<div class="wrap">{sib_html}</div>
<script src="{up}assets/stage.js?v={ASSET_VER}" defer></script>
<script type="module" src="{up}assets/social.js?v={ASSET_VER}"></script>
"""
        jsonld = {
            "@context": "https://schema.org", "@type": "LearningResource",
            "name": w["title"], "description": first_sentence(w["purpose"], 200),
            "learningResourceType": "Simulation", "educationalLevel": "고등학교",
            "inLanguage": "ko", "isAccessibleForFree": True, "license": SITE["license_url"],
            "about": [t["name"], t["subName"], t["unitName"]],
            "educationalAlignment": {"@type": "AlignmentObject", "alignmentType": "educationalSubject", "targetName": "행성우주과학"},
            "creator": {"@type": "Organization", "name": f"{SITE['school']} 1학년 학생"},
            "url": f"{SITE['base_url']}/works/{w['id']}/",
        }
        urls.append(page(f"works/{w['id']}/index.html", f"{w['title']} | {t['name']} 시뮬레이션 | {SITE['name']}",
                         desc, body, 2, jsonld=jsonld, og_image=og,
                         extra_head=KATEX_HEAD if MATH_RE.search(" ".join([w[k] for k, _, _ in SECTIONS] + [w["knownIssues"], w.get("teacherNote") or ""] + [json.dumps(q, ensure_ascii=False) for q in (w.get("quizSim") or [])])) else ""))
    return urls


def build_fair():
    body = f"""
<div class="wrap narrow-top fair">
  <p class="eyebrow">2026년 12월 14일 ~ 18일 · 반별 수업 뒤 50분</p>
  <h1 class="ptitle">온라인 시뮬레이션 박람회</h1>
  <ol class="steps">
    <li><b>학번 넣기</b> 나에게 배정된 작품 3편이 나옵니다. 1편은 내 작품과 같은 중단원, 2편은 다른 대단원 작품입니다.</li>
    <li><b>자유 2편 고르기</b> 단원별 목록에서 보고 싶은 작품 2편을 더 고릅니다.</li>
    <li><b>작품마다 약 6분</b> 설명을 읽고, 직접 값을 바꿔 보고, 시뮬레이션 안의 탐구 문제를 풀고, 피드백을 남깁니다. 탐구 문제의 정답과 해설도 틀릴 수 있으니 직접 확인하고, 오류를 찾으면 넣은 값과 나온 값을 함께 적어 주세요.</li>
  </ol>
  <form id="fairForm" class="fair-form" autocomplete="off">
    <label for="fsid">학번</label>
    <input id="fsid" inputmode="numeric" pattern="1[1-5][0-9][0-9]" maxlength="4" placeholder="네 자리 숫자" required>
    <button class="btn" type="submit">배정 작품 보기</button>
  </form>
  <p id="fairMsg" class="cmsg" aria-live="polite"></p>
  <div id="fairOut" hidden>
    <h2 class="h2">배정 작품 3편</h2>
    <div class="cards" id="fairCards"></div>
    <h2 class="h2">자유 작품 2편</h2>
    <p class="muted">단원별 목록에서 마음에 드는 작품을 고르세요. 피드백을 남긴 작품은 이 기기에서 체크 표시가 됩니다.</p>
    <p><a class="btn ghost" href="../index.html#units">단원별 목록 열기</a></p>
  </div>
  <section class="guide">
    <h2 class="h2">좋은 피드백 쓰는 법</h2>
    <ul>
      <li><b>과학 내용 확인</b>: 답을 아는 값(예: 지구의 긴반지름 1 AU)을 넣어 결과가 맞는지 보고, 넣은 값과 나온 값을 적습니다.</li>
      <li><b>극단값</b>: 변인을 0이나 아주 큰 값으로 바꿨을 때 이상한 결과가 나오는지 봅니다.</li>
      <li><b>잘한 점과 개선 제안</b>: 무엇이 이해에 도움이 되었는지, 무엇을 더하면 좋을지 구체적으로 씁니다.</li>
      <li>댓글은 <b>익명</b>으로 보이고, 학번은 선생님만 봅니다. 서로 존중하는 말로 써 주세요.</li>
    </ul>
  </section>
  <section class="guide">
    <h2 class="h2">박람회가 끝나면</h2>
    <ul>
      <li><b>선생님 메모</b>: 박람회에서 나온 피드백과 찾은 오류를 선생님이 정리해, 12월 18일 뒤에 작품 페이지의 교사 검토 의견으로 알립니다.</li>
      <li><b>고친 작품 다시 내기</b>: 원하는 학생은 받은 피드백을 반영해 고친 HTML을 다시 낼 수 있습니다. 확인한 뒤 사이트의 작품을 고친 것으로 바꿉니다. 수행평가 점수는 바뀌지 않습니다. <b>12월 31일까지 Teams 개인 채팅으로 선생님께</b> 고친 HTML 파일을 보내 주세요.</li>
    </ul>
  </section>
</div>
<script>window.FAIR_SALT="astro-sim-fair-2026";</script>
<script src="../assets/fair.js?v={ASSET_VER}" defer></script>
"""
    page("fair/index.html", f"온라인 시뮬레이션 박람회 | {SITE['name']}", "행성우주과학 시뮬레이션 박람회: 배정 작품 3편과 자유 작품 2편을 둘러보고 피드백을 남깁니다.", body, 1)


def build_about():
    body = f"""
<div class="wrap narrow-top prose">
  <h1 class="ptitle">이 시뮬레이션들은 어떻게 만들어졌나요</h1>
  <p>{SITE['school']} 1학년 학생 90명이 {SITE['year']}학년도 2학기 <b>행성우주과학</b> 수업에서 만든 작품입니다. 학생마다 교과서 중단원 16개, 소주제 32개 가운데 하나를 골라, 같은 반에서는 한 중단원에 2명까지만 고르도록 조율했습니다. 그래서 작품을 모으면 교과서 전체 흐름을 따라갈 수 있습니다.</p>
  <h2>만든 방법</h2>
  <ol>
    <li><b>계획</b>: 현상, 핵심 수식, 조작 변인과 출력, 단순화 가정, 답을 아는 확인용 값을 먼저 정했습니다.</li>
    <li><b>바이브 코딩</b>: 생성형 AI에 말로 요청해 HTML 시뮬레이션을 만들었습니다. 모든 작품은 파일 하나로 브라우저에서 실행됩니다.</li>
    <li><b>검증</b>: 확인용 값, 극단값, 단위와 크기, 교과서 자료와 비교로 AI가 만든 결과를 직접 확인하고 고쳤습니다.</li>
    <li><b>탐구와 소개</b>: 완성한 시뮬레이션으로 탐구 문제를 풀고, 목적, 원리, 사용 방법, 한계점을 정리했습니다.</li>
  </ol>
  <h2>공통 규칙</h2>
  <p>조작 변인 2개 이상, 눈에 띄는 출력 1개 이상, 핵심 수식이 실제 계산에 쓰일 것, 설명 패널, 수식 표시(KaTeX), 1280×720 한 화면, 전체 화면 버튼.</p>
  <h2>이용할 때</h2>
  <ul>
    <li>학생 작품이라 단순화한 가정과 오류가 있을 수 있습니다. 작품마다 <b>알려진 한계와 오류</b>를 함께 적었습니다. 오류를 찾아 토의하는 활동 자료로도 쓸 수 있습니다.</li>
    <li>수업과 교재 연구에 자유롭게 쓰되, 출처(행성우주과학 탐구 시뮬레이션, {SITE['school']})를 밝혀 주세요. 상업적 이용은 할 수 없습니다({SITE['license']}).</li>
    <li>작품은 학생 이름 없이 작품 번호로만 공개하며, 학생 모두 웹 공개에 동의했습니다.</li>
  </ul>
</div>"""
    page("about/index.html", f"만든 과정과 이용 안내 | {SITE['name']}", "고등학생이 생성형 AI로 천문 시뮬레이션을 만들고 직접 검증한 과정과 이용 안내.", body, 1)


def build_seo(urls):
    base = SITE["base_url"].rstrip("/")
    today = date.today().isoformat()
    all_urls = [base + "/", base + "/about/"] + urls
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"<url><loc>{e(u)}</loc><lastmod>{today}</lastmod></url>" for u in all_urls]
    xml.append("</urlset>")
    open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(xml))
    robots = "User-agent: *\nAllow: /\nDisallow: /fair/\n" + f"Sitemap: {base}/sitemap.xml\n"
    open(os.path.join(DOCS, "robots.txt"), "w", encoding="utf-8").write(robots)
    open(os.path.join(DOCS, ".nojekyll"), "w").write("")


def main():
    build_home()
    u1 = build_topics()
    u2 = build_works()
    build_fair()
    build_about()
    build_seo(u1 + u2)
    # 박람회 배정 자료 복사
    os.makedirs(os.path.join(DOCS, "data"), exist_ok=True)
    fair = json.load(open(os.path.join(ROOT, "data", "fair.json"), encoding="utf-8"))
    titles = {w["id"]: {"t": w["title"], "s": f"{TOPICS[w['topic']]['code']} {TOPICS[w['topic']]['name']}", "u": UNIT_NUM[w["unit"]]} for w in WORKS}
    json.dump({"a": fair, "w": titles}, open(os.path.join(DOCS, "data", "fair.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("built", len(WORKS), "works,", len(u1), "topics; indexable =", SITE["indexable"])


if __name__ == "__main__":
    main()
