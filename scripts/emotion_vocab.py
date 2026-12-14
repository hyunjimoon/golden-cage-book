#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""감정 이름의 **정본** — 여기서 이름을 새로 적지 않는다. `09_rotor_stator.py` 의
CLUSTERS 를 불러온다.

왜 이 파일이 생겼나 — 2026-12-15 에 세어 보니 감정 이름이 **네 벌** 돌고 있었다.

    로터 자  15   ← 씨앗 낱말까지 달린 유일한 벌. 그래서 이것이 정본이다.
    amb(🦴)  13   ← 일화 frontmatter 「양가감정」. **씨앗을 돌리면 열둘이 15 안에 산다**
                  — 정말 밖은 「조급」 하나다(2026-12-15 실측).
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


def resolve(name):
    """이름 하나를 묶음으로. 못 찾으면 None.

    ⚠️ **씨앗을 돌려야 한다 — 이름만 맞대면 안 된다.** 씨앗은 묶음 이름이 아니라
       **말투를 받으라고** 있다. CLUSTERS 주석이 그렇게 적는다 — 「고마움은 뒤에
       합/해/드가 붙은 말투로만 선다. **「고마」가 나머지를 받는다**」. 그 「나머지」가
       바로 일화가 쓴 `고마움` 이다. 이름만 맞대면 **씨앗이 받으라고 지은 말이 전부
       위반으로 뜬다.** 「묶음에서만 쓴다」가 「묶음 **이름으로만** 쓴다」는 아니다.
       2026-12-15 🔴사건이 재서 짚었다 — 첫 판은 이름만 맞댔고 둘을 헛잡았다.

    ⚠️ 이름 먼저, 씨앗은 그다음이다 — 묶음 이름이 제 씨앗에 없는 것이 있다
       (「놀람」의 씨앗은 놀랐·놀라·놀란…이라 「놀람」 자신은 안 걸린다).
    """
    if name in NAMES:
        return name
    for n, seeds, _note in CLUSTERS:
        if any(_M.seed(s).search(name) for s in seeds):
            return n
    return None


def unknown(names):
    """어느 묶음으로도 안 풀리는 이름만. 빈 목록 = 통과.

    🚫 **풀린 이름을 묶음 이름으로 바꾸라고 하지 마라.** 「안도」는 조였다 풀린 것이고
       「평온」은 애초에 잔잔한 것이다 — 묶음이 같아도 그 칸이 적는 것은 **쓴 사람이
       그때 느낀 것**이지 묶음 이름이 아니다. 치환하면 세는 쪽이 편해지려고 적는 쪽을
       깎는 꼴이 된다(저자 문장 교체 금지).
    """
    return sorted({n for n in names if n and resolve(n) is None})


def name_not_in_own_seeds():
    """제 이름이 **제 씨앗에 안 걸리는** 묶음. 지금은 「놀람」 하나다.

    왜 세나 — 씨앗을 **어간**으로 적고 이름을 **명사**로 적으면 그 묶음은 제 이름에
    안 걸린다(놀람의 씨앗은 놀랐·놀라·놀란…이다). `resolve()` 가 이름을 먼저 보니
    지금은 안 터지지만, 씨앗만 돌리는 자를 누가 새로 지으면 그 묶음부터 떨어진다.
    ➔ 씨앗을 더할 때 이 칸을 본다. 2026-12-15 🔴사건이 짚었다.

    🚫 이 수를 「고칠 것」으로 읽지 마라 — 이름을 씨앗에 밀어 넣으면 「놀람이 왔다」
       같은 말까지 집는다. **알고 두는 칸**이지 0 으로 만들 칸이 아니다.
    """
    return [n for n, seeds, _note in CLUSTERS
            if not any(_M.seed(s).search(n) for s in seeds)]


if __name__ == "__main__":
    print("감정 이름 정본 %d벌 — %s" % (len(NAMES), " · ".join(NAMES)))
    _odd = name_not_in_own_seeds()
    print("제 이름이 제 씨앗에 안 걸리는 묶음 %d%s"
          % (len(_odd), (" — " + " · ".join(_odd)) if _odd else ""))
