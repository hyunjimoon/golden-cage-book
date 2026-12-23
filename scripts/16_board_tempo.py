#!/usr/bin/env python3
r"""현황판의 두 박자 — 생각이 선 날과 일이 선 날을 한 화면에 포갠다.

세는 것 둘.
  · 생각 = 「마무리 현황판」(#166)의 글. 날짜·부피·무엇에 대한 글인지.
  · 일   = 이 저장소의 커밋. 날짜별 수.

왜 포개나 — 「생각과 일의 진척 속도」를 물으면 대개 한쪽만 센다. 글만 세면 쓴 날이
빠진 날이 쉰 날처럼 보이고, 커밋만 세면 무엇을 향해 민 것인지가 안 보인다. 둘을
같은 가로축에 놓아야 **생각이 어디로 돌았고 일이 언제 몰렸나**가 같이 읽힌다.

주제 가르기는 낱말 수다 — 원고 · 자(尺)·도구 · 밖(출판사·발표·사업·가족).
⚠️ 이 가르기는 **낱말을 센 것이지 뜻을 읽은 것이 아니다.** 한 글이 셋을 다 말하면
   가장 많이 쓴 쪽으로 간다. 경계의 글은 틀릴 수 있고, 그래서 아래 띠에 **둘째 주제**를
   흐린 색으로 같이 그린다 — 한 색으로만 그리면 없는 확신이 생긴다.

읽는 것 = GitHub #166 코멘트(gh) · git log.   쓰는 것 = img/meter/board_tempo.{svg,png}

쓰기: python3 scripts/16_board_tempo.py
"""
import os, re, json, subprocess, datetime, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_SVG = os.path.join(ROOT, "img", "meter", "board_tempo.svg")
OUT_PNG = os.path.join(ROOT, "img", "meter", "board_tempo.png")

REPO  = "hyunjimoon/golden-cage-book"
ISSUE = 166

# 주제 셋 — 낱말로만 가른다
CAT = {
    "원고":   ["장", "원고", "에필로그", "제사", "§結", "docx", "문장", "대사", "인물", "소설", "퇴고"],
    "자·도구": ["자(尺)", "생성기", "스크립트", ".py", "실측", "재니", "세니", "그래프", "동형", "자를"],
    "밖":     ["출판사", "민음사", "편집자", "발표", "제안서", "계약", "시장", "TAM", "사업",
              "투자", "학술교류", "교수", "부모", "아버지", "어머니"],
}
COLOR = {"원고": "#C04A3B", "자·도구": "#2F7D5B", "밖": "#2B5CA8"}   # 🔴행동 · 🟢자 · 🔵밖


