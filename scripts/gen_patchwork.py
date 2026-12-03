#!/usr/bin/env python3
"""조각천 모음 — docs/essays/ 를 부록 2(한글같은 삶소설) 머리에 한 눈으로 편다.

왜 생성기인가: 조각은 늘고 깔리는 자리는 바뀐다. 손으로 적은 표는 쓴 날에만 참이다.
읽는 것 둘뿐 — docs/essays/*.md(조각) · chapters/ch*.md(깔린 자리).
쓰는 것 하나 — appendices/app3_craft_of_startup_novel.md 의 조각천 블록.

쓰기: python3 scripts/gen_patchwork.py
"""
import glob, os, re, sys, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "appendices", "app3_craft_of_startup_novel.md")
BASE = "https://hyunjimoon.github.io/golden-cage-book/interactive/reader.html?file="
OPEN, CLOSE = "<!-- 조각천:시작 -->", "<!-- 조각천:끝 -->"

# 고치·실 두 수는 **이 저장소 밖**(이슈)에서 센 것이라 여기서 못 센다. 그래서 잰 날을 같이 박는다.
#   늙으면 #155 에서 다시 세어 이 두 줄만 고친다. 천 한 줄은 아래 build() 가 매번 직접 센다.
COCOON, YARN, ASOF = 935, 462, "2026-12-03"
C155 = "https://github.com/hyunjimoon/golden-cage-book/issues/155#issuecomment-7371803432"

CH = {"ch1_mirror_cage": "1 거울", "ch2_telescope_cage": "2 망원경",
      "ch3_glass_cage": "3 스테인굴레스", "ch4_clock_cage": "4 시계",
      "ch5_mirror_nest": "5 101₂호", "ch6_butterfly_nest": "6 나비",
      "ch7_tulip_nest": "7 튤립구근", "ch8_mist_nest": "8 안개",
      "ch9_raven_nest": "9 까마귀", "ch10_mirror_close": "10 101₃호"}
ORDER = list(CH)
# 사이드바 점과 **같은 색**이어야 한 색이 한 장을 가리킨다. reader.html 의 CH_COLORS 를 베낀다.
#   ⚠️ 베낀 값이라 저쪽이 바뀌면 여기가 갈린다 — 색을 고칠 일이 생기면 두 곳을 같이 본다.
DOT = {"ch1_mirror_cage": "#6A86FF", "ch6_butterfly_nest": "#6A86FF",
       "ch2_telescope_cage": "#A882E8", "ch7_tulip_nest": "#A882E8",
       "ch3_glass_cage": "#FF6F63", "ch8_mist_nest": "#FF6F63",
       "ch4_clock_cage": "#3FB45C", "ch9_raven_nest": "#3FB45C",
       "ch5_mirror_nest": "#B9C2CE", "ch10_mirror_close": "#B9C2CE"}


def laid():
    """깔린 자리 = 공개면 본문이 실제로 가리키는 곳. 글이 선언한 자리가 아니다."""
    out = {}
    for p in glob.glob(os.path.join(ROOT, "chapters", "ch*.md")):
        ch = os.path.basename(p)[:-3]
        if ch not in CH:
            continue
        s = io.open(p, encoding="utf-8").read()
        for n in re.findall(r"docs/essays/(\d+)_", s):
            out.setdefault(n, set()).add(ch)
    return out


def patches():
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, "docs", "essays", "*.md")),
                    key=lambda x: int(os.path.basename(x).split("_")[0])):
        slug = os.path.basename(p)[:-3]
        n = slug.split("_")[0]
        title = io.open(p, encoding="utf-8").read().split("\n", 1)[0].lstrip("# ").strip()
        rows.append((n, slug, title))
    return rows


def _band(full, total):
    """가로 띠 셋 — 누르면 그 걸음의 글이 열린다.

    ⚠️ `<style>` 블록도 `<script>` 도 쓰지 않는다. reader.html 은 innerHTML 로 넣으므로
       script 는 안 돌고, style 은 마크다운 줄처리에 먹힐 수 있다. **인라인 style 만** 쓴다 —
       GitHub 은 그걸 떼지만 그때는 글자만 남아 그대로 읽힌다. 접기는 <details> 로 — JS 가 필요 없다.
    ⚠️ 블록 안에 **빈 줄을 두지 않는다.** 빈 줄이 들어가면 마크다운이 끊고 <p> 를 끼운다.
    """
    CARD = ("flex:1 1 180px;min-width:0;border:1px solid currentColor;border-radius:9px;"
            "padding:12px 14px;opacity:.95")
    SUM = "cursor:pointer;list-style:none;font-weight:600;font-size:1.05rem"
    NUM = "font-family:ui-monospace,Menlo,monospace;font-size:1.5rem;display:block;margin:.2rem 0"
    SUB = "font-size:.85rem;opacity:.7;margin:0"
    BODY = "font-size:.88rem;margin:.6rem 0 0;line-height:1.6"
    # 날 <a> 는 reader.html 의 링크 색을 못 받아 기본 파랑으로 뜬다(실측). 글자색을 물려받게 한다.
    LNK = "color:inherit;text-decoration:underline;text-underline-offset:3px"
    def card(nm, does, num, unit, inner):
        return (f'<details style="{CARD}"><summary style="{SUM}">{nm} ▸</summary>'
                f'<span style="{NUM}">{num}<small style="font-size:.6em;opacity:.7"> {unit}</small></span>'
                f'<p style="{SUB}">{does}</p><p style="{BODY}">{inner}</p></details>')
    return (
        '<p style="margin:.2rem 0 .6rem"><b>고치 → 실 → 천.</b> 걸음마다 단위가 하나다. '
        '누르면 그 걸음의 글이 열린다. <b>이 부록은 셋째 걸음(천)의 장부다.</b></p>'
        '<div style="display:flex;gap:10px;flex-wrap:wrap;margin:0 0 1.2rem">'
        + card("고치", "쓴 글이 쌓인다", COCOON, "편",
               f'이 저장소의 공개 이슈에 쓴 글 전부다. 아직 아무 자도 안 걸렸다 — '
               f'세기만 한다. <a href="{C155}" style="{LNK}">{ASOF} 실측 →</a>')
        + card("실", "글을 올로 가른다", YARN, "올",
               f'조각글을 이어 붙인 글 68편에서 올 {YARN}개를 갈랐다. '
               f'둥지가 많은 곳은 #78 노래 · #166 현황판 · #177 이미지화 언어다. '
               f'<a href="{C155}" style="{LNK}">목록 전수 →</a>')
        + card("천", "올이 본문을 받친다", f"{full} / {total}", "조각",
               '아래 표가 그 장부다. 한 조각이 한 글이고, 「깔린 자리」는 '
               '그 글이 본문에 닿은 곳이다.')
        + '</div>')


