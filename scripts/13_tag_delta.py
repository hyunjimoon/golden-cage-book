#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""두 판을 한 자 위에 놓는다 — 태그 둘의 거울짝(야성)과 감정을 한 장에 그린다.

쓰는 법:  python3 13_tag_delta.py [옛태그] [새태그]
          python3 13_tag_delta.py 원고-2026-11-22 원고-2026-12-03

재는 자 셋 — 셋 다 이 저장소 안에 있다(SSOT, 여기선 부를 뿐 다시 안 짓는다):
  ① 거울짝 = yaseong_core.py        장 하나가 미는 힘(길이·어휘 희귀도·표기 전환·화행)
  ② 감정   = 09_rotor_stator.py     대사에서 감정 낱말 열다섯 칸
  ③ 제사 빚 = 14_epigraph_debt.py    연이 연 감각을 본문이 갚았나 (5~10장)

── 왜 「한 자 위에」인가 (2026-12-04 실측) ───────────────────────────
  yaseong_core 의 자(GM·GS·음절 bigram 말뭉치)는 **넘긴 열 장으로 매번 다시 맞춰진다.**
  그래서 옛 판을 따로 돌리고 새 판을 따로 돌려 빼면, 원고가 민 몫과 자가 민 몫이 한 수에
  섞인다 — 같은 글을 자만 바꿔 재 보니 장 하나가 최대 **0.045** 움직였다.
  그래서 한 장마다 **옛 본문과 새 본문을 한 run 에 같이 넣는다.** 한 줄 안의 두 점은
  같은 자 위에 선다.
  감정 자는 씨앗이 고정이라 이 함정이 없다. 대신 **분모**가 필요하다 — 열하루 사이에
  대사가 두 배로 늘었으므로, 적중 수가 아니라 「대사 1,000자에 몇 개」로 본다.

