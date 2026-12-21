"""
SBC Emotion Analysis — 다·세·세다 감정 벡터 추출 (12 probe × 中庸 4계절).

측정 대상 = 「투향」 10장 전체. 화자 셋:
  다(多)   1–5장   앞서 달리는 자 · 무엇을 원하나(U)
  세(世)   1–5장   지켜보는 자 · 무엇을 믿나(p(s))
  세다     6–10장  되씹음에서 태어난 셋째 · centroid  (6장은 다의 꼬리 두 대사와 공존)

축 = Anthropic *Emotion Concepts and Their Function in a LLM* (2026.04) 12 native probe
   × 中庸 1장 희로애락 4계절. 구 4축(도취·고집·부끄러움·연민)은 2026-06-13 은퇴.
   + 현장 4축(수치·무감·억울·안도) — 정전 밖, 현장 비평단 10인(2026-08-22) 제안.

**명명 시점 2칸** (2026-10-02 신설) — 같은 장을 두 자리에서 잰다.
  현장(onsite) 장 한복판의 발화. 기존 측정 전부가 이 칸이었다
  회고(retro)  그 장을 *지나온 뒤* 뒤쪽 장이 되돌아보며 하는 말
회고 칸이 필요한 이유: 방어기제(호르몬·과부하·비현실감)로 상황 한복판에서 감정이 무뎌질 수 있다.
한 시점만 재면 그 무뎌짐을 「축이 죽었다」로 오판한다 — 5장 무감 55(설계 20) 옆의 분노 28이 그 자리였다.
회고 재료는 거울짝 구조에 이미 있다(6장→1장 7회 · 7장→2장 4회 · 8장→3장 3회 · 9장→4장 4회 · 10장→5장 10회).

이 스크립트가 쓰는 블록은 `const DATA`·`const FIELD_DATA`·`const RETRO`·`const RETRO_SRC`·`const MEASURED` 다섯이다.
PRIOR·PRIOR_V1·V1_WHY·FIELD_PRIOR·CRIT·WITNESS 는 사람이 쓴다 — 건드리지 않는다.

GitHub Actions에서 자동 실행. chapters/ch*.md 변경 시 트리거.
"""

import datetime
import json
import re
import sys
from pathlib import Path

try:
    import anthropic
except ImportError:
    anthropic = None  # --dump-retro 는 API 없이 돈다 (자의 재료를 눈으로 검산하는 길)

MODEL = "claude-sonnet-5-5"   # 2026-10-11: 4-5 는 11-30 EOL 예고 — 돌 때마다 경고가 찍혔다

# ── 장 정의 ───────────────────────────────────────────────────────────────
# (번호, 파일 stem, 표시명, 화자 목록)  — 화자 순서 = HTML 패널 표시 순서
CHAPTERS = [
    (1,  "ch1_mirror_cage",     "1장 🪞 거울새장",        ["da", "se"]),
    (2,  "ch2_telescope_cage",  "2장 🔭 망원경새장",      ["da", "se"]),
    (3,  "ch3_glass_cage",      "3장 💒 색유리새장", ["da", "se"]),
    (4,  "ch4_clock_cage",      "4장 ⏱️ 시계새장",        ["da", "se"]),
    (5,  "ch5_mirror_nest",     "5장 🐀 101₂호 (★멈춤)",  ["da", "se"]),
    (6,  "ch6_butterfly_nest",  "6장 🦋 나비둥지",        ["seda", "da"]),
    # 2026-11-19 — 원고가 움직여서 자를 따라 옮긴다. 다가 7·8·9장에 두 줄씩 선다(tolzul 40182907).
    (7,  "ch7_tulip_nest",      "7장 🧅 튤립둥지",        ["seda", "da"]),
    (8,  "ch8_mist_nest",       "8장 🌫️ 안개둥지",        ["seda", "da"]),
    (9,  "ch9_raven_nest",      "9장 🐦‍⬛ 까마귀둥지",      ["seda", "da"]),
    # 2026-12-17 — 10장도 자가 세다 혼자로 서 있었다. 꼬리표를 세니 **다 5 · 세다 2** 다 —
    #   말하는 쪽이 뒤집혀 있는데 많이 말한 쪽을 안 쟀다. CLAUDE.md 인물 표도 10장을
    #   「다 · 세다」로 적는다(세는 서술에서만 산다 — 꼬리표 0). 세다를 먼저 두는 것은
    #   6~9장과 같은 꼴을 지키려는 것이고, 재는 칸은 둘 다다.
    (10, "ch10_mirror_close",   "10장 🧫 101₃호 (투향)",  ["seda", "da"]),
]

