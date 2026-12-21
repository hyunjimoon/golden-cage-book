#!/usr/bin/env python3
"""고치실천 모음 — docs/essays/ 를 부록 3(한글같은 삶소설) 머리에 한 눈으로 편다.

왜 생성기인가: 천은 늘고 깔리는 자리는 바뀐다. 손으로 적은 표는 쓴 날에만 참이다.
읽는 것 셋 — docs/essays/*.md(천) · chapters/ch*.md(깔린 자리) · 천 머리의 선언.
쓰는 것 하나 — appendices/app3_craft_of_startup_novel.md 의 고치실천 블록.

⚠️ 「올·조각」은 2026-12-03 이 파일이 지어 쓴 별명이고 **은퇴했다**. 살의 단위는
   고치·실·천 셋뿐이다(#166 12.04). 되살리지 마라.

쓰기: python3 scripts/gen_patchwork.py
"""
import glob, os, re, sys, io, urllib.parse

# 🔂 **낱말 울타리 — 두 말이 다른 것을 가리킨다(2026-12-20 자장 룰링).**
#   **천** = 이 글이 **무엇이냐.** 고치 ➔ 실 ➔ 천, 세 걸음은 다 수로 잰다(990 ➔ 2074 ➔ 26).
#            부록 이름·첫 그림·`patchwork_spine` 이 이 말을 쥔다. 규칙은 안 준다.
#   **살** = 이 글이 **어떻게 붙느냐.** 허브 구멍 하나에 살 하나 · 양쪽에 걸려야 당겨진다 ·
#            느슨한 살 하나가 진원을 깬다. 규칙은 전부 이쪽이다.
#   🚫 서로의 자리를 넘지 마라 — 넘으면 한 글이 두 이름으로 세어지고, 그때부터 수가 갈린다.
#      (12-20 에 비유 셋을 재어 바퀴를 골랐다. 고른 자취는 pair_of 머리에 있다.)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "appendices", "app3_craft_of_startup_novel.md")
BASE = "https://hyunjimoon.github.io/golden-cage-book/interactive/reader.html?file="
OPEN, CLOSE = "<!-- 고치실천:시작 -->", "<!-- 고치실천:끝 -->"

# 고치·실 두 수는 **이 저장소 밖**(이슈)에서 센 것이라 여기서 못 센다. 그래서 잰 날을 같이 박는다.
#   늙으면 #155 에서 다시 세어 이 두 줄만 고친다. 천 한 줄은 아래 build() 가 매번 직접 센다.
# ⚠️ 2026-12-11 — 실이 462 에서 2074 로 **4.5배** 뛴 것은 글이 는 게 아니다.
#   12-03 판은 고치에 「200자 이상」 바닥을 두고 셌는데 그 바닥은 임자가 고른 수라 뺐다.
#   그래서 **실이 고치보다 많다** — 고치 하나에서 실이 여러 올 나오기 때문이고, 이게 참이다.
COCOON, YARN, ASOF = 990, 2074, "2026-12-11"
C155 = "https://github.com/hyunjimoon/golden-cage-book/issues/155#issuecomment-7371803432"

CH = {"ch1_mirror_cage": "1 거울", "ch2_telescope_cage": "2 망원경",
      "ch3_glass_cage": "3 색유리", "ch4_clock_cage": "4 시계",
      "ch5_mirror_nest": "5 101₂호", "ch6_butterfly_nest": "6 나비",
      "ch7_tulip_nest": "7 튤립구근", "ch8_mist_nest": "8 안개",
      "ch9_raven_nest": "9 까마귀", "ch10_mirror_close": "10 101₃호",
      # 2026-12-20 — 에필로그를 **자리**로 들인다. 부록4 는 세고 여기는 안 세어, 같은 것을
      #   경계만 달리 센 두 자가 됐다(차이가 꼭 하나였다 — 글 56). 넓은 쪽으로 맞춘다.
      #   ⚠️ 자리이지 **장이 아니다** — 아래 CHAP 과 pair_of 가 그 선을 지킨다.
      "ch10_epilogue": "에필로그"}
ORDER = list(CH)                 # 자리 열하나 (그리는 차례)
CHAP = ORDER[:10]                # 장 열 (「n/10 장」을 세는 자리 · declared() 의 색인)
# 사이드바 점과 **같은 색**이어야 한 색이 한 장을 가리킨다. reader.html 의 CH_COLORS 를 베낀다.
#   ⚠️ 베낀 값이라 저쪽이 바뀌면 여기가 갈린다 — 색을 고칠 일이 생기면 두 곳을 같이 본다.
DOT = {"ch1_mirror_cage": "#6A86FF", "ch6_butterfly_nest": "#6A86FF",
       "ch2_telescope_cage": "#A882E8", "ch7_tulip_nest": "#A882E8",
       "ch3_glass_cage": "#FF6F63", "ch8_mist_nest": "#FF6F63",
       "ch4_clock_cage": "#3FB45C", "ch9_raven_nest": "#3FB45C",
       "ch5_mirror_nest": "#B9C2CE", "ch10_mirror_close": "#B9C2CE",
       "ch10_epilogue": "#B9C2CE"}   # 에필로그는 10장 색을 물려받는다 — 그 방의 꼬리다