⚠️ 입체 금지 — 값은 공통 눈금 위 위치로만 (CLAUDE.md).
⚠️ 장 이름은 글자상징으로 — 이모지는 파일명·moc 에만 (2026-12-04 룰링).
"""
import os, re, sys, glob, shutil, subprocess, importlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from yaseong_core import load, stats, GLOBAL

OLD_TAG = sys.argv[1] if len(sys.argv) > 1 else "원고-2026-11-22"
NEW_TAG = sys.argv[2] if len(sys.argv) > 2 else "원고-2026-12-03"
WORK    = os.environ.get("WORK") or os.path.join("/tmp", "13_tag_delta")
# 파일 이름이 「어느 두 판인가」를 지고 다닌다 — 릴리스 자산으로 올라가면 이름이 곧 주소다.
SPAN    = "_".join(re.findall(r"\d{4}-\d{2}-\d{2}", OLD_TAG + " " + NEW_TAG)) or "두판"
STEM    = f"13_tag_delta_{SPAN}"
OUT_SVG = os.path.join(HERE, STEM + ".svg")
OUT_PNG = os.path.join(HERE, STEM + ".png")
OUT_MD  = os.path.join(HERE, STEM + "_릴리스.md")
# 릴리스에 자산으로 올리면 이 주소에서 바로 걸린다(커밋 안 해도 산다).
IMG_URL = (f"https://github.com/hyunjimoon/golden-cage-book/releases/download/"
           f"{__import__('urllib.parse', fromlist=['quote']).quote(NEW_TAG)}/{STEM}.png")
DREW    = os.environ.get("DREW") or datetime.date.today().isoformat()

# 짝색 — 정전은 CLAUDE.md §짝색(1↔6 파랑 · 2↔7 보라 · 3↔8 빨강 · 4↔9 초록 · 5↔10 노랑).
# 어두운 바닥에서 읽히도록 밝기만 올린 값이다. 색의 뜻(어느 짝인가)은 그대로다.
PAIR = {1: "#4D7BFF", 2: "#9A6BD8", 3: "#F0605A", 4: "#53B86A", 5: "#E8BC5C"}
BG, INK, GRID, HI, DIM = "#0B0B0C", "#EDE7DC", "#242422", "#E8BC5C", "#6E6A62"
NAME = {1: "1 거울", 2: "2 망원경", 3: "3 색유리", 4: "4 시계", 5: "5 101₂호",
        6: "6 나비", 7: "7 튤립구근", 8: "8 안개", 9: "9 까마귀", 10: "10 101₃호"}
CH = [str(i) for i in range(1, 11)]

# ── 판 둘을 푼다 ─────────────────────────────────────────────────────
def unpack(tag):
    d = os.path.join(WORK, tag)
    if not os.path.isdir(os.path.join(d, "chapters")):
        os.makedirs(d, exist_ok=True)
        tar = subprocess.run(["git", "-C", ROOT, "archive", tag, "chapters/"],
                             stdout=subprocess.PIPE, check=True).stdout
        subprocess.run(["tar", "-x", "-C", d], input=tar, check=True)
    return os.path.join(d, "chapters")

A_DIR, B_DIR = unpack(OLD_TAG), unpack(NEW_TAG)

def pick(d, ch):
    c = sorted(glob.glob(os.path.join(d, f"ch{ch}_*.md")))
    if ch == "10": c = [p for p in c if "epilogue" not in p]
    assert len(c) == 1, f"{d} ch{ch} 가 하나로 안 잡힌다: {c}"
    return c[0]

# ── ① 거울짝 — 한 장마다 옛·새를 한 run 에 같이 넣는다 ────────────────
#   거울짝 하나를 보려면 **네 수**가 한 자 위에 있어야 한다 — 옛 a · 옛 b · 새 a · 새 b.
#   그래서 장마다 따로 돌리지 않고 **스무 장을 한 run 에 통째로** 넣는다.
WD = os.path.join(WORK, "_한자위에")
shutil.rmtree(WD, ignore_errors=True); os.makedirs(WD)
for ch in CH:
    shutil.copy(pick(B_DIR, ch), os.path.join(WD, f"NEW_{ch}.md"))
    shutil.copy(pick(A_DIR, ch), os.path.join(WD, f"OLD_{ch}.md"))
files = [(f"{t_}_{c}.md", "", "") for t_ in ("OLD", "NEW") for c in CH]
_docs, measure = load(WD + "/", files)
YA = {c: {"o": stats(measure(f"OLD_{c}.md"), GLOBAL)["density"],
          "n": stats(measure(f"NEW_{c}.md"), GLOBAL)["density"]} for c in CH}
shutil.rmtree(WD, ignore_errors=True)

# ── ② 감정 — 씨앗이 고정이라 두 판을 그냥 재도 같은 자다. 분모를 같이 받는다 ──
R = importlib.import_module("09_rotor_stator")
# ── ③ 제사 빚 — 씨앗 고정이라 두 판을 그냥 재도 같은 자다 (2026-12-12 들임) ──
#   왜 들였나 — 12-03↔12-12 에 ①은 다섯 중 넷이 제 잡음 안이었고 ②는 대사가 ×1.0 이라
#   물을 것이 없었다. 그 아흐레에 **혼자 크게 움직인 자**가 이것이다(공개면 6 ➔ 3).
EPD = importlib.import_module("14_epigraph_debt")
def emo(d):
    R.SRC = d
    per, _prof, _ev, _vec, body = R.measure()
    out = {}
    for ch in CH:
        h = sum(per[(ch, w)] for w, _c in R.CAST)
        b = sum(body[(ch, w)] for w, _c in R.CAST)
        out[ch] = {"hit": h, "body": b, "dens": (1000.0 * h / b) if b else None}
    return out
EA, EB = emo(A_DIR), emo(B_DIR)
PA, PB = EPD.measure(A_DIR), EPD.measure(B_DIR)
PCH = [c for c in EPD.CH if c in PA and c in PB]      # 시 연으로 여는 장만 (5~10)
pa_t, pb_t = (sum(len(PA[c]["debt"]) for c in PCH),
              sum(len(PB[c]["debt"]) for c in PCH))

# ── 그리기 ───────────────────────────────────────────────────────────
# 해상도 규칙 — 자릿수는 **그 자리를 벌 때만** 쓴다.
#   야성 거리는 0.05 단위로 움직이므로 소수 둘, 감정 밀도는 0~3.5 범위라 소수 하나,
#   대사량은 「몇 자」가 아니라 **몇 배 늘었나**가 읽을 값이라 ×N.N 로 적는다.
W, LX = 1480, 46
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def t(x, y, s, sz, col, bold=False, anc="start", op=1.0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" fill="{col}" '
            f'text-anchor="{anc}" opacity="{op}"'
            f'{" font-weight=\"700\"" if bold else ""}>{esc(str(s))}</text>')
def dot(x, y, r, fill, col, wd=2.0):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{col}" stroke-width="{wd}"/>'

o = []
PAIRS = [(1, 6), (2, 7), (3, 8), (4, 9), (5, 10)]
X0, X1 = 330, 1090
OD, ND = "전", "후"

tb = sum(e["body"] for e in EB.values()); ta = sum(e["body"] for e in EA.values())
th = sum(e["hit"] for e in EB.values()); ha = sum(e["hit"] for e in EA.values())
da, db_ = 1000.0 * ha / ta, 1000.0 * th / tb
def half(E, chs):
    h = sum(E[c]["hit"] for c in chs); b = sum(E[c]["body"] for c in chs)
    return 1000.0 * h / b
CAGE, NEST = ["1", "2", "3", "4"], ["6", "7", "8", "9"]
ca, cb, na, nb = half(EA, CAGE), half(EB, CAGE), half(EA, NEST), half(EB, NEST)

# ══ 머리
o.append(t(LX, 52, "두 판을 한 자 위에 놓았다", 34, INK, bold=True))
# ── 머리 석 줄도 **세어서 짓는다** (2026-12-12) ───────────────────────────
#   「열하루 사이」·「두 배 늘었는데」·「앞은 묽어지고 뒤는 진해졌다」가 글자로 박혀 있었다.
#   셋 다 11-22↔12-03 의 이야기다. 12-03↔12-12 은 **아흐레**고 대사는 **×1.0** 이고
#   앞뒤가 **둘 다 안 움직였다** — 박아 두면 판이 바뀔 때마다 거짓이 된다.
_dd = re.findall(r"(\d{4})-(\d{2})-(\d{2})", OLD_TAG + " " + NEW_TAG)
_span = ((datetime.date(*map(int, _dd[1])) - datetime.date(*map(int, _dd[0]))).days
         if len(_dd) == 2 else None)
_KO = {1:"하루",2:"이틀",3:"사흘",4:"나흘",5:"닷새",6:"엿새",7:"이레",8:"여드레",
       9:"아흐레",10:"열흘",11:"열하루",12:"열이틀",13:"열사흘",14:"보름"}
o.append(t(LX, 82, f"{OLD_TAG[-5:]}  →  {NEW_TAG[-5:]}   ·   "
                   f"{_KO.get(_span, f'{_span}일') if _span else '두 판'} 사이", 17, HI))
_bl = sum(EB[c]["body"] for c in CH if EB[c]["body"]) / max(
      1, sum(EA[c]["body"] for c in CH if EA[c]["body"]))
o.append(t(LX, 116, f"대사가 {ta/1e4:.1f}만 자에서 {tb/1e4:.1f}만 자로 ×{_bl:.1f}, "
                    f"감정 밀도는 {da:.1f} → {db_:.1f}"
                    f"{' 올랐다' if db_ > da + .05 else ' 내렸다' if db_ < da - .05 else ' 그대로다'}.",
           17, INK, op=.8))
_mv = lambda x, y, u, d, f: f if abs(y - x) < .05 else (u if y > x else d)
o.append(t(LX, 142, f"앞 넷(1–4장) {ca:.1f}→{cb:.1f} {_mv(ca,cb,'진해지고','묽어지고','그대로고')}, "
                    f"뒤 넷(6–9장) {na:.1f}→{nb:.1f} {_mv(na,nb,'진해졌다','묽어졌다','그대로다')}.",
           17, HI, op=.95))
o.append(dot(W - 196, 110, 7, BG, INK, 2));  o.append(t(W - 182, 115, OD, 15, INK, op=.6))
o.append(dot(W - 142, 110, 7.5, INK, INK));  o.append(t(W - 128, 115, ND, 15, INK, op=.6))

# ══ 판 ① 거울짝 — 두 장의 실제 자리와, 그 사이 거리
#    처음 보는 사람에게 「+0.017」은 뜻이 없다. 자리를 찍고 거리만 수로 적는다.
ylo = min(min(v["o"], v["n"]) for v in YA.values())
yhi = max(max(v["o"], v["n"]) for v in YA.values())
yp = (yhi - ylo) * .08
ax = lambda v: X0 + (v - ylo + yp) / (yhi - ylo + 2 * yp) * (X1 - X0)
gaps = [(abs(YA[str(b)]["n"] - YA[str(a)]["n"]), abs(YA[str(b)]["o"] - YA[str(a)]["o"]))
        for a, b in PAIRS]

AY = 214
o.append(t(LX, AY, "① 거울짝 다섯 — 짝지은 두 장이 서로 얼마나 먼가", 21, INK, bold=True))
o.append(t(LX, AY + 26, "가로 눈금 = 야성. 그 장의 문장이 평균 몇 σ 튀는가 "
                        "(길이 · 낯선 말 · 표기 바뀜 · 묻고 외침).", 13.5, INK, op=.55))
o.append(t(LX, AY + 45, "선 하나가 짝 하나다. 선이 짧을수록 두 장이 닮았다.", 13.5, INK, op=.55))
TY = AY + 76
o.append(f'<line x1="{X0-20}" y1="{TY}" x2="{X1+20}" y2="{TY}" stroke="{GRID}" stroke-width="1.5"/>')
k = round(ylo, 1)
while k <= yhi + .1:
    if ylo - yp <= k <= yhi + yp:
        gx = ax(k)
        o.append(f'<line x1="{gx:.1f}" y1="{TY}" x2="{gx:.1f}" y2="{TY+5}" stroke="{GRID}" stroke-width="1.5"/>')
        o.append(t(gx, TY - 8, f"{k:.1f}σ", 12.5, INK, anc="middle", op=.5))
    k = round(k + .1, 2)
o.append(t(X1 + 56, TY - 8, "두 장 사이 거리", 12.5, INK, op=.45))
narrowed = 0
for i, (a, b) in enumerate(PAIRS):
    y, col = TY + 58 + i * 74, PAIR[a]
    gn, go = gaps[i]
    if gn < go: narrowed += 1
    o.append(t(LX, y + 4, f"{NAME[a]}  ↔  {NAME[b]}", 17, col, bold=True))
    for va, vb, yy, fill, wd, opq, lab in ((YA[str(a)]["o"], YA[str(b)]["o"], y - 13, BG, 2.0, .28, 0),
                                           (YA[str(a)]["n"], YA[str(b)]["n"], y + 15, col, 3.6, 1.0, 1)):
        o.append(f'<line x1="{ax(va):.1f}" y1="{yy}" x2="{ax(vb):.1f}" y2="{yy}" '
                 f'stroke="{col}" stroke-width="{wd}" opacity="{opq}"/>')
        # 두 점이 겹칠 만큼 가까우면 한 점으로 찍고 이름도 하나로 — 「거리 0」이 그렇게 보여야 한다.
        if abs(ax(va) - ax(vb)) < 11:
            o.append(dot((ax(va) + ax(vb)) / 2, yy, 7.5, fill, col, 2.0))
            if lab: o.append(t((ax(va) + ax(vb)) / 2, yy + 26, f"{a}·{b}", 12.5, col, anc="middle", op=.85))
        else:
            for v, ch in ((va, a), (vb, b)):
                o.append(dot(ax(v), yy, 7.5, fill, col, 2.0))
                if lab: o.append(t(ax(v), yy + 26, ch, 12.5, col, anc="middle", op=.85))
    o.append(t(X1 + 56, y + 8, f"{go:.2f}  →  {gn:.2f}", 17, INK, op=.85))
    o.append(t(X1 + 196, y + 8, "좁아졌다" if gn < go else "벌어졌다", 16,
               col if gn < go else HI, bold=True))
SET = {1: "하나가", 2: "둘이", 3: "셋이", 4: "넷이", 5: "다섯 다"}
o.append(t(LX, TY + 58 + 5 * 74 + 12,
           f"다섯 중 {SET[narrowed]} 좁아졌다 — 거울짝이 서로 닮아 가는 중이다.", 16, INK, op=.72))

# ══ 판 ② 감정
dens = [e["dens"] for e in list(EA.values()) + list(EB.values()) if e["dens"] is not None]
bx = lambda v: X0 + v / (max(dens) * 1.06) * (X1 - X0)
BY = TY + 58 + 5 * 74 + 74
o.append(t(LX, BY, "② 감정 — 대사가 얼마나 감정을 머금었나", 21, INK, bold=True))
o.append(t(LX, BY + 26, "가로 눈금 = 그 장의 대사 1,000자마다 감정 낱말 몇 개. "
                        "다·세·세다 세 입의 대사만 셌다.", 13.5, INK, op=.55))
for k in range(0, int(max(dens)) + 1):
    gx = bx(k)
    o.append(f'<line x1="{gx:.1f}" y1="{BY+54}" x2="{gx:.1f}" y2="{BY+54+10*42}" stroke="{GRID}" stroke-width="1"/>')
    o.append(t(gx, BY + 48, f"{k}개", 12.5, INK, anc="middle", op=.45))
for i, ch in enumerate(CH):
    y = BY + 84 + i * 42
    n = int(ch); col = PAIR[n if n <= 5 else n - 5]
    o.append(t(LX, y + 6, NAME[n], 17, col, bold=True))
    ea, eb = EA[ch], EB[ch]
    if eb["dens"] is None:
        o.append(t(X0 + 10, y + 6, "임자가 적힌 대사가 없는 장 — 빈칸이지 0이 아니다", 14.5, DIM))
        continue
    # 🐛 2026-12-12 — 문지기가 **새 판만** 봤다. 옛 판이 빈칸이고 새 판에 수가 서면
    #   bx(None) 로 죽는다. 실측: 10장이 12-10 에 임자 적힌 대사를 처음 얻어 이 자리에서
    #   스크립트가 멈췄다. **빈칸에서 수로 건너온 장은 선이 없다** — 이을 두 점이 없으니
    #   점 하나와 「이 판에 처음 선다」로 적는다. 0 에서 자란 것이 아니기 때문이다.
    if ea["dens"] is None:
        o.append(dot(bx(eb["dens"]), y, 7.5, col, col))
        o.append(t(X1 + 56, y + 6, f'—  →  {eb["dens"]:.1f}', 17, INK, op=.85))
        o.append(t(X1 + 196, y + 6, "이 판에 처음 선다", 15, HI, op=.9))
        continue
    o.append(f'<line x1="{bx(ea["dens"]):.1f}" y1="{y}" x2="{bx(eb["dens"]):.1f}" y2="{y}" '
             f'stroke="{col}" stroke-width="3.6" opacity=".45"/>')
    o.append(dot(bx(ea["dens"]), y, 7.5, BG, col, 2.0))
    o.append(dot(bx(eb["dens"]), y, 7.5, col, col))
    o.append(t(X1 + 56, y + 6, f'{ea["dens"]:.1f}  →  {eb["dens"]:.1f}', 17, INK, op=.85))
    o.append(t(X1 + 196, y + 6, f'대사 ×{eb["body"]/ea["body"]:.1f}', 15, INK, op=.5))

# ══ 판 ③ 제사 빚 — 칸 격자 ──────────────────────────────────────────
#   🐛 2026-12-12 — 처음엔 ①②와 같은 「점 둘을 잇는 선」으로 그렸다. 안 읽혔다.
#      까닭 둘 — ⑴ **갚은 장과 빚진 장이 똑같이 생긴다.** 8장(2➔0)과 10장(1➔2)이
#      둘 다 「두 점 사이 선」이라 붉은 글자를 읽어야만 갈렸다. 선은 방향을 안 지닌다.
#      ⑵ 세는 것이 0~2 인 작은 정수라 **위치 축이 과했다** — 눈금 셋짜리 축이다.
#   그래서 수가 아니라 **칸 자체**를 그린다. 이 자의 내용은 「몇 칸」이 아니라
#   **「어느 감각 칸이 비었나」**이기 때문이다. 한 칸 = 한 감각, 색이 곧 상태다.
SENSES = [n for n, _ in EPD.SENSE]
CY = BY + 84 + 10 * 42 + 56
o.append(t(LX, CY, "③ 제사 빚 — 연이 연 감각을 본문이 갚았나", 21, INK, bold=True))
o.append(t(LX, CY + 26, "5\u223c10장은 시 〈세는 세 다로 싹튼다〉의 한 연으로 연다. "
                        "연이 연 감각 칸을 본문이 한 번도 안 쓰면 그 칸이 빚이다.", 13.5, INK, op=.55))
# 범례 — 네 상태를 글자로 먼저 박는다(색만으로는 안 읽힌다)
_LEG = [("계속 갚음", DIM, DIM, 0), ("이번에 갚았다", "#53B86A", "#53B86A", 1),
        ("계속 빚", BG, "#F0605A", 2), ("이번에 생긴 빚", "#F0605A", "#F0605A", 3)]
_lx = LX
for _nm, _f, _st, _k in _LEG:
    o.append(dot(_lx + 7, CY + 50, 6.5, _f, _st, 2.0))
    o.append(t(_lx + 20, CY + 55, _nm, 13, INK, op=.62))
    _lx += 20 + len(_nm) * 13.2 + 26
o.append(t(_lx + 6, CY + 55, "빈 곳 = 연이 그 칸을 안 열었다", 13, INK, op=.38))

GX0 = LX + 150                      # 칸 격자 왼쪽 끝
GW  = 64                            # 한 칸 너비
for k, nm in enumerate(SENSES):      # 칸 이름 머리
    o.append(t(GX0 + k * GW + GW / 2, CY + 88, nm.replace("·", "·\n"), 11.5, INK,
               anc="middle", op=.5))
for i, ch in enumerate(PCH):
    y = CY + 116 + i * 38
    n = int(ch); col = PAIR[n if n <= 5 else n - 5]
    o.append(t(LX, y + 5, NAME[n], 16, col, bold=True))
    a_, b_ = len(PA[ch]["debt"]), len(PB[ch]["debt"])
    for k, nm in enumerate(SENSES):
        ea_, ba_ = PA[ch]["cells"][nm]
        eb_, bb_ = PB[ch]["cells"][nm]
        if not eb_:                 # 연이 안 연 칸 — 빈칸이지 0이 아니다
            continue
        was = bool(ea_) and not ba_   # 전에 빚이었나
        now = not bb_                 # 지금 빚인가
        if now and was:       f_, st_ = BG, "#F0605A"          # 계속 빚
        elif now:             f_, st_ = "#F0605A", "#F0605A"    # 이번에 생긴 빚
        elif was:             f_, st_ = "#53B86A", "#53B86A"    # 이번에 갚았다
        else:                 f_, st_ = DIM, DIM                # 계속 갚음
        o.append(dot(GX0 + k * GW + GW / 2, y, 7.5, f_, st_, 2.0))
    _c = "#F0605A" if b_ > a_ else ("#53B86A" if b_ < a_ else INK)
    o.append(t(X1 + 56, y + 5, f"{a_}  →  {b_}", 16, _c, op=.95 if b_ != a_ else .6,
               bold=b_ != a_))
_pfy = CY + 116 + len(PCH) * 38
o.append(t(LX, _pfy + 6, f"안 갚은 칸 모두 {pa_t} → {pb_t}."
                         f"  1\u223c4장은 산문 제사(모방/위안/붕괴)라 이 자가 못 센다 — 빈칸이지 0이 아니다.",
           16, INK, op=.72))

FY = _pfy + 58
o.append(f'<line x1="{LX}" y1="{FY-20}" x2="{W-LX}" y2="{FY-20}" stroke="{GRID}" stroke-width="1.5"/>')
o.append(t(LX, FY, f"{DREW} 잰 것 · 두 태그의 공개 chapters/ · scripts/13_tag_delta.py", 13.5, INK, op=.45))

H = FY + 30
svg = ([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="Apple SD Gothic Neo, Noto Sans CJK KR, Noto Sans KR, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="{BG}"/>'] + o + ["</svg>"])
open(OUT_SVG, "w", encoding="utf-8").write("\n".join(svg))
subprocess.run(["rsvg-convert", "-w", str(W), OUT_SVG, "-o", OUT_PNG], check=True)

# ── 릴리스 본문에 붙일 토막 ──────────────────────────────────────────
rows = "\n".join(
    f"| {NAME[a]} ↔ {NAME[b]} | {gaps[i][1]:.2f} | {gaps[i][0]:.2f} | "
    f"{'좁아졌다' if gaps[i][0] < gaps[i][1] else '벌어졌다'} |" for i, (a, b) in enumerate(PAIRS))
def _erow(c):
    """감정 한 줄. 빈칸은 세 꼴이다 — 둘 다 없다 · 새로 선다 · 있던 것이 는다."""
    a, b = EA[c]["dens"], EB[c]["dens"]
    if b is None:
        return f"| {NAME[int(c)]} | — | — | 임자 적힌 대사 없음 |"
    if a is None:   # 빈칸 ➔ 수. 이을 두 점이 없으니 배수도 없다(0 에서 자란 것이 아니다)
        return f"| {NAME[int(c)]} | — | {b:.1f} | **이 판에 처음 선다** |"
    return f"| {NAME[int(c)]} | {a:.1f} | {b:.1f} | ×{EB[c]['body']/EA[c]['body']:.1f} |"
erows = "\n".join(_erow(c) for c in CH)

def _prow(c):
    a_, b_ = len(PA[c]["debt"]), len(PB[c]["debt"])
    pa_, pb_ = set(PA[c]["debt"]), set(PB[c]["debt"])
    paid = " · ".join(sorted(pa_ - pb_)) or "—"          # 이번에 갚은 칸
    new = sorted(pb_ - pa_)                               # 이번에 생긴 빚
    left = " · ".join(f"**{n}**" if n in new else n for n in sorted(pb_)) or "다 갚았다"
    return f"| {NAME[int(c)]} | {a_} | {b_} | {paid} | {left} |"
prows = "\n".join(_prow(c) for c in PCH)

# ── 머리 문장은 **세어서 짓는다** (2026-12-12) ─────────────────────────────
# 🐛 전에는 「대사가 두 배로 늘었는데 … 조금 내려갔을 뿐입니다 · 앞은 묽어지고 뒤는 진해졌다」가
#    f-string 에 **글자로 박혀** 있었다. 그 셋은 11-22↔12-03 의 이야기였고, 12-03↔12-12 에는
#    셋 다 거짓이다 — 대사는 ×1.0 이고(안 늘었다) 밀도는 2.0➔2.1 로 **올랐고** 앞뒤가 둘 다
#    안 움직였다. 수는 자가 내는데 **뜻은 사람이 박아 둔** 꼴이라, 판이 바뀌어도 같은 말을 했다.
#    자가 못 세는 것을 적으면 그 줄은 다음 판에서 반드시 거짓이 된다.
def _move(x, y, up, down, flat="그대로입니다", eps=0.05):
    return flat if abs(y - x) < eps else (up if y > x else down)
_blen = sum(EB[c]["body"] for c in CH if EB[c]["body"]) / max(
         1, sum(EA[c]["body"] for c in CH if EA[c]["body"]))
_lede = (
    f"**대사 길이는 ×{_blen:.1f}, 감정 밀도는 {da:.1f} → {db_:.1f}"
    f"{'로 올랐습니다' if db_ > da + .05 else '로 내렸습니다' if db_ < da - .05 else ', 그대로입니다'}.** "
    f"앞 넷(1\\~4장)은 {ca:.1f} → {cb:.1f}로 {_move(ca, cb, '진해졌고', '묽어졌고', '그대로고')}, "
    f"뒤 넷(6\\~9장)은 {na:.1f} → {nb:.1f}로 {_move(na, nb, '진해졌습니다', '묽어졌습니다')}.")
open(OUT_MD, "w", encoding="utf-8").write(f"""## 두 판을 한 자 위에 놓았다