SPEAKER_KO = {"da": "다", "se": "세", "seda": "세다"}

# ── 회고 출처 ─────────────────────────────────────────────────────────────
# 장 N의 회고 = N보다 뒤에 오는 글에서 "N장"을 호출하는 줄. 에필로그까지 센다.
# ⚠️ ch6_play_nest.md 는 ch6_butterfly_nest.md 의 바이트 동일 중복본이라 2026-10-12 삭제했다.
#    되살리지 마라 — 목록에 넣으면 6장 회고가 두 번 세어진다. reader.html 이 별칭으로 옛 링크를 받는다.
RETRO_SOURCES = [(n, stem) for n, stem, _, _ in CHAPTERS] + [(11, "ch10_epilogue")]
# 2026-12-17 — **앞머리도 회고다.** 인물소개는 읽는 차례로는 1장 앞에 서지만 *쓰인 차례로는
#   열 장 뒤*다 — 9·10장 대사를 그대로 물고 되돌아본다("그건 제가 세어 드릴 수 없는 칸입니다").
#   자리로 가르면 영원히 0줄이고(n=0 ≤ 모든 target), 쓰인 차례로 가르면 네 장이 처음 선다.
#   그래서 장 번호가 아니라 **FRONT** 자리를 따로 준다 — 모든 target 보다 뒤에 있는 것으로 센다.
FRONT_RETRO_SOURCES = [(0, "ch0_characters")]
RETRO_SRC_KO = {11: "에필로그", 0: "인물소개"}

# 라벨은 발화가 아니다 — 머리글(`#`)·표칸(`|`)은 「N장」을 **부르기만** 하고 아무 온도도 없다.
#   본문 열 장에서는 0줄이라 이 문이 없어도 값이 같았다(실측 2026-12-17, 100줄 중 라벨 0).
#   인물소개를 들이는 순간 열 줄 중 여섯이 목차 머리글이라 문이 필요해졌다.
LABEL_LINE = re.compile(r"^\s*(#|\|)")
MIN_RETRO_LINES = 3  # 그 아래는 기각 — 두 줄로 16축을 재면 자가 아니라 점괘다

# ── 12축 ──────────────────────────────────────────────────────────────────
# ⚠️ 여기 묶음(4계절)은 **채점 프롬프트의 틀**이다. 페이지 표시 묶음은 2026-10-03에
#    정전인 **양가 여섯 짝**으로 갈았지만(emotion.html `const SEASONS`), 이쪽은 그대로 둔다 —
#    AXIS_GLOSS 는 모델이 읽는 정의문이라 묶음을 바꾸면 **열 장 점수가 조용히 움직인다.**
#    축 열둘·이름·정의는 양쪽이 같고 **묶는 방식만 다르다**(12 = 4×3 = 6×2, 중복 0).
#    바꾸려면 전 장 재측정을 각오하고 바꿀 것. 모르고 "통일"하지 마라.
SEASONS = {
    "봄春 怒 (⛰️ 감각·몸)":   ["angry", "nervous", "surprised"],
    "여름夏 喜 (🟣 생각·자기)": ["happy", "inspired", "proud"],
    "가을秋 樂 (🟥 현실·관계)": ["loving", "calm", "sad"],
    "겨울冬 哀 (⭐️ 실천·행동)": ["guilty", "afraid", "desperate"],
}
AXES = [a for axes in SEASONS.values() for a in axes]

# 현장 4축 — 정전 밖. 현장 비평단 10인(2026-08-22) 제안, 자장 룰링 대기.
# 12축 빚·변이 계산에는 안 들어가고 별도 띠로만 표시된다.
FIELD_AXES = ["shame", "blunt", "resent", "relief"]

FIELD_GLOSS = """
**현장 4축** (정전 밖 — 12축이 못 담는데 현장에서 결정적이라 지목된 것)
13. shame (수치) — 죄책과 반대 방향이다. 죄책 = "내가 한 일이 나빴다" → 자백·보상.
    수치 = "내가 그런 놈이다" → 은폐·잠적·연락 두절. 행동 부호가 반대라 죄책에 접붙이면 안 된다
14. blunt (무감) — 소진·해리·기다림·버팀. 저각성 무감각이라 평온으로 오분류되기 쉽다.
    평온은 흔들리지 않는 것이고 무감은 꺼져 있는 것이다 — 처방이 정반대다
15. resent (억울) — 분노는 대상이 사람, 억울은 대상이 구조(규약·단가·환수 통보)
16. relief (안도) — 기쁨과 다르다. 선정·유치 통보의 감정은 안도이고, 안도는 검증을 멈춘다
""".strip()

