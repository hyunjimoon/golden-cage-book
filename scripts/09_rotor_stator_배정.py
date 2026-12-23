#!/usr/bin/env python3
r"""배정과 실측 — 「이 장에서 이 감정이 난다」는 주장이 원고에 서 있나.

정전은 장마다 두 사람에게 감정을 하나씩 배정했다. 이 판은 그 스무 칸을 **하나씩 열어**
배정한 낱말이 대사에 실제로 섰는지, 섰다면 **어떤 말로** 섰는지를 그대로 보여 준다.

배정 출처 둘 —
  · 6\~9장 여덟 칸 = /reader 표결 2026-09-15, #135
  · 1\~4장·5·10장 = 거울짝 다섯의 감정짝, #9 2026-11-01
    ⚠️ 1\~4장은 정전이 **꺼짐(음화)** 이라 부른 자리다. 0 이 결함이 아니라 **설계**다.
    ⚠️ 1\~4장에서 「어느 사람이 그 감정을 지나」는 정전이 안 적었다. 6\~9장의 짝을 그대로
       내려 읽은 것이라 **추정**이고, 판에 점선으로 적는다.

읽는 것 = 09_rotor_stator 의 씨앗과 화자 판정 하나.  쓰는 것 = img/meter/ 아래 둘.

쓰기: python3 scripts/09_rotor_stator_배정.py
"""
import io, os, re, glob, importlib.util, subprocess, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("rs", os.path.join(HERE, "09_rotor_stator.py"))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

OUT_SVG = os.path.join(ROOT, "img", "meter", "emotion_assigned.svg")
OUT_PNG = os.path.join(ROOT, "img", "meter", "emotion_assigned.png")
DREW = os.environ.get("DREW") or datetime.date.today().isoformat()

# 장 → (다 배정, 상대 배정, 상대 이름, 켜짐인가)
ASSIGN = {
    "1":  ("절망·수치", "놀람",  "세",   False), "2":  ("두려움·압도", "사랑", "세",  False),
    "3":  ("분노",      "슬픔",  "세",   False), "4":  ("죄책",       "환희", "세",  False),
    # 2026-12-17 룰링 — 5↔10 의 낱말을 처음 세운다. 셋은 #73 이 이미 적었고(자유=예속 1·6 ·
    #   무지=힘 2↔7 · 궤적→궤도 4→9) 5↔10 은 비어 있었다. 유도가 요구하는 것은 **한 낱말이
    #   5장에서 꺼지고 10장에서 켜지는 것**이고, 다의 사랑이 그 꼴이다 — 열 장에서 바닥이
    #   5장(40) 꼭대기가 10장(78). 죄책(10장 다 1위 82)은 기각했다: 1·3·9·10장 모두 1위에
    #   평균 60 이라 장이 아니라 **인물의 상수**다. 상대 칸의 평온은 10장 세다 72 대 다 40 —
    #   낱말은 맞고 자리가 틀렸던 것이다. 자긍은 10장 본문 0건이라 통째로 내린다.
    #   따라서 5장은 두 낱말이 **꺼진** 극, 10장은 **켜진** 극이다 — 5장의 0 은 빚이 아니다.
    #   되짚을 자리: 이슈 #9 의 2026-12-17 코멘트.
    "5":  ("사랑",       "평온",  "세",   True),
    "6":  ("절망·수치", "놀람",  "세다", True),  "7":  ("두려움·압도", "사랑", "세다", True),
    "8":  ("분노",      "슬픔",  "세다", True),  "9":  ("죄책",       "환희", "세다", True),
    "10": ("사랑",       "평온",  "세다", True),
}
NAMES = [c for c, _s, _x in R.CLUSTERS]

# 배정 낱말이 클러스터 열다섯 밖이면 자가 조용히 None 을 돌려준다 — 「못 재는 칸」과
# 똑같이 보여서 오타가 안 드러난다(2026-12-17 실측: 5장 상대 칸이 「영감」이었고 그 낱말은
# 클러스터에 없다). 0 도 None 도 아닌 **세 번째 뜻**이므로 여기서 세운다.
_bad = sorted({w for row in ASSIGN.values() for w in row[:2]} - set(NAMES))
if _bad:
    raise SystemExit("배정 낱말이 클러스터 밖이다: %s\n  쓸 수 있는 것: %s"
                     % (" · ".join(_bad), " · ".join(NAMES)))