def _frag(txt, i):
    """닻이 올라탄 줄에서 **닻에 가장 가까운 구절**을 뗀다.

    2026-12-15 — 그전까지 `re.findall` 로 번호만 긁고 **자리를 버렸다.** 그래서 천의
    상(像)이 「장」이었고, 세 층 지도의 선(`rd="파일｜문장조각"`)과 종류가 달랐다.
    막은 것은 자료가 아니라 이 자였다 — 실측하니 닻 전부가 제 구절을 그 장에서 유일하게 쥔다.
    🚫 줄**번호**는 안 쓴다 — 원고가 한 줄만 움직여도 썩는다. 구절은 따라온다.
    """
    ls = txt.rfind("\n", 0, i) + 1
    t = re.sub(r"<sup>.*$", "", txt[ls:i])
    # 2026-12-20 — 꾸밈표를 뗀다. 이 구절이 이제 `?q=` 의 **닻**이고, reader 는 렌더된 글자
    #   마디에서 찾는다 — `**` 가 섞이면 못 찾아 장 맨 위에 선다(깨지진 않지만 안 뛴다).
    t = re.sub(r"[*_`]", "", t).rstrip()
    return t[-26:].strip()


def laid():
    """깔린 자리 = 공개면 본문이 실제로 가리키는 곳. 글이 선언한 자리가 아니다.

    돌려주는 것 둘 — 장(어느 방) 과 **구절**(그 방 어느 줄). 구절이 상을 줄로 내린다.
    """
    out, rdx = {}, {}
    for p in glob.glob(os.path.join(ROOT, "chapters", "ch*.md")):
        ch = os.path.basename(p)[:-3]
        if ch not in CH:
            continue
        s = io.open(p, encoding="utf-8").read()
        for m in re.finditer(r"docs/essays/(\d+)_", s):
            out.setdefault(m.group(1), set()).add(ch)
            # 줄번호도 같이 쥔다 (2026-12-20 자장 룰링 — 「정확한 대사의 line number 링크 희망」).
            #   🔗 닻은 **구절과 줄번호 둘 다**로 건다: `?q=구절#L줄`. reader 가 q 로 구절을 찾아
            #   뛰고 해시를 그 자리로 다시 쓰며, 못 찾으면 #L 이 받는다. 원고가 움직이면 q 가 따라가고,
            #   q 가 어긋나면 L 이 그 순간의 자리를 가리킨다 — 둘 중 하나는 늘 선다.
            ln = s.count("\n", 0, m.start()) + 1
            rdx.setdefault(m.group(1), set()).add((ch, _frag(s, m.start()), ln))
    return out, rdx


def layer_of(seats):
    """실 = 한 자리 · 천 = 두 자리 이상. **새 단위가 아니라 고치를 장으로 묶은 것**이다."""
    return "천" if len(seats) > 1 else "실"


def pair_of(seats):
    """살이 어느 두 칸을 잇나. 자전거 바퀴로 적는다(2026-12-20 자장 룰링).

    🔂 비유 셋을 같은 자로 재어 고른 자리다 — 사다리 0칸 · 사철제본 1칸 · 바퀴 2칸.
      재는 칸은 「예쁜가」가 아니라 **「자에 칸을 하나 더 주나」**였다(#166).
      바퀴만 **중심(허브=101)**이 있고, 다이나모는 **글 55 가 이미 쓰던 말**이다.

    테에 열 장이 서고 **1부(1\u223c5)와 2부(6\u223c10)가 허브를 사이에 두고 마주 본다.**
    살(글 한 편)이 **양쪽에 다 걸려야** 당겨진다. 거울짝 p↔p+5 는 그중 **허브를 곧장
    지나는 지름**이지 걸림의 정의가 아니다 — 그걸 정의로 쓰던 것이 12-20 까지의 자였고,
    그래서 3·5·7 에 걸려 **이미 양쪽을 짚은** 글(65)이 「한쪽만 걸린 글」로 섰다.
    """
    ns = _chap_ns(seats)
    if is_pair(seats):
        return "**%d↔%d**" % tuple(ns)
    if is_cloth(seats):
        a = " · ".join(str(n) for n in ns if n <= 5)
        b = " · ".join(str(n) for n in ns if n > 5)
        return "**1부 %s ↔ 2부 %s**" % (a, b)
    if len(seats) > len(ns):            # 에필로그가 섞였다 — 장이 아니라 자리다
        return "에필로그에 걸린다"
    if not ns:
        return "—"
    return ("1부에만" if ns[-1] <= 5 else "2부에만") + (" 여럿" if len(ns) > 1 else "")


def _chap_ns(seats):
    return sorted(int(c[2:].split("_")[0]) for c in seats if c in CHAP)


