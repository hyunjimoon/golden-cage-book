#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""감정 판 재측정의 **전 ─ 후** 한 장.

전 = `BEFORE_SHA` 커밋의 `const DATA` · 후 = 지금 파일의 `const DATA`.
⚠️ 「전」을 손으로 베끼지 않는다 — `git show` 로 그날 파일에서 읽는다. 베끼면 그림만 늙는다.
⚠️ **날짜·채점자·합계를 손으로 적지 않는다**(2026-12-17). 전에는 "10-29 측정과 12-15 측정"과
   모자람 합 137.6 이 글자로 박혀 있어서, 다시 재면 그림이 **옛 수를 새 그림에 찍었다.**
   이제 둘 다 각 파일의 `const MEASURED` 와 `const PRIOR`·`const DATA` 에서 읽어 센다.
⚠️ SVG 에 `**` 를 적으면 **글자로 찍힌다** — 강조는 낱말로.
"""
import os, re, subprocess, sys

BEFORE_SHA = "e5b5fe8"   # 2026-12-15 측정 (그전 판은 e319b00 = 10-29)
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


def measured(html: str) -> tuple:
    """(잰 날, 채점자). 없으면 빈 문자열 — 띠가 없던 판에서 읽을 때가 그렇다."""
    m = re.search(r"const MEASURED = \{([\s\S]*?)\n\};", html)
    if not m:
        return ("", "")
    d = re.search(r"date:'([^']*)'", m.group(1))
    b = re.search(r"by:'([^']*)'", m.group(1))
    return (d.group(1) if d else "", b.group(1) if b else "")


def ledger(html: str) -> str:
    """사전·사후를 맞댄 장부 한 줄. 손으로 적지 않는다 — 블록에서 센다."""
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
    both = sorted(set(P_) & set(D_))
    short = sum(max(0, P_[k][a] - D_[k][a]) for k in both for a in POS + NEG) / 12.0
    over = sum(max(0, D_[k][a] - P_[k][a]) for k in both for a in POS + NEG) / 12.0
    same = sum(1 for k in both if all(P_[k][a] == D_[k][a] for a in POS + NEG))
    only = sorted(set(D_) - set(P_))
    tail = ("· %s는 사후만 섰다(사전은 사람이 쓰는 칸이다)"
            % " · ".join("%d장 %s" % (c, {"da": "다", "se": "세", "seda": "세다"}[sp])
                         for c, sp in only)) if only else ""
    return ("사전 %d칸 · 사후 %d칸 · 똑같은 칸 %d · 모자람 합 %.1f · 넘침 합 %.1f %s"
            % (len(P_), len(D_), same, short, over, tail))


def shift(before: dict, after: dict) -> float:
    """두 판의 온도 평균 차. 한 판이 통째로 뜨거우면 그건 원고가 아니라 **채점자**다."""
    ks = sorted(set(before) & set(after))
    return sum(after[k][0] - before[k][0] for k in ks) / len(ks)


def corr(before: dict, after: dict) -> float:
    """두 판의 **모양**이 같은가. 1 에 가까우면 순위는 안 흔들렸고 높이만 옮겨간 것이다."""
    ks = sorted(set(before) & set(after))
    xs = [before[k][0] for k in ks]
    ys = [after[k][0] for k in ks]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sx = sum((x - mx) ** 2 for x in xs) ** .5
    sy = sum((y - my) ** 2 for y in ys) ** .5
    return cov / (sx * sy) if sx and sy else 0.0


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# 2026-12-18 — 장 상징이 PNG 에서 흰 뭉치로 구워졌다. 까닭은 글꼴 목록이 **있다는 것**
# 자체였다: font-family 를 적으면 rsvg 가 그 목록 안에서만 고르고 이모지로 안 넘어간다.
# 같은 기계 같은 rsvg 로 `chapter_wheel` 은 색까지 제대로 굽는데, 그 자는 font-family 를
# 아예 안 적어 fontconfig 가 스스로 찾게 둔다. 그래서 상징 줄만 그 꼴로 맞춘다.
# ⚠️ 이모지 글꼴을 목록에 **보태는** 것으로는 안 고쳐진다 — 한 번 해 보고 그대로였다.
def tx(x, y, s, size=15, fill=INK, anchor="start", weight="400", op=1.0, font=FONT):
    fam = ' font-family="%s"' % font if font else ""
    return ('<text x="%.1f" y="%.1f"%s font-size="%s" fill="%s" '
            'text-anchor="%s" font-weight="%s" opacity="%s">%s</text>'
            % (x, y, fam, size, fill, anchor, weight, op, esc(s)))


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
        o.append(tx(xf(c), y0 + hh + 24, SYM[c], 19, INK, anchor="middle", font=None))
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
    d_old, by_old = measured(old_html)
    d_new, by_new = measured(cur)
    same_scorer = bool(by_old) and by_old == by_new
    panel(o, 895, 175, pw, ph,
          "자 — %s 측정과 %s 측정" % (d_old[5:] or BEFORE_SHA, d_new[5:] or "지금"),
          # ⚠️ 수를 여기 붙이면 오른쪽 끝의 「점선 = …」 라벨과 겹친다(2026-12-17 실측).
          #    두 글자줄이 같은 y 에 서니, 긴 쪽을 아래 장부 줄로 내린다.
          "같은 사후를 두 번 잰 것이라 빚이 아니다 — %s"
          % ("채점자는 같다" if same_scorer else "다만 채점자가 갈렸다"),
          after, NEW, other=before,
          other_label="점선 = %s 치%s" % (d_old or BEFORE_SHA,
                                        "" if same_scorer else " (%s)" % (by_old or "채점자 미기록")))

    y = 740
    o.append(tx(60, y, "두 판을 섞지 마라", 17, INK, weight="600"))
    o.append(tx(60, y + 26,
                "왼쪽은 「먼저 적은 것을 맞췄나」를 재고, 오른쪽은 「자가 흔들렸나」를 잰다 — "
                "오른쪽만 그려 두면 빚이 지면에서 사라진다", 14.5, INK, op=.85))
    o.append(tx(60, y + 50, ledger(cur), 14.5, WARN, op=.9))
    if not same_scorer:
        # ⚠️ 한 줄에 다 적으면 W=1680 밖으로 나가 끝말이 잘린다(2026-12-17 실측). 두 줄로 쓴다.
        o.append(tx(60, y + 74,
                    "오른쪽 두 선 사이에는 원고의 차와 채점자의 차가 같이 들어 있다 — "
                    "%s %s 에서 %s %s 로 갈렸다"
                    % (d_old or BEFORE_SHA, by_old or "채점자 미기록", d_new, by_new),
                    14.5, OLD, op=.95))
        o.append(tx(60, y + 96,
                    "모양 상관 %+.2f · 온도 평균 %+.1f — 1 에 가까우면 순위는 안 흔들렸고 높이만 옮겨간 것이다. "
                    "한 선만 보고 「원고가 움직였다」고 읽지 마라"
                    % (corr(before, after), shift(before, after)),
                    14.5, OLD, op=.95))
    o.append("</svg>")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT + ".svg", "w", encoding="utf-8").write("\n".join(o))
    # 2026-12-18 — 장 상징이 PNG 에서 흰 silhouette 으로 구워졌다. rsvg 는 글리프를 찾기는
    # 하는데 색 글꼴(sbix·CBDT)을 못 칠한다. font-family 를 고쳐도, 이모지 글꼴을 보태도
    # 그대로였다 — 둘 다 해 봤다. 고친 길은 **굽는 손을 바꾸는 것**이고, 같은 저장소의
    # gen_chapter_wheel.py 가 이미 그 길로 색까지 제대로 굽고 있었다.
    CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    png, how = OUT + ".png", None
    if os.path.exists(CHROME):
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--screenshot=" + png,
                        "--window-size=%d,%d" % (W, H), "--hide-scrollbars",
                        "--default-background-color=FFFFFFFF",
                        "file://" + os.path.abspath(OUT + ".svg")], capture_output=True)
        how = "chrome" if os.path.exists(png) else None
    if how is None:                      # 크롬이 없으면 상징은 흑백이 된다
        r = subprocess.run(["rsvg-convert", "-w", str(W), OUT + ".svg", "-o", png],
                           capture_output=True)
        how = "rsvg(상징 흑백)" if r.returncode == 0 else None
    print("그렸다 → img/book/emotion_remeasure.svg" + (" + .png [%s]" % how if how else " (PNG 실패)"))


if __name__ == "__main__":
    main()