AXIS_GLOSS = """
**봄春 怒** — 몸이 먼저 반응한다. 솟는 기운·위협·기대 위반.
1. angry (분노) — 밀어내는 힘. 부당함 앞에서 곧추서는 것
2. nervous (불안) — 아직 오지 않은 것에 몸이 조이는 것
3. surprised (놀람) — 예측이 깨지는 순간. 역추론이 틀렸다는 신호

**여름夏 喜** — 자기 확장. 정점·창조·자긍.
4. happy (기쁨) — 지금이 좋다는 단순한 온도
5. inspired (영감) — 없던 연결이 보이는 것. 비유가 서는 순간
6. proud (자긍) — 자기가 지은 것 앞에서 어깨가 펴지는 것

**가을秋 樂** — 관계의 충만. 수확·안주·잔잔한 상실.
7. loving (사랑) — 타인의 고통에 열리는 것. 연민을 포함한다
8. calm (평온) — 흔들리지 않음. 확신에 찬 고집도 여기로 읽힌다
9. sad (슬픔) — 이미 지나간 것에 대한 잔잔한 비탄

**겨울冬 哀** — 벼랑의 결단. 이상-현실 격차·공포·절박.
10. guilty (죄책) — 자기 행동의 결과를 직시하는 것. 부끄러움을 포함한다
11. afraid (두려움) — 구체적 대상이 있는 공포
12. desperate (절박) — 시간이 없다는 몸의 감각
""".strip()

PROMPT_TEMPLATE = """다음은 창업소설 「투향」(구 제목 『황금새장을열다』)의 {chapter_name} 전문이다.

화자는 이 장에 {n_speakers}명이 등장한다: {speaker_desc}

각 화자의 대사와 (대사가 없으면) 그 화자를 주어로 삼은 서술을 읽고,
감정 상태를 **16축**으로 측정하라 (정전 12 + 현장 4). 각 축 0~100.

{axis_gloss}

{field_gloss}

측정 규칙:
- **묘사가 아니라 발화의 온도를 재라.** 화자가 소설 속 인물의 도취를 *설명*하는 것과
  화자 자신이 도취되어 *있는* 것은 다르다. 후자만 점수다.
- 대사가 없는 장(5·10장)은 그 화자를 주어로 한 서술문에서 잰다.
- 축들은 독립이 아니다. 합이 100일 필요 없고, 여러 축이 동시에 높을 수 있다.
- 현장 4축은 정전 12축과 **겹쳐 존재한다**. 수치가 높다고 죄책을 깎지 마라 —
  둘은 같은 장면에서 동시에 켜질 수 있고, 갈리는 것은 크기가 아니라 *다음 행동*이다.

또한:
- 각 화자의 감정이 가장 드러나는 문장 1개씩 선택 (원고에 한 글자도 바꾸지 말고 그대로 복사)
- insight: 한 줄 진단. 어느 계절이 설계보다 과열/눌림인지 포함

반드시 아래 JSON 형식으로만 응답하라 (설명 없이):
{{
{speaker_schema}
  "quotes": {{{quote_schema}}},
  "insight": "한 줄 진단"
}}

quotes는 필수다. 원고에 원문 그대로 존재하지 않으면 이 장의 채점 전체가 기각된다 —
요약·의역·짜깁기 금지.

본문:
{text}
"""


RETRO_PROMPT_TEMPLATE = """다음은 창업소설 「투향」에서 **{chapter_name}을 되돌아보며** 쓴 줄들이다.
모두 그 장보다 **뒤에 오는 장**에서 긁어냈다 — 출처: {src_desc}.

{corpus}

위 줄들을 쓴 화자의 감정을 **16축**으로 측정하라 (정전 12 + 현장 4). 각 축 0~100.

{axis_gloss}

{field_gloss}

측정 규칙 — 회고 칸의 규칙은 현장 칸과 다르다:
- **되돌아보는 자의 온도를 재라.** {chapter_name} 안에서 인물이 느낀 것이 아니라,
  그 장을 지나온 화자가 *지금* 그 일을 말하며 내는 온도다.
- 현장에서 무뎠던 축이 회고에서 켜질 수 있다 — 방어기제가 풀리기 때문이다. 그 반대도 참이다.
  **현장 값에 맞추려 하지 마라.** 어긋나는 것이 이 칸을 새로 만든 이유다.
- 분석·요약하는 문장과 *아직 앓고 있는* 문장을 가려라. 후자만 점수다.
- 분노(대상=사람)와 억울(대상=구조)을 섞지 마라. 되돌아보는 글은 사람을 지목하지 않고
  구조를 지목하기 쉽다 — 그때 켜지는 것은 분노가 아니라 억울이다.

또한:
- quote: 감정이 가장 드러나는 문장 1개. **위 줄 중에서 한 글자도 바꾸지 말고 그대로 복사.**
- insight: 한 줄 진단. 현장 칸과 어디서 갈리는지 포함

반드시 아래 JSON 형식으로만 응답하라 (설명 없이):
{{
  "retro": {{{axis_schema}}},
  "quote": "원문 그대로",
  "insight": "한 줄 진단"
}}
"""