def is_pair(seats):
    """짝에 떨어지나 — **판정은 수로 한다.** 2026-12-20 까지 이 판정을 글자(`✅`)로 했고,
    그래서 표의 꾸밈을 고치면 셈이 같이 깨졌다. 자장 룰링(상징 열넷 밖 이모지 금지)으로
    ✅·✗ 를 걷으면서 판정을 글자에서 떼어 냈다 — 꾸밈과 셈은 같은 자리에 두지 않는다."""
    ns = _chap_ns(seats)
    return len(ns) == 2 and ns[1] - ns[0] == 5 and len(seats) == 2


def is_cloth(seats):
    """당겨졌나 — **양쪽에 다 걸렸나.** 1부(1\u223c5)에 하나, 2부(6\u223c10)에 하나.

    is_pair 는 이 중 가장 짧게 오간 꼴(p↔p+5)이고, 천의 **정의가 아니라 한 꼴**이다.
    """
    ns = _chap_ns(seats)
    return any(n <= 5 for n in ns) and any(n > 5 for n in ns)


def declared():
    """선언한 자리 = 천이 **제 머리에** 적은 장. 원고가 가리키는 곳과 다를 수 있고,
    그 어긋남이 곧 작업지시다 — laid() 와 짝이지 대체가 아니다.

    ⚠️ 이 둘을 한 수로 합치지 마라(2026-12-11). 합치면 「글이 그렇다고 했다」가
       「원고가 그렇다」로 올라선다. 받침 수를 세는 자는 laid() 하나뿐이다.
    """
    out = {}
    for p in glob.glob(os.path.join(ROOT, "docs", "essays", "*.md")):
        nm = os.path.basename(p).split("_")[0]
        s = io.open(p, encoding="utf-8").read()
        # 「N부 걸이」는 12-20 하루만 쓴 꼴이다 — 글 머리를 빚 꼴로 되돌리면서 걷었다.
        #   **읽는 것만 남긴다.** 자를 꼴마다 늘리진 않되, 읽던 꼴을 끊지도 않는다 —
        #   끊으면 그 꼴로 적힌 글의 선언이 조용히 0 이 된다(12-20 에 그 일을 두 번 겪었다).
        for m in re.finditer(r"\*\*(?:빚 쓴 자리|빚 갚으러 가는 자리|[12]부 걸이)\s*→\s*(\d{1,2})장\*\*", s):
            c = CHAP[int(m.group(1)) - 1]
            out.setdefault(nm, set()).add(c)
        # 2026-12-20 — **옛 꼴도 읽는다.** 위 한 꼴만 읽던 자가 「선언 0」을 내서, 제 자리를
        #   적어 둔 일곱 편(37·38·40·43·44·48·51)이 표에서 **빈 줄**로 섰다. 적힌 것을 못 읽고
        #   「아직 못 찾았다」로 보인 것이라, 거짓 0 이 아니라 **거짓 빈칸**이었다.
        #   꼴: `만나는 자리 — **1 거울 · 6 나비**` — 번호만 집는다(상징 이름은 은퇴한 것이 섞인다:
        #   「3 스테인굴레스」는 지금 「3 색유리」다. 이름으로 맞추면 그 줄이 조용히 떨어진다).
        # `걸린 자리 — **3 · 5 · 7 · 10장**` — 여럿을 한 줄로 적은 꼴(가로지르는 글).
        for ln in re.findall(r"걸린 자리 — \*\*(.+?)\*\*", s):
            for d in re.findall(r"\d{1,2}", ln):
                if 1 <= int(d) <= 10:
                    out.setdefault(nm, set()).add(CHAP[int(d) - 1])
            if "에필로그" in ln:      # 자리지 장이 아니다 — 짝 셈에선 빠지고 선언에는 선다
                out.setdefault(nm, set()).add("ch10_epilogue")
        for ln in re.findall(r"만나는 자리 —(.+)", s):
            for d in re.findall(r"\*\*\s*(\d{1,2})\s", ln):
                if 1 <= int(d) <= 10:
                    out.setdefault(nm, set()).add(CHAP[int(d) - 1])
    return out


# 2026-12-15 — 감정 이름의 정본은 emotion_vocab(뿌리 = 09_rotor_stator.CLUSTERS)이다.
#   천에 감정을 다는 까닭 — 감정 판은 「4장이 죄책이 모자라다」를 내는데, 천은 장만 알아
#   그 말을 못 받았다. 이름이 한 벌이 되면 빈손 천이 「어느 장 어느 감정을 받칠까」로 선다.
#   ⚠️ 찾기에 쓰고 판정에 쓰지 마라 — 씨앗이 대사용이라 논설문에는 약하다(아래 꼬리말).
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from emotion_vocab import score as _emo_score
except Exception:
    _emo_score = lambda _t: {}


