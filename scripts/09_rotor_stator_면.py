#!/usr/bin/env python3
"""감정이 선 면 둘 — 대사와 지문을 **한 눈금** 위에 나란히 둔다.

왜 이 그림인가: 「열 장 전체로 보자」가 막힌 까닭은 축의 수가 아니라 **면**이었다.
09_rotor_stator 는 `**이름:**` 꼴 대사만 읽고, 5장·10장에는 그 꼴이 한 줄도 없다.
그 사실은 수로 적으면 표 열 줄이 필요한데, 한 눈금 위에 올리면 **한 눈**이다.

읽는 것 = 09_rotor_stator.measure() 하나(같은 씨앗·같은 화자 판정).  쓰는 것 = img/meter/ 아래 둘.
⚠️ `interactive/diagrams/` 에 두지 않는다 — sync 의 고아 청소가 지우는 자리다.

쓰기: python3 scripts/09_rotor_stator_면.py
"""
import os, importlib.util, subprocess, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("rs", os.path.join(HERE, "09_rotor_stator.py"))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

OUT_SVG = os.path.join(ROOT, "img", "meter", "emotion_two_surfaces.svg")
OUT_PNG = os.path.join(ROOT, "img", "meter", "emotion_two_surfaces.png")
DREW = os.environ.get("DREW") or datetime.date.today().isoformat()

W, H = 1240, 430
BG, INK, GRID, HI, NO = R.BG, R.INK, R.GRID, R.HI, R.NO
X0, X1, YB, YT = 92, 1186, 330, 96        # 그림틀
esc, t = R.esc, R.t


def main():
    per, _prof, _ev, _vec, body = R.measure()
    talk = {c: sum(per[(c, w)] for w, _ in R.CAST) for c, _ in R.CHS}
    narr = {c: per[(c, "지문")] for c, _ in R.CHS}
    tb   = {c: sum(body[(c, w)] for w, _ in R.CAST) for c, _ in R.CHS}
    nb   = {c: body[(c, "지문")] for c, _ in R.CHS}
    top = max(list(talk.values()) + list(narr.values()))
    step = (X1 - X0) / len(R.CHS)
    y = lambda v: YB - (YB - YT) * v / top
    o = []

    # 눈금 — 수 하나가 두 뜻을 받지 않도록 세로는 「적중 수」 하나뿐이다
    for v in range(0, top + 1, 4):
        o.append(f'<line x1="{X0}" y1="{y(v):.1f}" x2="{X1}" y2="{y(v):.1f}" '
                 f'stroke="{GRID}" stroke-width="1"/>')
        o.append(t(X0 - 12, y(v) + 4, str(v), 12, GRID, anc="end"))
    o.append(t(X0 - 12, YT - 16, "적중 수", 12, GRID, anc="end"))

    bw = 26
    for i, (c, nm) in enumerate(R.CHS):
        cx = X0 + step * (i + .5)
        for j, (v, col, bd) in enumerate(((talk[c], INK, tb[c]), (narr[c], HI, nb[c]))):
            x = cx - bw - 3 + j * (bw + 6)
            if v:
                o.append(f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{bw}" height="{YB - y(v):.1f}" '
                         f'fill="{col}" fill-opacity="{.92 if j == 0 else .80}"/>')
                o.append(t(x + bw / 2, y(v) - 7, str(v), 13, col, anc="middle", bold=True))
            else:
                # 🚨 0 은 막대가 없어 눈에 안 띈다. 그런데 이 그림의 주장이 바로 그 0 이다.
                o.append(f'<line x1="{x:.1f}" y1="{YB}" x2="{x + bw:.1f}" y2="{YB}" '
                         f'stroke="{NO}" stroke-width="3"/>')
                o.append(t(x + bw / 2, YB - 7, "0", 13, NO, anc="middle", bold=True))
            # 분모 — 그 면이 몇 자인가. 수가 아니라 자릿수만 쓴다(천 단위)
            o.append(t(x + bw / 2, YB + 17, f"{bd/1000:.1f}" if bd else "0",
                       10.5, col, anc="middle", op=.55))
        o.append(t(cx, YB + 38, nm, 12.5, INK, anc="middle", op=.85))

    o.append(f'<line x1="{X0}" y1="{YB}" x2="{X1}" y2="{YB}" stroke="{GRID}" stroke-width="1.5"/>')

    # 5·10 을 묶는다 — 이 그림이 하는 주장 하나
    for c in ("5", "10"):
        i = [k for k, (cc, _) in enumerate(R.CHS) if cc == c][0]
        cx = X0 + step * (i + .5)
        o.append(f'<line x1="{cx:.1f}" y1="{YB + 46}" x2="{cx:.1f}" y2="{YB + 58}" '
                 f'stroke="{NO}" stroke-width="1.5" stroke-opacity=".7"/>')
    i5 = [k for k, (cc, _) in enumerate(R.CHS) if cc == "5"][0]
    i10 = [k for k, (cc, _) in enumerate(R.CHS) if cc == "10"][0]
    x5, x10 = X0 + step * (i5 + .5), X0 + step * (i10 + .5)
    o.append(f'<line x1="{x5:.1f}" y1="{YB + 58}" x2="{x10:.1f}" y2="{YB + 58}" '
             f'stroke="{NO}" stroke-width="1.5" stroke-opacity=".7"/>')
    o.append(t((x5 + x10) / 2, YB + 76, "이 두 장에는 「**이름:**」 꼴 대사가 한 줄도 없다", 13, NO,
               anc="middle", bold=True))

    # 머리 — 한 줄로
    o.append(t(X0 - 12, 42, "감정이 선 면 둘", 23, INK, bold=True))
    o.append(t(X0 - 12, 68,
               f"대사 {sum(talk.values())} + 지문 {sum(narr.values())} = {sum(talk.values())+sum(narr.values())}"
               "  ·  막대 아래 작은 수 = 그 면의 글자 수(천 자)", 13.5, GRID))
    # 범례 — 글자 둘. 새 그림말을 안 만든다
    for k, (lab, col) in enumerate((("대사", INK), ("지문", HI))):
        o.append(f'<rect x="{X1 - 150 + k * 78}" y="34" width="13" height="13" fill="{col}"/>')
        o.append(t(X1 - 132 + k * 78, 46, lab, 13, col))

    o.append(t(X0 - 12, H - 14,
               f"실측 {DREW} · 공개면 chapters/ · 자 scripts/09_rotor_stator.py "
               "(씨앗 열다섯 칸) · 「다른 입」과 인용은 안 센다", 11.5, GRID))

    head = ['<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" font-family="Apple SD Gothic Neo, Noto Sans CJK KR, '
            f'Noto Sans KR, Helvetica Neue, Helvetica, Arial, sans-serif">',
            f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    open(OUT_SVG, "w", encoding="utf-8").write("\n".join(head + o) + "\n</svg>")
    subprocess.run(["rsvg-convert", "-w", str(W), OUT_SVG, "-o", OUT_PNG], check=True)
    print(f"PNG {OUT_PNG} ({os.path.getsize(OUT_PNG)/1024:.0f} kB)")
    print("대사 " + " ".join(f"{c}:{talk[c]}" for c, _ in R.CHS))
    print("지문 " + " ".join(f"{c}:{narr[c]}" for c, _ in R.CHS))


if __name__ == "__main__":
    main()