![{OLD_TAG} ↔ {NEW_TAG}]({IMG_URL})

{_lede}
그리고 **거울짝 다섯 중 {SET[narrowed]} 좁아졌습니다** — 짝지은 두 장이 서로 닮아 가는 중입니다.

### 거울짝 — 짝지은 두 장이 서로 얼마나 먼가

야성(문장이 평균 몇 σ 튀는가)으로 잰 **두 장 사이 거리**입니다. 작을수록 닮았습니다.

| 짝 | 전 | 후 | |
|:--|--:|--:|:--|
{rows}

### 감정 — 대사 1,000자마다 감정 낱말 몇 개

| 장 | 전 | 후 | 대사가 는 배수 |
|:--|--:|--:|--:|
{erows}

### 제사 빚 — 연이 연 감각을 본문이 갚았나

5\\~10장은 시 〈세는 세 다로 싹튼다〉의 한 연으로 엽니다. **그 연이 연 감각 칸을 본문이 한 번도 안 쓰면 빚입니다.** 작을수록 좋습니다.

| 장 | 전 | 후 | 이번에 갚은 칸 | 아직 안 갚은 칸 |
|:--|--:|--:|:--|:--|
{prows}

**굵은 칸이 이번에 새로 생긴 빚입니다.**

**안 갚은 칸 모두 {pa_t} → {pb_t}.** 1\\~4장은 산문 제사(모방/위안/붕괴)라 이 자가 못 셉니다 — 빈칸이지 0이 아닙니다.