W, H = 1320, 752
BG, INK, GRID, HI, NO = R.BG, R.INK, R.GRID, R.HI, R.NO
DA, SEDA = R.DA, R.SEDA
SUB = "#8A867C"   # 머리글 설명 — GRID 는 눈금용이라 글씨로 쓰면 안 읽힌다
esc, t = R.esc, R.t


def cells():
    """스무 칸 — 배정 낱말이 선 횟수와 **실제로 쓰인 말**, 그리고 그 장의 1위."""
    per, _prof, _ev, vec, _body = R.measure()

    def pick(ch):
        c = sorted(glob.glob(os.path.join(R.SRC, f"ch{ch}_*.md")))
        return [p for p in c if "epilogue" not in p][0] if ch == "10" else c[0]

    face, out = {}, {}
    for ch, _ in R.CHS:                       # 입별 원문을 다시 모은다(말 자체를 보이려고)
        cur, buf = None, {}
        for ln in R.N(open(pick(ch), encoding="utf-8").read()).splitlines():
            if ln.startswith("#"): cur = None
            if R.QUOTE.match(ln): continue
            m = R.TAG.match(ln)
            if m: cur = m.group(1)
            k = cur if cur in ("다", "세", "세다") else ("지문" if cur is None else None)
            if k: buf.setdefault(k, []).append(ln)
        face[ch] = {k: "\n".join(v) for k, v in buf.items()}

    for ch, _ in R.CHS:
        da_k, ot_k, ot_w, lit = ASSIGN[ch]
        for who, k in ((("다"), da_k), (ot_w, ot_k)):
            txt = face[ch].get(who, "")
            if k not in NAMES:
                out[(ch, who)] = (None, [], k); continue
            seeds = R.CLUSTERS[NAMES.index(k)][1]
            words = []
            for sd in seeds:
                for m in R.seed(sd).finditer(txt):
                    words.append((m.group(0) + R.TAIL.match(txt[m.end():]).group(0)).strip())
            out[(ch, who)] = (len(words), words, k)
        v = vec.get((ch, "다"))
        tops = {}
        for w in ("다", "세", "세다", "지문"):
            vv = vec.get((ch, w))
            if not vv or not max(vv): continue
            i = max(range(len(NAMES)), key=lambda j: vv[j])
            tops[w] = (NAMES[i], vv[i])
        out[(ch, "1위")] = tops
    return out


PAIRS = [("1", "6"), ("2", "7"), ("3", "8"), ("4", "9"), ("5", "10")]
HTML = os.path.join(ROOT, "interactive", "emotion.html")