def _emo(path, k=2):
    """그 글이 가장 세게 든 감정 둘. 비면 빈 글자 — 0 은 「감정이 없다」가 아니다."""
    try:
        got = _emo_score(io.open(path, encoding="utf-8").read())
    except Exception:
        return ""
    top = sorted(got.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
    return " · ".join(f"{n} {c}" for n, c in top)


def twist():
    """비틂 = 글이 제 머리에 적은 **「갚는 꼴」** 한 줄. 짝이 어떻게 뒤집히는지를 그 글이 진다.

    2026-12-20 — 부록4 「천」이 쥐던 **단 하나의 고유 칸**이다. 나머지 칸은 이 표와 겹쳤다.
      그래서 부록4 를 지우지 않고 이 칸만 들려 보냈다(🗂️ 합칠 땐 접는다).
      🚫 이 칸으로 받침을 세지 마라 — 받침은 laid() 하나만 센다. 이건 **글의 선언**이다.
    """
    out = {}
    for p in glob.glob(os.path.join(ROOT, "docs", "essays", "*.md")):
        nm = os.path.basename(p).split("_")[0]
        # 🔂 두 꼴을 다 읽는다 — 12-20 까지 「갚는 꼴」만 읽어서 「비틂 한 글자」로 적은
        #    글(65)의 비틂이 **빈칸으로 보였다**. 안 적은 것이 아니라 못 읽은 것이다.
        m = re.search(r"\*\*(?:갚는 꼴|비틂 한 글자)\*\*\s*—\s*(.+)",
                      io.open(p, encoding="utf-8").read())
        if m:
            out[nm] = re.sub(r"[*`]", "", m.group(1)).strip()
    return out


def patches():
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, "docs", "essays", "*.md")),
                    key=lambda x: int(os.path.basename(x).split("_")[0])):
        slug = os.path.basename(p)[:-3]
        n = slug.split("_")[0]
        title = io.open(p, encoding="utf-8").read().split("\n", 1)[0].lstrip("# ").strip()
        rows.append((n, slug, title, _emo(p)))
    return rows


