#!/usr/bin/env python3
"""감정 토막 — 자가 집은 대사 줄을 그대로 뽑는다.

왜: 09_rotor_stator 는 「두려움 6」까지만 돌려준다. **어느 대사 6 줄인지는 안 남긴다.**
그래서 사람이 목록을 손으로 모으면 자와 맞는지 대조할 길이 없었다.
읽는 것 = chapters/ch*.md 하나뿐. 쓰는 것 없음(화면으로만).
"""
import os, sys, glob, re, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("rs", os.path.join(HERE, "09_rotor_stator.py"))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

def pick(ch):
    c = sorted(glob.glob(os.path.join(R.SRC, f"ch{ch}_*.md")))
    if ch == "10": c = [p for p in c if "epilogue" not in p]
    return c[0]

want = sys.argv[1:] or [c for c, _ in R.CHS]
for ch, nm in R.CHS:
    if ch not in want: continue
    cur, rows = None, []
    for i, ln in enumerate(R.N(open(pick(ch), encoding="utf-8").read()).splitlines(), 1):
        if ln.startswith("#"): cur = None
        if R.QUOTE.match(ln): continue          # 제사·인용은 남의 입
        m = R.TAG.match(ln)
        if m: cur = m.group(1)
        if cur not in ("다", "세", "세다"): continue
        hit = [k for k, sds, _ in R.CLUSTERS if any(R.seed(s).search(ln) for s in sds)]
        if hit: rows.append((cur, "·".join(hit), i, ln))
    print(f"\n### {nm}  — 자가 집은 대사 {len(rows)} 줄")
    for who, k, i, ln in rows:
        body = re.sub(r"^\*{0,2}[^*:]{1,14}:\*{0,2}\s*", "", ln).strip()   # 별표가 있든 없든 — 2026-12-22
        print(f"  [{k}] {who} (:{i})  {body[:110]}")

# 🚨 2026-12-05 실측 — 5장·10장이 **0 줄**이다. 씨앗 탓이 아니다:
#    그 두 장에는 `**이름:**` 꼴 대사가 **한 줄도 없다**(서술과 표제로만 쓰인 장).
#    0 을 보면 씨앗을 고치기 전에 **입이 있는지** 먼저 본다 — 아래 한 줄이 그 검문이다.
#      grep -cE '^\*{0,2}[^*:]{1,14}:\*{0,2} ' chapters/ch5_mirror_nest.md
