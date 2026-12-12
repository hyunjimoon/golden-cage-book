#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""제사가 연 감각, 본문이 안 갚은 감각 — 장 5~10 (gcb #9 · #135).

5~10장은 시 〈세는 세 다로 싹튼다〉의 한 연으로 시작한다. 저자가 제 감각을 가장
정확히 적었다고 고른 언어다. 그러면 **제사는 장식이 아니라 그 장이 갚아야 할 청구서**다 —
연이 연 감각 칸을 본문이 한 번도 안 쓰면 그게 **빚**이다.

  갚음  제사가 연 칸을 본문도 쓴다
  빚    제사가 열었는데 본문이 **한 번도** 안 쓴다   ← 이 자의 산출물
  덤    제사에 없던 칸을 본문이 쓴다 (빚이 아니다)

── 이 파일이 여기 있는 까닭 (2026-12-12) ──────────────────────────────
  **이 저장소가 씨앗표(SENSE·BODY_PAT)의 정본이다.** 2026-11-27 로터·스테이터 룰링과
  같은 꼴이다 — 공개면 판이 `chapters/` 를 읽어 **밖에서 그대로 돌고**, 태그 둘을
  견주는 자(13_tag_delta.py)가 이것을 부른다. tolzul 의 `.claude/gen_epigraph_debt.py`
  는 **같은 씨앗으로 vault 정본을 재는 다른 면**이고, 씨앗은 여기서 받아 간다.
  🚫 **씨앗표를 저쪽에 베끼지 마라.** 베끼는 순간 갈라진 쌍둥이가 된다.
  ⚠️ 면이 둘인 것은 흠이 아니다 — vault 정본과 공개면은 **다른 수를 낼 수 있고**,
     그 차이가 「아직 안 커밋됐다」를 드러낸다(2026-12-12 실측 17,387자).

── 10장을 들인 까닭 (2026-12-12) ─────────────────────────────────────
  옛 판은 *「10장은 연으로 시작하지 않는다」*며 5~9만 봤다. **그 말은 늙었다** —
  실측하니 10장은 **12-03 태그에도** `달을 쏘 세 / 메아리 / 세 쏘 다 / 다 쏘 세` 로
  연을 열고 있었다. 배제 사유가 사라졌으므로 10장을 센다.
  1~4장은 산문 제사(모방/위안/붕괴)라 감각 씨앗이 없다 — **빈칸이지 0이 아니다.**

쓰는 법:  python3 14_epigraph_debt.py [chapters디렉터리]
          from importlib import import_module; import_module("14_epigraph_debt").measure(d)
