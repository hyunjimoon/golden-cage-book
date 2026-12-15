#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""자가 바뀌기 **전과 후**를 한 장에.

2026-12-15 룰링 — `.py` 를 고치는 커밋에는 **전/후를 보여 주는 예시 그림**을 같이 붙인다.
까닭: 자를 고친 커밋은 글로 읽으면 「무엇이 달라졌나」가 안 보인다. 수가 움직인 자리를
그림으로 두면 석 달 뒤에도 `--oneline` 밖에서 판단할 수 있다.

이 그림이 보이는 것 — `09_rotor_stator.py` 에 `SIGN`·`temper()` 가 선 전과 후.
  전: 묶음 열다섯 적중 **횟수**. 방향이 없어 감정 판의 온도와 **포갤 수 없다**.
  후: 같은 수에 부호를 먹여 **온도 한 줄**로 접고, 모델 온도와 같은 축에 겹친다.
"""
import importlib.util as u
import io
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
BG, INK, GRID, HI, DIM = "#090c15", "#E9E4D8", "#232A3A", "#E8BC5C", "#6E7585"
MOD, SEED, WARN = "#5B9BD5", "#E08A3C", "#FF6F63"
W, H = 1680, 1048
POS = ["inspired", "surprised", "loving", "happy", "calm", "proud"]
NEG = ["nervous", "desperate", "afraid", "angry", "sad", "guilty"]


def rotor():
    s = u.spec_from_file_location("_rt", os.path.join(HERE, "09_rotor_stator.py"))
    m = u.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def model_temp():
    """감정 판이 그리는 온도 — 장마다 선 입들의 평균."""
    h = io.open(os.path.join(ROOT, "interactive", "emotion.html"), encoding="utf-8").read()
    blk = h[h.index("const DATA = {"):]
    out = {}
    for ch in range(1, 11):
        seg = re.search(r"\n  %d: \{(.*?)\n  \}," % ch, blk, re.S)
        if not seg:
            continue
        ts = []
        # ⚠️ 열쇠 앞을 막지 않으면 `da:` 가 **`seda:` 안의 da** 를 집는다 —
        #    그러면 6~10장에서 다와 세다가 똑같은 값으로 나와 「두 입이 일치한다」는
        #    그럴듯한 거짓이 선다. 2026-12-15 에 이 함정에 한 번 빠졌다.
        for mm in re.finditer(r"(?:^|[\s,{])(da|se|seda):\{([^}]*)\}", seg.group(1)):
            d = {k: int(v) for k, v in re.findall(r"(\w+):(\d+)", mm.group(2))}
            if all(a in d for a in POS + NEG):
                ts.append(sum(d[a] for a in POS) / 6 - sum(d[a] for a in NEG) / 6)
        if ts:
            out[ch] = sum(ts) / len(ts)
    return out


def seed_temp(m):
    """이 자가 뱉는 온도 — 대사와 지문을 합쳐 글자 천 자당 (양 − 음)."""
    _per, _prof, _ev, vec, body = m.measure()
    raw, out = {}, {}
    for ch in range(1, 11):
        tot, chars = [0] * 15, 0
        for who in ("다", "세", "세다", "지문"):
            v = vec.get((str(ch), who))
            if v:
                tot = [a + b for a, b in zip(tot, v)]
                chars += body.get((str(ch), who), 0)
        raw[ch] = tot
        out[ch] = m.temper(tot, chars)
    return raw, out


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tx(x, y, t, sz, col, bold=False, anc="start", op=1.0):
    return (f'<text x="{x}" y="{y}" font-size="{sz}" fill="{col}" opacity="{op}" '
            f'text-anchor="{anc}"{" font-weight=\"700\"" if bold else ""}>{esc(str(t))}</text>')


def build():
    m = rotor()
    mod, (raw, sd) = model_temp(), seed_temp(m)
    chs = [c for c in range(1, 11) if c in mod and sd.get(c) is not None]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="Apple SD Gothic Neo, Noto Sans CJK KR, '
         f'Noto Sans KR, sans-serif">', f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    o.append(tx(54, 58, "묶음 열다섯에 부호를 달면, 세던 자가 겹쳐 볼 수 있는 자가 된다", 30, INK, bold=True))
    o.append(tx(54, 92, "같은 원고 · 같은 적중 수. 달라진 것은 부호 하나뿐이다.", 16.5, INK, op=.62))

    # ── 전 — 횟수 막대. 방향이 없다
    LX, TY = 54, 150
    o.append(tx(LX, TY, "전 — 묶음별 적중 횟수", 21, DIM, bold=True))
    o.append(tx(LX, TY + 26, "열다섯 칸이 서 있지만 「어느 쪽으로」 선지는 안 적힌다 — 그래서 감정 판의 온도와 포갤 수 없다.", 15, DIM, op=.85))
    names = [c[0] for c in m.CLUSTERS]
    # ⚠️ 한 장만 그리면 빈 그림이 된다 — 1장은 열다섯 중 둘만 선다. 열 장을 합쳐야 자가 보인다.
    one = [sum(raw[c][i] for c in raw) for i in range(15)]
    mx = max(one) or 1
    for i, (nm, v) in enumerate(zip(names, one)):
        x = LX + i * 105
        hgt = int(86 * v / mx)
        o.append(f'<rect x="{x}" y="{TY + 150 - hgt}" width="46" height="{hgt}" '
                 f'fill="{DIM}" opacity=".75"/>')
        o.append(tx(x + 23, TY + 140 - hgt, v, 13.5, DIM, anc="middle", op=.95))
        o.append(f'<g transform="translate({x + 23},{TY + 160}) rotate(38)">'
                 + tx(0, 0, nm, 13, DIM, op=.85) + '</g>')
    o.append(tx(LX, TY + 258, "열 장을 다 합쳐도 「어느 쪽으로」가 없다 — "
                "감정 판의 「1장 23.5 덥다」와 맞댈 수가 없다", 14.5, WARN, op=.95))

    # ── 후 — 온도 두 선
    BY = 540
    o.append(tx(LX, BY, "후 — 온도 두 선을 한 축에", 21, INK, bold=True))
    o.append(tx(LX, BY + 26, "부호가 서자 이 자도 온도를 뱉는다. 비로소 어느 쪽이 맞는지 물을 수 있다 — 두 선은 제 최대값으로 각각 폈다 — 세기가 아니라 꼴과 부호를 본다.",
                15, INK, op=.7))
    PX, PY, PW, PH = LX + 70, BY + 70, 1420, 300
    mid = PY + PH / 2
    o.append(f'<line x1="{PX}" y1="{mid}" x2="{PX + PW}" y2="{mid}" stroke="{GRID}" stroke-width="1.5"/>')
    o.append(tx(PX - 14, mid + 5, "0", 14, DIM, anc="end"))
    amx = max(abs(v) for v in list(mod.values()))
    smx = max(abs(v) for v in sd.values() if v is not None) or 1

    def pt(i, v, scale):
        return (PX + i * (PW / (len(chs) - 1)), mid - (PH / 2 - 16) * v / scale)

    for key, col, scale, lab in ((mod, MOD, amx, "모델 온도"), (sd, SEED, smx, "씨앗 온도")):
        pts = [pt(i, key[c], scale) for i, c in enumerate(chs)]
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3"/>'
                 % (" ".join(f"{x:.1f},{y:.1f}" for x, y in pts), col))
        for x, y in pts:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{col}"/>')
        o.append(tx(pts[-1][0] + 14, pts[-1][1] + 5, lab, 15, col, bold=True))
    clash = [c for c in chs if (mod[c] > 0) != (sd[c] > 0)]
    for c in clash:
        x, _ = pt(chs.index(c), 0, 1)
        o.append(f'<rect x="{x - 26}" y="{PY - 6}" width="52" height="{PH + 12}" '
                 f'fill="{WARN}" opacity=".10"/>')
    for i, c in enumerate(chs):
        x, _ = pt(i, 0, 1)
        o.append(tx(x, PY + PH + 30, f"{c}장", 15, WARN if c in clash else INK,
                    anc="middle", op=1 if c in clash else .75))
    o.append(tx(LX, PY + PH + 76,
                f"겹친 장 {len(chs)} · 상관 r = {corr(mod, sd, chs):+.2f} · "
                f"부호가 갈리는 장 {len(clash)}/{len(chs)}(붉은 칸)", 17, HI, bold=True))
    o.append(tx(LX, PY + PH + 104,
                "두 자는 아직 거의 다른 것을 잰다. 이 수가 이 고침의 값이다 — "
                "어제까지는 어느 쪽이 맞는지 물을 수조차 없었다.", 15, INK, op=.7))
    o.append("</svg>")
    return "\n".join(o)


def corr(a, b, chs):
    xs = [a[c] for c in chs]
    ys = [b[c] for c in chs]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sx = sum((x - mx) ** 2 for x in xs) ** .5
    sy = sum((y - my) ** 2 for y in ys) ** .5
    return cov / (sx * sy) if sx and sy else 0.0


if __name__ == "__main__":
    d = os.path.join(ROOT, "img", "book")
    os.makedirs(d, exist_ok=True)
    svg = os.path.join(d, "rotor_sign.svg")
    io.open(svg, "w", encoding="utf-8").write(build())
    subprocess.run(["rsvg-convert", "-w", str(W), svg,
                    "-o", os.path.join(d, "rotor_sign.png")], check=True)
    print("🌡️ 부호 전/후 한 장 — img/book/rotor_sign.png")
