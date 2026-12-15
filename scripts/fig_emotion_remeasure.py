#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""감정 판 재측정의 **전 ─ 후** 한 장.

전 = 2026-10-29 치(커밋 `e319b00` 의 `const DATA`) · 후 = 지금 파일의 `const DATA`.
⚠️ 「전」을 손으로 베끼지 않는다 — `git show` 로 그날 파일에서 읽는다. 베끼면 그림만 늙는다.
⚠️ SVG 에 `**` 를 적으면 **글자로 찍힌다** — 강조는 낱말로.
"""
import os, re, subprocess, sys

BEFORE_SHA = "e319b00"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "img", "book", "emotion_remeasure")

POS = ["inspired", "surprised", "loving", "happy", "calm", "proud"]
NEG = ["nervous", "desperate", "afraid", "angry", "sad", "guilty"]
KO = {"inspired":"영감","surprised":"놀람","loving":"사랑","happy":"기쁨","calm":"평온",
      "proud":"자긍","nervous":"불안","desperate":"절박","afraid":"두려움","angry":"분노",
      "sad":"슬픔","guilty":"죄책"}
SYM = {1: "🪞", 2: "🔭", 3: "💒", 4: "⏱️", 5: "🐀",
       6: "🦋", 7: "🧅", 8: "🌫️", 9: "🐦‍⬛", 10: "🧫"}

W, H = 1680, 860
BG, INK, GRID = "#090c15", "#E9E4D8", "#232A3A"
DIM, OLD, NEW, WARN = "#6E7585", "#5B9BD5", "#E8BC5C", "#FF6F63"
FONT = "'Helvetica Neue',Helvetica,Arial,sans-serif"


def _block(h: str, name: str) -> str:
    i = h.index("const %s = {" % name)
    j = h.index("{", i)
    d = 0
    for k in range(j, len(h)):
        if h[k] == "{":
            d += 1
        elif h[k] == "}":
            d -= 1
            if d == 0:
                return h[j:k + 1]
    raise ValueError("%s 블록이 안 닫힌다" % name)


def temps(html: str, name: str = "DATA") -> dict:
    """장마다 화자들의 온도 평균. 온도 = 양 여섯 평균 − 음 여섯 평균."""
    b = _block(html, name)
    out = {}
    for m in re.finditer(r"(?:^|\n)\s*(\d+):\s*\{", b):
        ch, j, d = int(m.group(1)), b.index("{", m.end() - 1), 0
        for k in range(j, len(b)):
            if b[k] == "{":
                d += 1
            elif b[k] == "}":
                d -= 1
                if d == 0:
                    seg = b[j:k + 1]
                    break
        vals = []
        for sp in ("da", "se", "seda"):
            mm = re.search(r"(?:^|[\s,{])%s:\s*\{([^}]*)\}" % sp, seg)
            if not mm:
                continue
            ax = dict((a, int(v)) for a, v in re.findall(r"(\w+):\s*(\d+)", mm.group(1)))
            if len(ax) < 12:
                continue
            vals.append(sum(ax[k2] for k2 in POS) / 6.0 - sum(ax[k2] for k2 in NEG) / 6.0)
        if vals:
            out[ch] = (sum(vals) / len(vals), len(vals))
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tx(x, y, s, size=15, fill=INK, anchor="start", weight="400", op=1.0):
    return ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" fill="%s" '
            'text-anchor="%s" font-weight="%s" opacity="%s">%s</text>'
            % (x, y, FONT, size, fill, anchor, weight, op, esc(s)))


def panel(o, x0, y0, w, hh, title, sub, data, colour, other=None,
          other_label="", gapname=None):
    o.append(tx(x0, y0 - 26, title, 21, INK, weight="600"))
    o.append(tx(x0, y0 - 6, sub, 13.5, DIM))
    lo, hi = -40.0, 30.0
    yf = lambda t: y0 + hh * (hi - t) / (hi - lo)
    xf = lambda c: x0 + w * (c - 1) / 9.0
    for t in (-40, -20, 0, 20):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>'
                 % (x0, yf(t), x0 + w, yf(t), INK if t == 0 else GRID))
        o.append(tx(x0 - 10, yf(t) + 4, "%+d" % t, 12, DIM, anchor="end"))
    if other:
        pts = " ".join("%.1f,%.1f" % (xf(c), yf(other[c][0])) for c in sorted(other))
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2" '
                 'stroke-dasharray="5 5" opacity=".55"/>' % (pts, OLD))
        for c in sorted(other):
            o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="none" stroke="%s" '
                     'stroke-width="1.6" opacity=".6"/>' % (xf(c), yf(other[c][0]), OLD))
        if other_label:
            o.append(tx(x0 + w, y0 - 6, other_label, 13, OLD, anchor="end"))
    pts = " ".join("%.1f,%.1f" % (xf(c), yf(data[c][0])) for c in sorted(data))
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3.2"/>' % (pts, colour))
    for c in sorted(data):
        t, n = data[c]
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>'
                 % (xf(c), yf(t), 7 if n > 1 else 4.5, colour))
        # ⚠️ 라벨을 늘 위에 두면 골짜기에서 선에 묻힌다 — 2026-12-15 에 한 번 그렇게 찍었다.
        #    아래로 내릴 자리는 「음수」가 아니라 **이웃보다 낮은 칸**이다(골짜기).
        nb = [data[k][0] for k in (c - 1, c + 1) if k in data]
        below = all(t <= x for x in nb) if nb else False
        o.append(tx(xf(c), yf(t) + (24 if below else -14), "%+.0f" % t,
                    12.5, colour, anchor="middle", weight="600"))
        if gapname and c in gapname:
            o.append(tx(xf(c), yf(t) + (42 if below else -32), gapname[c], 11.5,
                        WARN, anchor="middle", op=.85))
        o.append(tx(xf(c), y0 + hh + 24, SYM[c], 19, INK, anchor="middle"))
        o.append(tx(xf(c), y0 + hh + 42, "%d장" % c, 11.5, DIM, anchor="middle"))


def gaps(html):
    """장마다 **가장 큰 모자람** 한 축의 이름. 사전이 없는 칸은 비워 둔다."""
    b_p, b_d = _block(html, "PRIOR"), _block(html, "DATA")

    def recs(b):
        o = {}
        for m in re.finditer(r"(?:^|\n)\s*(\d+):\s*\{", b):
            ch, j, d = int(m.group(1)), b.index("{", m.end() - 1), 0
            for k in range(j, len(b)):
                if b[k] == "{":
                    d += 1
                elif b[k] == "}":
                    d -= 1
                    if d == 0:
                        seg = b[j:k + 1]
                        break
            for sp in ("da", "se", "seda"):
                mm = re.search(r"(?:^|[\s,{])%s:\s*\{([^}]*)\}" % sp, seg)
                if mm:
                    ax = dict((a, int(v)) for a, v in re.findall(r"(\w+):\s*(\d+)", mm.group(1)))
                    if len(ax) >= 12:
                        o[(ch, sp)] = ax
        return o

    P_, D_ = recs(b_p), recs(b_d)
    out = {}
    for ch in range(1, 11):
        worst = None
        for sp in ("da", "se", "seda"):
            if (ch, sp) not in P_ or (ch, sp) not in D_:
                continue
            pr, da = P_[(ch, sp)], D_[(ch, sp)]
            for a in POS + NEG:
                g = da[a] - pr[a]
                if worst is None or g < worst[0]:
                    worst = (g, a)
        if worst and worst[0] <= -15:
            out[ch] = "%s %d" % (KO[worst[1]], worst[0])
    return out


def main():
    cur = open(os.path.join(ROOT, "interactive", "emotion.html"), encoding="utf-8").read()
    old_html = subprocess.run(["git", "show", "%s:interactive/emotion.html" % BEFORE_SHA],
                              cwd=ROOT, capture_output=True, text=True, check=True).stdout
    prior, after = temps(cur, "PRIOR"), temps(cur, "DATA")
    before = temps(old_html)
    if len(after) != 10 or len(before) != 10:
        print("열 장이 다 안 잡힌다 — 전 %d · 후 %d" % (len(before), len(after)))
        sys.exit(1)

    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
         % (W, H, W, H), '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)]
    o.append(tx(60, 52, "감정 판 — 먼저 적은 것과 나중에 잰 것 (온도 = 양 여섯 평균 − 음 여섯 평균)",
                26, INK, weight="700"))
    o.append(tx(60, 78, "큰 점 = 두 입을 다 잰 장 · 작은 점 = 한 입만 잰 장 · 속 빈 점 = 맞댈 짝이 없는 칸",
                14, DIM))

    pw, ph = 700, 500
    panel(o, 95, 175, pw, ph, "빚 — 사전믿음과 사후",
          "두 선 사이 세로 간격이 곧 빚이다", after, NEW,
          other=prior, other_label="점선 = 사전믿음(사람이 쓴다)", gapname=gaps(cur))
    panel(o, 895, 175, pw, ph, "자 — 10-29 측정과 12-15 측정",
          "같은 사후를 두 번 잰 것이라 빚이 아니다", after, NEW,
          other=before, other_label="점선 = 2026-10-29 치")

    y = 740
    o.append(tx(60, y, "두 판을 섞지 마라", 17, INK, weight="600"))
    o.append(tx(60, y + 26,
                "왼쪽은 「먼저 적은 것을 맞췄나」를 재고, 오른쪽은 「자가 흔들렸나」를 잰다 — "
                "오른쪽만 그려 두면 빚이 지면에서 사라진다", 14.5, INK, op=.85))
    o.append(tx(60, y + 50,
                "사전 16칸 · 사후 19칸 · 똑같은 칸 0 · 모자람 합 137.6 · 넘침 합 74.5 · "
                "7·8·9장 다는 사후만 섰다(사전은 사람이 쓰는 칸이다)", 14.5, WARN, op=.9))
    o.append("</svg>")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT + ".svg", "w", encoding="utf-8").write("\n".join(o))
    r = subprocess.run(["rsvg-convert", "-w", str(W), OUT + ".svg", "-o", OUT + ".png"],
                       capture_output=True)
    print("그렸다 → img/book/emotion_remeasure.svg" + (" + .png" if r.returncode == 0 else " (PNG 실패)"))


if __name__ == "__main__":
    main()