<details><summary>세 자를 어떻게 맞췄나</summary>

**야성 자는 넘긴 장들로 매번 다시 맞춰집니다.** 옛 판을 따로 돌리고 새 판을 따로 돌려 빼면
원고가 민 몫과 자가 민 몫이 한 수에 섞입니다 — 같은 글을 자만 바꿔 재 보니 장 하나가 최대
0.05 움직였습니다. 거울짝 하나를 보려면 네 수(전 앞장·전 뒷장·후 앞장·후 뒷장)가 모두 같은
자 위에 있어야 하므로, **스무 장을 한 번에 통째로** 넣어 쟀습니다.

**감정 자는 씨앗이 고정이라 그 함정이 없습니다.** 대신 분모가 필요합니다. 적중 수만 보면
{ha}건에서 {th}건입니다. 같은 사이 대사 길이가 ×{_blen:.1f} 이므로, 적중 수가 아니라
1,000자당으로 봐야 뜻이 섭니다.

**제사 빚 자도 씨앗이 고정이고, 분모도 필요 없습니다** — 세는 것이 밀도가 아니라 **칸의 수**라
0과 1 사이에 해석이 안 들어갑니다. 그래서 셋 중 **잡음이 가장 작은 자**입니다. 다만 못 보는
것이 둘 있습니다 — ⑴ **1\\~4장은 산문 제사라 아예 안 세어집니다**(빈칸이지 0이 아닙니다)
⑵ 칸이 **열렸나 닫혔나만** 보고 얼마나 갚았는지는 안 봅니다. 한 번 쓰면 갚은 것입니다.