def figure(L, D, rows):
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

    full = sum(1 for n, _s, _t, _e in rows if n in L)
    seats = sum(len(v) for v in L.values())
    STEP = [("고치", COCOON, "편", "쓴 글이 쌓인다"),
            ("실", YARN, "", "고치를 토막으로 가른다"),
            ("천", len(rows), "편", "실을 글로 짠다"),
            ("받침", full, "편", "천이 본문을 받친다")]
    MX = max(s[1] for s in STEP)   # ⚠️ 고치가 아니라 **가장 큰 수**로 잰다 —
    #   실이 고치보다 많아서(2074 > 990) 고치 기준으로 재면 띠가 2.1배 밖으로 나간다.
    o = []
    o.append(tx(LX, 50, "고치 → 실 → 천, 그리고 척추에 닿은 자리", 30, INK, bold=True))
    # ⚠️ 「990편 가운데 10편」이라 적지 마라 — 그 10 은 고치가 아니라 **천**이라 부분집합이 아니다.
    #   한 천은 여러 고치의 실로 짠다. 단위가 갈리는 자리마다 「가운데」를 쓰면 거짓이 된다.
    o.append(tx(LX, 82, f"고치 {COCOON}편이 실 {YARN} 로 갈리고, 그 실로 짠 천 {len(rows)}편 가운데 "
                        f"{full}편이 원고를 받친다 — 닿은 자리는 {seats}곳이다.", 16.5, INK, op=.8))

    # ══ 띠 — 너비가 수에 그대로 비례한다(눈에 띄게 최소 5px).
    #   깔때기가 아니다: 고치→실에서 **늘고** 실→천에서 줄어든다. 고치 하나가 실 여럿을 낸다.
    BW, AY, BX = 520, 132, LX + 86
    o.append(tx(LX, AY, "① 네 걸음 — 띠의 길이가 곧 편수다", 19, INK, bold=True))
    for i, (nm, n, unit, does) in enumerate(STEP):
        y = AY + 36 + i * 52
        w = max(5.0, n / MX * BW)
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
    # 2026-12-20 — 옛 꼴은 **장마다 한 줄**이라 글 한 편이 제 짝의 두 줄에 **두 번** 찍혔다.
    #   점 55 개 중 26 개가 같은 수의 복사였다(47%). 바퀴로 보면 까닭이 분명하다 —
    #   글 한 편은 **살 하나**이고 허브를 지나 양끝에 닿는데, 장별로 세면 그 살이 **반으로 잘린다**.
    #   그래서 짝마다 한 줄로 세고 글은 **한 번만** 찍는다. 줄은 같은 x 에서 시작해
    #   길이가 곧 편수다(⚠️ 굵기로 값을 적지 않는다 — 공통 눈금 위 길이로만).
    o.append(tx(LX, BY, "② 살 스물여섯 — 어느 글이 어느 짝을 잇나", 19, INK, bold=True))
    counts = {c: sum(1 for v in L.values() if c in v) for c in ORDER}
    o.append(tx(LX, BY + 23, "살 하나 = 글 한 편. 왼끝은 1부(갇힌 자리), 오른끝은 2부(마주 앉는 자리)이고 "
                "가운데 허브 101 을 지난다. 점 옆 수 = 글 번호 · 줄 길이 = 그 짝을 받친 편수.",
                13.5, INK, op=.55))
    SX = 430
    bands = []
    for q in range(5):
        lo, hi = ORDER[q], ORDER[q + 5]
        bands.append((lo, hi, sorted((n for n, v in L.items() if lo in v and hi in v), key=int)))
    bands.append((ORDER[10], None, sorted((n for n, v in L.items() if ORDER[10] in v), key=int)))
    least = min(len(g) for _l, _h, g in bands[:5])
    for q, (lo, hi, got) in enumerate(bands):
        y = BY + 58 + q * 36
        name = CH[lo] if hi is None else f"{CH[lo]} ↔ {CH[hi]}"
        o.append(tx(LX, y + 5, name, 16.5, DOT[lo], bold=True))
        for kk, n in enumerate(got):
            cx = SX + kk * 74
            o.append(f'<circle cx="{cx}" cy="{y}" r="7" fill="{DOT[lo]}"/>')
            o.append(tx(cx + 13, y + 5, n, 14.5, INK, op=.8))
        o.append(tx(SX + 7 * 74 + 56, y + 5, f"{len(got)}편", 14, DOT[lo], op=.9))
        if hi is not None and len(got) == least:
            o.append(tx(SX + 7 * 74 + 122, y + 5, "가장 얇다", 13.5, HI, op=.8))
    extra = []
    for n in sorted(L, key=int):
        ns = _chap_ns(L[n])
        base = next((q for q in range(1, 6) if q in ns and q + 5 in ns), None)
        if base is None:
            continue
        ext = [c for c in ORDER if c in L[n] and c not in (ORDER[base - 1], ORDER[base + 4])]
        if ext:
            extra.append(f"{n}→" + "·".join(CH[c] for c in ext))
    LY = BY + 58 + 6 * 36 + 18
    if extra:
        o.append(tx(LX, LY, "짝 밖으로 더 닿은 자리 — " + " · ".join(extra), 13.5, DIM))
        LY += 30
    todo = sorted((n for n, _s, _t, _e in rows if n not in L), key=int)
    o.append(tx(LX, LY, f"아직 자리를 못 찾은 {len(todo)}편 — 품질로 떨어진 것은 하나도 없다",
                14.5, DIM))
    o.append(tx(LX, LY + 24, "  ".join(todo), 15, DIM, op=.85))
    mis = (len([k for k in L if k not in D]) + len([k for k in D if k not in L])
           + len([k for k in L if k in D and L[k] != D[k]]))
    o.append(tx(LX, LY + 52, f"원고가 가리키는 자리와 글이 선언한 자리가 {mis}편에서 어긋난다 "
                             f"— 받침은 원고 쪽만 센다", 14.5, HI, op=.8))

    FY = LY + 86
    o.append(f'<line x1="{LX}" y1="{FY-20}" x2="{W-LX}" y2="{FY-20}" stroke="{GRID}" stroke-width="1.5"/>')
    o.append(tx(LX, FY, f"고치·실 두 수는 {ASOF} 자로 다시 잰 것(#155) · 천·받침은 이 저장소에서 센다 "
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
    return (f"![고치 {COCOON}편 → 실 {YARN} → 천 {len(rows)}편 → 받침 {full}편, "
            f"그리고 그 {full}편이 열 장에 닿은 {seats}자리]"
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
    (L, RD), D, rows, TW = laid(), declared(), patches(), twist()
    full = sum(1 for n, _, _, _ in rows if n in L)
    seats = sum(len(v) for v in L.values())
    thin = sum(1 for c in CHAP if sum(1 for v in L.values() if c in v) <= 1)
    pct = round(full / max(len(rows), 1) * 100)
    # 천(짝을 꿰는 글) = 짝에 떨어지고 비틂을 적은 글. 부록4 가 「천」이라 부르던 수다.
    woven = sum(1 for n, _, _, _ in rows
                if n in L and is_cloth(L[n]) and TW.get(n))
    # 어긋남 셋 — 깔렸는데 글이 모름 · 글만 가리킴 · 서로 다른 장
    mute = sorted((k for k in L if k not in D), key=int)          # 돌아오는 길이 없다
    claim = sorted((k for k in D if k not in L), key=int)          # 아직 빈 주장이다
    clash = sorted((k for k in L if k in D and L[k] != D[k]), key=int)
    bar = ('<div style="display:flex;height:10px;border-radius:5px;overflow:hidden;'
           'margin:.5rem 0 1rem;border:1px solid currentColor">'
           f'<div style="width:{pct}%;background:currentColor;opacity:.75"></div>'
           f'<div style="width:{100-pct}%;background:transparent"></div></div>')
    # 🐀 수가 0 일 때 문장이 뜻을 뒤집는다 — 「0/10 장이 아직 한 편뿐이다」는 없다는
    #   말인데 「0번 장이 그렇다」로 읽힌다. 0 은 딴 문장으로 적는다.
    thin_s = ("열 장 전부에 하나씩은 닿았고 **한 편뿐인 장은 없다.** " if thin == 0
              else f"열 장 전부에 하나씩은 닿았으나 **{thin}/10 장이 아직 한 편뿐이다.** ")
    head = (f"**받친 것 {full} / {len(rows)} · 닿은 자리 {seats}.** "
            "이 표는 「좋은 글인가」를 안 묻는다 — **「이 책을 받치는가」만 묻는다.** "
            + thin_s
            + f"그중 **{woven}편이 거울짝 양쪽에 걸려 그 짝의 비틂을 진다**(짝 칸이 굵은 줄과 그 아래 한 줄).\n"
            + bar
            + f"\n⚠️ **원고가 가리키는 자리와 글이 선언한 자리가 어긋난다** — "
              f"깔렸는데 글이 제 자리를 모르는 것 **{len(mute)}편**({' · '.join(mute)}) · "
              f"글만 가리키고 원고엔 없는 것 **{len(claim)}편**({' · '.join(claim)}) · "
              f"서로 **다른 장**을 가리키는 것 **{len(clash)}편**({' · '.join(clash)}). "
              f"받침 수는 **원고 쪽만** 센다 — 글의 선언은 받침이 아니라 **빚**이다.\n")

    def _seat_one(n, c):
        return _one(n, c, {c2: (q, ln) for c2, q, ln in RD.get(n, ())})

    def seat_html(n):
        frag = {c: (q, ln) for c, q, ln in RD.get(n, ())}
        return " ".join(_one(n, c, frag) for c in sorted(L.get(n, ()), key=ORDER.index))

    def _one(n, c, frag):
        if True:
            dot = (f'<span style="white-space:nowrap"><i style="display:inline-block;width:7px;'
                   f'height:7px;border-radius:2px;margin-right:5px;vertical-align:1px;'
                   f'background:{DOT[c]}"></i>{CH[c]}</span>')
            if c not in frag:
                return dot
            q, ln = frag[c]
            # 🔗 2026-12-20 — 여기까지 와서 **누를 데가 없었다.** 장과 구절을 보여 주고도
            #   그 줄로 가는 길이 없어, 읽는 이가 장을 열어 눈으로 찾아야 했다.
            #   🚫 줄번호로 걸지 않는다 — 원고가 한 줄만 움직여도 썩는다(이 파일 _frag 의 규율).
            #   `?q=구절` 은 reader 의 jumpToQuery 가 받아 **구절을 찾아 뛰고** 해시를 그 줄로 다시 쓴다.
            #   못 찾으면 장 맨 위에 선다 — 깨지지 않는다. 해설 마커가 쓰는 길과 같다.
            # 🎨 2026-12-21 — 링크도 **짝 색**을 입는다. 점만 색이고 글자는 전부 한 색이라,
            #   한 줄에 선 두 자리가 어느 짝인지 **점을 다시 봐야** 알았다. DOT 가 정본이고
            #   거울짝 둘이 같은 값을 쓴다(DOT[1장] == DOT[6장]) — 그래서 짝 색이 곧 장 색이다.
            #   🚫 본문 산문 링크는 그대로 `--link` teal — 「누를 수 있다」만 말하는 자리다.
            return (f'{dot} <a href="{BASE}{c}&q={urllib.parse.quote(q)}#L{ln}" '
                    f'style="color:{DOT[c]}"><code>{q}</code> <sub>L{ln}</sub></a>')

    def decl_html(n):
        """선언은 **빈 점**으로 그린다 — 찬 점(깔림)과 눈으로 갈려야 한 표에 같이 설 수 있다."""
        where = sorted(D.get(n, ()), key=ORDER.index)
        return " ".join(
            f'<span style="white-space:nowrap"><i style="display:inline-block;width:7px;'
            f'height:7px;border-radius:2px;margin-right:5px;vertical-align:1px;'
            f'border:1.5px solid {DOT[c]};background:transparent"></i>{CH[c]}</span>'
            for c in where)

    def pair_no(n):
        """이 글이 **완성한** 거울짝들. 자리가 셋 넘으면 둘 이상을 완성할 수 있다."""
        ns = _chap_ns(L.get(n, ()))
        return [q for q in range(1, 6) if q in ns and q + 5 in ns]

    def table_done(items):
        """🧵 2026-12-20 — **짝으로 묶어 다시 짰다.** 전에는 글 번호순 26행 평면이었다.

        고친 까닭 넷(쪽을 눈으로 재고 수로 확인했다) —
          ⑴ **죽은 칸 둘.** 「천」 칸은 글 번호를 담고 머리글만 「천」이었고, 「층」 칸은
             26행이 전부 `천` 이었다(실측). 한 비트도 안 나르는 칸 둘이 표를 넓혔다.
          ⑵ **비틂이 26편 중 20편에서 64자에 잘렸다.** 잘린 문장은 안 읽힌다 — 안 자른다.
          ⑶ **짝이 흩어졌다.** 1↔6 이 31·37·38·48… 로 떨어져 다섯 짝이 안 보였다.
             짝을 **소제목으로 올리면** 그 칸이 통째로 사라지고 묶음이 동시에 선다.
          ⑷ **자리가 한 칸에 뭉쳐** 어느 쪽이 빚 쓴 자리고 어느 쪽이 갚는 자리인지 안 보였다.
             1부·2부 두 칸으로 가른다 — 책이 세는 방향이 그것이다.
        """
        by = {q: [] for q in range(1, 6)}
        rest = []
        for it in items:
            ps = pair_no(it[0])
            (by[ps[0]] if ps else rest).append(it)
        out = []
        for q in range(1, 6):
            if not by[q]:
                continue
            lo, hi = CHAP[q - 1], CHAP[q + 4]
            chip = ('<i style="display:inline-block;width:11px;height:11px;border-radius:3px;'
                    f'margin-right:7px;vertical-align:0;background:{DOT[lo]}"></i>')
            out.append(f"#### {chip} {q}↔{q+5} · {CH[lo]} ↔ {CH[hi]} — {len(by[q])}편\n")
            out.append(f"| 글 | 갚는 꼴 — 짝이 어떻게 뒤집히나 | 빚 쓴 자리 · {CH[lo]} | 갚으러 간 자리 · {CH[hi]} |")
            out.append("|:--|:--|:--|:--|")
            for n, slug, title, emo in by[q]:
                extra = [c for c in sorted(L.get(n, ()), key=ORDER.index) if c not in (lo, hi)]
                head = (f'**{n}** <a href="{BASE}docs/essays/{slug}" '
                        f'style="color:{DOT[lo]}">{title}</a>')
                tail = []
                if emo:
                    tail.append(emo)
                for q2 in pair_no(n)[1:]:
                    tail.append(f"{q2}↔{q2+5} 도 꿴다")
                if extra:
                    tail.append("덤 " + " ".join(CH[c] for c in extra))
                if n in clash:
                    tail.append(f"⚠ 글은 {decl_html(n)} 라 적었다")
                elif n in mute:
                    tail.append("⚠ 글이 제 자리를 안 적었다")
                if tail:
                    head += '<br><span style="opacity:.6">' + " · ".join(tail) + "</span>"
                out.append(f"| {head} | {TW.get(n) or '—'} | {_seat_one(n, lo)} | {_seat_one(n, hi)} |")
            out.append("")
        if rest:
            out.append(f"#### 짝을 아직 못 이룬다 — {len(rest)}편\n")
            out.append("| 글 | 깔린 자리 |")
            out.append("|:--|:--|")
            for n, slug, title, _ in rest:
                out.append(f"| **{n}** [{title}]({BASE}docs/essays/{slug}) | {seat_html(n)} |")
            out.append("")
        return "\n".join(out)

    def table_todo(items):
        if not items:
            return "_전부 받쳤다._\n"
        out = ["| 글 | 글이 가리키는 자리 |", "|:--|:--|"]
        for n, slug, title, _ in items:
            out.append(f"| **{n}** [{title}]({BASE}docs/essays/{slug}) | "
                       f"{decl_html(n) if n in D else '—'} |")
        return "\n".join(out) + "\n"

    DONE = [r for r in rows if r[0] in L]
    TODO = [r for r in rows if r[0] not in L]
    # ⚠️ 수를 한글로 박지 마라 — 조각이 늘면 「열셋」이 거짓이 된다(2026-12-04 고침).
    body = (f"### 받쳤다 — {len(DONE)}편\n\n"
            "거울짝 다섯으로 묶었다. 구절을 누르면 그 대사로 간다 — "
            "<b>찬 점</b>은 원고가 가리키는 자리, <b>빈 점</b>은 글이 제 머리에 적은 자리다.\n\n"
            f"{table_done(DONE)}\n"
            f"### 아직 못 받쳤다 — {len(TODO)}편\n\n"
            "받칠 대사를 아직 못 찾은 것이다. 품질로 떨어진 글이 하나도 없다.\n\n"
            f"{table_todo(TODO)}")
    return OPEN + "\n\n" + figure(L, D, rows) + "\n" + head + "\n" + body + "\n" + CLOSE


READER = os.path.join(ROOT, "interactive", "reader.html")
S_OPEN, S_CLOSE = "/* ⟦천:시작⟧", "    /* ⟦천:끝⟧ */"


def one_hole_one_spoke():
    """허브 구멍 하나에 살 하나 — 한 대사가 글 둘 이상을 받치면 운다(2026-12-20 자장 룰링).

    바퀴의 규칙이다. 한 구멍에 살을 둘 꿰면 플랜지가 깨진다 —
    지면에서는 **그 줄이 누구를 받치는지 흐려진다.** 조각보로만 보면 안 보이던 결함이라
    (실 둘이 한 자리를 써도 천은 이어진다) 비유를 바퀴로 바꾸면서 자에 새로 단 칸이다.
    🚫 고치지는 않는다 — 어느 글을 옮길지는 원고를 읽어야 안다. 세어서 가리키기만 한다.
    """
    bad = []
    for p in sorted(glob.glob(os.path.join(ROOT, "chapters", "*.md"))):
        for i, ln in enumerate(io.open(p, encoding="utf-8"), 1):
            ns = re.findall(r"docs/essays/(\d+)_", ln)
            if len(ns) > 1:
                bad.append("%s:%d ← 글 %s" % (os.path.basename(p), i, " · ".join(ns)))
    if bad:
        print("⚠️ 한 구멍에 살 둘 — %d 자리. 그 줄이 누구를 받치는지 흐려진다:" % len(bad))
        for b in bad:
            print("   ", b)
    return bad


def sidebar():
    """읽는 면 옆기둥의 글 목록. 2026-12-20 에 `gen_cheon_appendix.py`(vault)에서 넘겨받았다.

    왜 넘겨받나 — 그 자와 이 자가 **같은 것을 경계만 달리 세고 있었다**(#99 합침 걸음 4).
      이제 받침을 세는 자는 하나다. 묶음 둘은 이 표의 **짝 칸**이 그대로 가른다 —
      짝에 떨어지고 비틂을 적었으면 천, 아니면 한쪽. 수를 따로 세지 않는다.
    🔒 울타리 안만 쓴다. 울타리가 없으면 안 쓰고 울기만 한다 — 되돌림이 공짜인 쪽이 기본값이다.
    """
    (L, _), TW = laid(), twist()
    rows = [(n, slug, title) for n, slug, title, _ in patches() if n in L]
    cheon = [r for r in rows if is_cloth(L[r[0]]) and TW.get(r[0])]
    sil = [r for r in rows if r not in cheon]

    def block(rs):
        out = []
        for n, slug, title in sorted(rs, key=lambda r: (ORDER.index(sorted(L[r[0]], key=ORDER.index)[0]), int(r[0]))):
            c0 = sorted(L[n], key=ORDER.index)[0]
            out.append(f"        {{ id: 'docs/essays/{slug}', label: '{n} {title}', pair: '{c0}' }}")
        return ",\n".join(out)

    # 빈 묶음은 안 적는다 — 머리글만 선 빈칸은 「없다」가 아니라 「못 샜다」로 읽힌다.
    groups = [(g, rs) for g, rs in [("천 — 짝을 꿰는 글", cheon),
                                    ("한쪽만 걸린 글", sil)] if rs]
    body = ",\n".join("      { group: '%s', items: [\n%s\n      ] }" % (g, block(rs))
                      for g, rs in groups)
    blk = "    const ESSAYS = [\n" + body + "\n    ];"
    h = io.open(READER, encoding="utf-8").read()
    m = re.search(re.escape(S_OPEN) + r".*?\*/\n(.*?)\n" + re.escape(S_CLOSE), h, re.S)
    if not m:
        print("⚠️ 읽는 면에 ⟦천⟧ 울타리가 없다 — 옆기둥은 손 글이다. 안 쓴다")
        return
    if m.group(1) == blk:
        print(f"✔️ 옆기둥 그대로 — 천 {len(cheon)} · 한쪽 {len(sil)}")
        return
    io.open(READER, "w", encoding="utf-8").write(h[:m.start(1)] + blk + h[m.end(1):])
    print(f"🧵 옆기둥을 다시 적었다 — 천 {len(cheon)} · 한쪽 {len(sil)}")


def main():
    s = io.open(TARGET, encoding="utf-8").read()
    # 울타리는 **글자 그대로** 찾는다(re.escape) — 표의 꼴(정규식)로 찾으면 안내문에 적은
    #   예시가 먼저 맞아 생성물이 안내문 속에 들어앉는다. 🗺️ 세션이 reference_graph 에서 실측한 사고다.
    #   그래서 울타리가 **정확히 한 쌍**일 것까지 센다 — 둘이면 .*? 가 엉뚱한 구간을 먹는다.
    if s.count(OPEN) != 1 or s.count(CLOSE) != 1:
        sys.exit(f"🚫 {os.path.basename(TARGET)} 의 고치실천 울타리가 한 쌍이 아니다 "
                 f"(시작 {s.count(OPEN)} · 끝 {s.count(CLOSE)}) — 본문에 울타리 글자를 적지 마라")
    new = re.sub(re.escape(OPEN) + r".*?" + re.escape(CLOSE), lambda m: build(), s, flags=re.S)
    if new != s:
        io.open(TARGET, "w", encoding="utf-8").write(new)
        print("🧵 고치실천 모음을 다시 폈다")
    else:
        print("🧵 바뀐 것 없음")
    sidebar()
    one_hole_one_spoke()         # 울타리 둘을 한 손이 쓴다 — 한쪽만 늙는 일이 없게


if __name__ == "__main__":
    main()