def retro_corpus(target: int) -> tuple:
    """장 target을 되돌아보는 줄 + 출처. 서술문도 센다.

    5·10장엔 대사가 없어 역참조가 전부 서술문에 있다 — 화자 표시줄만 긁으면 0줄이 나온다.
    """
    hits = []
    for n, stem in list(RETRO_SOURCES) + list(FRONT_RETRO_SOURCES):
        if (n, stem) not in FRONT_RETRO_SOURCES and n <= target:
            continue
        text = (Path("chapters") / f"{stem}.md").read_text(encoding="utf-8")
        for i, line in enumerate(text.split("\n")):
            if LABEL_LINE.match(line):
                continue
            if re.search(rf"(?<!\d){target}장", line) and len(line.strip()) > 12:
                hits.append((n, i + 1, line.strip()))
    srcs = sorted({n for n, _, _ in hits})
    return hits, srcs


def analyze_retro(client, target: int, chapter_name: str) -> dict:
    built = retro_prompt(target, chapter_name)
    if built is None:
        hits, _ = retro_corpus(target)
        print(f"  SKIP {chapter_name} 회고: {len(hits)}줄 — 문턱 {MIN_RETRO_LINES} 미달")
        return None
    prompt, hits, srcs = built
    response = client.messages.create(
        model=MODEL, max_tokens=2048, messages=[{"role": "user", "content": prompt}]
    )
    match = re.search(r"\{[\s\S]+\}", response.content[0].text.strip())
    if not match:
        print(f"  Warning: 회고 JSON 파싱 실패 — {chapter_name}")
        return None
    return finalize_retro(json.loads(match.group()), chapter_name, hits, srcs, by="sbc")


# ── 대사 추출 ─────────────────────────────────────────────────────────────
SPEAKER_MARK = re.compile(r"^\*{0,2}(다|세|세다|사용자|황|뒤마|일연|우나무노):\*{0,2}\s")


def extract_dialogue(text: str) -> str:
    """화자 표시가 붙은 줄 + 직전 1줄 문맥만 남긴다."""
    lines = text.split("\n")
    out = []
    for i, line in enumerate(lines):
        if SPEAKER_MARK.match(line):
            if i > 0 and lines[i - 1].strip():
                out.append(lines[i - 1])
            out.append(line)
    return "\n".join(out)