{DREW} 잰 것 · 두 태그의 공개 `chapters/` · 자 = `scripts/yaseong_core.py` ·
`scripts/09_rotor_stator.py` · `scripts/14_epigraph_debt.py` · 그린 것 = `scripts/13_tag_delta.py`
</details>
""")

print(f"PNG {OUT_PNG} ({os.path.getsize(OUT_PNG)/1024:.0f} kB)")
print(f"MD  {OUT_MD}")
print(f"\n거울짝 — 두 장 사이 거리 (전 → 후)   좁아진 짝 {narrowed}/5")
for i, (a, b) in enumerate(PAIRS):
    print(f"  {NAME[a]:>12s} ↔ {NAME[b]:<10s} {gaps[i][1]:.2f} → {gaps[i][0]:.2f}")
print(f"\n감정 — 대사 1,000자마다 몇 개   전체 {da:.1f} → {db_:.1f}")
for c in CH:
    d = EB[c]["dens"]
    print(f"  {NAME[int(c)]:>12s}  " + ("대사 없음" if d is None
          else f'— → {d:.1f}   (이 판에 처음 선다)' if EA[c]["dens"] is None
          else f'{EA[c]["dens"]:.1f} → {d:.1f}   (대사 ×{EB[c]["body"]/EA[c]["body"]:.1f})'))
print(f"\n제사 빚 — 안 갚은 감각 칸 (전 → 후)   모두 {pa_t} → {pb_t}")
for c in PCH:
    a_, b_ = len(PA[c]["debt"]), len(PB[c]["debt"])
    print(f"  {NAME[int(c)]:>12s}  {a_} → {b_}"
          + (f"   {' · '.join(PB[c]['debt'])}" if PB[c]["debt"] else "   다 갚았다")
          + ("   ← 늘었다" if b_ > a_ else ""))
