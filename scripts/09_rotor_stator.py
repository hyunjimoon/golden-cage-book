#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""로터와 스테이터 — 감정 낱말로 센 열 장 (gcb #9).

2026-05-02 가 정의하고 한 번도 자동화하지 않은 10 cluster 를 구현한다.
새 자가 아니라 있는 자에 손잡이를 단 것이다(#9 ⭐ 「환산표가 없다」).

누가 말하나 — 다섯으로 가른다
  말머리 「다:」 「세:」 「세다:」 가 셋. 머리글이 발화 묶음을 끊는다.
  황·뒤마·일연 등 다른 입과, 임자가 안 적힌 줄(5·10장의 1인칭 문장)은
  빼 둔다 — 투향의 인물이 아니라 파서의 통이라 판에 올리지 않는다.

디자인 (2026-11-19 30 비판 중 상위 아홉 반영)
  · 인물 셋만 선으로 — 속말·해설은 아래 얇은 띠로 강등(종류가 다르다)
  · y 눈금을 세운다 · 0 은 선으로 안 잇는다
  · 라벨은 각 인물의 꼭대기에만 — 「고요」가 모든 점에 붙어 변별력이 0 이었다
  · 셋째 표 높이를 자동 계산 — 넘쳐서 바닥글과 겹쳤다
  · 범례를 선 끝에 직접 붙인다 · 0 인 칸 셋은 한 줄로 접는다

⚠️ 씨앗은 손으로 지었다. 바닥에 전부 적어 두니 누구든 다시 연다.
⚠️ SVG 에 이모지 금지(rsvg 에서 검은 네모).

이 사본은 **공개면 `chapters/` 를 읽는다.** 저자 vault 를 안 보므로 밖에서 그대로 돌아간다
(`05_style_converge.py` 와 같은 꼴). 말머리 서식이 동기화로 안 변해서 값은 저자 판과 같다 —
실측 2026-11-21: 1장 다 16·세 15, 7장 다 2·세다 16 으로 양쪽이 일치했다.

  python3 scripts/09_rotor_stator.py
"""
import os, re, glob, subprocess, unicodedata

N = lambda s: unicodedata.normalize("NFC", s)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "chapters")
OUT_SVG = os.path.join(HERE, "09_rotor_stator.svg")
PUB_PNG = os.path.join(HERE, "09_rotor_stator.png")
LEDGER  = os.path.join(HERE, "09_rotor_stator_장부.tsv")
DREW = os.environ.get("DREW") or __import__("datetime").date.today().isoformat()

BG, INK, GRID, HI = "#0B0B0C", "#EDE7DC", "#242422", "#E8BC5C"
DA, SE, SEDA = "#F08A3C", "#C9B99A", "#E07AC8"      # 인물 셋
NO = "#F0605A"

CLUSTERS = [
 ("두려움·압도", ["무서","두려","서늘","뜨끔","체한","숨이 막","떨렸","떨린","떨려","공포","불안","오싹","아찔","조마","겁이","겁나"], ""),
 # 🚨 2026-12-01 — 씨앗 「고요」가 **말버릇 「~고요」**를 집고 있었다(「알았고요」·「보이려고요」).
 #    실측: 열 장 대사에서 걸린 103 건 중 정적을 뜻한 것 **0**. 평온이 여덟 칸 1위였던 까닭이 전부 이것이다.
 #    「들리는」을 「흔들리는」 때문에 뺀 것과 같은 꼴이라, 뒤에 조사·어미가 붙은 꼴만 받는다.
 ("평온",       ["평온","고요한","고요하","고요히","고요가","고요를","(?<!위)안도","숨이 트","편안","잔잔","후련"], ""),
 # 🚨 2026-12-03 — 씨앗 「감사」가 **監査**를 집고 있었다(「자(尺) 자체를 감사하는 것」·「자를 감사하는 일」).
 #    이 책에서 감사는 監査가 본업이라(9장 까마귀), 안 좁히면 그 장이 통째로 고마움으로 물든다.
 #    고마움은 뒤에 합/해/드가 붙은 말투로만 선다. 「고마」가 나머지를 받는다.
 ("연민·고마움", ["고마","감사[합해드]","미안","안타까","연민","뭉클","애틋","짠했"], "05-02 둘 다 가졌다"),
 # 🚨 2026-12-03 — 씨앗 「경계」가 **境界**를 집고 있었다(「안개는 경계를 지웁니다」·「그 경계를 잃고」).
 #    실측 4건 중 3건이 境界. 警戒는 뒤에 하/한/했/합/심이 붙은 꼴뿐이라 그 꼴만 받는다.
 ("경계·의심",   ["의심","경계[하한했합심]","포획","수상","미심","떠보","간 보"], "05-02 세 전유"),
 # 🚨 2026-12-03 — 씨앗 「수치」가 **數値**를 집고 있었다(「데 비트의 수치」·「수치 문턱」).
 #    실측: chapters/ 전수 6건이 **전부 數値**, 羞恥 0건. 그 자리는 부끄·창피·민망이 이미 덮는다.
 #    「수치심」은 지금 0건이다 — 구멍이 아니라 경계다.
 ("절망·수치",   ["참담","부끄","수치심","절망","한심","창피","민망","비참","낯 뜨","울었","눈물","울음"], ""),
 # 🚨 2026-12-01 — 칸 넷을 세운다. #135 표결(2026-09-15)이 6~9장에 배정한 여덟 감정 중
 #    놀람·사랑·슬픔은 **셀 칸이 아예 없었고**, 절망과 죄책은 「절망·수치」 한 칸을 같이 썼다.
 #    다섯 칸으로 여덟을 재고 있었으니 배정이 내려왔는지 확인이 안 됐다.
 #    「자책」·「후회」를 절망·수치에서 떼어 죄책으로 옮겼다(대사 실측 둘 다 0 이라 기존 수는 안 변한다).
 ("놀람",       ["놀랐","놀라","놀란","뜻밖","의외","예상 못","멈칫","어리둥절","당황"], "09-15 표결 6장 세다"),
 ("사랑",       ["사랑","아끼","소중","그립","그리웠","반했"], "09-15 표결 7장 세다"),
 ("슬픔",       ["슬펐","슬픔","슬퍼","서러","쓸쓸","허전","먹먹","서글"], "09-15 표결 8장 세다"),
 ("죄책",       ["자책","죄책","죄스","내 탓","후회","양심"], "09-15 표결 9장 다"),
 ("분노",       ["분노","화가 나","화가 치","화를 냈","화를 내","짜증","분했","억울","역겨","혐오","미워","원망"], ""),
 # 🚨 2026-12-03 — 씨앗 「장난」이 **고장난·말장난**을 집고 있었다. 적중 둘이 전부 그것이었다.
 #    05-02 에도 둘 다 0 이라 이 묶음이 내려가는 것은 구멍이 아니라 경계다.
 ("장난",       ["웃었","웃음","(?<![고말])장난","농담","유쾌","재밌","익살","깔깔"], ""),
 ("해방",       ["해방","숨통"], ""),
 ("소진·물러남", ["지쳤","지친","무기력","허탈","체념","시들","식었","식은","텅 비","소진","넋"], "05-02 세의 가장 센 칸"),
 ("환희",       ["기뻤","기쁨","환희","벅찼","벅찬","신났","설렜","들떴","짜릿"], ""),
 ("자긍",       ["자랑","뿌듯","자긍","당당","우쭐"], ""),
]
CHS = [("1","1 거울"),("2","2 망원경"),("3","3 색유리"),("4","4 시계"),("5","5 101"),
       ("6","6 나비"),("7","7 튤립"),("8","8 안개"),("9","9 까마귀"),("10","10 투향")]
CAST = [("다", DA), ("세", SE), ("세다", SEDA)]
TAG = re.compile(r"^\*{0,2}([^*:]{1,14}):\*{0,2}\s")  # 별표가 있든 없든 — 2026-12-22
QUOTE = re.compile(r"^\s*>")
# 🚨 2026-12-03 — 자가 `txt.count(씨앗)` 으로 셌다. **경계가 없는 부분문자열 세기**다.
#    12-01 의 「고요」도, 오늘 걷어낸 數値·境界·監査·고장난·위안도도 전부 이 한 뿌리에서 나왔다.
#    이제 씨앗은 **꼴**이다 — 글자 그대로 찾되, 경계가 필요한 씨앗만 제 자리에 괄호로 적는다.
#    (「수치」처럼 참이 0 건인 씨앗은 꼴을 좁히는 대신 목록에서 뺐다.)
SEED = {}
# ── 부호 — 묶음마다 양(+)·음(−)·중립(0). 2026-12-15.
#
# 까닭: 감정 판(`interactive/emotion.html`)은 **온도**(양 여섯 축 평균 − 음 여섯 축 평균)를
#   그리고 이 자는 **적중 횟수**를 센다. 둘이 다른 것을 재니 어느 쪽이 맞는지 **물을 방법이
#   없었다.** 부호가 서면 이 자도 온도를 뱉고, 그때 두 선을 같은 축에 포갤 수 있다.
#   포개지면 둘 다 믿을 만하고, 갈라지면 그 장에서 하나가 틀린 것이다 — 그것이 보정이다.
# 🚫 이것은 「좋은 감정/나쁜 감정」이 아니다. **분모가 아니라 방향**이다 —
#   절망은 음이지만 5장에서 음이 깊은 것은 흠이 아니라 설계다.
# ⚠️ 놀람만 0이다. 놀람은 방향 없이 **세기만** 있다(좋은 놀람과 나쁜 놀람이 같은 말이다).
#   감정 판이 양 여섯·음 여섯으로 **정확히 갈리는** 것과 달리, 이쪽은 양 일곱·음 일곱·중립 하나다.
SIGN = {"평온": +1, "연민·고마움": +1, "사랑": +1, "장난": +1,
        "해방": +1, "환희": +1, "자긍": +1,
        "두려움·압도": -1, "경계·의심": -1, "절망·수치": -1, "슬픔": -1,
        "죄책": -1, "분노": -1, "소진·물러남": -1,
        "놀람": 0}


def temper(row, chars):
    """적중 벡터 하나를 **온도**로. 글자 천 자당 (양 적중 − 음 적중).

    🚫 맨 차(差)를 쓰지 마라 — 대사량이 11-22→12-03 에 두 배로 늘었다. 분모가 없으면
       「말이 늘어서 뜨거워진 것」을 「뜨거워진 것」으로 읽는다. 이 자가 이미 아는 함정이다.
    """
    if not chars:
        return None
    v = sum(SIGN[n] * c for (n, _s, _x), c in zip(CLUSTERS, row))
    return round(1000.0 * v / chars, 1)


def seed(sd):
    """씨앗 하나를 찾는 꼴. 괄호가 없으면 글자 그대로다."""
    if sd not in SEED:
        SEED[sd] = re.compile(sd if any(c in sd for c in "[](?<!") else re.escape(sd))
    return SEED[sd]
TAIL = re.compile(r"[가-힣]{0,4}")
FIRST = ("나는", "내가", "나를", "나도", "나에게", "나한테", "내 ", "우리는")
W, LX = 1480, 64


def wrap(s, n):
    """글자 수로 접는다 — 오른쪽 메모가 격자를 안 밀고 서게."""
    out, line = [], ""
    for word in s.split(" "):
        if len(line) + len(word) > n and line:
            out.append(line); line = word
        else:
            line = (line + " " + word).strip()
    out.append(line)
    return out


def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")


def t(x, y, s, sz, col, bold=False, anc="start", op=1.0):
    w = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" fill="{col}" '
            f'fill-opacity="{op}" text-anchor="{anc}"{w}>{esc(s)}</text>')


def measure():
    def pick(ch):
        c = sorted(glob.glob(os.path.join(SRC, f"ch{ch}_*.md")))
        if ch == "10": c = [p for p in c if "epilogue" not in p]
        assert len(c) == 1, f"ch{ch} 가 하나로 안 잡힌다: {c}"
        return c[0]
    # 🚨 2026-12-04 — 적중 수만 돌려주면 **분모가 없다.** 「다 26 대 세 11」은 대사량을
    #    모르면 뜻이 없다(11-22→12-03 에 대사가 두 배로 늘었다). body = 그 입이 말한 글자 수.
    per, prof, ev, vec, body = {}, {}, {}, {}, {}
    for ch, _ in CHS:
        cur, buf = None, {}
        for ln in N(open(pick(ch), encoding="utf-8").read()).splitlines():
            if ln.startswith("#"):
                cur = None
            # 🚨 2026-12-03 — `>` 로 시작하는 제사·인용 줄이 **직전 화자의 입**으로 세어졌다.
            #    6장 다의 사랑 4 건 중 2 건이 남의 문장이었다. 화자도 안 바꾸고 셈에도 안 넣는다.
            if QUOTE.match(ln):
                buf.setdefault("인용", []).append(ln)
                continue
            m = TAG.match(ln)
            if m: cur = m.group(1)
            if cur in ("다", "세", "세다"):
                key = cur
            elif cur is not None:
                key = "다른 입"
            else:
                key = "속말" if any(w in ln for w in FIRST) else "해설"
            buf.setdefault(key, []).append(ln)
        for who, _c in CAST:
            txt = "\n".join(buf.get(who, []))
            tot, words = 0, {}
            for name, seeds, _n in CLUSTERS:
                n = sum(len(seed(s).findall(txt)) for s in seeds)
                tot += n
                if n: prof[(who, name)] = prof.get((who, name), 0) + n
                for sd in seeds:
                    for m in seed(sd).finditer(txt):
                        w = (m.group(0) + TAIL.match(txt[m.end():]).group(0)).strip()
                        words[w] = words.get(w, 0) + 1
            per[(ch, who)] = tot
            body[(ch, who)] = len(re.sub(r"\*\*[^*]{1,14}:\*\*|\s", "", txt))
            vec[(ch, who)] = [sum(len(seed(s).findall(txt)) for s in seeds)
                              for _n, seeds, _x in CLUSTERS]
            if words:
                ev[(ch, who)] = sorted(words.items(), key=lambda kv: (-kv[1], kv[0]))
        # 🚨 2026-12-06 — 지문을 받는다. 5장·10장에는 `**이름:**` 꼴 대사가 **한 줄도 없다**
        #    (실측: 대사 0자 · 속말+해설 3,699자·1,480자). 그 두 장이 0 으로 보였던 까닭이 이것이고,
        #    같은 자를 속말·해설에 대면 **11건·3건**이 선다. 버리고 있던 것을 받는 것이라 자는 안 늘었다.
        #    ⚠️ 입이 아니라 **면**이다 — 지문은 **누구 감정인지 모른다.** 5장은 다·세가, 10장은 셋이
        #       함께 선 장이다. 그래서 `(ch,"지문")` 이라는 **딴 칸**에 둔다. 입의 수에 섞으면 귀속이 녹는다.
        #    🚫 `prof` 에는 안 넣는다 — prof 는 **인물**별 성향이고 지문은 인물이 아니다.
        #    🚫 `signature` 에도 안 넣는다 — 판에 안 그리는 사실로 그림을 다시 그리면
        #       **바뀐 것 없는 그림을 다시 민다**(「안 그리는 것이 곧 안 미는 것」).
        #    🚫 「다른 입」과 「인용」은 여전히 안 받는다 — 남의 입이다(12-03 룰링).
        gtxt = "\n".join(buf.get("속말", []) + buf.get("해설", []))
        gtot, gw = 0, {}
        for name, seeds, _n in CLUSTERS:
            gtot += sum(len(seed(s).findall(gtxt)) for s in seeds)
            for sd in seeds:
                for mm in seed(sd).finditer(gtxt):
                    k = (mm.group(0) + TAIL.match(gtxt[mm.end():]).group(0)).strip()
                    gw[k] = gw.get(k, 0) + 1
        per[(ch, "지문")] = gtot
        body[(ch, "지문")] = len(re.sub(r"\s", "", gtxt))
        vec[(ch, "지문")] = [sum(len(seed(s).findall(gtxt)) for s in seeds)
                            for _n, seeds, _x in CLUSTERS]
        if gw:
            ev[(ch, "지문")] = sorted(gw.items(), key=lambda kv: (-kv[1], kv[0]))
    return per, prof, ev, vec, body


def signature(per, prof):
    """판에서 눈에 보이는 사실만 적는다 — 이 넷이 그대로면 그림도 그대로다.

    수가 15 에서 16 으로 가는 것은 눈에 안 보인다. 그래서 안 센다.
    보이는 것은 넷뿐이다 — 칸이 서나 · 장마다 누가 1위인가 ·
    인물마다 어느 묶음이 꼭대기인가 · 어느 묶음이 판에 올라와 있나.
    """
    def top(pairs):
        hi = max(pairs, key=lambda kv: kv[0])
        return hi[1] if hi[0] else "—"
    L = []
    for ch, _ in CHS:
        L.append("칸\t%s\t%s" % (ch, "\t".join("O" if per[(ch, w)] else "-" for w, _ in CAST)))
    for ch, _ in CHS:
        L.append("1위\t%s\t%s" % (ch, top([(per[(ch, w)], w) for w, _ in CAST])))
    for w, _ in CAST:
        L.append("꼭대기\t%s\t%s" % (w, top([(prof.get((w, n), 0), n) for n, _s, _x in CLUSTERS])))
    L.append("선 묶음\t" + " · ".join(n for n, _s, _x in CLUSTERS
                                   if any(prof.get((w, n), 0) for w, _ in CAST)))
    return L


def ro(w):
    """받침에 맞는 「로/으로」 — 판 머리에 「사랑로」가 서던 자리다 (2026-12-03)."""
    c = w[-1]
    if not ("가" <= c <= "힣"):
        return w + "로"
    return w + ("로" if (ord(c) - 0xAC00) % 28 in (0, 8) else "으로")


def story(old, new):
    """장부 두 벌을 견주어 「유의미한 감정변화」 한 줄을 짓는다."""
    if old is None:
        return "처음 그린다"
    if len(old) != len(new):
        return "자가 바뀌었다 — 묶음이나 장의 수가 달라졌다"
    said = []
    for a, b in zip(old, new):
        if a == b:
            continue
        pa, pb = a.split("\t"), b.split("\t")
        if pb[0] == "칸":
            for (w, _), x, y in zip(CAST, pa[2:], pb[2:]):
                if x != y:
                    said.append("%s장 %s의 감정이 %s" % (pb[1], w,
                                "선다" if y == "O" else "사라진다"))
        elif pb[0] == "1위":
            said.append("%s장 1위가 %s에서 %s" % (pb[1], pa[2], ro(pb[2])))
        elif pb[0] == "꼭대기":
            said.append("%s의 꼭대기가 %s에서 %s" % (pb[1], pa[2], ro(pb[2])))
        else:
            o, n = set(pa[1].split(" · ")), set(pb[1].split(" · "))
            for x in sorted(n - o): said.append("묶음 「%s」가 판에 올라온다" % x)
            for x in sorted(o - n): said.append("묶음 「%s」가 판에서 내려간다" % x)
    if not said:
        return "변화 없음"
    head = " · ".join(said[:2])
    return head + ("" if len(said) <= 2 else " 외 %d건" % (len(said) - 2))


# ⚓ 고통 — 자장 룰링 2026-11-27.
#    「양심을 위해 고통을 느껴야 하며, 고통은 내 안의 충돌하는 가치관으로
#     다른 두 가치관(U1,U2) 하의 최적행동 a1*, a2* 는 행위자 내부의 양가감정이다.」
#
#    그래서 고통은 **높이가 아니라 차이**다. 지금까지 이 판은 「누가 얼마나 느끼나」만
#    그렸고 선 사이를 안 읽었다 — 다와 세가 같은 높이에 있어도 그게 화해인지
#    무관심인지 구별이 없었다.
#
#    ⚠️ 새 자를 안 만든다. 이미 센 **군집 열하나**를 두 인물 사이에서 견줄 뿐이다.
#       감정에 순서를 매기지 않는다(그건 새 자다) — 순서 없이 재는 코사인을 쓴다.
#    짝 — 1~4장은 다↔세, 6~9장은 다↔세다. 5·10장은 둘 다 입을 닫아 **못 잰다.**
PAIR = {**{c: "세" for c in "1234"}, **{c: "세다" for c in ("6", "7", "8", "9")}}

def pain(vec, per, ch):
    """(고통, 기울기, 짝) — 못 재면 (None, 0, None). 고통 = 1 − 두 군집벡터의 겹침."""
    other = PAIR.get(ch)
    if not other:
        return None, 0, None
    a, b = vec.get((ch, "다"), []), vec.get((ch, other), [])
    na = sum(x * x for x in a) ** .5
    nb = sum(x * x for x in b) ** .5
    if not na or not nb:
        return None, 0, other
    g = 1 - sum(x * y for x, y in zip(a, b)) / (na * nb)
    da, db = per[(ch, "다")], per[(ch, other)]
    tilt = (da - db) / (da + db) if (da + db) else 0     # + 면 다가 가져갔다
    return g, tilt, other


def build(per, prof, ev, vec, why=""):
    # ── 셋째 표의 줄 수를 먼저 세어 캔버스 높이를 정한다 (넘침 방지)
    blocks = []
    for ch, name in CHS:
        rs = [(w, c) for w, c in CAST if ev.get((ch, w))]
        blocks.append((name, ch, rs))
    nrow = sum(1 + len(rs) for _n, _c, rs in blocks)
    colrows = (nrow + 1) // 2

    o = []   # 높이는 끝에서 정해 머리에 끼운다

    o.append(t(LX, 54, "로터와 스테이터 — 감정 낱말로 센 열 장", 27, INK, bold=True))
    o.append(t(W - LX, 50, "이번에 다시 그린 까닭", 11, INK, anc="end", op=.45))
    o.append(t(W - LX, 70, why or "처음 그린다", 14, HI, anc="end", bold=True))
    o.append(t(LX, 86, "로터(다)는 몸으로 느끼고 스테이터(세)는 거리 둬 본다. 둘은 손잡이의 양 끝이 아니라 "
                       "동시에 있어야 도는 두 부품이다.", 15, INK, op=.78))
    # 2026-12-15 — 여기에 「5·10장엔 대사가 없다」가 박혀 있었다. 10장 다가 입을 열자 거짓이 됐다.
    #   입을 닫은 장을 **세어서** 적는다. 셋이 다 0 인 장만 그 자리에 선다.
    _mute = [c for c, _ in CHS if all(per[(c, w)] == 0 for w, _ in CAST)]
    _mute_s = ("·".join(_mute) + "장엔 인물의 대사가 없다") if _mute else "열 장 모두 인물이 입을 연다"
    o.append(t(LX, 110, "말수가 아니라 감정 낱말을 세었다 — 적은 말로 더 세게 당길 수 있다. "
                        f"{_mute_s}. 그 장의 감정은 임자가 안 적힌 1인칭 문장에 있고, 여기 셋에는 안 센다.",
               13.5, INK, op=.5))

    d14 = sum(per[(c, "다")] for c in "1234")
    s14 = sum(per[(c, "세")] for c in "1234")
    d69 = sum(per[(c, "다")] for c in "6789")
    s69 = sum(per[(c, "세다")] for c in "6789")
    o.append(f'<rect x="{LX}" y="130" width="{W-2*LX}" height="58" rx="5" '
             f'fill="{NO}" fill-opacity=".10" stroke="{NO}" stroke-opacity=".40"/>')
    # ⚠️ 2026-12-03 — 다의 높이만 두 번 찍으면 둥지 쪽이 더 높아 「식었다」의 반대로 읽힌다.
    #    식은 것은 높이가 아니라 **상대와 벌어진 거리**다. 그래서 네 수를 다 찍는다.
    # 2026-12-15 — 「식었다 … 줄었다」가 박혀 있었다. 거리가 늘어도 같은 글자가 서서
    #   그림이 제 수를 반박할 수 있다. 부호를 자료에서 읽는다.
    _g14, _g69 = d14 - s14, d69 - s69
    _verdict = ("로터가 식었다" if _g69 < _g14 else
                "로터가 더 달아올랐다" if _g69 > _g14 else "로터가 그대로다")
    _move = (f"앞선 거리 {_g14} ➔ {_g69}" if _g69 != _g14 else f"앞선 거리 {_g14} 그대로")
    o.append(t(LX + 16, 152, f"{_verdict} — 1~4장은 다 {d14} 대 세 {s14}, "
                             f"둥지 넷은 다 {d69} 대 세다 {s69}. {_move}.", 16, NO, bold=True))
    o.append(t(LX + 16, 176, "그 1~4장도 깎여 있었고 오늘 되돌렸다 — 05-02 가 적어 둔 다의 몸 어휘 중 여섯이 0 이었다"
                             "(한심·서늘·뜨끔·숨이 막·참담·울었다). 넷을 1~3장에 다시 넣었다. 4장은 안 깎여 안 건드렸다.",
               13, NO, op=.85))

    # ══ 판 영 — 고통 (폭 · 기울기 · 침묵)  2026-11-27
    #    ① 폭 = 두 인물의 감정이 갈린 정도. 겹치면 실오라기, 벌어지면 두껍다.
    #    ② 기울기 = 그 장의 행동을 누가 가져갔나. 다면 위로, 상대면 아래로.
    #    ③ 5·10 은 0 이 아니라 **끊어진 자리**다 — 둘 다 입을 닫아 못 잰 것이지
    #       갈등이 없는 것이 아니다. 0 으로 그리면 가장 중요한 두 장이 사라진다.
    PCY, PH = 232, 26
    ppx0, ppx1 = LX + 54, W - LX - 232
    pxs = {c: ppx0 + (ppx1 - ppx0) * i / (len(CHS) - 1) for i, (c, _) in enumerate(CHS)}
    o.append(t(ppx0 - 24, PCY - 2, "고통", 12.5, HI, anc="end", bold=True))
    o.append(t(ppx0 - 24, PCY + 13, "폭 = 갈림", 10.5, INK, anc="end", op=.42))
    o.append(t(ppx0 - 24, PCY + 26, "기울기 = 이긴 쪽", 10.5, INK, anc="end", op=.42))
    o.append(f'<line x1="{ppx0-16}" y1="{PCY}" x2="{ppx1+16}" y2="{PCY}" '
             f'stroke="{GRID}" stroke-width="1"/>')
    runs, cur = [], []
    for ch, _ in CHS:
        g, tilt, _o2 = pain(vec, per, ch)
        if g is None:
            if cur: runs.append(cur)
            cur = []
        else:
            cur.append((pxs[ch], PCY - tilt * 7, max(1.6, PH * g)))
    if cur: runs.append(cur)
    for rn in runs:
        up = " ".join(f"{x:.1f},{(y-h/2):.1f}" for x, y, h in rn)
        dn = " ".join(f"{x:.1f},{(y+h/2):.1f}" for x, y, h in reversed(rn))
        o.append(f'<polygon points="{up} {dn}" fill="{HI}" fill-opacity=".30" '
                 f'stroke="{HI}" stroke-opacity=".65" stroke-width="1"/>')
    for ch, _ in CHS:
        g, tilt, _o2 = pain(vec, per, ch)
        if g is None:                       # ③ 끊어진 자리 — 찢긴 금으로 적는다
            x = pxs[ch]
            o.append(f'<path d="M {x-7:.1f} {PCY-16} l 5 7 l -5 7 l 5 7" fill="none" '
                     f'stroke="{NO}" stroke-width="1.6" stroke-opacity=".9"/>')
            o.append(f'<path d="M {x+7:.1f} {PCY-16} l -5 7 l 5 7 l -5 7" fill="none" '
                     f'stroke="{NO}" stroke-width="1.6" stroke-opacity=".9"/>')
            o.append(t(x, PCY + 30, "못 잼", 10.5, NO, anc="middle", op=.9))
            continue
        o.append(t(pxs[ch], PCY - tilt * 7 - max(1.6, PH * g) / 2 - 6,
                   f"{g:.2f}", 10.5, HI, anc="middle", op=.92))
    _pk = max((c for c, _ in CHS if pain(vec, per, c)[0] is not None),
              key=lambda c: pain(vec, per, c)[0])
    o.append(t(ppx1 + 18, PCY - 2, f"가장 갈린 장 — {_pk}", 11.5, HI, bold=True))
    o.append(t(ppx1 + 18, PCY + 14, "위로 솟으면 다가,", 10.5, INK, op=.45))
    o.append(t(ppx1 + 18, PCY + 27, "아래로 처지면 상대가 가져갔다", 10.5, INK, op=.45))

    # ══ 판 하나 — 인물 셋
    TOP, BOT = 312, 516   # 고통 칸에 자리를 내주며 64 내렸다 (아래는 전부 BOT 기준)
    px0, px1 = LX + 54, W - LX - 232
    mx = max(per[(c, w)] for c, _ in CHS for w, _ in CAST)
    step = 4 if mx <= 12 else 5
    xs = {c: px0 + (px1 - px0) * i / (len(CHS) - 1) for i, (c, _) in enumerate(CHS)}
    yo = lambda v: BOT - (BOT - TOP) * v / (mx + 1)

    for g in range(0, mx + 2, step):
        y = yo(g)
        o.append(f'<line x1="{px0-16}" y1="{y:.1f}" x2="{px1+16}" y2="{y:.1f}" '
                 f'stroke="{GRID}" stroke-width="1"/>')
        o.append(t(px0 - 24, y + 4, str(g), 11.5, INK, anc="end", op=.45))
    # 2026-12-15 — 여기가 ("5", "10") 으로 **박혀** 있었다. 10장 다가 입을 열자
    #   (사랑받을·죄책을·죄책이 = 3) 그림이 제 표를 반박했다 — 아래 낱말표엔 3 이 적히는데
    #   띠는 「셋 다 입을 닫는다」였다. 자가 자료를 보게 고친다. 띠는 **셋이 다 0 인 장에만** 선다.
    for c in [c for c, _ in CHS if all(per[(c, w)] == 0 for w, _ in CAST)]:
        o.append(f'<rect x="{xs[c]-24:.1f}" y="{TOP-20}" width="48" height="{BOT-TOP+20}" '
                 f'fill="{HI}" fill-opacity=".11"/>')
        o.append(t(xs[c], TOP - 28, "셋 다 입을 닫는다", 12, HI, anc="middle", bold=True))
        # 0 과 「못 잼」은 다르다 — 위 고통 칸에서 끊어 그린 까닭이 여기다.

    for who, col in CAST:
        seg, pts = [], []
        for c, _ in CHS:
            v = per[(c, who)]
            if v:
                pts.append(f"{xs[c]:.1f},{yo(v):.1f}")
            else:
                if len(pts) > 1: seg.append(pts)
                pts = []
        if len(pts) > 1: seg.append(pts)
        for sp in seg:
            o.append(f'<polyline points="{" ".join(sp)}" fill="none" stroke="{col}" '
                     f'stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round"/>')
        for c, _ in CHS:
            v = per[(c, who)]
            if v:
                o.append(f'<circle cx="{xs[c]:.1f}" cy="{yo(v):.1f}" r="4.6" fill="{col}"/>')
    # 선 끝에 직접 이름을 붙인다 (범례를 없앤다)
    # ⚠️ 2026-12-03 — 손으로 박아 둔 밀기 값 셋이 수가 움직이자 겹쳤다(9장 다 6 · 세다 5).
    #    끝점을 모아 최소 간격만큼 벌린다 — 다음에 수가 또 움직여도 안 겹친다.
    ends = []
    for who, col in CAST:
        pts = [c for c, _ in CHS if per[(c, who)]]
        if not pts:
            continue
        ends.append([yo(per[(pts[-1], who)]), xs[pts[-1]], who, col,
                     sum(per[(c, who)] for c, _ in CHS)])
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 21)
    # 2026-12-15 — 합계를 끝점에 붙여 놨더니 **10장 값으로 읽혔다**(「다 61」 옆 실값은 3).
    #   끝점엔 이름만 두고 합계는 범례로 뗀다.
    for ey, ex, who, col, tot in ends:
        o.append(t(ex + 15, ey + 5, who, 15, col, bold=True))
    o.append(t(px0 - 24, TOP - 30, "감정", 12, INK, anc="end", op=.5))
    o.append(t(px0 - 24, TOP - 16, "낱말 수", 12, INK, anc="end", op=.5))
    o.append(t(px0 + 8, TOP + 16,
               "열 장 합계 " + " · ".join(f"{w} {sum(per[(c, w)] for c, _ in CHS)}"
                                      for w, _c in CAST),
               11.5, INK, op=.45))

    # 꼭대기에만 낱말을 단다
    for who, col in CAST:
        peak = max((c for c, _ in CHS), key=lambda c: per[(c, who)])
        lst = ev.get((peak, who))
        if not lst: continue
        lab = " · ".join(w for w, _n in lst[:3])
        o.append(t(xs[peak], yo(per[(peak, who)]) - 16, lab, 11.5, col, anc="middle", op=.95))
    v8 = per[("8", "다")]
    if v8:
        o.append(f'<circle cx="{xs["8"]:.1f}" cy="{yo(v8):.1f}" r="10" fill="none" '
                 f'stroke="{DA}" stroke-width="1.6" stroke-opacity=".85"/>')
        o.append(t(xs["8"], yo(v8) - 24, "오늘 몸을 돌려준 자리", 11, DA, anc="middle", op=.9))
    # 감정.html(12축)은 열 장 전부에 Prior·Posterior·Gap 이 있다. 갈리는 것은
    # 있다/없다가 아니라 Prior 를 언제 걸었나다 — 5~9장은 원고를 읽은 뒤에 걸었다.
    x5, x9 = xs["5"], xs["9"]
    o.append(f'<path d="M {x5:.1f} {BOT+44} L {x5:.1f} {BOT+52} L {x9:.1f} {BOT+52} '
             f'L {x9:.1f} {BOT+44}" fill="none" stroke="{NO}" stroke-width="1" stroke-opacity=".45"/>')
    o.append(t((x5 + x9) / 2, BOT + 70,
               "Prior 를 원고 읽은 뒤에 건 다섯 — 빚이 작게 나와도 정합의 증거가 아니다",
               11.5, NO, anc="middle", op=.8))
    o.append(t((x5 + x9) / 2, BOT + 88,
               "1·2·3·4·10 장은 원고보다 먼저 걸었다(반증 가능). "
               "자 = 감정.html 12축 2026-08-22 · /sbc 6축은 3·4장 둘만 돌았다",
               11, INK, anc="middle", op=.42))

    for c, name in CHS:
        o.append(t(xs[c], BOT + 26, name, 13, INK, anc="middle", op=.72))

    # ══ 판 둘 — 장 × 감정 격자
    # 🚨 2026-12-15 — 여기 있던 막대는 **열 장을 합친 것**이라 「어느 장을 고칠까」에 답을 못 했다.
    #    눈이 가장 먼저 닿는 칸(가장 큰 막대)이 장을 안 가리키는 수였다. 장을 되돌려 준다.
    #    ⚠️ 빈 칸은 「안 쟀다」가 아니라 **쟀는데 0** 이다 — 이 격자는 열 장 × 묶음 열다섯을 다 돈다.
    CY = BOT + 124
    o.append(t(LX, CY, "어느 장에서 무슨 감정이 섰나 — 장마다 1위에 금테를 둘렀다", 18, INK, bold=True))
    o.append(t(LX, CY + 22,
               "빈 칸은 「안 쟀다」가 아니라 쟀는데 0 이다. 칸 색 = 그 칸을 가장 많이 말한 입, "
               "짙기 = 낱말 수.", 12.5, INK, op=.5))
    dead = [n for n, _s, _x in CLUSTERS
            if not any(prof.get((w, n), 0) for w, _ in CAST)]
    GL, RNOTE = LX + 104, 264
    GW = W - LX - RNOTE - GL
    gw, rowh, gtop = GW / len(CHS), 23, CY + 64
    cell = {(c, k): sum(vec[(c, w)][k] for w, _ in CAST)
            for c, _ in CHS for k in range(len(CLUSTERS))}
    cmx = max(list(cell.values()) + [1])
    top1 = {}
    for c, _ in CHS:
        k = max(range(len(CLUSTERS)), key=lambda j: cell[(c, j)])
        top1[c] = k if cell[(c, k)] else None
    for i, (c, name) in enumerate(CHS):
        o.append(t(GL + gw * (i + .5), gtop - 10, name, 12, INK, anc="middle", op=.72))
    for k, (name, _sd, _nt) in enumerate(CLUSTERS):
        y = gtop + rowh * k
        empty = not any(cell[(c, k)] for c, _ in CHS)
        o.append(t(GL - 12, y + rowh * .7, name, 12, INK, anc="end",
                   op=.26 if empty else .82))
        for i, (c, _) in enumerate(CHS):
            v = cell[(c, k)]
            if not v:
                continue
            x = GL + gw * i
            col = max(CAST, key=lambda wc: vec[(c, wc[0])][k])[1]
            o.append(f'<rect x="{x+2:.1f}" y="{y+2:.1f}" width="{gw-4:.1f}" '
                     f'height="{rowh-4}" rx="3" fill="{col}" '
                     f'fill-opacity="{.16 + .62 * v / cmx:.3f}"/>')
            if top1[c] == k:
                o.append(f'<rect x="{x+2:.1f}" y="{y+2:.1f}" width="{gw-4:.1f}" '
                         f'height="{rowh-4}" rx="3" fill="none" stroke="{HI}" '
                         f'stroke-width="1.8"/>')
            o.append(t(x + gw / 2, y + rowh * .72, str(v), 12, INK,
                       anc="middle", bold=True, op=.95))
    gbot = gtop + rowh * len(CLUSTERS)
    o.append(f'<line x1="{GL}" y1="{gbot+4}" x2="{GL+GW:.1f}" y2="{gbot+4}" '
             f'stroke="{GRID}" stroke-width="1.5"/>')
    o.append(t(GL - 12, gbot + 26, "이 장의 1위", 12, HI, anc="end", bold=True))
    for i, (c, _) in enumerate(CHS):
        k = top1[c]
        o.append(t(GL + gw * (i + .5), gbot + 26,
                   CLUSTERS[k][0] if k is not None else "입을 안 뗐다",
                   12, HI if k is not None else INK, anc="middle", bold=True,
                   op=.95 if k is not None else .4))
    # 2026-12-15 — 격자를 세우자마자 1위가 거의 한 칸으로 몰렸다. 그게 이 판의 소득이라
    #   손으로 적지 않고 **세어서** 적는다. 몰린 칸이 바뀌면 문장도 같이 바뀐다.
    spoke = [c for c, _ in CHS if top1[c] is not None]
    if spoke:
        hot = max({top1[c] for c in spoke},
                  key=lambda k: sum(top1[c] == k for c in spoke))
        same = sum(top1[c] == hot for c in spoke)
        o.append(t(GL - 12, gbot + 50,
                   f"입을 뗀 {len(spoke)}장 중 {same}장의 1위가 같다 — "
                   f"「{CLUSTERS[hot][0]}」. 장이 바뀌어도 맨 위는 거의 안 바뀐다.",
                   13, NO if same * 2 > len(spoke) else INK, op=.9))
    base = gbot + 74
    rx2 = GL + GW + 22
    old0502 = [n for n, _s2, note in CLUSTERS if note.startswith("05-02")]
    gone  = [n for n in old0502 if not any(prof.get((w, n), 0) for w, _c in CAST)]
    moved = [n for n in old0502 if prof.get(("세다", n), 0) > prof.get(("세", n), 0)]
    says = []
    if moved:
        says.append(("세의 것이 세다로 갔다 — " + " · ".join(moved), NO))
    if gone:
        says.append(("05-02 에 세가 쥐었는데 지금 셋 다 0 — " + " · ".join(gone), NO))
    says.append(("한 줄이 통째로 0 인 묶음 " + str(len(dead)) + " — " + " · ".join(dead), INK))
    says.append(("05-02 도 0 이라 구멍이 아니라 경계다.", INK))
    for k, (txt, col) in enumerate(says):
        for j, piece in enumerate(wrap(txt, 22)):
            o.append(t(rx2, CY + 64 + k * 56 + j * 18, piece, 12, col,
                       op=.9 if col != INK else .5))

    # ══ 판 셋 — 낱말
    EY = base + 76
    o.append(t(LX, EY, "무슨 낱말이 이 수를 만들었나 — 원고에서 그대로 뽑았다", 18, INK, bold=True))
    o.append(t(LX, EY + 22, "× 는 같은 장에서 거듭 나온 횟수. 아래 낱말 말고 센 것은 없다.", 12.5, INK, op=.5))
    colw = (W - 2 * LX) / 2
    rows = []
    for name, ch, rs in blocks:
        rows.append(("H", name, bool(rs), None, None))
        for who, col in rs:
            lst = ev[(ch, who)]
            txt = " · ".join(f"{w}{chr(215)+str(c) if c > 1 else ''}" for w, c in lst[:9])
            rows.append(("R", who, col, txt, per[(ch, who)]))
    for i, r in enumerate(rows):
        cc, k = (0, i) if i < colrows else (1, i - colrows)
        x, y = LX + cc * colw, EY + 58 + k * 22
        if r[0] == "H":
            o.append(t(x, y, r[1], 13.5, HI, bold=True))
            if not r[2]:
                o.append(t(x + 72, y, "대사 없음 — 이 장의 감정은 임자가 안 적힌 1인칭 문장에 있다",
                           12, INK, op=.42))
        else:
            o.append(t(x + 20, y, r[1], 12.5, r[2], bold=True))
            o.append(t(x + 72, y, r[3], 12.5, INK, op=.82))
            o.append(t(x + colw - 30, y, str(r[4]), 12.5, r[2], anc="end", bold=True))

    H = EY + 58 + colrows * 22 + 86
    seeds = " · ".join(n for n, _s, _x in CLUSTERS)
    o.append(t(LX, H - 52, "씨앗은 손으로 지었다 — " + seeds +
               "   |   오탐 교정: 「화가 」 「화를 」 14건이 전부 대화·최적화·실화·변화였다. "
               "12-01 「고요」가 어미 「~고요」를 집어 103건 중 참이 0이었다. "
               "12-03 「수치」=數値 4 · 「경계」=境界 3 · 「감사」=監査 2 · 고장난·말장난 2 · 위안도 1 · 인용 줄 2 를 걷었다.",
               11, INK, op=.42))
    o.append(t(W - LX, H - 26,
               f"자 = chapters/ 전수 · 10 cluster(gcb #9 2026-05-02) · "
               f"생성기 scripts/09_rotor_stator.py · {DREW}", 11, INK, anc="end", op=.38))
    o.append("</svg>")
    head = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="Apple SD Gothic Neo, Noto Sans CJK KR, Noto Sans KR, '
            f'Helvetica Neue, Helvetica, Arial, sans-serif">',
            f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    return "\n".join(head + o)


if __name__ == "__main__":
    per, prof, ev, vec, _body = measure()
    # 지문은 판에 안 그린다(그 단은 ②다). 그래도 수는 늘 보여야 하므로 문턱 **앞**에 찍는다 —
    # 안 그리는 날에도 5·10장이 몇인지 알 수 있어야 한다.
    print("지문 " + " · ".join(f"{c}장 {per[(c, '지문')]}" for c, _ in CHS
                               if per[(c, "지문")]))
    new = signature(per, prof)
    old = None
    if os.path.exists(LEDGER):
        old = [l for l in N(open(LEDGER, encoding="utf-8").read()).splitlines()
               if l and not l.startswith("#")]
    drawn = os.path.exists(PUB_PNG) and os.path.exists(OUT_SVG)
    if old == new and drawn and not os.environ.get("FORCE"):
        # 날짜가 바닥글에 찍히므로, 다시 그리면 뜻이 안 바뀌어도 바이트가 바뀐다.
        # 그래서 「안 그리는 것」이 곧 「안 미는 것」이다.
        print("감정 변화 없음 — 다시 안 그린다")
        print("REASON=")
        raise SystemExit(0)
    why = story(old, new)
    if why == "변화 없음":
        why = "손으로 돌렸다 — 감정은 그대로다"
    open(OUT_SVG, "w", encoding="utf-8").write(build(per, prof, ev, vec, why))
    subprocess.run(["rsvg-convert", "-w", str(W), OUT_SVG, "-o", PUB_PNG], check=True)
    open(LEDGER, "w", encoding="utf-8").write(
        "# 로터·스테이터 감정 장부 — 생성기가 쓴다. 손으로 고치지 마라.\n"
        "# 이 넷이 그대로면 다시 안 그린다(09_rotor_stator.py signature).\n"
        f"# {DREW} — {why}\n" + "\n".join(new) + "\n")
    print(f"REASON={why}")
    print(f"PNG {PUB_PNG} ({os.path.getsize(PUB_PNG)/1024:.0f} kB)")
    print("장   " + "".join(f"{w:>6s}" for w, _ in CAST))
    for ch, name in CHS:
        print(f"{ch:3s} " + "".join(f"{per[(ch,w)]:6d}" for w, _ in CAST))