def build():
    """🗳️ /reader 8:0 (2026-12-04) — 받친 것과 못 받친 것을 **두 무리로 가른다.**

    까닭: 스물셋을 똑같이 그려 놓고 머리글만 10 이라 적으니 눈이 그 수를 못 믿었다.
    두 무리로 갈리면 ⑴ 10/23 이 보이고 ⑵ 켜가 저절로 서고 ⑶ 막대가 머리에 선다.
    🌗 값진 반대(황미선) — **못 받친 열셋을 위로 올리자**, 현장은 안 된 것부터 본다.
       안 뒤집었다. 뒤집으면 「열셋 실패」로 읽히고, 그건 docs/README 가 버린 읽기다.
       순서는 한 줄이면 바뀐다 — `for seg in (DONE, TODO)` 를 뒤집으면 된다.
    """
    L, rows = laid(), patches()
    full = sum(1 for n, _, _ in rows if n in L)
    seats = sum(len(v) for v in L.values())
    thin = sum(1 for c in ORDER if sum(1 for v in L.values() if c in v) <= 1)
    pct = round(full / max(len(rows), 1) * 100)
    bar = ('<div style="display:flex;height:10px;border-radius:5px;overflow:hidden;'
           'margin:.5rem 0 1rem;border:1px solid currentColor">'
           f'<div style="width:{pct}%;background:currentColor;opacity:.75"></div>'
           f'<div style="width:{100-pct}%;background:transparent"></div></div>')
    head = (f"**받친 것 {full} / {len(rows)} · 닿은 자리 {seats}.** "
            "이 표는 「좋은 글인가」를 안 묻는다 — **「이 책을 받치는가」만 묻는다.** "
            f"열 장 전부에 하나씩은 닿았으나 **{thin}/10 장이 아직 한 조각뿐이다.**\n"
            + bar)

    def seat_html(n):
        where = sorted(L.get(n, ()), key=ORDER.index)
        return " ".join(
            f'<span style="white-space:nowrap"><i style="display:inline-block;width:7px;'
            f'height:7px;border-radius:2px;margin-right:5px;vertical-align:1px;'
            f'background:{DOT[c]}"></i>{CH[c]}</span>' for c in where)

    def table(items, cols, empty):
        if not items:
            return f"_{empty}_\n"
        out = [f"| 조각 | 글 | {cols} |", "|:--:|:--|:--|"]
        for n, slug, title in items:
            out.append(f"| **{n}** | [{title}]({BASE}docs/essays/{slug}) "
                       f"| {seat_html(n) if n in L else '—'} |")
        return "\n".join(out) + "\n"

    DONE = [r for r in rows if r[0] in L]
    TODO = [r for r in rows if r[0] not in L]
    # ⚠️ 수를 한글로 박지 마라 — 조각이 늘면 「열셋」이 거짓이 된다(2026-12-04 고침).
    body = (f"#### 받쳤다 — {len(DONE)}편\n\n{table(DONE, '깔린 자리', '아직 없다')}\n"
            f"#### 아직 못 받쳤다 — {len(TODO)}편\n\n"
            "받칠 대사를 아직 못 찾은 것이다. 품질로 떨어진 글이 하나도 없다.\n\n"
            f"{table(TODO, '찾는 중', '전부 받쳤다')}")
    return OPEN + "\n\n" + _band(full, len(rows)) + "\n" + head + "\n" + body + "\n" + CLOSE


def main():
    s = io.open(TARGET, encoding="utf-8").read()
    # 울타리는 **글자 그대로** 찾는다(re.escape) — 표의 꼴(정규식)로 찾으면 안내문에 적은
    #   예시가 먼저 맞아 생성물이 안내문 속에 들어앉는다. 🗺️ 세션이 reference_graph 에서 실측한 사고다.
    #   그래서 울타리가 **정확히 한 쌍**일 것까지 센다 — 둘이면 .*? 가 엉뚱한 구간을 먹는다.
    if s.count(OPEN) != 1 or s.count(CLOSE) != 1:
        sys.exit(f"🚫 {os.path.basename(TARGET)} 의 조각천 울타리가 한 쌍이 아니다 "
                 f"(시작 {s.count(OPEN)} · 끝 {s.count(CLOSE)}) — 본문에 울타리 글자를 적지 마라")
    new = re.sub(re.escape(OPEN) + r".*?" + re.escape(CLOSE), lambda m: build(), s, flags=re.S)
    if new != s:
        io.open(TARGET, "w", encoding="utf-8").write(new)
        print("🧵 조각천 모음을 다시 폈다")
    else:
        print("🧵 바뀐 것 없음")


if __name__ == "__main__":
    main()