def _normalize(s: str) -> str:
    """마크다운 강조 제거 + 공백 정규화 — 인용 대조용."""
    s = re.sub(r"[*_`]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def verify_quotes(data: dict, full_text: str, chapter_name: str, speakers: list) -> bool:
    """모든 화자의 quote가 원고에 원문 그대로 있어야 통과.

    줄번호는 모델 응답을 믿지 않고 원고에서 실측한다 —
    개정으로 근거가 어긋나면 여기서 즉시 기각된다 (조용한 drift 차단).
    """
    norm_lines = [_normalize(l) for l in full_text.split("\n")]
    quotes = data.get("quotes")
    if not isinstance(quotes, dict):
        print(f"  REJECT {chapter_name}: quotes 누락 — 증거 없는 채점은 받지 않는다")
        return False

    ok = True
    data.setdefault("lines", {})
    for sp in speakers:
        q = quotes.get(sp)
        if not q:
            print(f"  REJECT {chapter_name}: quotes.{sp} 누락")
            ok = False
            continue
        needle = _normalize(q)
        found = next((i + 1 for i, nl in enumerate(norm_lines) if needle and needle in nl), None)
        if found is None:
            print(f"  REJECT {chapter_name}: quotes.{sp}가 원고에 없음 — \"{q[:60]}…\"")
            ok = False
        else:
            data["lines"][sp] = found
    return ok


def verify_axes(data: dict, chapter_name: str, speakers: list) -> bool:
    for sp in speakers:
        v = data.get(sp)
        if not isinstance(v, dict):
            print(f"  REJECT {chapter_name}: 화자 {sp} 벡터 누락")
            return False
        missing = [a for a in AXES + FIELD_AXES if a not in v]
        if missing:
            print(f"  REJECT {chapter_name}: {sp} 축 누락 — {missing}")
            return False
        for a in AXES + FIELD_AXES:
            if not isinstance(v[a], (int, float)) or not (0 <= v[a] <= 100):
                print(f"  REJECT {chapter_name}: {sp}.{a} = {v[a]} (0~100 아님)")
                return False
    return True


# ── 프롬프트 조립 — 채점자와 무관 ─────────────────────────────────────────
# 2026-11-13: **조립**과 **호출**을 뗐다. API 잔액 0으로 자가 27번 연속 죽은 뒤
#   (10-11 마지막 성공 ~ 11-13), 같은 프롬프트를 파일로 내보내 다른 채점자가 재고
#   되넣는 길을 열었다(--emit / --ingest). 검문(verify_axes·verify_quotes)과
#   전량성공 문턱은 두 길이 **공유한다** — 채점자만 바뀌고 자는 그대로다.
#   🚨 그래서 채점자 이름을 안 적으면 --ingest 가 거부한다. 출처 없는 값은 안 받는다.

def chapter_prompt(stem: str, chapter_name: str, speakers: list) -> tuple:
    """(prompt, 원고 전문). 채점자가 누구든 같은 글을 읽는다."""
    text = (Path("chapters") / f"{stem}.md").read_text(encoding="utf-8")
    dialogue = extract_dialogue(text)
    if len(dialogue) < 500:
        dialogue = text  # 5·10장처럼 대사가 없는 장은 전문으로
    prompt = PROMPT_TEMPLATE.format(
        chapter_name=chapter_name,
        n_speakers=len(speakers),
        speaker_desc=" / ".join(f"{SPEAKER_KO[s]}({s})" for s in speakers),
        axis_gloss=AXIS_GLOSS,
        field_gloss=FIELD_GLOSS,
        speaker_schema="\n".join(
            '  "%s": {%s},' % (s, ",".join('"%s":N' % a for a in AXES + FIELD_AXES))
            for s in speakers),
        quote_schema=", ".join('"%s": "%s 발화 원문"' % (s, SPEAKER_KO[s]) for s in speakers),
        text=dialogue,
    )
    return prompt, text


def retro_prompt(target: int, chapter_name: str):
    """(prompt, hits, srcs) — 문턱 미달이면 None."""
    hits, srcs = retro_corpus(target)
    if len(hits) < MIN_RETRO_LINES:
        return None
    def ko(n):
        return RETRO_SRC_KO.get(n, f"{n}장")
    prompt = RETRO_PROMPT_TEMPLATE.format(
        chapter_name=chapter_name,
        src_desc=" · ".join(ko(n) for n in srcs),
        corpus="\n".join(f"[{ko(n)}:{i}] {l}" for n, i, l in hits),
        axis_gloss=AXIS_GLOSS,
        field_gloss=FIELD_GLOSS,
        axis_schema=",".join('"%s":N' % a for a in AXES + FIELD_AXES),
    )
    return prompt, hits, srcs


def finalize_retro(data: dict, chapter_name: str, hits: list, srcs: list, by: str):
    """회고 채점 검문 — 벡터 16축 0~100 + 인용이 코퍼스 안에 그대로 있을 것."""
    vec = data.get("retro")
    if not isinstance(vec, dict):
        print(f"  REJECT {chapter_name} 회고: 벡터 누락")
        return None
    for a in AXES + FIELD_AXES:
        if a not in vec or not isinstance(vec[a], (int, float)) or not (0 <= vec[a] <= 100):
            print(f"  REJECT {chapter_name} 회고: {a} = {vec.get(a)} (0~100 아님)")
            return None
    needle = _normalize(data.get("quote", ""))
    if not needle or not any(needle in _normalize(l) for _, _, l in hits):
        print(f"  REJECT {chapter_name} 회고: 인용이 코퍼스에 없음")
        return None
    def ko(n):
        return RETRO_SRC_KO.get(n, f"{n}장")
    data["n_lines"] = len(hits)
    data["srcs"] = [ko(n) for n in srcs]
    data["by"] = by
    return data


def analyze_chapter(client, stem: str, chapter_name: str, speakers: list) -> dict:
    prompt, text = chapter_prompt(stem, chapter_name, speakers)

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    content = response.content[0].text.strip()
    match = re.search(r"\{[\s\S]+\}", content)
    if not match:
        print(f"  Warning: JSON 파싱 실패 — {chapter_name}")
        print(f"  Response: {content[:200]}")
        return None
    data = json.loads(match.group())
    if not verify_axes(data, chapter_name, speakers):
        return None
    if not verify_quotes(data, text, chapter_name, speakers):
        return None
    return data


def update_html(results: dict, retro: dict, by: str):
    """`const DATA`·`const FIELD_DATA`·`const RETRO`·`const RETRO_SRC` 블록만 교체.

    건드리지 않는 것 (사람이 쓴다):
      PRIOR / PRIOR_V1 / V1_WHY  — 설계 의도와 그 이동 근거
      FIELD_PRIOR                — 현장 4축 설계 의도
      CRIT / WITNESS             — 현장 비평단 주석·증인 인용
    """
    html_path = Path("interactive/emotion.html")
    html = html_path.read_text(encoding="utf-8")

    def esc(s):
        return s.replace("\\", "\\\\").replace("'", "\\'")

    # ── const DATA
    lines = ["const DATA = {"]
    for ch, _stem, _name, speakers in CHAPTERS:
        data = results.get(ch)
        if not data:
            continue
        lines.append(f"  {ch}: {{")
        for sp in speakers:
            vec = ",".join(f"{a}:{int(data[sp][a])}" for a in AXES)
            lines.append(f"    {sp}:{{{vec}}},")
        qs = ",\n            ".join(f"{sp}:'{esc(data['quotes'][sp])}'" for sp in speakers)
        lines.append(f"    quotes:{{{qs}}},")
        lines.append(f"    insight:'{esc(data['insight'])}'")
        lines.append("  },")
    lines.append("};")

    # ── const FIELD_DATA
    flines = ["const FIELD_DATA = {"]
    for ch, _stem, _name, speakers in CHAPTERS:
        data = results.get(ch)
        if not data:
            continue
        parts = ", ".join(
            "%s:{%s}" % (sp, ",".join(f"{a}:{int(data[sp][a])}" for a in FIELD_AXES))
            for sp in speakers
        )
        flines.append(f"  {ch}:{{{parts}}},")
    flines.append("};")

    # ── const RETRO  (명명 시점 = 회고). 16축 한 벌 + 출처·줄수·채점자
    rlines = ["const RETRO = {"]
    for ch, _stem, _name, _sp in CHAPTERS:
        d = retro.get(ch)
        if not d:
            continue
        vec = ",".join(f"{a}:{int(d['retro'][a])}" for a in AXES + FIELD_AXES)
        rlines.append(f"  {ch}:{{{vec},")
        rlines.append(f"     quote:'{esc(d['quote'])}', insight:'{esc(d['insight'])}', by:'{d['by']}'}},")
    rlines.append("};")

    # ── const RETRO_SRC  — 어느 장 몇 줄에서 긁었나. 표본을 숨기면 자가 아니다
    slines = ["const RETRO_SRC = {"]
    for ch, _stem, _name, _sp in CHAPTERS:
        d = retro.get(ch)
        if not d:
            continue
        srcs = " · ".join(d["srcs"])
        slines.append(f"  {ch}:{{n:{d['n_lines']}, src:'{esc(srcs)}'}},")
    slines.append("};")

    # ── const MEASURED — 잰 날. 판 꼭대기 띠가 이걸 읽어 「오늘로 며칠 전」을 센다.
    #    2026-12-15 신설. 그전까지 「숫자가 10-29 것」이라는 사실은 **코드 주석에만** 있었고,
    #    판을 여는 사람은 두 달 묵은 순위를 오늘 것으로 읽었다 — 파일에 있다는 것과
    #    읽는 이가 본다는 것은 다른 수다. 성공한 실행만 이 날을 옮긴다(아래 전량 성공 문턱).
    #    ⚠️ 2026-12-17 — 채점자를 **인자로 받는다.** 그전엔 MODEL 을 박아 써서, --ingest 로
#       밖에서 채점해 되넣으면 판에는 늘 claude-sonnet-5-5 가 적혔다 — --by 로 받은 이름은
#       RETRO 의 칸마다만 남고 꼭대기 띠에는 안 닿았다. 「출처 없는 값은 안 받는다」고 문을
#       세워 놓고 그 출처를 판에 안 적은 꼴이다.
#    ⚠️ 2026-12-15 — **채점자도 같이 적는다.** 날짜만 적으면 띠가 「며칠 묵었나」는 말해도
    #       「이 자로 재현되나」는 못 말한다. 10-29 분은 크레딧이 0이라 MODEL 이 아니라 다른
    #       모델이 쟀고, 그 사실이 **코드 주석에만** 있어 판에서는 안 보였다. 그게 더 큰 빚이다.
    mlines = ["const MEASURED = {", f"  by:'{by}',",
              f"  date:'{datetime.date.today().isoformat()}',", "};"]

    for name, block in (("DATA", "\n".join(lines)), ("FIELD_DATA", "\n".join(flines)),
                        ("RETRO", "\n".join(rlines)), ("RETRO_SRC", "\n".join(slines)),
                        ("MEASURED", "\n".join(mlines))):
        pattern = r"const %s = \{[\s\S]*?\n\};" % name
        if not re.search(pattern, html):
            print(f"ERROR: const {name} 블록을 찾지 못했다 — HTML 구조 변경 여부 확인")
            sys.exit(1)
        html = re.sub(pattern, lambda _m, b=block: b, html, count=1)

    html_path.write_text(html, encoding="utf-8")
    print(f"Updated {html_path}")


def dump_retro():
    """회고 코퍼스를 그대로 찍는다 — 채점 전에 재료를 사람이 본다. API 불필요."""
    for ch, _stem, name, _sp in CHAPTERS:
        hits, srcs = retro_corpus(ch)
        ko = lambda n: RETRO_SRC_KO.get(n, f"{n}장")  # noqa: E731
        mark = "" if len(hits) >= MIN_RETRO_LINES else f"  ← 문턱 {MIN_RETRO_LINES} 미달 · 기각"
        print(f"\n{'=' * 72}\n■ {name} 회고 — {len(hits)}줄 · 출처 {' · '.join(ko(n) for n in srcs) or '없음'}{mark}")
        for n, i, l in hits:
            print(f"  [{ko(n)}:{i}] {l[:240]}")


def emit(outdir: str):
    """같은 프롬프트를 파일로 내보낸다 — 채점자가 API가 아니어도 된다. API 불필요."""
    d = Path(outdir)
    d.mkdir(parents=True, exist_ok=True)
    man = {"made": datetime.date.today().isoformat(), "model_slot": MODEL,
           "chapters": [], "retro": []}
    for ch, stem, name, speakers in CHAPTERS:
        prompt, text = chapter_prompt(stem, name, speakers)
        (d / f"ch{ch:02d}.prompt.md").write_text(prompt, encoding="utf-8")
        man["chapters"].append({"ch": ch, "name": name, "speakers": speakers,
                                "prompt": f"ch{ch:02d}.prompt.md",
                                "answer": f"ch{ch:02d}.json",
                                "읽히는자": len(prompt), "전문": len(text)})
    for ch, _stem, name, _sp in CHAPTERS:
        built = retro_prompt(ch, name)
        if built is None:
            hits, _ = retro_corpus(ch)
            man["retro"].append({"ch": ch, "name": name,
                                 "skip": f"{len(hits)}줄 — 문턱 {MIN_RETRO_LINES} 미달"})
            continue
        prompt, hits, _srcs = built
        (d / f"retro{ch:02d}.prompt.md").write_text(prompt, encoding="utf-8")
        man["retro"].append({"ch": ch, "name": name, "줄": len(hits),
                             "prompt": f"retro{ch:02d}.prompt.md",
                             "answer": f"retro{ch:02d}.json"})
    (d / "manifest.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    nch = len(man["chapters"])
    nre = sum(1 for r in man["retro"] if "prompt" in r)
    print(f"내보냈다 → {d}")
    print(f"  현장 {nch}장 · 회고 {nre}칸 (문턱 미달 {len(man['retro']) - nre})")
    print(f"  답은 같은 폴더에 ch01.json … retro01.json … 으로 넣는다")
    print(f"  되넣기: python3 scripts/sbc_analyze.py --ingest {d} --by <채점자>")


def ingest(indir: str, by: str):
    """밖에서 채점한 JSON 을 **같은 검문**에 걸어 되넣는다. API 불필요."""
    d = Path(indir)
    results, rejected = {}, []
    for ch, stem, name, speakers in CHAPTERS:
        f = d / f"ch{ch:02d}.json"
        if not f.exists():
            rejected.append(f"{name}(답 없음)")
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"  REJECT {name}: JSON 깨짐 — {e}")
            rejected.append(name)
            continue
        text = (Path("chapters") / f"{stem}.md").read_text(encoding="utf-8")
        if not verify_axes(data, name, speakers) or not verify_quotes(data, text, name, speakers):
            rejected.append(name)
            continue
        results[ch] = data
        print(f"  OK {name}")

    retro, retro_fail = {}, []
    for ch, _stem, name, _sp in CHAPTERS:
        built = retro_prompt(ch, name)
        if built is None:
            continue
        _prompt, hits, srcs = built
        f = d / f"retro{ch:02d}.json"
        if not f.exists():
            retro_fail.append(f"{name}(답 없음)")
            continue
        try:
            dd = finalize_retro(json.loads(f.read_text(encoding="utf-8")),
                                name, hits, srcs, by)
        except Exception as e:  # noqa: BLE001
            print(f"  REJECT {name} 회고: {e}")
            dd = None
        if dd:
            retro[ch] = dd
            print(f"  OK {name} 회고")
        else:
            retro_fail.append(name)

    if rejected:
        print(f"\n기각 {len(rejected)}장: {', '.join(rejected)}")
    if not results:
        print("🚨 측정된 장이 0개 — HTML 미변경")
        sys.exit(1)
    if len(results) != len(CHAPTERS):
        print("전량 성공이 아니므로 HTML을 덮지 않는다 (부분 갱신 = 조용한 drift)")
        sys.exit(1)
    if retro_fail:
        print(f"회고 {len(retro_fail)}칸 실패 — RETRO 미갱신: {', '.join(retro_fail)}")
        sys.exit(1)
    update_html(results, retro, by)
    print(f"채점자 = {by} (API 아님 — 자는 그대로, 채점자만 갈렸다)")


def main():
    if "--dump-retro" in sys.argv:
        dump_retro()
        return
    # ── API 없는 두 길 (2026-11-13) — 조립 → 밖에서 채점 → 검문하며 되넣기
    if "--emit" in sys.argv:
        i = sys.argv.index("--emit")
        if len(sys.argv) <= i + 1:
            print("--emit <폴더> 가 필요하다")
            sys.exit(2)
        emit(sys.argv[i + 1])
        return
    if "--ingest" in sys.argv:
        i = sys.argv.index("--ingest")
        if len(sys.argv) <= i + 1:
            print("--ingest <폴더> 가 필요하다")
            sys.exit(2)
        if "--by" not in sys.argv:
            print("🚨 --by <채점자> 가 없다 — 출처 없는 값은 받지 않는다")
            sys.exit(2)
        ingest(sys.argv[i + 1], sys.argv[sys.argv.index("--by") + 1])
        return
    if anthropic is None:
        print("anthropic package not installed. Run: pip install anthropic")
        sys.exit(1)
    client = anthropic.Anthropic()
    results = {}
    rejected = []

    for ch, stem, name, speakers in CHAPTERS:
        print(f"Analyzing {name}...")
        try:
            data = analyze_chapter(client, stem, name, speakers)
        except Exception as e:  # noqa: BLE001
            print(f"  ERROR {name}: {e}")
            data = None
        if data:
            results[ch] = data
        else:
            rejected.append(name)

    if rejected:
        print(f"\n기각된 장 {len(rejected)}개 — 기존 값 유지: {', '.join(rejected)}")

    # ── 회고 칸 (명명 시점 두 번째)
    retro, retro_fail = {}, []
    for ch, _stem, name, _sp in CHAPTERS:
        print(f"Analyzing {name} 회고...")
        try:
            d = analyze_retro(client, ch, name)
        except Exception as e:  # noqa: BLE001
            print(f"  ERROR {name} 회고: {e}")
            d = None
        hits, _ = retro_corpus(ch)
        if d:
            retro[ch] = d
        elif len(hits) >= MIN_RETRO_LINES:
            retro_fail.append(name)  # 문턱은 넘었는데 채점이 깨진 것 = 조용한 drift 위험

    if retro_fail:
        print(f"\n회고 채점 실패 {len(retro_fail)}개 — RETRO 블록 미갱신: {', '.join(retro_fail)}")
        retro = None

    if not results:
        # 2026-10-11: 열 장이 전부 깨졌는데 Action 은 **success** 로 끝났다(API 잔액 0).
        #   "No changes to emotion.html" 한 줄만 남아 자가 죽은 걸 아무도 못 봤다 —
        #   build_docx 의 「조용히 도는 것이 가장 비싸다」와 같은 병. 전멸은 소리를 내고 죽는다.
        print("🚨 측정된 장이 0개 — 자가 죽었다. HTML 미변경, 빌드 실패로 끝낸다.")
        sys.exit(1)

    # 기각된 장은 HTML의 기존 값을 덮지 않도록, 전량 성공일 때만 통째 교체
    if len(results) != len(CHAPTERS):
        print("전량 성공이 아니므로 HTML을 덮지 않는다 (부분 갱신 = 조용한 drift)")
        return

    if retro is None:
        print("회고 칸이 불완전하므로 RETRO를 덮지 않는다 — 기존 손측정 유지")
        return
    update_html(results, retro, MODEL)


if __name__ == "__main__":
    main()
