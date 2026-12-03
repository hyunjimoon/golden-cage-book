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


def build():
    L, rows = laid(), patches()
    lines = ["| 조각 | 글 | 깔린 자리 |", "|:--:|:--|:--|"]
    for n, slug, title in rows:
        where = sorted(L.get(n, ()), key=ORDER.index)
        seat = " · ".join(CH[c] for c in where) if where else "— 아직 안 깔림"
        lines.append(f"| **{n}** | [{title}]({BASE}docs/essays/{slug}) | {seat} |")
    full = sum(1 for n, _, _ in rows if n in L)
    band = ("**고치 → 실 → 천.** 걸음마다 단위가 하나다. "
            f"**이 부록은 셋째 걸음(천)의 장부다.**\n\n"
            "| 걸음 | 하는 일 | 단위 | 지금 |\n|:--|:--|:--|:--|\n"
            f"| **고치** | 쓴 글이 쌓인다 | 편 | {COCOON} ([{ASOF}]({C155})) |\n"
            f"| **실** | 글을 올로 가른다 | 올 | {YARN} ([{ASOF}]({C155})) |\n"
            f"| **천** | 올이 본문을 받친다 | 조각 | **{full}** / {len(rows)} |\n")
    head = (f"**조각 {len(rows)} · 깔린 것 {full} · 빈 것 {len(rows) - full}.** "
            "조각은 혼자 서지 않는다— 깔린 자리가 그 조각의 모서리다. "
            "빈 칸은 결함이 아니라 아직 안 꿰맨 자리다.\n")
    return OPEN + "\n\n" + band + "\n" + head + "\n" + "\n".join(lines) + "\n\n" + CLOSE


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
