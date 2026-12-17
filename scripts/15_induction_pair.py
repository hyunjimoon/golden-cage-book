#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""5↔10 유도쌍의 낱말을 세운 근거를 한 장으로 — 이슈 #9 머리 그림.

왜 이 그림이 따로 서나: #73 이 적은 셋(자유=예속 1·6 · 무지=힘 2↔7 · 궤적→궤도 4→9)은
**한 낱말이 짝의 양끝에서 부호를 뒤집는 것**이다. 5↔10 만 비어 있었고, 그 자리에 들어갈
낱말은 「10장에서 큰 것」이 아니라 **5장에서 꺼지고 10장에서 켜지는 것**이다.
이 그림은 그 가름을 한 눈에 둔다 — 채택(사랑)과 기각(죄책)을 같은 축에 겹쳐 놓는다.

⚠️ 수는 하나도 안 적는다. `interactive/emotion.html` 의 const DATA 를 읽어서 그린다.
"""
import os, re, io, subprocess, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC  = os.path.join(ROOT, "interactive", "emotion.html")
OUT_SVG = os.path.join(ROOT, "img", "meter", "induction_pair.svg")
OUT_PNG = os.path.join(ROOT, "img", "meter", "induction_pair.png")

BG, INK, GRID, HI = "#0B0B0C", "#EDE7DC", "#242422", "#E8BC5C"
DA, SE, SEDA, NO  = "#F08A3C", "#C9B99A", "#E07AC8", "#F0605A"
SUB = "#8A867C"

KO = {'angry':'분노','nervous':'불안','surprised':'놀람','happy':'환희','inspired':'영감',
      'proud':'자긍','loving':'사랑','calm':'평온','sad':'슬픔','guilty':'죄책',
      'afraid':'두려움','desperate':'절박'}


def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")


def t(x, y, s, sz, col, bold=False, anc="start", op=1.0):
    w = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" fill="{col}" '
            f'fill-opacity="{op}" text-anchor="{anc}"{w}>{esc(s)}</text>')


def read():
    """DATA 와 MEASURED 를 읽는다 — 그림에 적히는 수의 유일한 출처."""
    s = io.open(SRC, encoding="utf-8").read()
    blk = re.search(r"const DATA\s*=\s*\{(.+?)\n\};", s, re.S).group(1)
    D, parts = {}, re.split(r"\n  (\d+):\s*\{", blk)
    for i in range(1, len(parts), 2):
        ch = int(parts[i])
        for who in re.finditer(r"(\w+):\s*\{([^}]*)\}", parts[i+1]):
            d = {KO[k]: int(v) for k, v in re.findall(r"(\w+):\s*(-?\d+)", who.group(2)) if k in KO}
            if d: D[(ch, who.group(1))] = d
    m = re.search(r"const MEASURED\s*=\s*\{(.+?)\};", s, re.S).group(1)
    date = re.search(r"date:\s*'([^']+)'", m).group(1)
    by   = re.search(r"by:\s*'([^']+)'", m).group(1)
    return D, date, by


W, H = 1420, 880
L, R_, TOP, BOT = 96, 920, 212, 566          # 꺾은선 판
PANEL = 964                                   # 오른쪽 띠 시작
# 범례는 겹치지 않게 **자리를 미리 잡는다** — 선 끝에 붙이면 값이 가까울 때 글자가 포개진다.
LEG = (250, 352, 454)


def main():
    D, date, by = read()
    da = [D[(c, 'da')] for c in range(1, 11) if (c, 'da') in D]
    mean = {a: sum(x[a] for x in da) / len(da) for a in KO.values()}

    love  = [D[(c, 'da')]['사랑'] for c in range(1, 11)]
    guilt = [D[(c, 'da')]['죄책'] for c in range(1, 11)]
    calm  = {c: D[(c, 'seda')]['평온'] for c in range(6, 11) if (c, 'seda') in D}

    X = lambda c: L + (R_ - L) * (c - 1) / 9.0
    Y = lambda v: BOT - (BOT - TOP) * v / 100.0

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="-apple-system,BlinkMacSystemFont,'
         f'\'Helvetica Neue\',AppleSDGothicNeo-Regular,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>']

    o.append(t(L, 64, "10장은 사랑이다", 40, INK, True))
    o.append(t(L, 100, "5↔10 유도쌍의 낱말은 「10장에서 큰 것」이 아니라 "
                       "「5장에서 꺼지고 10장에서 켜지는 것」이다", 19, SUB))
    o.append(t(L, 130, "#73 이 적은 셋 — 자유=예속(1·6) · 무지=힘(2↔7) · 궤적→궤도(4→9). "
                       "5↔10 은 비어 있었다", 17, HI, op=.85))

    # 5·10 두 기둥
    for c, lab in ((5, "5장 — 꺼진 극"), (10, "10장 — 켜진 극")):
        o.append(f'<rect x="{X(c)-26:.1f}" y="{TOP-18}" width="52" height="{BOT-TOP+18}" '
                 f'fill="{HI}" fill-opacity="0.07"/>')
        o.append(t(X(c), TOP - 26, lab, 15, HI, True, "middle"))

    # 눈금
    for v in (0, 20, 40, 60, 80, 100):
        o.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{R_}" y2="{Y(v):.1f}" stroke="{GRID}"/>')
        o.append(t(L - 14, Y(v) + 5, str(v), 13, SUB, anc="end"))
    for c in range(1, 11):
        o.append(t(X(c), BOT + 26, str(c), 15, INK if c in (5, 10) else SUB,
                   c in (5, 10), "middle"))
    o.append(t((L + R_) / 2, BOT + 52, "장", 14, SUB, anc="middle"))

    def poly(vals, chs, col, wid, dash=""):
        pts = " ".join(f"{X(c):.1f},{Y(v):.1f}" for c, v in zip(chs, vals))
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<polyline points="{pts}" fill="none" stroke="{col}" '
                f'stroke-width="{wid}" stroke-linejoin="round"{d}/>')

    # 기각 — 다의 죄책 (인물의 상수)
    o.append(poly(guilt, range(1, 11), NO, 2.4, "7 5"))
    o.append(f'<line x1="{L}" y1="{Y(mean["죄책"]):.1f}" x2="{R_}" y2="{Y(mean["죄책"]):.1f}" '
             f'stroke="{NO}" stroke-width="1" stroke-opacity="0.45" stroke-dasharray="2 6"/>')


    # 세다의 평온 — 6~10
    o.append(poly([calm[c] for c in sorted(calm)], sorted(calm), SEDA, 2.6))


    # 채택 — 다의 사랑
    o.append(poly(love, range(1, 11), DA, 4.2))
    for c in range(1, 11):
        r, col = (7, DA) if c in (5, 10) else (4, DA)
        o.append(f'<circle cx="{X(c):.1f}" cy="{Y(love[c-1]):.1f}" r="{r}" fill="{col}"/>')
    o.append(t(X(5), Y(love[4]) + 32, f"{love[4]} 최저", 17, DA, True, "middle"))
    o.append(t(X(10) - 34, Y(love[9]) - 18, f"{love[9]} 최고", 19, DA, True, "end"))

    # 범례 — 자리를 미리 잡은 세 칸
    legend = [
        (DA,   LEG[0], "다의 사랑", "채택",
         [f"5장 {love[4]} 로 바닥 · 10장 {love[9]} 로 꼭대기",
          "열 장 중 최저와 최고가 이 짝에 선다"]),
        (NO,   LEG[1], "다의 죄책", "기각",
         [f"10장 1위({guilt[-1]})지만 1·3·9·10장 모두 1위",
          f"평균 {mean['죄책']:.0f} — 장이 아니라 인물의 상수다"]),
        (SEDA, LEG[2], "세다의 평온", "자리 바꿈",
         [f"10장 세다 {calm[10]} 대 다 {D[(10,'da')]['평온']}",
          "낱말은 맞고 자리가 틀렸다"]),
    ]
    for col, yy, name, verdict, lines in legend:
        o.append(f'<rect x="{R_+22}" y="{yy-13}" width="26" height="4" fill="{col}" rx="2"/>')
        o.append(t(R_ + 58, yy - 5, name, 17, col, True))
        o.append(t(R_ + 58, yy + 18, verdict, 14, col, op=.75))
        for k, ln in enumerate(lines):
            o.append(t(R_ + 58, yy + 40 + k * 19, ln, 13, SUB))

    # 받치는 수 둘
    y0 = BOT + 102
    o.append(t(L, y0, "받치는 수 둘 — 서로 다른 것을 재는데 둘 다 사랑을 가리킨다", 17, INK, True))
    rows = [("9장 → 10장 움직임",
             sorted(((D[(10,'da')][a] - D[(9,'da')][a], a) for a in KO.values()), reverse=True)[:3]),
            ("다가 제 평균에서 벗어난 폭",
             sorted(((D[(10,'da')][a] - mean[a], a) for a in KO.values()), reverse=True)[:3])]
    for i, (lab, top3) in enumerate(rows):
        yy = y0 + 34 + i * 46
        o.append(t(L, yy, lab, 15, SUB))
        for j, (v, a) in enumerate(top3):
            xx = L + 320 + j * 180
            col = DA if a == "사랑" else SUB
            o.append(t(xx, yy, f"{a} {v:+.0f}", 17, col, a == "사랑"))
            if j == 0: o.append(t(xx + 108, yy, "← 1위", 13, DA, op=.8))

    # 오른쪽 아래 — 배정표 전/후
    yb = y0 - 4
    o.append(f'<rect x="{PANEL-16}" y="{yb-34}" width="{W-PANEL-24}" height="152" '
             f'fill="{INK}" fill-opacity="0.04" rx="6"/>')
    o.append(t(PANEL, yb, "배정표 10장", 15, INK, True))
    for i, (lab, d, s, col) in enumerate(
            [("전", "평온", "자긍", SUB), ("후", "사랑", "평온", INK)]):
        yy = yb + 34 + i * 34
        o.append(t(PANEL, yy, lab, 14, SUB))
        o.append(t(PANEL + 34, yy, f"다 {d}", 16, DA if lab == "후" else col, lab == "후"))
        o.append(t(PANEL + 150, yy, f"세다 {s}", 16, SEDA if lab == "후" else col, lab == "후"))
    o.append(t(PANEL, yb + 116, "자긍은 10장 본문 0건이었다", 13, SUB))

    drew = datetime.date.today().isoformat()
    o.append(t(L, H - 28, f"잰 날 {date} · 채점자 {by} · 그린 날 {drew}", 13, SUB))
    o.append(t(W - 48, H - 28,
               "자 둘 — 세기는 interactive/emotion.html 의 const DATA, "
               "낱말이 선 횟수는 scripts/09_rotor_stator_배정.py", 13, SUB, anc="end"))
    o.append("</svg>")

    os.makedirs(os.path.dirname(OUT_SVG), exist_ok=True)
    io.open(OUT_SVG, "w", encoding="utf-8").write("\n".join(o))
    print(f"SVG {OUT_SVG}")
    subprocess.run(["rsvg-convert", "-w", str(W), OUT_SVG, "-o", OUT_PNG], check=True)
    print(f"PNG {OUT_PNG} ({os.path.getsize(OUT_PNG)/1024:.0f} kB)")


if __name__ == "__main__":
    main()