def 부호(C):
    """짝 양끝의 부호를 세어 `emotion.html` 의 울타리 안을 다시 쓴다.

    왜 여기서 쓰나 — 2026-12-22 룰링으로 감정 자가 **부호**를 센다. 그 수를 내는 자가
    여기뿐인데 면은 다른 자(`03_sbc_analyze.py`, 모델이 열두 축에 점수를 매기는 자)가
    짓고 있어서, 면이 현행 결론을 안 지고 있었다.
    🚫 같은 파일을 둘이 쓰지만 **구역이 안 겹친다** — 저쪽은 `const DATA` 무리,
       여기는 `<!-- 부호:시작/끝 -->` 울타리 안뿐이다.
    """
    rows, 뒤 = [], {"뒤집힘": 0, "안 뒤집힘": 0, "거꾸로": 0, "못 잼": 0}
    for a, b in PAIRS:
        for i in (0, 1):
            말 = ASSIGN[a][i]
            역a = "다" if i == 0 else ASSIGN[a][2]
            역b = "다" if i == 0 else ASSIGN[b][2]
            la, lb = C[(a, 역a)][0], C[(b, 역b)][0]
            if la == 0 and lb == 0:   판, cls = "못 잼", "dim"
            elif lb > la:             판, cls = "뒤집힘", "ok"
            elif lb == la:            판, cls = "안 뒤집힘", "no"
            else:                     판, cls = "거꾸로", "no"
            뒤[판] += 1
            rows.append(f'<tr><td>{a}↔{b}</td><td class="{cls}">{말}</td>'
                        f'<td class="num">{la}</td><td class="num">{lb}</td>'
                        f'<td class="{cls}">{판}</td></tr>')
    셈 = " · ".join(f"{k} {v}" for k, v in 뒤.items())
    out = (
        '<!-- 부호:시작 -->\n'
        '  <section id="s-sign">\n'
        '    <h2><span class="n">00</span> 부호 — 짝의 양끝에서 낱말이 뒤집히나</h2>\n'
        '    <div class="ask">세는 것은 빈칸이 아니라 부호다. '
        '꺼진 극(왼쪽 새장)에서 안 서던 낱말이 켜진 극(오른쪽 둥지)에서 서는가.</div>\n'
        '    <style>#s-sign td{padding:3px 10px}#s-sign .num{text-align:right;opacity:.6}'
        '#s-sign .ok{color:var(--se)}#s-sign .no{color:var(--alert)}'
        '#s-sign .dim{color:var(--mute)}</style>\n'
        '    <table><tr><th>짝</th><th>낱말</th><th>꺼짐</th><th>켜짐</th><th>판정</th></tr>\n'
        + "\n".join("    " + r for r in rows) + '\n    </table>\n'
        f'    <div class="ask"><b>{셈}</b> — 낱말 열 가운데.</div>\n'
        '    <div class="ask" style="opacity:.7">이 면에는 감정 자가 <b>둘</b> 이고 합치지 않는다 — '
        '여기는 <b>세는 자</b>(배정 낱말이 섰나), 아래 열두 축은 <b>채점하는 자</b>(모델이 온도를 매긴다). '
        '묻는 것이 달라 한 자로 못 접는다.</div>\\n'
        '    <div class="ask">5장의 0 은 빚이 아니다 — 5장이 꺼진 극이라 거기 0 은 제자리다. '
        '흠은 <b>켜진 극의 0</b> 과 <b>안 움직인 수</b> 다.</div>\n'
        f'    <div class="ask" style="opacity:.55">실측 {DREW} · 자 09_rotor_stator_배정.py · '
        '배정 = 이슈 9 의 2026-12-17 룰링</div>\n'
        '  </section>\n'
        '<!-- 부호:끝 -->')
    h = io.open(HTML, encoding="utf-8").read()
    i, j = h.find("<!-- 부호:시작 -->"), h.find("<!-- 부호:끝 -->")
    if i < 0 or j < 0:
        print("🚨 emotion.html 에 `<!-- 부호:시작/끝 -->` 울타리가 없다 — 안 썼다")
        return
    io.open(HTML, "w", encoding="utf-8").write(h[:i] + out + h[j + len("<!-- 부호:끝 -->"):])
    print(f"면 emotion.html 부호 칸 {len(rows)} — {셈}")