def board():
    """#166 의 글을 날짜·부피·주제로 돌려준다."""
    out = subprocess.run(
        ["gh", "api", f"repos/{REPO}/issues/{ISSUE}/comments", "--paginate",
         "--jq", '.[] | {d:.created_at[:10], n:(.body|length), b:.body}'],
        capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.strip().split("\n"):
        r = json.loads(line)
        sc = {k: sum(r["b"].count(w) for w in ws) for k, ws in CAT.items()}
        order = sorted(sc, key=sc.get, reverse=True)
        rows.append({"d": r["d"], "n": r["n"], "top": order[0], "second": order[1],
                     "sc": sc, "flat": sum(sc.values()) == 0})
    return rows


BOT = re.compile(r"\[bot\]$")


def commits(since, until):
    """사람이 민 커밋만 날짜별로 센다. 봇은 손이 아니다."""
    out = subprocess.run(
        ["git", "-C", ROOT, "log", f"--since={since}", f"--until={until}",
         "--date=short", "--format=%ad\t%an"], capture_output=True, text=True, check=True).stdout
    cnt, dropped = collections.Counter(), collections.Counter()
    for line in out.strip().split("\n"):
        if not line:
            continue
        ds, an = line.split("\t", 1)
        if BOT.search(an):
            dropped[an] += 1
            continue
        cnt[ds] += 1
    return cnt, dropped


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    rows = board()
    days = sorted({r["d"] for r in rows})
    d0 = datetime.date.fromisoformat(days[0])
    d1 = datetime.date.today()
    span = (d1 - d0).days + 1
    cm, bots = commits(days[0], (d1 + datetime.timedelta(days=1)).isoformat())

    # ── 자리 ──────────────────────────────────────────────
    L, R, T = 92, 38, 112
    CW = 17                      # 하루 너비
    W = L + CW * span + R
    THINK_H, WORK_H, GAP = 190, 150, 78
    H = T + THINK_H + GAP + WORK_H + 110     # 꼬리 세 줄

    def x(ds):
        return L + CW * (datetime.date.fromisoformat(ds) - d0).days

    per = collections.defaultdict(list)
    for r in rows:
        per[r["d"]].append(r)
    nmax = max(r["n"] for r in rows)
    cmax = max(cm.values()) if cm else 1

    s = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" font-family="AppleSDGothicNeo-Regular, \'Apple SD Gothic Neo\', '
             f'NanumGothic, sans-serif">')
    s.append(f'<rect width="{W}" height="{H}" fill="#FAF7F0"/>')

    s.append(f'<text x="{L}" y="40" font-size="21" font-weight="700" fill="#241F1A">'
             f'현황판의 두 박자 — 생각이 선 날과 일이 선 날</text>')
    s.append(f'<text x="{L}" y="64" font-size="12.5" fill="#6B625A">'
             f'위 = #166 의 글(막대 높이 = 글자수 · 색 = 가장 많이 쓴 주제 · 흐린 색 = 둘째 주제) · '
             f'아래 = 이 저장소 커밋 수 · {days[0]} \u2192 {d1.isoformat()}</text>')

    for i, (k, c) in enumerate(reversed(list(COLOR.items()))):
        bx = L + CW * span - 86 - i * 92
        s.append(f'<rect x="{bx}" y="30" width="11" height="11" fill="{c}"/>')
        s.append(f'<text x="{bx+16}" y="40" font-size="12" fill="#4A423B">{k}</text>')

    base_t = T + THINK_H
    base_w = base_t + GAP + WORK_H

    # 주말 바탕
    for i in range(span):
        d = d0 + datetime.timedelta(days=i)
        if d.weekday() >= 5:
            s.append(f'<rect x="{L+CW*i}" y="{T-8}" width="{CW}" height="{base_w-T+8}" '
                     f'fill="#000" opacity="0.028"/>')

    # ── 위: 생각 ──────────────────────────────────────────
    s.append(f'<line x1="{L}" y1="{base_t}" x2="{L+CW*span}" y2="{base_t}" stroke="#241F1A" stroke-width="1.1"/>')
    s.append(f'<text x="{L-10}" y="{base_t-THINK_H+12}" font-size="11.5" fill="#6B625A" text-anchor="end">'
             f'{nmax//1000}천자</text>')
    s.append(f'<text x="{L-10}" y="{base_t+4}" font-size="12.5" fill="#241F1A" text-anchor="end" font-weight="700">생각</text>')

    for d, rs in per.items():
        stack = 0
        for r in sorted(rs, key=lambda r: -r["n"]):
            h = max(3, int(THINK_H * r["n"] / nmax))
            bx, by = x(d) + 2, base_t - stack - h
            col = "#9A9089" if r["flat"] else COLOR[r["top"]]
            s.append(f'<rect x="{bx}" y="{by}" width="{CW-4}" height="{h}" fill="{col}" rx="1.5"/>')
            if not r["flat"] and r["sc"][r["second"]] > 0:
                sh = max(2, int(h * r["sc"][r["second"]] / max(1, sum(r["sc"].values()))))
                s.append(f'<rect x="{bx}" y="{by+h-sh}" width="{CW-4}" height="{sh}" '
                         f'fill="{COLOR[r["second"]]}" opacity="0.45" rx="1.5"/>')
            stack += h + 1

    # ── 아래: 일 ─────────────────────────────────────────
    s.append(f'<line x1="{L}" y1="{base_w}" x2="{L+CW*span}" y2="{base_w}" stroke="#241F1A" stroke-width="1.1"/>')
    s.append(f'<text x="{L-10}" y="{base_w-WORK_H+12}" font-size="11.5" fill="#6B625A" text-anchor="end">{cmax}</text>')
    s.append(f'<text x="{L-10}" y="{base_w+4}" font-size="12.5" fill="#241F1A" text-anchor="end" font-weight="700">일</text>')
    s.append(f'<text x="{L-10}" y="{base_w+20}" font-size="10.5" fill="#6B625A" text-anchor="end">커밋</text>')

    for i in range(span):
        d = (d0 + datetime.timedelta(days=i)).isoformat()
        n = cm.get(d, 0)
        if not n:
            continue
        h = max(2, int(WORK_H * n / cmax))
        s.append(f'<rect x="{L+CW*i+2}" y="{base_w-h}" width="{CW-4}" height="{h}" fill="#3A332D" rx="1.5"/>')
        if n >= 30:
            s.append(f'<text x="{L+CW*i+CW/2}" y="{base_w-h-5}" font-size="10" fill="#3A332D" '
                     f'text-anchor="middle" font-weight="700">{n}</text>')

    # ── 날짜 눈금 ────────────────────────────────────────
    for i in range(span):
        d = d0 + datetime.timedelta(days=i)
        if d.day in (1, 8, 15, 22):
            s.append(f'<text x="{L+CW*i+CW/2}" y="{base_w+36}" font-size="10.5" fill="#6B625A" '
                     f'text-anchor="middle">{d.month}/{d.day}</text>')

    # ── 못 박은 날 ───────────────────────────────────────
    for j, (ds, label) in enumerate((("2026-11-18", "제출"), ("2026-12-20", "부모님과 삼십분"),
                                     ("2026-12-22", "보냄"))):
        if not (d0 <= datetime.date.fromisoformat(ds) <= d1):
            continue
        px = x(ds) + CW / 2
        ty = T - 18 - (18 if j % 2 else 0)        # 번갈아 올려 겹침을 푼다
        anchor = "end" if px > L + CW * span - 70 else "middle"
        s.append(f'<line x1="{px}" y1="{ty+5}" x2="{px}" y2="{base_w+6}" stroke="#241F1A" '
                 f'stroke-width="1" stroke-dasharray="3 3" opacity="0.5"/>')
        s.append(f'<text x="{px if anchor=="middle" else px-5}" y="{ty}" font-size="11" '
                 f'fill="#241F1A" text-anchor="{anchor}">{esc(label)}</text>')

    # ── 아래 한 줄 ───────────────────────────────────────
    tot = sum(r["n"] for r in rows)
    outer = [r for r in rows if r["top"] == "밖"]
    wdays = len([d for d in cm if cm[d]])
    s.append(f'<text x="{L}" y="{H-50}" font-size="12.5" fill="#241F1A">'
             f'생각 {len(rows)}건 · {tot:,}자 · 쓴 날 {len(days)}/{span}일  │  '
             f'일 {sum(cm.values())}커밋(사람) · 민 날 {wdays}/{span}일  │  '
             f'<tspan font-weight="700">「밖」이 머리에 선 글 {len(outer)}건</tspan>'
             f'{" (" + outer[0]["d"] + " 부터)" if outer else ""}</text>')
    s.append(f'<text x="{L}" y="{H-30}" font-size="11" fill="#8A8077">'
             f'돌린 날 {d1.isoformat()} · python3 scripts/16_board_tempo.py · '
             f'주제는 낱말을 센 것이지 뜻을 읽은 것이 아니다</text>')
    s.append(f'<text x="{L}" y="{H-12}" font-size="11" fill="#8A8077">'
             f'봇 {sum(bots.values())}건 뺐다{"(" + " · ".join(f"{k} {v}" for k, v in bots.most_common()) + ")" if bots else ""} · '
             f'아래 띠는 이 저장소가 받은 커밋이라 sync 로 옮긴 글이 두 번 선다 · '
             f'못 박은 날 셋은 잰 것이 아니라 손으로 적은 것이다</text>')
    s.append('</svg>')

    os.makedirs(os.path.dirname(OUT_SVG), exist_ok=True)
    open(OUT_SVG, "w", encoding="utf-8").write("\n".join(s))
    print(f"SVG {OUT_SVG}")
    subprocess.run(["rsvg-convert", "-w", str(W * 2), OUT_SVG, "-o", OUT_PNG], check=True)
    print(f"PNG {OUT_PNG} ({os.path.getsize(OUT_PNG)/1024:.0f} kB)")

    print(f"\n생각 {len(rows)}건 · {tot:,}자 · 쓴 날 {len(days)}/{span}")
    print(f"일   {sum(cm.values())}커밋(사람) · 민 날 {wdays}/{span} · 최대 {cmax} · 봇 {sum(bots.values())}건 뺐다")
    for k in COLOR:
        print(f"  {k:<6} 머리에 선 글 {len([r for r in rows if r['top']==k and not r['flat']])}건")


if __name__ == "__main__":
    main()