"""
import glob, io, os, re, sys, unicodedata

N = lambda s: unicodedata.normalize("NFC", s)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "chapters")

# 재는 장 — 시 연으로 여는 것만. 1~4 는 산문 제사라 이 자가 못 센다.
CH = ["5", "6", "7", "8", "9", "10"]

# ── 감각 여덟 칸 · 씨앗은 전부 **시 본문**에서 뽑았다 (바깥 사전 0개) ──────
#   🚨 「향」은 6연 동향·10연 「붉을 향」을 집는다 — 둘 다 방위지 냄새가 아니라 「의 향」으로 좁혔다.
#   🚨 첫 칸을 둘로 갈랐다 — 「돈 다/일어선 다」(자세가 어디를 가리키나)와
#      「흐른다/싹튼다」(무엇이 자라나)는 같은 기관이 아니다. 합치면 5↔10 축이 안 보인다.
SENSE = [
    ("자세·평형", ["돈 다", "흔들린", "일어선", "넘어지", "멈춘"]),
    ("운동·생장", ["흐른", "맺힌", "핀 다", "싹튼", "오른", "세우", "박찬", "쏜"]),
    ("시각",      ["보인", "눈", "빛", "밝은", "회색", "백야", "붉은", "붉을", "푸른", "파란", "밤", "낮"]),
    ("온도",      ["온기", "데우", "불씨", "불길", "불꽃", "이슬"]),
    ("촉각",      ["만진", "쥔", "받히며", "덮고", "심긴"]),
    ("후각",      ["맡는", "의 향", "비린"]),
    ("청각",      ["듣는", "소리", "공명"]),
    ("미각",      ["달 다", "취기"]),
]

# ── 본문 쪽은 **따로 세운 자**다 ─────────────────────────────────────
#   씨앗은 시의 표기(「달 다」·「의 향」)라 띄어쓰기가 있어 **산문엔 영영 안 맞는다.**
#   그래서 본문은 활용형을 받는 정규식으로 센다. 금지는 전부 실측에서 나왔다.
BODY_PAT = {
    "자세·평형": r"돈다|도는|흔들|일어서|일어선|넘어지|넘어진|멈춘|멈추|기울",
    "운동·생장": r"흐르|흐른|맺힌|맺히|피어|핀다|싹트|싹튼|오른다|오르는|세운다|박차|쏜다|쏘았|쐈|쏘는",
    "시각":      r"보인|보이는|눈[에을이]|빛|밝은|회색|붉|푸른|파란|어둑|환한",
    "온도":      r"온기|데우|불씨|불길|불꽃|이슬|따뜻|뜨겁|뜨거|차갑|차가운|식어|식은|미지근|얼어|서늘",
    "촉각":      r"만지|만진|쥐는|쥐어|쥔|받히|덮어|덮은|덮는|덮인|심긴|닿[아은는]",
    "후각":      r"맡[아은는다었]|비린|냄새|향기|내음|퀴퀴",
    # 🚫 「들리는」 금지 — 「흔들리는」 안에서 걸린다(실측 9장)
    "청각":      r"듣[고는지]|들린다|들려[오왔]|소리|공명|울린|귀[에를]",
    # 🚨 시적 허용 수용 2026-12-01 (자장 룰링) — 시는 「달 다」로 떼어 쓰고 산문은 「달아서」로 활용한다.
    #    🚫 「달아」·「달았」 단독 금지 — 매달다와 동음이의다(실측 10건이 전부 「각주 달아 둔」 꼴).
    #    🚫 「삼키」 금지 — 삼킴은 미각이 아니다(9장 「삼키면 블랙홀」은 입이지 맛이 아니다).
    "미각":      r"달다|달아서|달았어|달콤|달큰|단맛|쓴맛|씁쓸|짠맛|맛[이을은]|혀[에를]",
}


def split(path):
    """제사 묶음과 본문을 가른다. 제사 = 머리 40줄 안 **가장 긴** 「> 」 연속 묶음."""
    L = N(io.open(path, encoding="utf-8").read()).splitlines()
    best, bi, cur, ci = [], 0, [], 0
    for i, l in enumerate(L[:40]):
        if l.startswith(">"):
            if not cur:
                ci = i
            cur.append(l.lstrip("> ").strip())
        else:
            if len(cur) > len(best):
                best, bi = cur, ci + len(cur)
            cur = []
    if len(cur) > len(best):
        best, bi = cur, ci + len(cur)
    return "\n".join(x for x in best if x), "\n".join(L[bi:])


def pick(d, ch):
    c = sorted(glob.glob(os.path.join(d, f"ch{ch}_*.md")))
    if ch == "10":
        c = [p for p in c if "epilogue" not in p]
    return c[0] if c else None


def measure(srcdir=None):
    """장마다 {칸: (제사건수, 본문건수)} 와 안 갚은 칸 목록을 낸다."""
    d = srcdir or SRC
    out = {}
    for ch in CH:
        p = pick(d, ch)
        if not p:
            continue
        epi, body = split(p)
        cells = {}
        for name, seeds in SENSE:
            e = sum(epi.count(s) for s in seeds)
            b = len(re.findall(BODY_PAT[name], body))
            cells[name] = (e, b)
        # 빚 = 제사가 열었는데(e>0) 본문이 한 번도 안 쓴(b==0) 칸
        out[ch] = {"cells": cells, "epi": len(epi), "body": len(body),
                   "debt": [n for n, (e, b) in cells.items() if e and not b]}
    return out


if __name__ == "__main__":
    M = measure(sys.argv[1] if len(sys.argv) > 1 else None)
    tot = 0
    for ch in CH:
        if ch not in M:
            continue
        m = M[ch]; tot += len(m["debt"])
        print(f"{ch:>3}장  제사 {m['epi']:3d}자 · 본문 {m['body']:6d}자 · "
              f"안 갚은 칸 {len(m['debt'])} {m['debt']}")
    print(f"\n합계 안 갚은 칸 {tot}")