def main():
    C = cells()
    부호(C)
    o = []
    X0, Y0, RH = 64, 150, 50
    CW = 360                                   # 두 사람 칸 너비
    xDA, xOT, xTOP = X0 + 150, X0 + 150 + CW, X0 + 150 + CW * 2

    o.append(t(X0, 48, "배정한 감정이 대사에 서 있나 — 스무 칸", 24, INK, bold=True))
    o.append(t(X0, 76, "칸마다 「배정한 감정 / 대사에 실제로 쓰인 말」. 말이 없으면 그 감정은 "
                       "원고에서 한 번도 입 밖으로 안 나왔다는 뜻이다.", 13.5, SUB))
    o.append(t(X0, 98, "1~4장은 정전이 「꺼짐」이라 부른 자리다 — 거기서 0 은 결함이 아니라 "
                       "설계다. 6~9장은 「켜짐」이라 0 이 빚이다.", 13.5, SUB))

    for x, lab, col in ((X0, "장", GRID), (xDA, "다 (로터)", DA),
                        (xOT, "세 · 세다 (스테이터)", SEDA),
                        (xTOP, "그 장에 실제로 가장 많이 선 감정", HI)):
        o.append(t(x, Y0 - 14, lab, 13, col, bold=True))
    o.append(f'<line x1="{X0}" y1="{Y0 - 6}" x2="{W - 40}" y2="{Y0 - 6}" stroke="{GRID}" stroke-width="1.5"/>')

    for i, (ch, nm) in enumerate(R.CHS):
        y = Y0 + 24 + i * RH
        lit = ASSIGN[ch][3]
        if not lit:
            o.append(f'<rect x="{X0 - 10}" y="{y - 24}" width="{W - X0 - 30}" height="{RH - 6}" '
                     f'fill="{INK}" fill-opacity="0.030"/>')
        o.append(t(X0, y, nm, 14, INK if lit else GRID, bold=lit))
        if not lit:
            o.append(t(X0, y + 16, "꺼짐", 10.5, GRID))
        for x, who in ((xDA, "다"), (xOT, ASSIGN[ch][2])):
            n, words, k = C[(ch, who)]
            col = DA if who == "다" else SEDA
            if n is None:                                    # 잴 칸 자체가 없다
                o.append(t(x, y, f"{k}", 14.5, GRID, bold=True))
                o.append(t(x + len(k) * 15 + 10, y, "— 이 감정을 셀 칸이 자에 없다", 12, NO))
                continue
            o.append(t(x, y, k.split("·")[0], 14.5, col if n else GRID, bold=True))
            xs = x + len(k.split("·")[0]) * 15 + 8
            if n:
                o.append(t(xs, y, "／ " + " · ".join(words[:4]) + ("…" if n > 4 else ""),
                           12.5, col, op=.95))
            else:
                o.append(t(xs, y, "／ 없다", 12.5, NO if lit else GRID,
                           bold=lit, op=1 if lit else .6))
        tops = C[(ch, "1위")]
        seg = " · ".join(f"{w} {a} {b}" for w, (a, b) in tops.items())
        o.append(t(xTOP, y, seg or "—", 12.5, HI, op=.9))

    yb = Y0 + 24 + len(R.CHS) * RH + 18
    o.append(f'<line x1="{X0}" y1="{yb - 22}" x2="{W - 40}" y2="{yb - 22}" stroke="{GRID}" stroke-width="1"/>')
    stuck = sum(1 for ch, _ in R.CHS
                if any(a.startswith("두려움") for a, _b in C[(ch, "1위")].values()))
    o.append(t(X0, yb, f"오른쪽 칸을 세로로 읽어라 — 열 장 가운데 {stuck}장에서 1위가 "
                       "「두려움」이다. 배정은 장마다 다른데 원고는 한 자리에 못 박혀 있다.",
               14, HI, bold=True))
    o.append(t(X0, H - 18, f"실측 {DREW} · 공개면 chapters/ · 자 scripts/09_rotor_stator.py · "
                           "배정 출처 = #135 표결(6\\~9장) · #9 2026-11-01 거울짝(나머지). "
                           "1\\~4장의 사람 배정은 짝에서 내려 읽은 추정이다.", 11.5, GRID))

    head = ['<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="Apple SD Gothic Neo, Noto Sans CJK KR, '
            f'Noto Sans KR, Helvetica Neue, Helvetica, Arial, sans-serif">',
            f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    open(OUT_SVG, "w", encoding="utf-8").write("\n".join(head + o) + "\n</svg>")
    subprocess.run(["rsvg-convert", "-w", str(W), OUT_SVG, "-o", OUT_PNG], check=True)
    print(f"PNG {OUT_PNG} ({os.path.getsize(OUT_PNG)/1024:.0f} kB)")
    for ch, nm in R.CHS:
        a = C[(ch, "다")]; b = C[(ch, ASSIGN[ch][2])]
        print(f"{nm:<16} 다 {a[2]:<10}{a[0]}  {ASSIGN[ch][2]} {b[2]:<8}{b[0]}")


if __name__ == "__main__":
    main()
