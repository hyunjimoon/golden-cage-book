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
      "ch3_glass_cage": "3 색유리", "ch4_clock_cage": "4 시계",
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


def figure(L, rows):
    """고치→실→천 네 걸음과, 그 끝이 척추 열 장에 닿은 자리를 한 장에 그린다.

    ⚠️ 입체 금지 · 값은 공통 눈금 위 길이로만 (CLAUDE.md).
    ⚠️ 장 이름은 글자상징 — 이모지는 파일명·moc 에만 (2026-12-04 룰링).

    카드 셋을 이 그림이 대신한다. 카드는 수 셋만 말했고 **어디에 닿았는지가 없었다.**
    한 뜻을 두 번 말하지 않으려고 카드는 걷었다 — 출처 한 줄만 남긴다.
    """
    BG, INK, GRID, HI, DIM = "#090c15", "#E9E4D8", "#232A3A", "#E8BC5C", "#6E7585"
    W, LX = 1180, 44
    def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    def tx(x, y, t, sz, col, bold=False, anc="start", op=1.0):
        b = ' font-weight="700"' if bold else ''
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" fill="{col}" '
                f'text-anchor="{anc}" opacity="{op}"{b}>{esc(str(t))}</text>')

    full = sum(1 for n, _s, _t in rows if n in L)
    seats = sum(len(v) for v in L.values())
    STEP = [("고치", COCOON, "편", "쓴 글이 쌓인다"),
            ("실", YARN, "올", "글을 올로 가른다"),
            ("천", len(rows), "조각", "올을 글로 다듬는다"),
            ("받침", full, "조각", "조각이 본문을 받친다")]
    o = []
    o.append(tx(LX, 50, "고치 → 실 → 천, 그리고 척추에 닿은 자리", 30, INK, bold=True))
    o.append(tx(LX, 82, f"쓴 글 {COCOON}편 가운데 {full}편이 원고를 받친다 — "
                        f"{100*full/COCOON:.1f}%. 닿은 자리는 {seats}곳이다.", 16.5, INK, op=.8))

    # ══ 깔때기 — 너비가 편수에 그대로 비례한다(눈에 띄게 최소 5px)
    BW, AY, BX = 520, 132, LX + 86
    o.append(tx(LX, AY, "① 네 걸음 — 띠의 길이가 곧 편수다", 19, INK, bold=True))
    for i, (nm, n, unit, does) in enumerate(STEP):
        y = AY + 36 + i * 52
        w = max(5.0, n / STEP[0][1] * BW)
        o.append(tx(LX, y + 15, nm, 17, INK, bold=True))
        o.append(f'<rect x="{BX}" y="{y}" width="{w:.1f}" height="19" rx="3" '
                 f'fill="{HI}" opacity="{1.0 - i * .17:.2f}"/>')
        o.append(tx(BX + w + 12, y + 15, f"{n}{unit}", 17, INK, bold=True))
        o.append(tx(BX + BW + 130, y + 15, does, 14.5, INK, op=.6))
        if i:
            o.append(tx(LX, y - 9, f"×{n/STEP[i-1][1]:.2f}", 12.5, DIM))
    o.append(tx(LX, AY + 36 + 4 * 52 + 6,
                "가장 좁아지는 목은 실 → 천이다. 거기가 병목이다.", 15, INK, op=.7))

    # ══ 척추 — 장마다 몇 조각이 닿았나, 어느 조각인가
    BY = AY + 36 + 4 * 52 + 52
    o.append(tx(LX, BY, "② 척추 열 장 — 어느 조각이 어디를 받치나", 19, INK, bold=True))
    thin = [c for c in ORDER if sum(1 for v in L.values() if c in v) <= 1]
    o.append(tx(LX, BY + 23, f"열 장 전부 하나씩은 닿았고, {len(thin)}장이 아직 하나뿐이다.", 13.5, INK, op=.55))
    for i, c in enumerate(ORDER):
        y = BY + 54 + i * 34
        got = sorted((n for n, v in L.items() if c in v), key=int)
        o.append(tx(LX, y + 5, CH[c], 16.5, DOT[c], bold=True))
        for k, n in enumerate(got):
            cx = 230 + k * 74
            o.append(f'<circle cx="{cx}" cy="{y}" r="7" fill="{DOT[c]}"/>')
            o.append(tx(cx + 13, y + 5, n, 14.5, INK, op=.8))
        if len(got) <= 1:
            o.append(tx(316, y + 5, "한 조각뿐", 13.5, HI, op=.75))
    LY = BY + 54 + 10 * 34 + 24
    todo = sorted((n for n, _s, _t in rows if n not in L), key=int)
    o.append(tx(LX, LY, f"아직 자리를 못 찾은 {len(todo)}조각 — 품질로 떨어진 것은 하나도 없다",
                14.5, DIM))
    o.append(tx(LX, LY + 24, "  ".join(todo), 15, DIM, op=.85))

    FY = LY + 58
    o.append(f'<line x1="{LX}" y1="{FY-20}" x2="{W-LX}" y2="{FY-20}" stroke="{GRID}" stroke-width="1.5"/>')
    o.append(tx(LX, FY, f"고치·실 두 수는 {ASOF} 이슈 실측(#155) · 천·받침은 이 저장소에서 센다 "
                        f"· 그린 것 = scripts/gen_patchwork.py", 13, INK, op=.45))

    H = FY + 28
    svg = ([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="Apple SD Gothic Neo, Noto Sans CJK KR, Noto Sans KR, sans-serif">',
            f'<rect width="{W}" height="{H}" fill="{BG}"/>'] + o + ["</svg>"])
    # 🚨 `interactive/diagrams/` 에 두면 안 된다 — sync_to_golden_cage_book.sh 의 고아 청소가
    #    PUBLISHED_DIAGRAMS 에 없는 것을 **지운다.** 부록이 이미 쓰는 자리는 `img/` 다
    #    (app3_iceberg_elephant.png · wtk_iceberg.svg). 거기는 안 쓸린다.
    d = os.path.join(ROOT, "img", "book")   # 부록이 쓰는 그림은 book/ 에 선다
    os.makedirs(d, exist_ok=True)
    io.open(os.path.join(d, "patchwork_spine.svg"), "w", encoding="utf-8").write("\n".join(svg))
    import subprocess
    subprocess.run(["rsvg-convert", "-w", str(W),
                    os.path.join(d, "patchwork_spine.svg"),
                    "-o", os.path.join(d, "patchwork_spine.png")], check=True)
    # `../img/` 상대주소 — reader.html(기준 interactive/) 과 GitHub(기준 appendices/)
    # 양쪽에서 같은 한 장을 가리킨다. 부록의 다른 그림 둘이 쓰는 꼴 그대로다.
    return (f"![고치 {COCOON}편 → 실 {YARN}올 → 천 {len(rows)}조각 → 받침 {full}조각, "
            f"그리고 그 {full}조각이 열 장에 닿은 {seats}자리]"
            f"(../img/book/patchwork_spine.png)\n\n"
            f"**고치 → 실 → 천.** 걸음마다 단위가 하나고, 이 부록은 셋째 걸음(천)의 장부다. "
            f"고치·실 두 수는 저장소 밖에서 센 것이다 — [{ASOF} 실측 →]({C155}).\n")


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
    return OPEN + "\n\n" + figure(L, rows) + "\n" + head + "\n" + body + "\n" + CLOSE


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
