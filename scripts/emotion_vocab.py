#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""감정 이름의 **정본** — 여기서 이름을 새로 적지 않는다. `09_rotor_stator.py` 의
CLUSTERS 를 불러온다.

왜 이 파일이 생겼나 — 2026-12-15 에 세어 보니 감정 이름이 **네 벌** 돌고 있었다.

    로터 자  15   ← 씨앗 낱말까지 달린 유일한 벌. 그래서 이것이 정본이다.
    amb(🦴)  13   ← 일화 frontmatter 「양가감정」. 셋이 밖에 있었다.
    감정 판   12   ← emotion.html 의 축(영문)
    05-02    10   ← 뿌리

이름이 네 벌이면 「4장이 죄책이 모자라다」(감정 판)와 「38편이 죄책을 들고 있다」(천)가
**서로를 못 본다.** 사상을 새로 만들 것 없이 **이름만 한 벌로** 하면 맞대진다.

🚫 여기에 이름 목록을 복사해 적지 마라. 복사본은 늙는다 — 그 늙음이 애초에 이 파일이
   생긴 까닭이다. 묶음을 고치려면 `09_rotor_stator.py` 의 CLUSTERS 를 고친다.

쓰는 법
    from emotion_vocab import NAMES, score, unknown
    score(글)        → {묶음이름: 적중 수}  (0 인 묶음은 안 담는다)
    unknown(이름들)   → 정본 밖 이름만 (빈 목록이면 통과)
"""
import importlib.util
import os

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "09_rotor_stator.py")


def _rotor():
    spec = importlib.util.spec_from_file_location("_rotor_vocab", _P)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)          # __name__ 이 __main__ 이 아니라 그림은 안 그린다
    return m


_M = _rotor()
CLUSTERS = _M.CLUSTERS
NAMES = [c[0] for c in CLUSTERS]


def score(text):
    """글 하나를 묶음별 적중 수로. 로터가 대사에 쓰는 바로 그 씨앗을 쓴다.

    ⚠️ 이 수는 **찾기**에 쓰고 **판정**에는 쓰지 마라. 씨앗이 대사용이라 논설문에는
       약하다 — 2026-12-15 실측: 천 24편 중 7편이 0이었고 그 안에 **이미 받친 넷**이
       들어 있었다. 0 을 「감정이 없다」로 읽으면 멀쩡한 글이 탈락한다.
    """
    out = {}
    for name, seeds, _note in CLUSTERS:
        n = sum(len(_M.seed(s).findall(text)) for s in seeds)
        if n:
            out[name] = n
    return out


def unknown(names):
    """정본 밖 이름만 돌려준다. 빈 목록 = 통과."""
    return sorted({n for n in names if n and n not in NAMES})


if __name__ == "__main__":
    print("감정 이름 정본 %d벌 — %s" % (len(NAMES), " · ".join(NAMES)))
