# ──────────────────────────────────────────────────────────────────────────
#  6. 「이거 그냥 당신 얘기잖아요」   ·   👁️ 세 층 지도 — 주춧돌 셋이 이어졌나
#  원본  <저자 vault>/.claude/gen_graph_data.py   —   손으로 고치지 마라 — .claude/publish_scripts.py 가 찍는다
# ──────────────────────────────────────────────────────────────────────────

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_graph_data.py — Build 3-Layer Galaxy Knowledge Graph Data:
  Layer 1 (Computational): 상징_감정 (22 Emoji/Emotion Nodes)
  Layer 2: 🍇 지식 knowledge
  Layer 3: 경험 experience 두 갈래 — 📜 간접경험 second_hand · 🎞️ 직접경험 first_hand
  그리고 🏭 사례 example. ⚠️ 옛 이름 god·element 는 안 쓴다(2026-12-05 자장).
  (vault 폴더 이름 「신의전언」·「생각원소」는 아직 옛말이다 — 폴더는 안 건드렸다)
  
Generates JSON for golden-cage-book/interactive/reference_graph.html
"""
import os, re, json, sys, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import molt_map as _molt          # 🐍 탈피 코일의 자(尺) — SSOT

# ⚠️ 경로 교정 2026-09-18 — 구 경로 (사람 폴더 — 역할로 가렸다) 는 **전부 존재하지 않는다.**
#   폴더가 `On/me_문현지/제품/…` 로 옮겨진 뒤에도 생성기가 안 따라와, 다섯 소스가 모두
#   `os.path.exists()` 에서 조용히 False 가 되어 **빈 층으로 그려지고 있었다.**
#   조용한 실패라 그래프는 계속 나왔고, 그래서 아무도 못 봤다 — 「없음」은 발견이 아니라 자(尺) 신호.
VAULT_ROOT = "/Users/hyunjimoon/tolzul"          # Obsidian vault 루트 (vault 이름 = tolzul)
ME_DIR     = "/Users/hyunjimoon/tolzul/시공간멜로디/On/me_문현지"
TOLZUL_DIR = os.path.join(ME_DIR, "제품/소설")
import vault_paths as _VP                        # 🧭 폴더 이름 SSOT
from vault_paths import ELEMENTS_DIR, GODS_DIR
# 🔔 끊기면 소리가 나게 — 없는 폴더는 빈 목록을 돌려주고, 그러면 이 자가 「0개」를 멀쩡히 그린다.
if _VP.check(): raise SystemExit("❌ 폴더가 없다: " + " · ".join(_VP.check())
                                 + "\n   폴더 이름을 바꿨으면 .claude/vault_paths.py 두 줄을 고쳐라.")
# 2026-09-18 이관: 일화원소 → me_문현지/기억🎞️ · 상징_감정 → me_문현지/감정_상징
# ⚠️ 2026-10-09 재교정: 상징이 하위폴더 `대본_감정이미지`(이모지 4개)를 가리켜 L1 이 점 4개로 쪼그라들어 있었다.
#    실물 이모지 .md 16개는 부모 `감정_상징/` 에 있다. 하위폴더는 그 중 다섯의 사본 — SSOT 위반, 정리 필요.
EPISODES_DIR = os.path.join(ME_DIR, "생산자", "기억")               # L3 직접경험
SYMBOLS_DIR  = os.path.join(ME_DIR, "생산자", "감정_상징")        # L1 상징·감정

for _n, _d in [("ELEMENTS", ELEMENTS_DIR), ("GODS", GODS_DIR),
               ("EPISODES", EPISODES_DIR), ("SYMBOLS", SYMBOLS_DIR)]:
    if not os.path.isdir(_d):
        raise SystemExit(f"❌ {_n}_DIR 없음 — 경로가 또 썩었다: {_d}")

import unicodedata
import io

# ── 공개 금지 제목 (⚓ 자장 2026-10-29) ───────────────────────────────────
#  이 토큰이 든 파일은 **점으로도 라벨로도 안 나간다.** 공개 그래프는 제목만으로도 공개다.
#  같은 목록이 .claude/redact_private.py 에도 있다 — 둘 다 고칠 것.
PRIVATE_TOKENS = ()   # ⚠️ 사본에서 비웠다 — 목록 자체가 비공개 제목이다.
#   공개 사본에 적으면 「제목만으로도 공개」라는 그 룰링을 이 줄이 깬다.
#   실제 목록은 원본 .claude/gen_graph_data.py 와 .claude/redact_private.py 에 있다.
def _private(name):
    return any(t in unicodedata.normalize("NFC", name) for t in PRIVATE_TOKENS)
def _vp(abspath):
    """점 → vault 상대경로.  없으면 "" — 화면이 「열기」를 안 띄운다.
       ⚠️ NFC 정규화 필수: macOS listdir 이 NFD 를 주면 Obsidian 이 파일을 못 찾는다."""
    if not abspath or not os.path.exists(abspath): return ""
    return unicodedata.normalize("NFC", os.path.relpath(abspath, VAULT_ROOT))

GRAPH_HTML   = os.environ.get("GRAPH_OUT",
               "/Users/hyunjimoon/golden-cage-book/interactive/reference_graph.html")

# ── 출력은 옮겨도 입력은 안 옮긴다 (2026-12-14) ─────────────────────────────
#   GRAPH_OUT 으로 임시 폴더에 돌려 지면과 맞대는 것이 이 자의 검산법인데,
#   감정 자 둘(09_rotor_stator_배정.py · 장부.tsv)의 주소가 **출력 경로에서**
#   파생돼 있었다 — 임시로 돌리면 둘 다 못 찾고, 잡힌 예외가 「감정 없이 간다」로
#   조용히 지나간다. **검산하려고 돌린 판이 검산 대상과 다른 판**이 된다.
#   12-14 에 실제로 났다: 임시 실행이 FileNotFoundError 를 냈는데 원인이 원고가
#   아니라 내가 옮긴 출력 경로였다. 점·선은 감정을 안 쓰므로 그 비교는 성립했지만,
#   감정이 점수에 들어가는 자였으면 **거짓 어긋남**이 났다.
#   ➔ 입력은 공개면 뿌리에 못 박는다. GRAPH_JSON 만 출력을 따라간다.
GCB_SCRIPTS  = "/Users/hyunjimoon/golden-cage-book/scripts"

# ── 자는 하나다 (2026-11-29) ───────────────────────────────────────────────
# 전에는 자가 아홉이었다 — 문턱 셋(MIN_USAGE·MIN_WIRE·RESCUE_WIRE) · DROP_LEAVES ·
#   PRUNE 손잡이 · 최소비용최대흐름(baesun_mcmf) · 탐욕 최소덮개(jisik_cover) ·
#   자리 출처 네 값 · 글자째 인용.
# 그런데 눈 셋이 서로 다른 방법으로 원고를 읽었고, 판을 가른 것은 전부 **하나**였다:
#   *원고를 펴서 그 장에 그게 적혀 있나 본다.* 나머지 여덟은 답을 못 바꿨다
#   (실측 — 문턱을 전부 0으로 열고 돌려도 산출 md5 가 같았다).
# 그래서 하나만 남겼다. 종이 한 장에 10줄 × 3칸을 긋고 장을 펴면 사람도 재현한다.
#   경험 = §1 이 쥔 일화 · 지식 = §2 가 세운 이름 · 사례 = §3 이 든 회사 이름.
# 명부(🧱 주춧돌 표)가 없으면 **멈춘다** — 조용히 옛 기계로 돌아가지 않는다.

# ── 2026-09-18 자(尺) 교체 ────────────────────────────────────────────────────
#  구 `_in_body(ch)` 는 원소 **frontmatter 의 자기 신고**만 봤다 — 원고를 안 읽었다.
#  그래서 586 간선이 관측이 아니라 *주장*이었다. 이제 3차 원고 본문을 실제로 스캔한다.
#  ⚠️ 원소 파일 자체는 여전히 채석장에만 있다(144편). 채석장 = 재고, 원고 = 진실.
MANUSCRIPT_DIR = os.path.join(TOLZUL_DIR, "4차소통/원고")
_CH_FILE = {1:"1🪞_거울새장",2:"2🔭_망원경새장",3:"3💒_색유리새장",4:"4⏱️_시계새장",
            5:"5🐀_101",6:"6🦋_나비사용자",7:"7🌷_튤립기술자",8:"8🌫️_안개투자자",
            9:"9🐦‍⬛_까마귀협력자",10:"10🧫_101"}
def _manuscript():
    """장번호 → 본문 텍스트.  없으면 빈 문자열."""
    out={}
    for c,f in _CH_FILE.items():
        fp=os.path.join(MANUSCRIPT_DIR,f+".md")
        out[c]=open(fp,encoding="utf-8").read() if os.path.exists(fp) else ""
    return out
_MANU=_manuscript()
if not any(_MANU.values()):
    raise SystemExit(f"❌ MANUSCRIPT_DIR 이 비었다 — 자가 또 썩었다: {MANUSCRIPT_DIR}")

def _cited(eid):
    """원소 id 를 **실제로 무는** 장 번호 집합.
       맨몸 g코드와 [[경로/eid|별칭]] 위키링크를 모두 센다(부분문자열이면 둘 다 잡힌다).
       짧은 형태 gN_NN 도 같은 원소로 센다."""
    short=re.match(r"(g\d_\d\d)",eid)
    hits=set()
    for c,t in _MANU.items():
        if not t: continue
        if eid in t or (short and re.search(re.escape(short.group(1))+r"(?![0-9])",t)):
            hits.add(c)
    return hits

def _in_body(ch):
    if not ch: return False
    return any(re.fullmatch(r"(10|[1-9])(-[0-9])?|전|부[0-9]?|1-[45]|6-9", part)
               for part in re.split(r"[·\s]+", ch))

def _episode_wired():
    """일화원소 다이나모선이 무는 생각원소 → 문 일화 편수."""
    from collections import Counter
    hit = Counter()
    if not os.path.isdir(EPISODES_DIR): return hit
    for f in os.listdir(EPISODES_DIR):
        if not (f.startswith("ep") and f.endswith(".md")) or _private(f): continue
        txt = open(os.path.join(EPISODES_DIR, f), encoding="utf-8").read()
        i = txt.find("## 🔗 다이나모선")
        if i < 0: continue
        # ⚠️ 2026-09-18 — 링크 83/138 이 **전체 경로**였는데 원소 id 와 통째로 비교해
        #   교집합이 0 이었다. 실측 73 원소가 통째로 안 보였다. basename 으로 잰다.
        seen = {m.group(1).strip().split("/")[-1]
                for m in re.finditer(r"\[\[([^\]|]+)", txt[i:])}
        for k in seen: hit[k] += 1
    return hit

def parse_fm(path):
    if not os.path.exists(path): return {}
    txt = open(path, encoding="utf-8").read().split("\n")
    if len(txt) < 3 or txt[0] != "---": return {}
    try:
        end = txt.index("---", 1)
    except ValueError:
        return {}
    fm = {}
    for line in txt[1:end]:
        m = re.match(r'^([a-z_가-힣]+):\s*(.*)$', line)   # 한글 키(마찰·연료) 허용
        if not m: continue
        k, v = m.group(1), m.group(2).strip()
        # 🐛 2026-12-07 — 따옴표 친 값 뒤의 YAML 주석이 값에 붙어 지도 라벨로 샜다
        #   (`work_ko: "전쟁론"   # 원고가 부르는 이름 — …` 넷이 점 위에 통째로 떴다).
        #   따옴표가 있으면 닫는 따옴표까지가 값이고, 없으면 ` #` 앞까지가 값이다.
        if v.startswith('"') and v.count('"') >= 2:
            v = v[1:v.index('"', 1)]
        else:
            v = v.split(" #")[0].rstrip().strip('"')
        fm[k] = v
    return fm

POLES = {"🦋":"user", "🧅":"tech", "🌫️":"investor", "🐦‍⬛":"collab"}

# ── 자리 출처 `pos` — 2026-10-29 ─────────────────────────────────────────────
#  👁️ 눈의 자는 「적힌 것만 센다」인데, 정작 이 지도가 **자리를 누가 박았는지**
#  말하지 않았다. 55편의 일화가 이웃 투표로 받은 자리를, 제 입으로 신고한 자리와
#  똑같은 점으로 그렸다 — 그림이 추정을 관측으로 둔갑시킨 셈이다.
#    self — 파일이 제 장을 적었다 (상징 `- **장**:` · 신의전언 frontmatter · 원소 frontmatter)
#    obs  — 파일은 안 적었는데 **원고가 문다** (원소만. 신고보다 센 증거라 자리를 준다)
#    vote — **이웃이 투표**해 준 자리 (일화만. 일화 파일엔 장이 아예 없다)
#    none — 자리 없음. 전반·부록 열에 선다 — 숨길 결손이 아니라 **산출물**이다.
POS_SELF, POS_OBS, POS_VOTE, POS_NONE = "self", "obs", "vote", "none"

# ── 장(章) 스파인 — 네 층이 공통으로 붙는 축 (2026-09-06 신설) ──────────────
# ── 짝색 다섯 (SSOT = .claude/CLAUDE.md §거울짝) ─────────────────────────
#   1↔6 파랑 · 2↔7 보라 · 3↔8 빨강 · 4↔9 초록 · 5↔10 노랑(중앙 101).
#   색이 극이 아니라 **거울짝**을 뜻한다(재해소 2026-09-21 ⚓ 룰링).
PAIR_COLOR = {1:"#0026FB", 6:"#0026FB", 2:"#6D23C7", 7:"#6D23C7",
              3:"#F82218", 8:"#F82218", 4:"#006610", 9:"#006610",
              5:"#FFD53A", 10:"#FFD53A", 0:"#9a8f7a"}
# 📕·다·세·세다는 **짝이 없다** — 공간 열이 짝색 다섯을 나눠 갖고, 시간 하나와 인물 셋은
#   그 위를 가로지른다. 짝색을 주면 제 것 아닌 짝을 입는다. 그래서 따로 둔다.
NOPAIR = {"📕":"#B4443A", "🔫":"#cfc6b4", "🧫":"#cfc6b4"}
# 띠로 그리는 넷 — 상징 줄에는 안 세운다(아래 「인물 띠 넷」). 세다는 파일이 없어 띠에서만 산다.
BAND_SYMS = {"📕", "🔫", "🧫"}

# 장 이름도 글자로 쓴다 (룰링 2026-11-25 — 상징과 같은 까닭). 이모지가 제 색을 들고 와
#   짝색 다섯과 부딪혔고, 🧫이 10장과 세를 겹쳐 가리켰다. 주소는 안 바꾼다 — 라벨만 간다.
CHAP = {1:"1 거울",2:"2 망원경",3:"3 색유리",4:"4 시계",5:"5 101₂호",
        6:"6 나비",7:"7 튤립구근",8:"8 안개",9:"9 까마귀",10:"10 101₃호"}
def _chaps(*fields):
    """'5·7·부2' · '7·9장' · '1-4' · '전' · 9 → {장번호}. 부록·전반은 0(전반) 으로."""
    out=set()
    for f in fields:
        if not f: continue
        for part in re.split(r"[·,\s]+", str(f)):
            part=part.strip().replace("장","")
            if not part: continue
            m=re.fullmatch(r"(\d+)\s*-\s*(\d+)", part)
            if m:
                a,b=int(m.group(1)),int(m.group(2))
                out |= {c for c in range(min(a,b),max(a,b)+1) if c in CHAP}; continue
            if re.fullmatch(r"\d+", part) and int(part) in CHAP: out.add(int(part)); continue
            if part in ("전","전반") or part.startswith("부"): out.add(0)
    return out

nodes = []
edges = []
node_ids = set()
# 🪓 2026-11-27 가지치기 — DATA 에서 **화면이 안 읽는 밭**을 뺐다.
#   · depth · marr_layer · r : reference_graph.html 이 한 번도 안 읽는다(반지름은 RAD 가 센다).
#   · emo · emov (구 CHAP_EMO) : 감정 궤적 겹을 거두면서 읽는 눈이 사라졌다.
#     열 장 중 값이 있던 것은 **셋뿐**(5 혼재 0 · 8 바닥 −2 · 10 꼭대기 +2)이고
#     6·7·9 는 그림이 제 손으로 이어 그린 점이었다. 3/10 은 궤적이 아니다.
#     배정 자체는 살아 있다 — SSOT 는 🧠LEXICON §12감정×6연이고, 여기 싣지 않을 뿐이다.
CHAP_POLE = {6:"🦋", 7:"🧅", 8:"🌫️", 9:"🐦‍⬛"}   # 둥지 네 장 = 네 극

# 🔡 장 한 줄 — 카드에서 「이 단추를 누르면 무엇이 나오나」를 한 구절로 답한다 (2026-12-11).
#   SSOT 는 **장 대문 판의 맺음**(gen_panel_text.py 글[c]["맺음"])이고 거기서 읽어 온다.
#   ⚠️ 여기에 베껴 적지 마라 — 베끼면 판과 지도가 따로 늙는다.
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from gen_panel_text import 글 as _PANEL
    CHAP_ONE = {c: _PANEL[c]["맺음"] for c in _PANEL}
except Exception as _e:                      # 판 생성기가 없으면 빈칸으로 둔다 — 지어내지 않는다
    print("   ⚠️ 장 한 줄을 못 읽었다(%s) — 카드 단추에 구절이 안 붙는다" % _e)
    CHAP_ONE = {}

for c,lab in CHAP.items():
    nodes.append({"id":f"ch{c}","label":lab,"pc":PAIR_COLOR.get(c,PAIR_COLOR[0]),
                  "layer":"chapter","chap":c,
                  "one":CHAP_ONE.get(c,""),
                  "pole":CHAP_POLE.get(c,""), "pos":"spine",
                  "vpath":_vp(os.path.join(MANUSCRIPT_DIR, _CH_FILE[c]+".md"))})
    node_ids.add(f"ch{c}")
# 🪦 걷어낸 둘 (2026-12-07) — 둘 다 **아무것도 안 세는 그림**이었다.
#   `ch0 전반·부록` — 그 열이 쥔 선은 「나는 장이 없다」는 신고 넷과 뿌리 선 하나뿐이었다.
#     자리 없는 책을 모아 두는 칸은 **좌석이 없다는 말을 열 하나로 그린 것**이고,
#     룰링 2026-11-27(원고가 안 부르고 좌석도 없으면 점을 안 세운다)과 같은 칼에 걸린다.
#   `황금새장을열다 🪞투향`(뿌리) — 선 열하나가 전부 `spine`, 「책이 장을 쥔다」였다.
#     장이 책에 든다는 말을 열한 번 한다. 지워서 잃는 사실이 0 이다.
#   ⚠️ 되살리지 마라. 되살리려면 **그 칸이 세는 것**을 먼저 적어라.

# 2. Layer 1: 상징_감정 (Computational / 22 Nodes)
# L1 상징 = **이모지 파일만** (2026-09-06). 폴더에 상징 아닌 것이 섞여 있었다 —
#   세는세다로싹튼다(5~10연 감정 배정 설계) · 선악상변화(그 짝, 생리 축)
#   · claude_emotions · 감정교육 ⏱️.  넷 다 물밑 설계라 L1 점으로 서면 안 된다.
# ⑶ 🔫(多)·🧫(世) 는 키가 `**자리**` 라 위 정규식에 애초에 안 걸리지만, 걸리게 고치지 않는다.
#   두 파일이 **스스로** 「챕터 상징 아님 — 책 전체를 관통하는 메타 상징」이라 적어 두었다
#   (룰링 2026-07-28). 거기 적힌 5·10장 링크로 장을 붙이면 관측이 아니라 **파생**이고,
#   그것은 #155 의 「백필은 하지 않았다 — 파생시키면 실제값이 언제나 기대값과 같아져
#   이탈이 영영 안 읽힌다」와 같은 자리다. 전반에 둔다.
#   그 결과 10장 상징 칸은 0으로 남는다 — 숨길 결손이 아니라 산출물이다(빈칸이 다음 책).
META_SYMBOLS = {"🔫", "🧫"}
# 2026-11-08 — 보이는 글자만 간다(룰링 2026-11-07: 기술자 극의 글자는 🌷가 아니라 🧅).
#   주소는 안 바꾼다 — 상징 파일 이름 `🌷.md`도, 원고 `7🌷_튤립기술자.md`도 그대로다.
#   id 는 주소(sid)로 두고 **label 만** 갈아 끼운다. 공개 그래프가 아직 🌷를 띄우고 있었다.
GLYPH = {"🌷": "🧅"}
# ── 상징 열넷 = 글자로 쓴다 (룰링 2026-11-25) ─────────────────────────
#   까닭 둘. ⑴ **색** — 짝색 다섯(1↔6 파랑 · 2↔7 보라 · 3↔8 빨강 · 4↔9 초록 · 5↔10 노랑)이
#   배정을 끝냈는데 이모지가 제 색을 들고 와 짝색과 부딪힌다. 글자는 색을 안 들고 온다.
#   ⑵ **글리프 충돌** — 7장이 🌷/🧅 둘, 5장이 🐀/🚪 둘, 🧫이 세이면서 10장 주소였다.
#   글자로 쓰면 셋 다 사라진다. **주소(파일 이름)는 안 바꾼다 — 라벨만 간다.**
#   gcb #81 「상징 명부 — 책에 남는 열넷」이 SSOT다. 여기 없는 글자는 vault 주소일 뿐이다.
SYM14 = {"🪞":"거울", "🔭":"망원경", "💒":"색유리", "⏱️":"시계", "🐀":"쥐",
         "🦋":"나비", "🌷":"구근", "🌫️":"안개", "🐦‍⬛":"까마귀",
         "📕":"붉은 일기장", "🔫":"다", "🧫":"세"}
#   빠진 둘 — 10장 상징은 설계도에 **빈칸**이고(빈칸이 다음 책), 세다는 **파일이 없다**.
#   0으로 적지 않는다. 생기면 여기 한 줄.
_is_symbol = lambda f: bool(re.match(r"^[\U0001F000-\U0001FAFF\u2190-\u2BFF\uFE0F\u200D]+\.md$", f))
symbol_links = []
symbol_files = [f for f in os.listdir(SYMBOLS_DIR) if f.endswith(".md") and _is_symbol(f) and not _private(f)] if os.path.exists(SYMBOLS_DIR) else []
for sf in symbol_files:
    sid = sf.replace(".md", "")
    if sid in node_ids: continue
    _txt = open(os.path.join(SYMBOLS_DIR, sf), encoding="utf-8").read()
    # ⚠️ 2026-10-14 — 장 줄을 **못 읽고 있었다**. 상징 16개가 하나도 빠짐없이 「전반」에 쌓여
    #   있었고(실측 16/16), 제품지도(#135)의 상징 열이 1~10장 전부 점선이었다. 원인 셋:
    #     ⑴ 링크가 전체 경로(`[[시공간멜로디/On/.../1🪞_거울새장]]`)라
    #        `re.match(r"\d+")` 가 첫 글자 「시」에서 떨어진다 → 언제나 0
    #     ⑵ re.search 라 **첫 링크 하나만** 읽는다 → 🪞(1·5·9)·🚪(5↔10)의 나머지가 사라진다
    #   줄 전체를 잡고, 링크마다 **파일 이름만** 떼어 앞 숫자를 읽는다.
    _ml = re.search(r"^\s*-\s*\*\*장\*\*\s*:\s*(.+)$", _txt, re.M)
    _cs = set()
    if _ml and sid not in META_SYMBOLS:
        for _l in re.findall(r"\[\[(.*?)\]\]", _ml.group(1)):
            _d = re.match(r"(\d+)", _l.split("|")[0].strip().split("/")[-1])
            if _d: _cs |= _chaps(_d.group(1))
    _first = min(_cs) if _cs else 0
    if sid not in SYM14: continue          # 열넷 밖은 vault 주소일 뿐 — 책에도 그래프에도 안 간다
    # ⚠️ 2026-11-25 — **띠로 가는 넷은 줄에서 뺀다.** 둘 다 그리면 1장에서 📕이 거울을
    #   덮고, 전반 칸의 다·세가 화면 오른쪽 끝에 잘린다. 공간 열은 줄에 서고(한 장에 하나)
    #   시간 하나와 인물 셋은 **구간**이라 띠로 간다 — 같은 것을 두 꼴로 그리지 않는다.
    if sid in BAND_SYMS: continue
    nodes.append({"id": sid, "label": SYM14[sid], "layer": "symbol",
                  "pc": NOPAIR.get(sid, PAIR_COLOR.get(_first, PAIR_COLOR[0])),
                  "chap": _first, "pos": (POS_SELF if _cs else POS_NONE),
                  "pole": (sid if sid in POLES else ""),
                  "vpath": _vp(os.path.join(SYMBOLS_DIR, sf))})
    node_ids.add(sid)
    for c in (_cs or {0}): edges.append({"s": sid, "t": f"ch{c}", "kind": "told"})
    # ⚠️ 2026-09-20 — 상징 파일의 위키링크를 **아예 안 읽고 있었다**.
    #   원소·일화만 읽은 탓에 상징 15개가 장 이름표에만 매달린 바큇살이 됐다
    #   (허브 12개를 빼면 원작 47 + 상징 15가 통째로 떨어져 나갔다).
    #   상징 루프는 다른 층보다 **먼저** 돌아 node_ids 가 아직 비어 있으므로,
    #   일화와 같은 방식으로 뒤로 미뤄 둔다 — 여기서 이으면 그 장의 점밖에 못 문다.
    _txt_links = re.findall(r'\[\[(.*?)\]\]', _txt)
    symbol_links.extend((sid, l.split("|")[0].strip().split("/")[-1]) for l in _txt_links)

# 3. Layer 3: 신의전언 (Implementational / Classical Primary Sources)
god_files = [f for f in os.listdir(GODS_DIR) if f.endswith(".md") and not _private(f)] if os.path.exists(GODS_DIR) else []
for gf in god_files:
    gid = gf.replace(".md", "")
    if gid in node_ids: continue
    fm = parse_fm(os.path.join(GODS_DIR, gf))
    # 📏 읽는 이가 못 읽는 이름을 지도에 걸지 않는다 — 「La Peste」가 아니라 「페스트」.
    #   한국어를 **지어내지 않는다**. 이미 적혀 있는 자리 둘만 쓴다:
    #   ⑴ frontmatter `work_ko:` ⑵ 파일 이름의 한글 토막(= 자장이 주소로 쓴 그 이름).
    #   둘 다 없으면 원어를 그대로 둔다 — 적힌 적 없는 이름은 빈칸으로 남긴다.
    label = fm.get("work", gid)
    _ko = (fm.get("work_ko") or "").strip()
    if not _ko:
        _stem = gid.replace("📜", "").split("_")[-1].strip()
        if _stem and (any("\uac00" <= c <= "\ud7a3" for c in _stem) or _stem.isdigit()):
            _ko = _stem
    if _ko: label = _ko
    if not label or label == gid:
        label = gid.replace("📜", "")
    # 📜 파일이 둘을 따로 적어 둔다 — `chapter:` 는 **제 장 하나**,
    #   `chapter_label:` 은 **걸리는 장 전부**. 전에는 둘을 한 자루에 부어 min 을 집었고,
    #   그래서 정전 다섯이 제 장이 아니라 **가장 이른 장**에 섰다
    #   (검은튤립 7→5 · 안개 8→2 · M. Butterfly 6→5 · 삼국유사 9→4 · 1984 5→1).
    #   자를 새로 세우지 않는다 — 원고가 이미 적어 둔 칸을 안 버리면 된다.
    _own = _chaps(fm.get("chapter",""))
    _cs = _chaps(fm.get("chapter_label",""), fm.get("chapter",""))
    # 📜 가 「왜 그 장인가」를 적어 둔 유일한 자리 = 본문 첫 줄.
    #   까닭 칸을 새로 만들지 않는다 — 35편 × 평균 두 장을 손으로 채우게 되고, 자가 하나 는다.
    #   원고가 이름을 안 부르는 선(신고 선)에서 독자가 읽을 것은 이 한 줄뿐이다.
    _body = open(os.path.join(GODS_DIR, gf), encoding='utf-8').read().split("---", 2)[-1]
    # 인용 토막으로 시작하는 파일이 있어 카드에 「> **인공심장.**」처럼 꼴글자가 샜다.
    #   꼴만 벗긴다 — 글자는 안 고친다(저자 문장이다).
    _why = next((l.strip() for l in _body.split("\n")
                 if l.strip() and not l.startswith("#")), "")
    _why = re.sub(r"^[>\s]+", "", _why).replace("**", "")
    # 🔒 공개면에 **vault 경로를 올리지 않는다** (2026-12-07). 비공개는 본문이 아니라
    #   링크 제목으로 샌다 — `[[긴/경로/이름|보임]]` 을 「보임」만 남기고 접는다.
    #   그리고 90자에서 자르면 `[[` 가 열린 채 끝나 경로 토막이 그대로 보였다.
    _why = re.sub(r"\[\[([^\]|]*)\|([^\]]*)\]\]", r"\2", _why)
    _why = re.sub(r"\[\[([^\]]*)\]\]", lambda m: m.group(1).split("/")[-1], _why)
    _why = _why[:90]
    if "[[" in _why: _why = _why[:_why.rindex("[[")].rstrip(" ·,")
    nodes.append({"id": gid, "label": "📜 " + label, "layer": "second_hand",
                  "chap": (min(_own) if _own else (min(_cs) if _cs else 0)),
                  "pos": (POS_SELF if _cs else POS_NONE),
                  "why": _why,
                  "vpath": _vp(os.path.join(GODS_DIR, gf))})
    node_ids.add(gid)
    for c in (_cs or {0}): edges.append({"s": gid, "t": f"ch{c}", "kind": "told"})

# 4. Layer 2: 생각원소 (Algorithmic / 154 Concept Nodes)
# 🚫 README·INDEX 는 원소가 아니라 **문**이다 — 세면 없는 개념 둘이 지식 층에 선다.
#    (2026-12-09: README 가 여태 원소로 섞여 있었고, INDEX 가 새로 생겨 둘이 됐다)
_NOT_ELEM = {"README.md", "INDEX.md"}
elem_files = [f for f in os.listdir(ELEMENTS_DIR)
              if f.endswith(".md") and f not in _NOT_ELEM and not _private(f)] if os.path.exists(ELEMENTS_DIR) else []
_WIRE_N = _episode_wired()
_WIRED = set(_WIRE_N)
for ef in elem_files:
    eid = ef.replace(".md", "")
    if eid in node_ids: continue
    _obs = _cited(eid)                          # 원고가 실제로 무는 장 (관측)
    _cs = _chaps(parse_fm(os.path.join(ELEMENTS_DIR, ef)).get("chapter",""))
    # ⚠️ 2026-10-29 — 신고가 없으면 **관측된 장**에 세운다.
    #   구 코드는 _cs 가 비면 무조건 chap 0(전반) 이었다. 원고가 7장에서 무는 원소가
    #   「자리 없음」 열에 서 있었고, 동시에 ch0 로 가는 주장 간선까지 하나 얹혔다 —
    #   원고가 무는 것은 신고보다 **센 증거**다. 관측을 전반으로 깎지 않는다.
    if _cs:    _chap, _pos, _claim = min(_cs), POS_SELF, _cs
    elif _obs: _chap, _pos, _claim = min(_obs), POS_OBS, set()
    else:      _chap, _pos, _claim = 0, POS_NONE, {0}
    nodes.append({"id": eid, "label": eid, "layer": "knowledge",
                  "chap": _chap, "pos": _pos,
                  "vpath": _vp(os.path.join(ELEMENTS_DIR, ef))})
    node_ids.add(eid)
    for c in _claim:
        edges.append({"s": eid, "t": f"ch{c}", "obs": 1 if c in _obs else 0, "kind": "told"})
    for c in sorted(_obs - _claim):             # 원고는 무는데 원소가 신고 안 한 장
        edges.append({"s": eid, "t": f"ch{c}", "obs": 1, "kind": "pass"})
    # Parse wikilinks inside element file to build edges
    content = open(os.path.join(ELEMENTS_DIR, ef), encoding="utf-8").read()
    # 2026-09-06: 구 코드는 `nid in target or target in nid` 부분일치로 이었다.
    #   짧은 id가 긴 id에 먹혀 헛선가 생긴다(g4_01_거울 ⊂ 여러 이름). 정확 일치만 쓴다.
    for link in re.findall(r'\[\[(.*?)\]\]', content):
        target = link.split("|")[0].strip().split("/")[-1]
        if target in node_ids and target != eid:
            edges.append({"s": eid, "t": target, "kind": "ref"})
# 5. Layer 3-b: 🎞️일화원소 (Implementational / 직접경험)
#    신의전언(📜 간접경험)과 같은 L3 층. 차이는 layer 값("first_hand") 하나.
#    선은 wikilink *정확 일치*로만 만든다 — 생각원소의 느슨한 부분일치와 달리
#    일화는 어떤 원소를 낳았는지가 주장이므로, 헛선가 곧 거짓 주장이 된다.
# ⚠️ 2026-09-18 — 「00_ 아닌 모든 .md」는 **덜렁이(Type I)** 필터였다.
#   폴더가 일화 전용일 때만 참인 규칙인데, `기억🎞️` 로 옮기며 점·향·🗣️feedback 이 같이 살게 되어
#   셋이 가짜 일화 점로 섰다(48 → 51). 폴더가 아니라 **이름**으로 잰다 — `_episode_wired()` 와 같은 자.
episode_files = sorted(f for f in os.listdir(EPISODES_DIR)
                       if f.startswith("ep") and f.endswith(".md") and not _private(f)) if os.path.exists(EPISODES_DIR) else []
# 소심이(Type II) 대칭 점검 — 이름 규약을 안 따르는 일화가 생기면 여기서 잡힌다.
_orphan = [f for f in os.listdir(EPISODES_DIR)
           if f.endswith(".md") and not f.startswith(("ep", "00_", "점", "향", "🗣️"))]
if _orphan:
    print(f"   ⚠️ ep 로 시작 안 하는 .md {len(_orphan)}건 — 일화면 개명, 아니면 이 목록에 등록: {_orphan}")
episode_links = []
for pf in episode_files:
    pid = pf.replace(".md", "")
    fm = parse_fm(os.path.join(EPISODES_DIR, pf))
    label = "🎞️ " + pid.split("_", 1)[-1].replace("_", " ")
    # 🔥다이나모선: 마찰(고통) 기록 여부가 점/선의 발광을 결정한다
    fric = fm.get("마찰", "")
    _pole = next((e for e in POLES if e in fm.get("극","")), "")
    # 🐍 탈피 코일 — 자(尺)는 molt_map 하나뿐이다. 날짜 파서를 여기서 또 쓰지 않는다.
    _ym, _prec = _molt.to_ym(fm.get("날짜", ""))
    nodes.append({"id": pid, "label": label,
                  "layer": "first_hand", "friction": fric, "dynamo": bool(fric), "pole": _pole,
                  "coil": _molt.coil_of(_ym, _prec) or "",
                  "vpath": _vp(os.path.join(EPISODES_DIR, pf))})
    node_ids.add(pid)
    content = open(os.path.join(EPISODES_DIR, pf), encoding="utf-8").read()
    for link in re.findall(r'\[\[(.*?)\]\]', content):
        # ⚠️ 2026-09-20 — basename 으로 잰다. 여기만 전체경로를 통째로 비교하고 있었다.
        #   같은 버그를 `_episode_wired()` 에서는 2026-09-18 에 이미 고쳤는데 **그리는 쪽엔
        #   안 따라왔다** — 그래서 거르는 자와 긋는 자가 다른 책을 봤다. 실측: 일화 링크
        #   626개 중 37%가 전체경로 → element↔episode 간선이 202 이어야 할 자리에 **2개**.
        #   다이나모선(L3→L2 코일)이 통째로 안 보였고, 그 없는 코일 위에서 「겔·평균 차수
        #   7.4」 진단이 나왔다. 고친 뒤 ⟨k⟩ 3.36→5.37, ch0 제거 시 최대덩어리 42%→84%.
        episode_links.append((pid, link.split("|")[0].strip().split("/")[-1]))

# 일화의 장 = 그 일화가 무는 생각원소들의 최빈 장 (2026-09-06).
#   일화 자체엔 chapter 가 없다. 없다고 전부 「전반」에 몰면 47개가 한 열에 뭉쳐
#   가로축이 죽는다 — 무는 원소가 어느 장에 사는지로 자리를 준다.
_elem_chap = {n["id"]: n.get("chap", 0) for n in nodes if n["layer"] == "knowledge"}
_ep_votes = {}
for _pid, _t in episode_links:
    _t = _t.split("/")[-1]
    if _t in _elem_chap and _elem_chap[_t]:
        _ep_votes.setdefault(_pid, []).append(_elem_chap[_t])
def _declared_chap(eid):
    """일화가 **제 입으로** 신고한 장 = frontmatter `투향장:`.

    ⚠️ 2026-11-26 — 아래 옛 주석의 전제가 깨졌다. 「일화 파일엔 장이 아예 없다」고
       적혀 있었고 그래서 자리를 전부 투표로 줬는데, 실측하니 **67편 중 30편이
       `투향장:` 을 신고한다.** 신고가 있는데 투표로 덮으면 자리가 틀린다 —
       ep27 은 9장을 신고했는데 8장에 앉았고, ep35 는 10장을 신고했는데 2장에 앉았다.
       자리 출처의 서열(self > obs > vote)은 이미 이 파일에 적혀 있다. 그걸 지킨다.
       값 뒤에 「# … 실측 …」 주석이 붙는 일이 있어 앞 숫자만 끊어 읽는다.
    """
    for d in (EPISODES_DIR,):
        p = os.path.join(d, eid + ".md")
        if not os.path.exists(p): continue
        try: t = open(p, encoding="utf-8").read()
        except Exception: continue
        m = re.search(r"^투향장:\s*(\d{1,2})\b", t, flags=re.M)
        if m and 0 < int(m.group(1)) <= 10: return int(m.group(1))
    return None

_self_seat = 0
for n in nodes:
    if n["layer"] == "first_hand":
        _d = _declared_chap(n["id"])
        v = _ep_votes.get(n["id"], [])
        if _d:
            n["chap"], n["pos"] = _d, POS_SELF; _self_seat += 1
        else:
            # 신고가 없으면 자리는 남이 투표해 준 것이다 — 신고한 점과 같은 모양으로
            # 그리면 그림이 추정을 관측이라 말하게 된다. 그래서 도넛으로 남긴다.
            n["chap"] = max(set(v), key=v.count) if v else 0
            n["pos"] = POS_VOTE if v else POS_NONE
print("   🪑 일화 자리 — 제 입으로 신고 %d · 이웃 투표 %d · 없음 %d"
      % (_self_seat,
         sum(1 for n in nodes if n["layer"] == "first_hand" and n["pos"] == POS_VOTE),
         sum(1 for n in nodes if n["layer"] == "first_hand" and n["pos"] == POS_NONE)))

dynamo_ids = {n['id'] for n in nodes if n.get('dynamo')}
# 일화 → 생각원소 선은 모든 점이 등록된 뒤 정확 일치로 연결
for pid, target in episode_links:
    if target in node_ids and target != pid:
        edges.append({"s": pid, "t": target, "dynamo": pid in dynamo_ids, "kind": "ref"})

# 상징 → (원소·원작·일화) 도 같은 자리에서. 정확 일치만.
_sym_drawn = 0
for sid, target in symbol_links:
    if target in node_ids and target != sid:
        edges.append({"s": sid, "t": target, "kind": "ref"}); _sym_drawn += 1
print(f"   🪞 상징 링크: {len(symbol_links)}개 중 {_sym_drawn}개 이음")

# 4극 — 구 get_sector 는 이름 부분일치 + `abs(hash(nid))%4` 폴백이라 절반이 난수였다(2026-09-06 폐기).
#   실데이터가 있다: 일화 frontmatter `극:` · 상징 파일명 넷 · 둥지 6~9장.
#   좌표는 층×장이 이미 쓰므로 극은 **테두리 색** 한 채널로 얹는다.
def get_sector(nid):
    return 0

# 잎 제거: 📜신의전언·🔵상징 중 뿌리에만 매달린 것
# ⚠️ 2026-09-20 — 같은 두 점을 잇는 선을 **링크가 나올 때마다** 그었다.
#   한 편이 같은 원소를 다섯 번 부르면 다섯 줄. 실측 186/658(28%)이 겹선이라
#   평균 차수 ⟨k⟩ 가 통째로 부풀고, 그 값 위에서 「겔」 판정이 나왔다.
#   쌍으로 접되 무게(w)를 남긴다 — 여러 번 부른 것은 굵게 그리면 되지, 여러 줄이 아니다.
#   플래그(obs·dynamo)는 OR 로 합친다. 한 번이라도 관측됐으면 관측된 선이다.
# 🏷️ 선 이름 넷 — **무슨 자로 그었나.** 센 것이 약한 것을 덮는다.
#   seat 좌석(주춧돌 표가 앉혔다) > ink 원고가 제 손으로 쓴 `[[ ]]`
#   > ref 재료 파일끼리 가리킨 `[[ ]]` > lean 기댄 책 > told 파일이 제 장을 신고했다
#   · ask 3차가 청했다 > pass 스침(글자째 다른 장에 있다). spine 제본선은 안 겹친다.
#   ⚠️ **이름 없는 선을 남기지 않는다** — 머리글이 「선 153」이라 적고 이름을 86 만 세면
#     나머지 67 이 어느 자로 그어졌는지 그림에 묻는 길이 없다(2026-12-06 고침).
#   ⚠️ ink 와 ref 는 **어디에 적혔나**가 다르다 — ink 는 책에 실리는 원고, ref 는 채석장
#     파일이다. 같은 꼴로 그리면 「책이 가리킨다」와 「내 메모가 가리킨다」가 섞인다.
#   같은 쌍이 두 자에 다 걸릴 때 약한 쪽이 이기면 앉은 자리가 스친 자리로 보인다.
_KRANK = {"pass": 1, "told": 2, "ask": 2, "lean": 3, "ref": 4,
          "ink": 5, "seat": 6, "spine": 7}

def _fold(edges):
    seen = {}
    for e in edges:
        k = tuple(sorted((e["s"], e["t"])))
        if k in seen:
            t = seen[k]; t["w"] = t.get("w", 1) + 1
            for f in ("obs", "dynamo", "rd"):
                if e.get(f): t[f] = e[f]
            if _KRANK.get(e.get("kind"), 0) > _KRANK.get(t.get("kind"), 0):
                t["kind"] = e["kind"]
        else:
            n = dict(e); n["w"] = 1; seen[k] = n
    return list(seen.values())

# 원고 전문 — 아래 자 둘(주춧돌 실측 · 이름 부르나)이 같이 쓴다. 한 번만 읽는다.
_PAGE_DIR = os.path.join(TOLZUL_DIR, "4차소통/원고")
_PAGE_FILES = ["0_여는물음","0_머릿말","0_인물소개","1🪞_거울새장","2🔭_망원경새장",
               "3💒_색유리새장","4⏱️_시계새장","5🐀_101","6🦋_나비사용자",
               "7🌷_튤립기술자","8🌫️_안개투자자","9🐦‍⬛_까마귀협력자","10🧫_101"]
_pages = {}
for _f in _PAGE_FILES:
    try: _pages[_f] = unicodedata.normalize("NFC", open(os.path.join(_PAGE_DIR, _f + ".md"), encoding="utf-8").read())
    except Exception: pass
_page = "".join(_pages.values())

# ── 📄 **재는 면은 하나다** — 공개면(`chapters/`)을 여기서 한 번 읽는다 (2026-12-29 위로 옮김)
#   왜 옮겼나 — 이 블록이 닻 바로 앞에 있어서, 그보다 **앞**에 서는 자들(이름을
#   부르나 · 선 검문 · 자리)은 어쩔 수 없이 **작업본**을 읽었다. 면이 둘이면
#   「선은 그었는데 닻은 빈다」가 생기고, 그 빈 닻이 「원고에 없다」인지 「아직
#   안 실렸다」인지 아무도 모른다. 한 면에서 재면 **선과 닻이 같이 서거나 같이 빈다.**
_RD = {1:"ch1_mirror_cage", 2:"ch2_telescope_cage", 3:"ch3_glass_cage",
       4:"ch4_clock_cage", 5:"ch5_mirror_nest", 6:"ch6_butterfly_nest",
       7:"ch7_tulip_nest", 8:"ch8_mist_nest", 9:"ch9_raven_nest",
       10:"ch10_mirror_close"}
# ⚠️ 2026-12-06 — 전에는 `_CHFILE`(주춧돌 블록 안의 사본)을 보고 `in dir()` 로 감싸
#   있었다. 사본을 지우자 **조용히 빈 사전이 되어 닻 95개가 전부 장 머리까지만** 갔다.
#   장 파일 이름의 SSOT 는 위쪽 `_CH_FILE` 하나다 — 사본을 두지 않는다.
# ⚠️ 닻은 **링크가 열 바로 그 면**에서 고른다 — `chapters/` 공개판이다 (2026-12-24).
#   전에는 vault 작업본에서 골랐고 🙋‍♀️ 가 **든 줄만** 뺐다. 그런데 잔차는 블록이라
#   이어지는 `➔` 줄에는 그 글자가 없다. 9장 ep34 의 닻이 「➔ 매화사 넉 줄은 안
#   지웠다 — 같은 종이 `바:46` …」 을 집었고, sync 가 그 줄을 걷으니 **공개면에 0건**
#   이라 링크가 조용히 빗나갔다. 손으로 거르는 자를 고칠 것이 아니라 **잴 면을 바꾼다**:
#   비계 문지기가 이미 걷어 낸 면을 읽으면 거를 것이 애초에 없다.
#   ⚠️ 공개면이 vault 보다 늦으면 닻이 빈다 — 그게 맞다. 아직 안 실린 구절로 링크를
#     걸면 또 빗나간다. 「틀린 닻보다 빈 닻이 낫다」가 여기서도 선다.
_GCB_CH = "/Users/hyunjimoon/golden-cage-book/chapters"
_RDPAGE, _rdsrc = {}, {"공개면": 0, "작업본": 0}
for _c in _RD:
    _t = ""
    try:
        _t = unicodedata.normalize("NFC", open(os.path.join(_GCB_CH, _RD[_c] + ".md"),
                                               encoding="utf-8").read())
        _rdsrc["공개면"] += 1
    except Exception:
        _t = _pages.get(_CH_FILE.get(_c, ""), ""); _rdsrc["작업본"] += 1
    # ⚠️ 주석을 여기서 걷지 마라 — `<!--일화:NN-->`·`<!--지식:이름-->` 표식을 보고
    #    닻을 고르는 가지가 있다. 걷으면 그 가지가 조용히 죽는다(2026-12-24 되돌림).
    #    글자로 안 세는 일은 `_nodes_of` 와 각 가지의 뒷정리가 한다.
    _RDPAGE[_c] = "\n".join(l for l in _t.splitlines() if "\U0001f64b" not in l)
print("   📄 닻을 고른 면 — 공개면 %d장 · 작업본 %d장(공개면에 없어서)"
      % (_rdsrc["공개면"], _rdsrc["작업본"]))

def _name_probes(fm, nid):
    """원고가 이 책을 부를 만한 **이름**. 원고의 인용 규약이 「번호 + 한국어 제목」이고
       저자는 성만 적히므로, ⑴ 한국어 이름의 각 토막 ⑵ 파일명의 한국어 토막
       ⑶ 원제 ⑷ 번역 제목 을 다 넣는다. 두 글자 이하는 버린다 — 아무 데나 걸린다."""
    out = []
    out += [t for t in re.split(r"\s+", fm.get("author_ko", "")) if t]
    # ⚠️ 2026-12-22 — 여기가 **한글 토막만** 줍고 있었다. 노드 이름이 전부 라틴인
    #   📜repenning_sterman_… 은 찾아볼 이름이 0개가 되어 「안 부른다」로 섰는데,
    #   9장이 `Repenning`·`Sterman` 을 제 이름으로 부르고 있었다. **원고가 아니라
    #   씨앗이 틀린 0** 이다. 라틴 토막도 줍는다 — 네 글자 아래는 아래 문턱이 거른다.
    out += [t for t in re.split(r"[_\s]+", nid.replace("📜", "")) if t]
    for k in ("work", "work_ko", "title_ko"):
        v = fm.get(k, "")
        if v: out.append(re.sub(r"^\d{3}\s*", "", v).strip())
    seen, keep = set(), []
    for t in out:
        t = t.strip(" 『』「」\"'")
        # ⚠️ 길이 문턱이 둘이다 — 한국어 이름은 두 글자가 보통이다(「오웰」·「표범」).
        #    라틴 글자에만 >3 을 건다. 처음에 >2 하나로 재서 오웰·람페두사를 잃었다.
        _ok = len(t) >= 2 if re.search(r"[가-힣]", t) else len(t) > 3
        if _ok and t not in seen:
            seen.add(t); keep.append(t)
    return keep

# ⚠️ 2026-12-29 — 이 자가 **책 전체**를 모집단으로 쟀다. 사례·지식은 「그 장 한 파일이
#   이 이름을 부르나」로 재는데 📜 만 「책 어딘가가 부르나」였다. 그래서 9장이 한 번 부른
#   『삼국유사』가 4·6·8장으로 가는 선 셋을 같이 통과시켰다 — **점은 검문을 받고 선은
#   안 받는** 꼴이다. 같은 자를 **장마다** 돌려 `_god_say` 에 적어 둔다. 선 검문(아래
#   「📜 선도 그 장 원고로」)과 닻(`_anchor`)이 같은 한 번의 측정을 나눠 쓴다 — 자는 안 는다.
#   ⚠️ **이름 하나가 책 하나를 가리키는 것은 아니다** — 「오웰」은 이 지도의 오웰 책
#      넷에 다 걸린다. 그래서 자를 두 눈금으로 읽는다. `_god_say`(**아무 이름이나**)는
#      **끊을 때**만 쓰고 — 0건이어야 끊으니 넉넉한 쪽이 보수적이다 — `_god_firm`
#      (**이 책만 가진 이름**)은 **그을 때·자리를 옮길 때** 쓴다. 약한 증거로 선을
#      더하면 지금 고치는 병을 반대쪽에서 또 앓는다. 이것은 `_INK` 가 2026-12-07 에
#      쓴 규칙(「한 권뿐인 저자만 이름으로 걸고」)을 같은 꼴로 민 것이다.
_sq = lambda t: re.sub(r"\s+", "", t).lower()   # 띄어쓰기·대소문자를 지운 꼴

def _ev_names(fm, nid):
    """**증거로 쓸 이름** — `_name_probes` 의 부분집합이고, **통째 이름**만 남긴다.
       왜 좁히나 — 닻은 토막이 틀려도 구절 하나가 빗나갈 뿐이지만, 증거는 토막 하나에
       **선이 선다.** 실측 2026-12-29: 파일 이름을 낱말로 쪼갠 탓에 4장의 영어 낱말
       `makes` 가 『Trickster Makes This World』를 4장에 앉혔고, 3장의 `Zero` 가
       『Zero to One』을 3장에 앉혔다 — 둘 다 그 책을 한 번도 안 부르는 장이다.
       ⚠️ 자를 새로 세우는 것이 아니다. 같은 이름표에서 **쓸 수 있는 것만** 고른다."""
    out, _stem = [], nid.replace("\U0001f4dc", "").replace("📜", "")
    _ak = (fm.get("author_ko") or "").strip()
    if _ak:
        out.append(_ak)
        if len(_ak.split()) > 1: out.append(_ak.split()[-1])      # 성만 부르는 자리
    for _k in ("work", "work_ko", "title_ko"):
        for _v in str(fm.get(_k, "")).split("·"):                 # 한 칸에 두 권 적은 자리
            _v = re.sub(r"^\d{3}\s*", "", _v).strip(" 『』「」\"'")
            if _v: out.append(_v)
    out.append(_stem.split("_")[0])                               # 저자 토막 (flaubert)
    out.append(_stem.split("_", 1)[-1].replace("_", " "))         # 작품 토막 (마담보바리)
    seen, keep = set(), []
    for t in out:                                                 # 문턱은 `_name_probes` 와 같다
        t = t.strip(" 『』「」\"'")
        if (len(t) >= 2 if re.search(r"[가-힣]", t) else len(t) > 3) and t not in seen:
            seen.add(t); keep.append(t)
    return keep
_mute, _god_say, _god_firm, _prb, _seed9 = [], {}, {}, {}, []
_gnodes = [n for n in nodes if n["layer"] == "second_hand"]
for _n in _gnodes:
    try: _fm = parse_fm(os.path.join(GODS_DIR, _n["id"] + ".md")) or {}
    except Exception: _fm = {}
    _n["_ps"] = _name_probes(_fm, _n["id"])          # 닻이 쓰는 넓은 이름표
    _n["_ev"] = _ev_names(_fm, _n["id"])             # 증거가 쓰는 좁은 이름표
    for _p in _n["_ev"]: _prb.setdefault(_sq(_p), set()).add(_n["id"])
for _n in _gnodes:
    _ps, _ev = _n.pop("_ps"), _n.pop("_ev")
    # 원고는 성을 대문자로 적고 노드 이름은 소문자라 **둘 다 내려서** 견준다.
    _hit = [p for p in _ps if p.lower() in _page.lower()]
    _only = [p for p in _ev if len(_prb[_sq(p)]) == 1]
    # 📄 **공개면**(`_RDPAGE`)에서 잰다 — 닻이 읽는 그 면이다. 작업본으로 재면
    #    「선은 그었는데 눌러도 구절이 없다」가 생긴다(실측 12-29: 그렇게 선 아홉).
    # ⚠️ **띄어쓰기를 지우고 견준다** — 이름 하나가 파일 이름에서는 붙어 있고(`마담보바리`)
    #    지면에서는 떨어져 있다(`036 마담 보바리`). 글자째 견주면 **거짓 0** 이 선다
    #    (12-29 실측: 플로베르가 그랬다. 6장이 제 손으로 부르는데 자가 못 봤다).
    #    닻은 이 꼴을 못 쓴다 — 닻은 지면에 **그대로 있는 글자**여야 하므로 원본으로 찾는다.
    # ⚠️ **끊는 자는 넓은 이름표(`_ps`)로 읽는다** — 닻이 쓰는 바로 그 이름표다. 좁은
    #    것으로 끊었더니 닻이 **구절까지 집은 선 넷**(모키어→4장 · 1984→6장 …)을 같이
    #    끊었다(12-29 실측). 「닻이 집는데 선이 없다」는 있을 수 없는 꼴이다.
    _god_say[_n["id"]] = {_c for _c in _RDPAGE
                          if any(_sq(p) in _sq(_RDPAGE[_c]) for p in _ps)}
    _god_firm[_n["id"]] = {_c for _c in _RDPAGE
                           if any(_sq(p) in _sq(_RDPAGE[_c]) for p in _only)}
    # 🌱 씨앗 빚 — **붙여야만** 걸리는 자리는 frontmatter 에 `work_ko:` 가 없다는 뜻이다.
    for _c in _god_say[_n["id"]]:
        if not any(p.lower() in _RDPAGE[_c].lower() for p in _ps):
            _seed9.append((_n["id"], _c))
    # 🌗 **점은 지우지 않고 찍는다**(2026-11-23 규약 그대로). 이름 자는 거짓 0 을 내는
    #    자다 — 12-29 실측: 씨앗은 `조엘 모키르` 인데 지면은 「조엘 모키어」라 적어, 4장이
    #    제 손으로 부르는 책이 「어느 장도 안 부른다」로 섰다. 그런 자로 **점을 지우면**
    #    원고가 멀쩡한데 지도가 깎인다. 지우는 것은 **선**뿐이고, 점은 노란 점선으로 운다.
    _n["named"] = bool(_hit)
    if not _hit: _mute.append((_n["id"], _ps))
# 🌗 둘을 같이 적는다 — 「책이 부른다」와 「장이 부른다」가 갈리는 수가 곧 빚이다.
_only0 = [i for i, c in _god_say.items() if not c and i not in {m[0] for m in _mute}]
print("   📏 원고가 이름을 부르나 — 📜 %d 중 **책이 안 부르는 것 %d · 열 장 밖(머릿말·인물소개)에만 선 것 %d**"
      % (sum(1 for n in nodes if n["layer"] == "second_hand"), len(_mute), len(_only0)))
for _i, _p in _mute:
    print("      🚨 %-44s 찾아본 이름 %s" % (_i, _p))
for _i in _only0:
    print("      🚨 %-44s 열 장 중 어느 장도 안 부른다 — 0_* 면에만 있다" % _i)
if _seed9:
    print("      🌱 띄어쓰기를 지워야만 걸리는 자리 %d — 씨앗에 `work_ko:` 를 적어라: %s"
          % (len(_seed9), " · ".join("%s→%d장" % (i.replace("📜", ""), c) for i, c in _seed9)))

# ── 🏭 사례 점이 전집 `company/` 를 문다 (2026-12-06) ───────────────────────
#  왜 — 사례 점 열여덟이 **라벨 한 글자**만 들고 있었다. 전집 137편에 갈등·결말이
#  이미 적혀 있는데 지도가 안 읽어, 점을 눌러도 갈 곳이 없고 카드가 빈 채였다.
_CO_DIR = os.path.join(ME_DIR, "제품/전집/company")
# ⚠️ **별칭 다섯** — 원고는 한글로 쓰고 전집 주소는 영문이다. 손으로 쥔 표이고
#   실측으로 다섯뿐이다(남은 열셋은 이름이 그대로 맞물린다 — 전수 확인 2026-12-06).
#   제록스·블록버스터는 전집 파일이 **아예 없다** — 지어내지 않고 빈칸으로 둔다.
#   「Tesla↔테슬라」만 방향이 거꾸로다: 원고 7장은 둘 다 쓰고 6장은 한글만 쓴다.
# ⚠️ 왼쪽이 **명부가 쓰는 이름**(= 지도 라벨), 오른쪽이 원고·전집이 쓰는 다른 꼴.
#   2026-12-07 — 명부의 기업명 여덟을 한글로 통일하자 선이 149→142 로 끊겼다.
#   원고가 아직 `Tesla`·`Better Place` 를 쓰고(7장은 한 장 안에서 두 꼴을 섞어 쓴다),
#   남의 장은 못 고치니 **여기서 둘 다 집는다.** 원고가 한글로 통일되면 오른쪽만 지운다.
_ALIAS = {"코닥": ["Kodak"], "위워크": ["WeWork"], "세그웨이": ["Segway"],
          "노키아": ["Nokia"], "테슬라": ["Tesla"],
          "제록스": ["xerox_parc"], "블록버스터": ["blockbuster"],
          "퀴비": ["Quibi"], "주세로": ["Juicero"], "러에코": ["LeEco", "leeco"],
          "베터플레이스": ["Better Place", "better_place"],
          "메르카도리브레": ["MercadoLibre"], "비욘드미트": ["Beyond Meat"],
          "버진오빗": ["Virgin Orbit"]}

# 열쇠 → (파일 이름, 주소). ⚠️ `co` 로 내보내는 것은 **파일 이름**이어야 한다 —
#   원고가 `[[leeco]]` 로 부르므로 `company:` 값("LeEco")을 들고 있으면 안 걸린다.
_CO = {}
if os.path.isdir(_CO_DIR):
    for _cf in sorted(os.listdir(_CO_DIR)):
        if not _cf.endswith(".md"): continue
        _cp = os.path.join(_CO_DIR, _cf)
        _cs2 = unicodedata.normalize("NFC", _cf)[:-3]
        for _k2 in (_cs2, re.sub(r"^[^0-9A-Za-z가-힣]+", "", _cs2)):
            _CO.setdefault(_k2, (_cs2, _cp))
        _cc = str((parse_fm(_cp) or {}).get("company", "")).strip().strip('"')
        _cc = re.sub(r"\s*\(.*?\)\s*", "", _cc).strip()
        if _cc: _CO.setdefault(_cc, (_cs2, _cp))

def _co_meta(nm):
    """사례 이름 → 전집 파일의 이름·주소·갈등·결말. 없으면 빈 칸을 돌려준다."""
    _flat = lambda t: t.lower().replace("_", "").replace(" ", "")
    for _k in [nm] + _ALIAS.get(nm, []):
        _kl = _flat(_k)
        _hit = next((st for st in sorted(_CO) if _flat(st) == _kl), None) \
            or next((st for st in sorted(_CO) if _flat(st).startswith(_kl)), None)
        if not _hit: continue
        _stem, _p = _CO[_hit]; _fm = parse_fm(_p) or {}
        _o = {"co": _stem, "vpath": _vp(_p)}
        if _fm.get("갈등") and _fm["갈등"] != "미정": _o["conf"] = _fm["갈등"]
        if _fm.get("outcome"): _o["out"] = _fm["outcome"]
        # 🫀 사례도 사람이 겪는다 — 카드가 이미 쥔 세 칸을 지도까지 올린다 (2026-12-07).
        #   `원고한줄` 은 **원고가 그 사례를 말한 대목**에서 길어 올린 한 줄이고,
        #   `founder`·`emotion` 은 전부터 카드에 있었는데 지도가 안 읽고 있었다.
        if _fm.get("원고한줄"): _o["gist"] = str(_fm["원고한줄"]).strip().strip('"')
        if _fm.get("emotion"):  _o["feel"] = str(_fm["emotion"]).strip().strip('"')
        if _fm.get("key_metric"): _o["metric"] = str(_fm["key_metric"]).strip().strip('"')
        # ⚠️ 카드의 `founder` 는 라틴 이름이고 원고는 한글로 부른다(賈躍亭 → 자웨팅).
        #   그래서 **원고가 부르는 이름**을 쥔 `원고인물` 이 있으면 그쪽이 이긴다.
        _fd = re.sub(r"[\[\]\"]", "", str(_fm.get("원고인물") or _fm.get("founder", ""))
                     ).split("|")[-1].strip()
        if _fd and _fd.lower() != str(_fm.get("company", "")).strip().lower():
            _o["who"] = _fd
        return _o
    return {}

# ── 🧱 주춧돌 셋 — 장마다 무엇이 **최종으로** 앉았나 (2026-11-27 신설) ──────────
#    원본 = 원고 폴더의 `주춧돌_셋_장마다.md` 한 표. 발행본은 gcb #166 이다.
#
#    왜 필요한가 — 자리를 일화 frontmatter 의 `투향장:` 으로 주면 **신고한 것이 전부**
#    들어온다(30편). 그런데 장마다 앉는 것은 그중 **고른 둘**이다. 표가 코멘트에만
#    있어서 생성기가 못 읽었고, 그래서 그래프와 표가 열 편 어긋나 있었다.
#    ⚠️ 표를 여기 베끼지 않는다 — 읽는다. 베끼면 SSOT 가 둘이 된다.
_ESSAY_DIR = "/Users/hyunjimoon/golden-cage-book/docs/essays"
_ESSAY_URL = "https://github.com/hyunjimoon/golden-cage-book/blob/main/docs/essays/"
def _essay_meta(num):
    """에세이 번호 → {제목, 주소}. 파일이 없으면 빈칸을 돌려준다(지어내지 않는다)."""
    try:
        hit = next(f for f in sorted(os.listdir(_ESSAY_DIR))
                   if f.startswith(str(num) + "_") and f.endswith(".md"))
    except Exception:
        return {}
    head = ""
    for l in open(os.path.join(_ESSAY_DIR, hit), encoding="utf-8"):
        if l.startswith("# "): head = l[2:].strip(); break
    return {"essay": head or hit[:-3], "essayUrl": _ESSAY_URL + hit, "essayNo": str(num)}

_CORNER_MD = os.path.join(_PAGE_DIR, "주춧돌_셋_장마다.md")
CORNER = {}
try:
    _rows = [l for l in open(_CORNER_MD, encoding="utf-8").read().split("\n")
             if re.match(r"^\|\s*\d{1,2}\s*\|", l)]
    for _l in _rows:
        _c = [x.strip() for x in _l.strip().strip("|").split("|")]
        _ch = int(_c[0])
        _split = lambda t: [x.strip() for x in t.split("·")
                            if x.strip() and x.strip() not in ("—", "(빈칸)", "**(빈칸)**")]
        CORNER[_ch] = {"ep": [x.strip("*") for x in _split(_c[1])],
                       "g":  [x.strip("*") for x in _split(_c[2])],
                       "example": [x.strip("*") for x in _split(_c[3])]}
except Exception as _e:
    print("   🚨 주춧돌 표를 못 읽었다 — 자리를 신고(투향장)로 둔다:", _e)

if CORNER:
    # ── 🧱 표가 세 층을 **통째로** 짓는다 (2026-11-27 단순화 룰링) ─────────────
    #   전에는 자가 아홉이었다 — 최소비용최대흐름·탐욕 최소덮개·문턱 셋·자리 출처 네 값·
    #   `투향장:` 신고·글자째 인용·이름 부르나. 그런데 👁️ 눈 셋이 토큰검색·통독·반증
    #   **서로 다른 방법으로 같은 답에 닿았고**, 판을 가른 자는 하나뿐이었다 —
    #   *원고를 펴서 그 장에 그게 있나 본다.* 나머지 여덟은 답을 못 바꿨다.
    #   그래서 그 하나만 남긴다. 종이에 다섯 줄로 되는 것이 이 지도의 자다.
    #   ⚠️ baesun_mcmf · jisik_cover 는 **지우지 않는다** — 「채석장에서 무엇을 고를까」를
    #      푸는 기획 도구로 제자리에 둔다. 이 지도는 「책에 무엇이 들어갔나」만 묻는다.
    #      두 물음이 한 표에 있던 것이 빚이었다.
    _drop = {n["id"] for n in nodes if n["layer"] in ("first_hand", "knowledge")}
    nodes = [n for n in nodes if n["id"] not in _drop]
    edges = [e for e in edges if e["s"] not in _drop and e["t"] not in _drop]
    node_ids -= _drop

    # ⚠️ 2026-12-06 — 번호는 **열쇠로 못 쓴다.** `ep68` 이 두 파일이었고(「거절 넷을 한 줄씩
    #    지운 마흔이틀」 · 「보여 달라고 했다」), 이 자리가 조용히 한 쪽을 덮어썼다. 표가
    #    「ep68」 이라 적으면 어느 쪽인지 기계가 **모르는데 안다고 답했다** — 실측: 보여 달라고
    #    했다의 양가감정이 지도에서 통째로 사라졌다. 그래서 이름 전체도 열쇠로 같이 받고,
    #    번호가 겹치면 **소리 내어 멈춰 세운다**(표가 번호만 적으면 그 줄이 틀린 자리에 앉는다).
    _EPT, _EPF, _dupe = {}, {}, {}
    for _f in sorted(os.listdir(EPISODES_DIR)):
        _m = re.match(r"^(ep\d+)_(.+)\.md$", unicodedata.normalize("NFC", _f))
        if _m:
            _num, _stem = _m.group(1), _m.group(0)[:-3]
            _dupe.setdefault(_num, []).append(_stem)
            for _k in (_num, _stem):                       # 번호 · 이름 전체 둘 다 열쇠
                _EPT[_k] = _m.group(2).replace("_", " ")
                _EPF[_k] = os.path.join(EPISODES_DIR, _f)
    for _num, _ss in sorted(_dupe.items()):
        if len(_ss) > 1:
            print(f"   🚨 번호 {_num} 이 {len(_ss)}개 — 표에는 **이름 전체**를 적어야 자리가 선다: {_ss}")

    # ── 🫀 갈등 하나 · 양가감정 둘 (2026-12-02 신설) ────────────────────────────
    #  왜 — 직접경험 점이 지도에서 **제목만** 들고 있었다. 「그 장 세 원소를 꿰는 실은
    #  감정」이 규약인데(gcb #186), 꿰는 쪽인 감정이 지도에 한 글자도 없었다.
    #  ⚠️ 자를 새로 만들지 않는다 — 갈등은 일화 frontmatter `마찰:` 이 이미 쥐고 있고,
    #     그 옆칸 `양가감정:` 하나만 더 선다. 낱말은 09_rotor_stator 의 묶음 열넷에서만 쓴다.
    #  갈등은 한 줄로 보이고(얹힘 앞 토막), 카드가 얹힘까지 펼친다 — 날짜가 붙은 기록이라 안 깎는다.
    def _ep_fm_chap(eid):
        """일화 파일이 `투향장:` 에 적은 장. 안 적혔으면 0 — 「쓰려고 정한 것」이라 비어도 정상이다."""
        p = _EPF.get(eid)
        if not p: return 0
        fm = parse_fm(p)
        m = re.match(r"\s*(\d+)", str(fm.get("투향장", "")))
        return int(m.group(1)) if m else 0

    def _ep_heart(eid):
        p = _EPF.get(eid)
        if not p: return {}
        fm = parse_fm(p)
        out = {}
        fr = fm.get("마찰", "")
        if fr:
            fr = fr.strip()
            out["conf"] = re.split(r"\s*\(2\d{3}-", fr)[0].strip()   # 얹힘 앞 토막
            tail = fr[len(out["conf"]):].strip().strip("()").strip()
            if tail: out["more"] = tail                              # 날짜 붙은 얹힘 — 안 깎는다
        amb = fm.get("양가감정", "")
        if amb:
            pair = []
            for part in amb.split(" · "):
                bits = re.split(r"\s+—\s+", part.strip(), maxsplit=1)
                if len(bits) == 2: pair.append([bits[0].strip(), bits[1].strip()])
            if pair: out["amb"] = pair
        return out

    # 🎞️ 경험 — §1 이 쥔 일화. **점 하나, 선 여럿**이다(정전과 같은 꼴).
    #   전에는 장마다 점을 새로 지어, 두 장에 선 일화 하나(ep02)가 똑같은 점 둘로 보였다.
    #   「점이 아니라 선이다」는 이 지도의 규칙이고, 일화만 예외일 까닭이 없다.
    #   앉는 장 = 일화 파일이 `투향장:` 에 적은 장(원고에 든 장 안에 있을 때만), 없으면 가장 이른 장.
    _ep_chs = {}
    for _ch, _v in sorted(CORNER.items()):
        for _e in _v["ep"]: _ep_chs.setdefault(_e, []).append(_ch)
    for _e, _chs in _ep_chs.items():
        _want = _ep_fm_chap(_e)
        _seat = _want if _want in _chs else min(_chs)
        _id = "ex_" + _e
        nodes.append({"id": _id, "label": "🎞️ " + _EPT.get(_e, _e), "depth": 3,
                      "marr_layer": 3, "layer": "first_hand", "r": 11, "chap": _seat,
                      "pos": POS_SELF, "pole": "", "ep": _e, **_ep_heart(_e)})
        node_ids.add(_id)
        for _c in _chs: edges.append({"s": _id, "t": "ch%d" % _c, "w": 1, "kind": "seat"})
    # 🍇 지식 · 🏭 사례도 **점 하나, 선 여럿**이다 (2026-12-06).
    #   전에는 id 에 장번호를 박았다(`kn_4_…` · `case_02_…`). 그러면 같은 이름이 두 장에
    #   서는 순간 **점이 둘로 쪼개져** 둘 다 차수 1 이 된다 — 한 재료가 여러 장에 선다는
    #   이 지도의 규칙을 일화만 지키고 둘은 안 지켰다. 이름을 열쇠로 쓴다.
    _g_chs, _case_chs = {}, {}
    for _ch, _v in sorted(CORNER.items()):
        for _g in _v["g"]:       _g_chs.setdefault(_g, []).append(_ch)
        for _nm in _v["example"]: _case_chs.setdefault(_nm, []).append(_ch)
    for _g, _chs in _g_chs.items():           # 지식 — §2 가 세운 것 (이름 그대로)
        # 📎 2026-12-07 — 지식 점 열셋이 **전부 이름뿐**이었다. 그 이름을 세운 글이
        #   `docs/essays/` 에 있는데 지도에서 그리로 가는 길이 0 이었다 — 사례 점이
        #   「이름과 결말뿐」이던 것과 같은 결손이다. 명부 칸이 `이름 (에세이 53)` 꼴로
        #   번호를 쥐면 공개면 파일을 찾아 제목과 주소를 같이 싣는다. 새 파일은 안 만든다.
        _em = re.search(r"\(에세이\s*(\d+)\)\s*$", _g)
        _gn = _g[:_em.start()].strip() if _em else _g
        _id = "kn_" + re.sub(r"\s+", "_", _gn)
        nodes.append({"id": _id, "label": _gn, "layer": "knowledge",
                      "chap": min(_chs), "pos": POS_SELF, "pole": "",
                      **(_essay_meta(_em.group(1)) if _em else {})})
        node_ids.add(_id)
        for _c in _chs: edges.append({"s": _id, "t": "ch%d" % _c, "w": 1, "kind": "seat"})
    _ep_seat = {e: c for c, v in CORNER.items() for e in v["ep"]}
    # 🏭 사례 — 원고가 쥔 이름. **신고가 아니라 실측이다**: 그 장 원고에 글자째 있나.
    #    열 방 중 5·10 은 마디면이라 사례가 0 이고, 그 빈칸은 결손이 아니라 산출물이다.
    _case_hit = 0
    for _nm, _chs in _case_chs.items():
        _pr = [_nm] + _ALIAS.get(_nm, [])
        _in = any(p in _pages.get(_CH_FILE.get(min(_chs), ""), "") for p in _pr)
        _case_hit += bool(_in)
        _cid = "case_" + re.sub(r"\s+", "_", _nm)
        nodes.append({"id": _cid, "label": _nm,
                      "layer": "example", "chap": min(_chs),
                      "pos": POS_SELF if _in else POS_NONE, "pole": "",
                      **_co_meta(_nm)})
        _m2 = nodes[-1]
        if _m2.get("who"):
            # 🚫 카드의 이름을 원고가 말한 것처럼 보이면 안 된다. 성(姓)·전체 이름 중
            #    하나라도 그 장 원고에 글자째 있을 때만 「원고가 부른다」로 센다.
            _pg2 = _pages.get(_CH_FILE.get(min(_chs), ""), "")
            _m2["whoIn"] = any(w and w in _pg2
                               for w in [_m2["who"]] + _m2["who"].split())
        node_ids.add(_cid)
        for _c in _chs: edges.append({"s": _cid, "t": "ch%d" % _c, "w": 1, "kind": "seat"})
    _ncase = sum(len(v["example"]) for v in CORNER.values())
    _nep   = sum(len(v["ep"]) for v in CORNER.values())
    print("   🧱 주춧돌 표 — 경험 %d · 지식 %d · 사례 %d(원고가 쥔 것 %d) · 1장 빈칸 %d"
          % (_nep, len({g for v in CORNER.values() for g in v["g"]}),
             _ncase, _case_hit, 2 - len(CORNER.get(1, {}).get("ep", []))))

# ── 🔗 선 셋을 더 그린다 — 👣 스침 · 🖋️ 원고의 손 · 📚 기댄 책 (2026-12-06) ──────
#  왜 — 사례 열여덟과 지식 열둘이 **차수가 전부 1** 이었다(실측 30/30). 주춧돌 표가
#  세는 것은 「앉은 자리」 하나뿐이고 지도가 그 표만 읽어, 한 점에서 한 장으로 가는
#  외다리 서른 개가 됐다. 그런데 원고는 더 쥐고 있다 — 같은 이름을 다른 장에서 부르고,
#  장과 장 사이에 제 손으로 `[[ ]]` 를 열넷 적어 뒀다.
#  ⚠️ **자는 하나 그대로다** — 셋 다 *원고를 펴서 그 장에 그게 있나 본다*. 보는 자리가
#    달라서 선에 이름을 달아 가늘게/굵게 가른다(화면이 굵기와 점선으로 읽는다).
#  ⚠️ **점은 새로 안 세운다** — 좌석 없는 이름(6장 애플 · 4·6장 넷플릭스 · 3장 theranos ·
#    8장 nubank)은 11-27 자장 판정대로 사례가 아니다. 좌석 있는 이름에만 선을 더한다.
_own_ch = {}
for _e in edges:
    if isinstance(_e.get("t"), str) and _e["t"].startswith("ch") and _e["t"][2:].isdigit():
        _own_ch.setdefault(_e["s"], set()).add(int(_e["t"][2:]))

# ① 👣 스친 자리 — 좌석 있는 이름이 **다른 장 원고에 글자째** 있다.
_pass_n = []
for _n in nodes:
    if _n["layer"] not in ("example", "knowledge"): continue
    _pr = [_n["label"]] + _ALIAS.get(_n["label"], [])
    for _c, _f in sorted(_CH_FILE.items()):
        if _c in _own_ch.get(_n["id"], set()): continue
        if any(p in _pages.get(_f, "") for p in _pr):
            edges.append({"s": _n["id"], "t": "ch%d" % _c, "kind": "pass"})
            _pass_n.append("%s→%d장" % (_n["label"], _c))
print("   👣 스친 자리 %d — %s" % (len(_pass_n), " · ".join(_pass_n) or "없다"))

# ── 📜 선도 **그 장 원고**로 검문한다 (2026-12-29) ─────────────────────────
#  뿌리 — 이 자리에 선을 놓던 것은 원고가 아니라 frontmatter 두 칸(`chapter` ·
#  `chapter_label`)이었다. 그 칸은 2026-06-14(`d1075e8b` 「본문 10장 전수 스캔」)에
#  한 번 적힌 뒤 **아무도 다시 안 쟀다** — 장 번호가 바뀌고 원고가 다시 쓰이는 동안
#  칸은 늙지 않는 척 서 있었다. 실측: 『삼국유사』의 `"4·6·8·9장"` 중 4·6·8 은
#  **그날의 원고에도** 「일연」·「삼국유사」가 0건이었다. 신고가 틀린 채로 반 년을 섰다.
#  ⚠️ 빈 닻으로는 안 막힌다 — 닻이 비면 선은 **장 머리로** 갔고, 독자에게는
#    「원고에 있다」와 구별되지 않는 **선 하나**로 보였다. 「틀린 닻보다 빈 닻이 낫다」를
#    선에도 민다: **틀린 선보다 없는 선이 낫다.**
#  ⚠️ **자는 안 는다** — 위 `_god_say`(닻이 쓰는 `_name_probes` 를 장마다 돌린 것)를
#    읽기만 한다. 한 번 잰 값을 점·선·닻 셋이 나눠 쓴다.
#  ⚠️ 재는 면은 **작업본**(`_pages`)이다 — 위 `named` 와 같은 면이라야 둘이 안 갈린다.
#    공개면으로 재면 sync 가 늦은 날 멀쩡한 선이 사라진다. 빈 닻은 괜찮고 **빈 선은 거짓**이다.
#  ⚠️ `ink`(원고의 `[[ ]]`)·`ask`(3차 청구 명부)는 **안 건드린다.** 앞엣것은 이미 원고의
#    손이고, 뒤엣것은 고르는 자가 아니라 명부다(2026-12-06 규약).
_told9, _cut9, _add9, _keep9 = {}, [], [], []
for _e in edges:
    _s9, _t9 = _e.get("s"), _e.get("t")
    if not (_e.get("kind") == "told" and _s9 in _god_say
            and isinstance(_t9, str) and _t9.startswith("ch") and _t9[2:].isdigit()
            and int(_t9[2:])):
        _keep9.append(_e); continue
    _c9 = int(_t9[2:])
    _told9.setdefault(_s9, set()).add(_c9)
    if _c9 in _god_say[_s9]: _keep9.append(_e)
    else: _cut9.append((_s9, _c9))
edges = _keep9
# 👣 거꾸로도 본다 — 원고가 부르는데 신고에 없는 장. 깎기만 하는 자는 반쪽이다.
#    **이 책만 가진 이름**(`_god_firm`)으로 부른 자리만 긋는다 — 「오웰」처럼 책 넷이
#    나눠 쓰는 이름은 어느 책인지 못 가리므로 **세기만 한다**(아래 ⚖️). 꼴은 `pass` 다,
#    사례·지식이 쓰는 그 꼴 그대로 — 「그 장에 이름이 있다」가 같은 말이기 때문이다.
_amb9 = []
for _s9 in sorted(_god_say):
    for _c9 in sorted(_god_say[_s9] - _told9.get(_s9, set())):
        if _c9 in _god_firm.get(_s9, set()):
            edges.append({"s": _s9, "t": "ch%d" % _c9, "kind": "pass"})
            _add9.append("%s→%d장" % (_s9.replace("📜", ""), _c9))
        else:
            _amb9.append("%s→%d장" % (_s9.replace("📜", ""), _c9))
print("   📜 간접경험 선을 그 장 원고로 검문 — 끊은 신고선 %d · 원고가 쥐었는데 신고에 없던 선 %d · 이름이 겹쳐 못 가린 자리 %d"
      % (len(_cut9), len(_add9), len(_amb9)))
for _s9, _c9 in _cut9:
    print("      ✂️ %-34s frontmatter 는 %d장이라는데 그 장이 그 이름을 0번 부른다"
          % (_s9.replace("📜", ""), _c9))
if _add9:
    print("      👣 " + " · ".join(_add9))
if _amb9:
    print("      ⚖️ 못 가린 자리 — " + " · ".join(_amb9) + "  (저자 이름을 책 여럿이 나눠 쓴다)")
# 🪑 점가 **선 자리**도 같은 자로 고친다 — 선만 고치면 선은 4장으로 가는데 점는 9장
#   열에 서 있는 꼴이 된다(실측: 📜mokyr 가 그랬다. 원고는 4장에서만 「모키어」를 부르고
#   주춧돌 표는 📜를 9장에 적어 뒀다). **원고가 무는 것이 신고보다 센 증거다** —
#   생각원소가 2026-10-29 에 이미 쓴 규약을 📜 에도 그대로 민다(`POS_OBS`).
for _n in nodes:
    if _n["layer"] != "second_hand": continue
    # 옮길까는 **넉넉한 자**로 묻고(지금 자리에 증거가 0인가), 어디로는 **엄한 자**로만
    # 답한다 — 엄한 자가 비면 **안 옮긴다.** 「오웰」처럼 책 넷이 나눠 쓰는 이름으로
    # 자리를 정하면, 끊은 거짓 선을 **거짓 자리**로 되살리는 꼴이 된다.
    _cs9 = _god_firm.get(_n["id"]) or set()
    if _cs9 and _n.get("chap") not in (_god_say.get(_n["id"]) or set()):
        print("      🪑 %-34s %s장 ➔ %d장 — 그 이름을 부르는 장으로 민다"
              % (_n["id"].replace("📜", ""), _n.get("chap"), min(_cs9)))
        _n["chap"], _n["pos"] = min(_cs9), POS_OBS
# 🔧 처방 — 고칠 것은 원고가 아니라 **칸**이다. 그대로 베껴 넣을 수 있게 적어 둔다.
for _s9 in sorted({s for s, _ in _cut9} | {s for s in _god_say
                                           if _god_say[s] - _told9.get(s, set())}):
    print("      🔧 %-34s chapter_label: \"%s\"   (신고 \"%s\")"
          % (_s9.replace("📜", ""),
             "·".join(str(c) for c in sorted(_god_say[_s9])) + "장" if _god_say[_s9] else "(없다)",
             "·".join(str(c) for c in sorted(_told9.get(_s9, set()))) + "장"
             if _told9.get(_s9) else "(없다)"))

# ② 🖋️ 원고가 제 손으로 쓴 선 — 원고의 `[[ ]]` 를 읽는다. 신고도 추론도 아니고 **손**이다.
#    📜 는 세문전 번호(`series_no`)와 한국어 저자 이름으로 걸린다 — 원고의 인용 규약이
#    「번호 + 제목」이고 저자는 한글 이름으로 부른다. 날짜·그 밖의 이름은 점이 아니라 통과.
_INK, _SER, _AUTH = {}, {}, {}
for _n in nodes:
    if _n["layer"] == "chapter" and _n.get("chap") in _CH_FILE:
        _INK[_CH_FILE[_n["chap"]]] = _n["id"]
    if _n["layer"] == "first_hand" and _n.get("ep"):
        _INK[_n["ep"]] = _n["id"]
    if _n["layer"] == "example" and _n.get("co"):
        _INK[_n["co"]] = _n["id"]
        _INK[re.sub(r"^[^0-9A-Za-z가-힣]+", "", _n["co"])] = _n["id"]
_have_now = {n["id"] for n in nodes}
for _gf in god_files:
    _gid = _gf[:-3]
    if _gid not in _have_now: continue
    _f4 = parse_fm(os.path.join(GODS_DIR, _gf)) or {}
    _sn = str(_f4.get("series_no", "")).strip().strip('"')
    _ak = str(_f4.get("author_ko", "")).strip()
    if _sn: _SER[_sn] = _gid
    if _ak: _AUTH.setdefault(_ak, []).append(_gid)
# ⚠️ 한 저자가 책을 여럿 쥐면 **이름 하나로는 어느 책인지 모른다** (2026-12-07).
#   전에는 `setdefault` 라 **먼저 읽힌 파일**이 이름을 가져갔다 — 4장의 `[[미셸 투르니에]]`
#   가 그 장이 말하는 『방드르디』가 아니라 『외면일기』로 갔고, 원고가 한 번도 안 부른
#   책이 4장에 앉아 있었다. 지도는 원고의 상이어야 한다.
#   한 권뿐인 저자만 이름으로 걸고, 여럿이면 **그 장이 번호로 같이 부른 책**으로 간다.
for _ak2, _gs in _AUTH.items():
    if len(_gs) == 1: _INK.setdefault(_ak2, _gs[0])
_ink_n, _amb = [], []
for _c, _f in sorted(_CH_FILE.items()):
    _links = re.findall(r"\[\[([^\]]+)\]\]", _pages.get(_f, ""))
    _norm = [unicodedata.normalize("NFC", x.split("|")[0].split("#")[0].strip().split("/")[-1])
             for x in _links]
    _here = {_SER[m.group(1)] for x in _norm
             for m in [re.match(r"^(\d{3})\s", x)] if m and m.group(1) in _SER}
    for _t in _norm:
        _m5 = re.match(r"^(\d{3})\s", _t)
        _tid = _SER.get(_m5.group(1)) if _m5 else _INK.get(_t)
        if _tid is None and _t in _AUTH:            # 저자 이름인데 책이 여럿이다
            _pick = [g for g in _AUTH[_t] if g in _here]
            _tid = _pick[0] if len(_pick) == 1 else None
            _amb.append("%d장 [[%s]]→%s" % (_c, _t, _tid or "못 가린다"))
        if _tid is None:
            _m6 = re.match(r"^(ep\d+)_", _t)
            if _m6: _tid = _INK.get(_m6.group(1))
        if _tid is None or _tid == "ch%d" % _c: continue
        edges.append({"s": _tid, "t": "ch%d" % _c, "kind": "ink"})
        _ink_n.append("%d장→%s" % (_c, _t))
print("   🖋️ 원고가 제 손으로 쓴 선 %d — %s" % (len(_ink_n), " · ".join(_ink_n) or "없다"))
if _amb: print("   ⚖️ 저자 이름이 책 여럿을 쥔 자리 %d — %s" % (len(_amb), " · ".join(_amb)))

# ③ 📚 기댄 책 — 지식 이름이 부르는 저자의 📜(「지라르 삼각형」의 지라르가 그 📜다).
#    한 저자가 이 지도에 책 **둘 이상**이면 안 긋는다 — 어느 책인지 원고가 안 적었다.
_auth = {}
for _gf in god_files:
    _gid = _gf[:-3]
    if _gid not in _have_now: continue
    _ak = str((parse_fm(os.path.join(GODS_DIR, _gf)) or {}).get("author_ko", "")).strip()
    if _ak and len(_ak.split()[-1]) >= 2:
        _auth.setdefault(_ak.split()[-1], []).append(_gid)
_lean_n = []
for _n in nodes:
    if _n["layer"] != "knowledge": continue
    for _w in re.split(r"[\s·]+", _n["label"]):
        for _sur, _gs in sorted(_auth.items()):
            if len(_gs) == 1 and _w.startswith(_sur):
                edges.append({"s": _n["id"], "t": _gs[0], "kind": "lean"})
                _lean_n.append("%s→%s" % (_n["label"], _gs[0].replace("📜", "")))
print("   📚 기댄 책 %d — %s" % (len(_lean_n), " · ".join(_lean_n) or "없다"))

# ④ 🪢 재료끼리 가리킨 선 — 📜 파일과 🎞️ 일화 파일이 **제 손으로 쓴** `[[ ]]`.
#    왜 — 상징과 생각원소의 위키링크는 읽는데 📜·🎞️·🏭 는 **한 번도 안 읽었다**. 그래서
#    오웰 넷이 서로 모르는 네 점이었고, 일화 열둘이 서로를 가리키는 줄을 다 잃었고,
#    전집이 Quibi·Juicero·Better Place 를 한 묶음으로 적어 둔 것이 지도에 없었다.
#    참조 지도인데 재료가 서로를 가리킨 선이 0 이면 그릴 것이 바큇살밖에 안 남는다.
_REF = dict(_INK)
for _n in nodes:                                  # 📜 는 번호 없이 id 로도 걸린다
    if _n["layer"] == "second_hand": _REF.setdefault(_n["id"], _n["id"])
def _ref_links(path, me):
    """그 파일이 가리킨 점들. 세문전 번호·일화 번호·📜 id 를 다 본다."""
    _out = set()
    try: _t = unicodedata.normalize("NFC", open(path, encoding="utf-8").read())
    except Exception: return _out
    for _l in re.findall(r"\[\[([^\]]+)\]\]", _t):
        _g = _l.split("|")[0].split("#")[0].strip().split("/")[-1]
        _m7 = re.match(r"^(\d{3})\s", _g)
        _c7 = _SER.get(_m7.group(1)) if _m7 else _REF.get(_g)
        if _c7 is None:
            _m8 = re.match(r"^(ep\d+)_", _g)
            if _m8: _c7 = _INK.get(_m8.group(1))
        if _c7 and _c7 != me and not _c7.startswith("ch"): _out.add(_c7)
    return _out
_ref_n = []
for _n in nodes:
    _p7 = None
    if _n["layer"] == "second_hand": _p7 = os.path.join(GODS_DIR, _n["id"] + ".md")
    elif _n["layer"] == "first_hand": _p7 = _EPF.get(_n.get("ep"))
    elif _n["layer"] == "example" and _n.get("vpath"):
        _p7 = os.path.join(VAULT_ROOT, _n["vpath"])     # 전집 `company/` 파일
    if not _p7: continue
    for _t7 in sorted(_ref_links(_p7, _n["id"])):
        edges.append({"s": _n["id"], "t": _t7, "kind": "ref"})
        _ref_n.append("%s→%s" % (_n["id"].replace("📜", ""), _t7.replace("📜", "")))
print("   🪢 재료끼리 가리킨 선 %d — %s" % (len(_ref_n), " · ".join(_ref_n) or "없다"))

_before = len(edges)
edges = _fold(edges)
print(f"   🔗 겹선 접기: {_before} → {len(edges)} (겹 {_before - len(edges)})")

if not CORNER:
    sys.exit("🚨 명부(주춧돌_셋_장마다.md)를 못 읽었다 — 자가 없으면 그리지 않는다.")

# ── 📨 3차 청구선 (2026-12-06) ───────────────────────────────────────────────
#  3차 손글씨 122건 중 **18건**이 「이 자료를 이 장에 걸어라」고 적었다. 그런데 원고가
#  아직 그 이름을 안 부르므로, 아래 `_keep_god`(= 원고가 부르나) 가 전부 떨어뜨린다.
#  빈칸이 그림에서 사라지면 「청한 적이 없다」와 구별이 안 된다 — 그래서 명부로 남긴다.
#  ⚠️ **자는 안 는다.** 고르는 자는 그대로 하나고(원고가 부르나), 이 블록은 *고르는 자가
#    아니라 명부*다 — 2026-11-25 「명부에는 덮개를 안 돌린다」와 같은 꼴이다.
#  ⚠️ **닻도 안 단다.** 구절이 원고에 아직 없으니 선은 **장 머리까지만** 간다.
#    아래 `_anchor` 가 이름을 못 찾아 저절로 그렇게 된다 — 여기서 손대지 않는다.
#  화면은 `named=False` 를 이미 점선 고리로 그린다(reference_graph.html). 새 그림말 없음.
# ⚠️ 2026-12-11 — 폴더가 `사람현지피드백3차` → `사람현지피드백3-1차` 로 **이름만 바뀌었다**.
#    지워진 게 아니라 옮겨진 것인데 이 주소가 옛 이름을 봐서 생성기가 sys.exit 했다(지도가 열흘 늙었다).
#    `3-2차` 는 사진뿐이고 청구선 명부가 없다 — 판독되면 그때 더한다.
ASK_TSV = os.path.join(MANUSCRIPT_DIR, "사람현지피드백3-1차", "3차_청구선.tsv")
if not os.path.exists(ASK_TSV):
    sys.exit("🚨 3차 청구선 명부가 없다 — %s" % ASK_TSV)
_ask_rows = []
for _ln in io.open(ASK_TSV, encoding="utf-8"):
    _ln = _ln.rstrip("\n")
    if not _ln.strip() or _ln.lstrip().startswith("#"): continue
    _f = [c.strip() for c in _ln.split("\t")]
    if len(_f) < 3 or not _f[2].isdigit(): continue
    _ask_rows.append((_f[0], unicodedata.normalize("NFC", _f[1]), int(_f[2])))
_have = {n["id"] for n in nodes}
_asked, _ask_new, _ask_nofile = set(), 0, 0
for _no, _mid, _ch in _ask_rows:
    if _mid == "-" or _mid not in _have:
        _ask_nofile += 1; continue
    _asked.add(_mid)
    if _ch and not any(e["s"] == _mid and e["t"] == "ch%d" % _ch for e in edges):
        edges.append({"s": _mid, "t": "ch%d" % _ch, "ask": _no, "kind": "ask"}); _ask_new += 1
print("   📨 3차 청구 — 명부 %d줄 · 살린 점 %d · 새 선 %d · 자료 파일 없음 %d"
      % (len(_ask_rows), len(_asked), _ask_new, _ask_nofile))

# 표가 명부다. 흐름도도 덮개도 안 돌린다 — 깎을 것이 애초에 없다.
_keep_ep = {n["id"] for n in nodes if n["layer"] == "first_hand"}
_keep_el = {n["id"] for n in nodes if n["layer"] == "knowledge"}
# 📜🪞 의 불 = 장 열. 같은 탐욕 덮개를 장 위에서 돌린다.
_claim = {n["id"]: ({n["chap"]} if n.get("chap") else set())
          for n in nodes if n["layer"] in ("second_hand", "symbol")}
for e in edges:
    for a, t in ((e["s"], e["t"]), (e["t"], e["s"])):
        if a in _claim and isinstance(t, str) and t.startswith("ch") and t[2:].isdigit():
            if int(t[2:]):
                _claim[a].add(int(t[2:]))
for _n in nodes:                      # 신고 0 → 선이 센 장으로 (원고가 센 것이 신고보다 세다)
    if _n["layer"] in ("second_hand", "symbol") and not _n.get("chap"):
        _cs = _claim.get(_n["id"]) or set()
        if _cs: _n["chap"] = min(_cs)
_homeless = {n["id"] for n in nodes
             if n["layer"] in ("second_hand", "symbol") and not n.get("chap")}
_lay = {n["id"]: n["layer"] for n in nodes}
_fires = set(range(1, 11))
# 📜 도 **같은 자 하나**로 고른다 (2026-11-27) — 덮개를 돌리지 않고 「원고가 그 책
#   이름을 부르나」만 본다. 종이로도 된다: 책 이름을 원고에서 찾아보면 끝이다.
_named = {n["id"] for n in nodes if n["layer"] == "second_hand" and n.get("named")}
# ⚠️ 2026-12-29 — **점을 고르는 자는 안 바꿨다.** 위 선 검문이 선을 끊으면 장으로 가는
#   선이 하나도 안 남는 📜 가 생기는데, 그래도 점은 제 신고 자리에 **노란 점선**으로 선다
#   — 「적혀 있으나 원고가 안 부른다」가 그 그림이고, 지우면 그 말이 사라진다.
#   이름 자는 거짓 0 을 내므로(씨앗 철자 하나로 0 이 된다) **지우는 쪽에 안 쓴다.**
# 📨 3차가 청한 📜 는 원고가 아직 안 불러도 남긴다 — named=False 그대로라 점선으로 선다.
_keep_god = sorted(_named | {i for i in _asked
                             if _lay.get(i) == "second_hand"})
# ⚠️ 2026-11-25 — **명부에는 덮개를 안 돌린다.** 돌렸더니 🪞가 1·5·9 를 덮어
#   🐦‍⬛까마귀가 「이미 덮였다」로 떨어졌고, 📕(열 장)을 넣자 나머지 여덟이 통째로
#   잉여가 됐다. 덮개는 **많은 것 중 고르는 자**고 열넷은 **고를 것이 아니라 명부**다.
#   자가 틀린 게 아니라 댄 자리가 틀렸다.
_keep_sym = [i for i, l in _lay.items() if l == "symbol"]

_keep = ({n["id"] for n in nodes if n["layer"] == "chapter"}
         | _keep_ep | _keep_el | set(_keep_god) | set(_keep_sym)
         | {n["id"] for n in nodes if n["layer"] == "example"}) - _homeless
_n0, _e0 = len(nodes), len(edges)
nodes = [n for n in nodes if n["id"] in _keep]
edges = [e for e in edges if e["s"] in _keep and e["t"] in _keep]
print("   ⛺️ 가차없이 깎았다 — 점 %d → %d · 선 %d → %d"
      % (_n0, len(nodes), _e0, len(edges)))
print("      🎞️ 일화 %d(자리) · 🍇 생각원소 %d(덮개) · 📜 신의전언 %d(장 덮개) · 🪞 상징 %d(장 덮개)"
      % (len(_keep_ep), len(_keep_el), len(_keep_god), len(_keep_sym)))

# ── 🎞️ 일화 자리는 **지면이 단 꼬리표**가 정한다 (2026-12-22) ───────────────
#   지금까지 자리는 일화 파일의 `투향장` 신고에서 왔다. 그건 **말뭉치의 주장**이고,
#   지면이 그 장면을 실제로 싣는지와 별개다. 그래서 9장에서 「곁— 청하지 않은 손」을
#   걷어냈는데 그것이 지던 ep27 이 **9장 점으로 그대로 서 있었다.** 지운 것이 그래프에
#   반영 안 되는 길이 바로 이것이다.
#   ⚠️ 「파일에 있다」 ≠ 「독자가 본다」. 본체는 지면이고 `투향장` 은 프록시다.
#   ⚠️ 제목·글귀로는 못 잰다 — 일화는 이름으로 안 불리고 장면으로 풀린다. 믿을 것은
#      저자가 제 손으로 단 `<!--일화:NN-->` 뿐이다.
_pagetag = {}
for _fn, _tx in _pages.items():
    _m = re.match(r"(\d+)\D", _fn)
    if not _m: continue
    _pagetag[int(_m.group(1))] = {t.lstrip("0") for t in re.findall(r"<!--일화:([0-9a-z_]+)-->", _tx)}
_drop = set()
for _x in nodes:
    if _x["layer"] != "first_hand": continue
    _e = re.sub(r"^ep", "", _x.get("ep", "")).split("_")[0].lstrip("0")
    if _e and _e not in _pagetag.get(_x.get("chap"), set()):
        _drop.add(_x["id"])
        print("      ✂️ ep%s — 그래프는 %s장이라는데 그 장 지면에 꼬리표가 없다" % (_e, _x.get("chap")))
if _drop:
    nodes = [n for n in nodes if n["id"] not in _drop]
    edges = [e for e in edges if e["s"] not in _drop and e["t"] not in _drop]
    print("      🎞️ 지면이 안 단 일화 %d개를 내렸다 — 점 %d · 선 %d" % (len(_drop), len(nodes), len(edges)))

# ── 🍇 지식도 같은 자로 — 지면이 안 단 것은 내린다 (2026-12-24 자장 룰링) ──────────
#   이름 대조는 샌다. 12-23 실측 — 9장은 「검사(檢査)의 역설」이라 漢字를 끼워 적고
#   8장은 「세 개의 S」라 풀어 쓴다. 이름으로 grep 하면 둘 다 0 으로 서고, 그 0 을
#   믿으면 멀쩡한 원고를 깎는다. 그래서 저자가 제 손으로 단 `<!--지식:이름-->` 만 믿는다.
#   🎞️ 일화의 ✂️ 검문과 같은 꼴이고, 까닭도 같다 — 표는 「쓰려던 것」을 쥘 수 있고
#   지면은 「든 것」만 쥔다. 이 지도가 묻는 것은 뒤쪽이다.
_ktag = {}
for _fn, _tx in _pages.items():
    _m = re.match(r"(\d+)\D", _fn)
    if not _m: continue
    _ktag[int(_m.group(1))] = {unicodedata.normalize("NFC", t)
                               for t in re.findall(r"<!--지식:([^>]+)-->", _tx)}
_kdrop = set()
for _x in nodes:
    if _x["layer"] != "knowledge": continue
    _nm = unicodedata.normalize("NFC", _x.get("label", "")).strip()
    if _nm and _nm not in _ktag.get(_x.get("chap"), set()):
        _kdrop.add(_x["id"])
        print("      ✂️ 지식 %s — 그래프는 %s장이라는데 그 장 지면에 꼬리표가 없다"
              % (_nm, _x.get("chap")))
if _kdrop:
    nodes = [n for n in nodes if n["id"] not in _kdrop]
    edges = [e for e in edges if e["s"] not in _kdrop and e["t"] not in _kdrop]
    print("      🍇 지면이 안 단 지식 %d개를 내렸다 — 점 %d · 선 %d"
          % (len(_kdrop), len(nodes), len(edges)))

# ── 🧬 동형 검문 — 세 층을 **제 장**에 맞댄다 (2026-12-22) — 깎은 뒤에 센다 ──────────────────
#   「원고와 그래프가 동형이어야 한다」는 자장의 제약을 수로 건다. 지금까지 📜 한 층만,
#   그것도 **책 전체**를 모집단으로 셌다. 사례·지식 쉰네 점은 아무도 안 셌다.
#   여기서는 더 센 자를 쓴다 — 점이 든 `chap` **그 장 한 파일**이 그 이름을 부르나.
#   ⚠️ 🎞️ 일화 층은 **이 자로 못 잰다.** 일화는 제목으로 불리지 않고 장면으로 풀어 쓰인다
#      (「네 싸움을 골라라」는 원고에 안 나오고 그 장면이 나온다). 자리 맞음은 다른 자가
#      이미 센다 — 「🪑 일화 자리 — 제 입으로 신고 · 이웃 투표」. 여기서 0 을 보고
#      일화를 지우면 **자가 틀려서 원고를 깎는** 꼴이 된다.
_ISO = {}
for _L in ("example", "knowledge"):
    _bad = []
    _ns  = [x for x in nodes if x["layer"] == _L]
    for _x in _ns:
        _lab = re.sub(r"^[^\w가-힣]+", "", _x.get("label", "")).strip()
        _pr  = [_lab] + [t for t in re.split(r"[\s·]+", _lab) if len(t) >= 2]
        if _x.get("co"): _pr.append(_x["co"])
        # ⚠️ `_pages` 열쇠는 장 번호가 아니라 **파일 이름**이다. 번호로 물으면 늘 빈
        #   글이 와서 **전부 「안 부른다」**가 된다 — 거짓 0 이 스물이 나온다.
        _tgt = next((v for k, v in _pages.items()
                     if re.match(r"%d\D" % _x.get("chap", 0), k)), "") if _x.get("chap") else ""
        if not any(q and q.lower() in _tgt.lower() for q in _pr):
            _bad.append((_x.get("chap"), _lab, _pr))
    _ISO[_L] = (len(_ns) - len(_bad), len(_ns))
    for _c, _lab, _pr in _bad:
        print("      🚨 %s장이 안 부르는 %s 점 — %s  찾아본 이름 %s" % (_c, _L, _lab, _pr))
# ⚠️ 2026-12-29 — 여기가 `named`(=**책 어딘가**가 부르나)를 읽고 있었다. 옆 두 층은
#   「그 장 한 파일이 부르나」로 재는데 📜 만 모집단이 책이라, 통과하는 자가 **셋이
#   아니라 둘**이었다. `_god_say` 로 바꿔 셋을 같은 자에 건다 — 점가 **선 자 그 장**이
#   그 이름을 부르나.
# 📜 는 **세기만 하고 막지 않는다** (2026-12-29). 두 까닭이다 — ⑴ 선 쪽은 이미 위에서
#   끊었으므로 거짓 주장은 그림에 안 남는다 ⑵ 이름 자는 씨앗 철자 하나로 거짓 0 을 내는데
#   (`조엘 모키르` ↔ 지면 「조엘 모키어」) 그 0 으로 생성기를 멈추면 **원고가 멀쩡한 날
#   지도가 안 나온다.** 막는 자는 꼬리표(`<!--지식:-->`)로 재는 두 층에만 건다.
# 📨 청구 명부는 아예 뺀다 — 「원고가 아직 안 불러도 남긴다」가 그 명부의 뜻이다(12-06).
_sh = [n for n in nodes if n["layer"] == "second_hand"]
_shbad = [n for n in _sh if n["id"] not in _asked
          and n.get("chap") not in _god_say.get(n["id"], set())]
for _x in _shbad:
    print("      🌗 %s장이 안 부르는데 선 📜 — %s (점선으로 세운다 · 선은 0)"
          % (_x.get("chap"), _x["id"]))
print("   🧬 📜 자리 동형 — %d/%d (막지 않고 센다 · 씨앗 철자가 0 을 만든다)"
      % (len(_sh) - len(_shbad), len(_sh)))
print("   🧬 동형 — " + " · ".join("%s %d/%d" % (k, v[0], v[1]) for k, v in _ISO.items())
      + "   (🎞️ 일화는 제목으로 안 불린다 — 자리 자가 따로 센다)")
# 🔒 **강한 제약**(자장 2026-12-22) — 셋 중 하나라도 제 장에서 안 불리면 그래프를 안 쓴다.
#   그래프는 원고의 그림자여야 한다. 원고에 없는 점이 서면 읽는 이가 **책에 있는 줄 안다.**
#   막히면 할 일은 둘 중 하나다 — 그 장이 그 이름을 부르게 쓰거나, 점을 내리거나.
#   ⚠️ 0 을 보면 **씨앗부터 읽어라.** 오늘 스물 중 넷이 자가 라틴 성을 안 주워 생긴
#      거짓 0 이었고, 스물 전부가 열쇠를 번호로 물어 생긴 거짓 0 이었다.
if any(h < t for h, t in _ISO.values()):
    raise SystemExit("🚨 동형 불통과 — 원고가 안 부르는 점이 그래프에 섰다. 위 🚨 줄을 보라")

# ── 🧬 되돌아보는 자 — 지면 ➔ 그래프 (2026-12-22) ──────────────────────────
#   위 검문은 **한 방향**만 본다. 점이 원고에 불리나. 그래서 **지면이 새로 진 것이
#   점으로 안 섰을 때** 아무도 안 운다. 실제로 그랬다 — 10장 §3-A 에 날짜 붙은 경험
#   여덟이 들어왔는데 그래프는 그중 둘만 글로 쥐고 있었고(ep72·ep15, 둘 다 `투향장` 이
#   비어 그래프에서 떨어진다), 나머지 다섯은 말뭉치에 **글 자체가 없다**.
#   ⚠️ **막지 않고 센다.** 지면이 앞서 나가는 것은 결함이 아니라 순서다 — 말뭉치가
#      따라오면 된다. 막으면 원고가 못 나간다. 자는 「조용히 지나가지 않게」가 전부다.
#   ⚠️ 마디(2025-12-13)까지만 센다. 2026 년 날짜는 **겪은 일이 아니라 고친 날**이라
#      넣으면 스물셋이 울고, 그 소리에 묻혀 진짜 다섯이 안 보인다(실측).
_DATE = re.compile(r"20[0-9]{2}[.\-][01][0-9](?:[.\-][0-3][0-9])?")
try:
    _epc = "".join(open(os.path.join(EPISODES_DIR, _f), encoding="utf-8").read()
                   for _f in os.listdir(EPISODES_DIR) if _f.endswith(".md"))
except Exception:
    _epc = ""
_known = {_d.replace(".", "-") for _d in _DATE.findall(_epc)}
_onpage = {}
for _fn, _tx in _pages.items():
    _m = re.match(r"(\d+)\D", _fn)
    if not _m: continue
    for _l in _tx.split("\n"):
        if _l.lstrip().startswith(">") or "🙋‍♀️" in _l or "<!--" in _l: continue
        for _d in _DATE.findall(_l):
            _c = _d.replace(".", "-")
            if _c <= "2025-12-31": _onpage.setdefault(_c, set()).add(int(_m.group(1)))
_gap = sorted(_d for _d in _onpage if _d not in _known)
# ⚠️ 2026-12-22 — 이 자는 **날짜가 말뭉치 어딘가에 있나**를 잰다. 「그 경험이
#   글로 있나」가 아니다. 둘은 다르고, 섞어 적었더니 **셋을 안다**고 울었는데 글을
#   맞대 보니 **하나**였다 — 2024-10 은 다른 일화(ep27 학위)의 날짜였고, 2025-12-13
#   은 ep15 에 있지만 **주는 손이 반대**다(§3-A 는 「이름은 남이 준다」인데 ep15 의
#   그날은 자장이 이름을 붙인 날이다). 같은 날이라고 같은 일이 아니다.
#   그러니 「아는 것」은 **윗값**이고 「모르는 것」은 **아랫값**이다. 참값은 사람이
#   글을 맞대야 나온다 — 자는 어디를 맞대야 하는지만 가리킨다.
print("   🧬 되돌아보는 자 — 지면이 진 경험 날짜 %d · 날짜가 말뭉치에 있는 것 %d(윗값)"
      " · **글이 없는 것 %d(아랫값)**"
      % (len(_onpage), len(_onpage) - len(_gap), len(_gap)))
for _d in _gap:
    print("      🚨 %s  %s장 — 지면엔 있고 기억 말뭉치엔 글이 없다" % (_d, sorted(_onpage[_d])))


# ── 🪞 상징 층을 장 줄로 접는다 (2026-12-07) ────────────────────────────────
#  왜 — 아홉 중 **일곱이 제 장 라벨을 한 번 더 말했다**(🪞거울↔「1 거울」·🌫️안개↔「8 안개」).
#  겹말인 줄 이미 알고 렌더러가 11-27 에 이름만 숨기는 예외를 달아 뒀다 — 예외로 가리는
#  것은 고친 것이 아니다. 접으면 **거울짝 다섯이 장 줄에서 바로 보인다**(1↔6 · 2↔7 …)
#  — 「장 번호 차가 5」가 곧 짝이 되고, 짝을 상징 층에서 따로 설명할 일이 없어진다.
#  🪞가 1·5·9 셋을 쥐던 것도 장↔장 선으로 살아남는다. 제 장을 가리킨 선만 사라진다.
_S2C = {n["id"]: "ch%d" % n["chap"] for n in nodes
        if n["layer"] == "symbol" and n.get("chap")}
nodes = [n for n in nodes if n["layer"] != "symbol"]
for _e in edges:
    _e["s"] = _S2C.get(_e["s"], _e["s"]); _e["t"] = _S2C.get(_e["t"], _e["t"])
_be = len(edges)
edges = _fold([e for e in edges if e["s"] != e["t"]])
print("   🪞 상징 %d 점을 장 줄로 접었다 — 선 %d → %d (제 장 가리킨 겹말이 사라졌다)"
      % (len(_S2C), _be, len(edges)))

for n in nodes:
    n.setdefault("pole", "")
    n.setdefault("pos", "")

# ── 👁️ 자리 기재 센서스 — 화면이 쓰는 숫자와 **같은 자**로 여기서도 찍는다 ──
from collections import Counter as _PC
_pc = _PC((n["layer"], n["pos"]) for n in nodes if n["layer"] not in ("root", "chapter"))
_tot = sum(_pc.values())
_nm = {"symbol": "🪞상징", "knowledge": "🍇지식", "second_hand": "📜간접경험", "first_hand": "🎞️직접경험"}
print("   👁️ 자리 기재 — 적힌 "
      f"{sum(v for (l, p), v in _pc.items() if p in ('self', 'obs'))}"
      f" · 이어 그린 {sum(v for (l, p), v in _pc.items() if p == 'vote')}"
      f" · 빈칸 {sum(v for (l, p), v in _pc.items() if p == 'none')} / {_tot}")
for _l in ("knowledge", "second_hand", "first_hand"):
    print(f"      {_nm[_l]} self {_pc[(_l,'self')]} · obs {_pc[(_l,'obs')]} "
          f"· vote {_pc[(_l,'vote')]} · none {_pc[(_l,'none')]}")

# Update GRAPH_HTML with the 3-Layer DATA
# ⚠️ vpath 는 **로컬 vault 경로**다. 공개판(golden-cage-book)에 실으면 내 디스크 구조가 공개된다.
#    obsidian:// 도 남의 기기에선 어차피 안 열린다 — 공개 출력에서는 털어낸다.
_PUBLIC = "golden-cage-book" in GRAPH_HTML
if _PUBLIC:
    for _n in nodes: _n.pop("vpath", None)
    print("   🔒 공개판 출력 — vpath 제거(로컬 경로 비공개)")

# ── 🔗 닻 — 점마다 **원고의 어느 자리**로 가나 (2026-11-27 신설) ──────────
#    왜 — 지도는 공간 축이고 원고는 시간 축이다. 둘이 같은 것을 가리키는데 서로를
#    못 가리켰다. 「이 점이 책의 어디냐」를 사람이 눈으로 찾아야 했다.
#
#    reader.html 이 이미 `?file=…&q=…` 로 **구절을 찾아 형광까지** 한다. 그러니
#    새 기계를 안 만든다 — 점마다 **그 장 원고에 실제로 있는 구절 하나**를 재서
#    달아 주면 끝이다. 자가 하나 더 느는 게 아니라, **이미 쓰는 자의 답을 적어 두는** 것.
#
#    ⚠️ 닻은 **재서** 단다. 못 재면 장 머리로 보내고 `q` 를 비운다 — 없는 구절을
#       달면 링크가 조용히 빗나가고, 그게 바로 묵은 표의 병이었다.
# 🚫 실명 — 목록도 **거는 자리**도 `silmyeong_gate.py` 하나가 쥔다 (룰링 2026-11-27).
#    자의 단위는 「사람」이 아니라 **「사람 × 층」**이다 — 같은 이름이 일화원소에선 빚이고
#    인용에선 갚음이다. 📜읽은 것·🧩지식만 이름을 세울 수 있고, 나머지 층은 막는다.
from silmyeong_gate import NAMES as _FORBIDDEN, scan as _silmyeong, allowed_layer as _cite_ok


# ── 🖋️ 원고가 **번호로** 부른 장 (2026-12-07) ───────────────────────────────
#  왜 — `[[ ]]` 는 vault 관습이라 **독자에게 안 보인다.** 본문의 「5장에서 앉았던
#  방이다」는 독자가 읽는 글자다. 약한 증거가 아니라 **센 증거**인데 자가 못 봤다:
#  거울짝 5↔10 이 10장 본문에 넉 줄 서 있는데 지도에서는 빈칸이었다(상징 층에도
#  10장 🧫 점이 없어 짝선이 애초에 그려진 적이 없다).
#  꼴은 `ink` 에 합친다 — 「원고가 제 손으로 저 장을 부른다」는 같은 말이라 선꼴을 안 늘린다.
#  ⚠️ 잔차(🙋‍♀️)·인용(>)·표(|)·머리(#) 줄은 뺀다 — 저자가 독자에게 쓴 문장이 아니다.
#  ⚠️ 조사를 걸러 세지 마라 — 처음 `장(?![가-힣])` 로 쟀더니 「5장에서」가 떨어져
#     5↔10 이 0 으로 보였다. 자가 틀렸는데 원고가 빈 것처럼 읽혔다.
_CHNUM = re.compile(r"(?<![0-9])(10|[1-9])\s*장(?!면)")
_num_n, _num_rd = {}, {}
for _c, _f in sorted(_CH_FILE.items()):
    # ⚠️ 2026-12-24 — 여기도 **공개면**(_RDPAGE)을 읽는다. 작업본을 읽으니 `rd` 가
    #   vault 에만 있는 글자를 달았고, 같은 병이 두 자리에서 났다.
    for _ln in _RDPAGE.get(_c, "").splitlines():
        _s2 = _ln.strip()
        if not _s2 or _s2[0] in ">|#" or "\U0001f64b" in _s2: continue
        for _m in _CHNUM.finditer(_s2):
            _b = int(_m.group(1))
            if _b == _c or _b not in _CH_FILE: continue
            _num_n[(_c, _b)] = _num_n.get((_c, _b), 0) + 1
            _num_rd.setdefault((_b, _c), _s2)   # 자르기는 **서식을 걷은 뒤**에 한다
            edges.append({"s": "ch%d" % _b, "t": "ch%d" % _c, "kind": "ink"})
_be2 = len(edges); edges = _fold(edges)
_mp = lambda p: _num_n.get((p, p+5), 0) + _num_n.get((p+5, p), 0)
print("   🖋️ 원고가 번호로 부른 장 %d쌍 · %d회 · 선 %d → %d — 거울짝 %s"
      % (len(_num_n), sum(_num_n.values()), _be2, len(edges),
         " · ".join("%d\u2194%d %d" % (p, p+5, _mp(p)) for p in range(1, 6))))

def _longest_shared(src, page, lo=14, hi=70):
    """src 와 page 가 **함께 쥔 가장 긴 토막**. 없으면 None.
       n-gram 집합으로 걸러서 늘린다 — 원고가 6만 자라 전수 비교는 못 쓴다."""
    if not src or not page: return None
    grams = {page[i:i+lo] for i in range(len(page) - lo + 1)}
    best = None
    i = 0
    while i <= len(src) - lo:
        g = src[i:i+lo]
        if g in grams:
            j = lo
            while i + j < len(src) and j < hi and src[i:i+j+1] in page: j += 1
            cand = src[i:i+j]
            if best is None or len(cand) > len(best): best = cand
            i += 1
        else:
            i += 1
    return best

# ⚓ 룰링 2026-11-27 (둘째) — **닻은 점이 아니라 선이 쥔다.**
#    까닭(실측) — 점과 장은 1:다다. 📜『The Lever of Riches』는 4장과 9장 둘에 서고,
#    『三國遺事』는 넷에 선다. 점에 닻을 하나 달면 **나머지가 못 닿는다** —
#    1:다 점 아홉이 선 서른을 쥐는데 점 클릭으로 닿는 곳은 아홉뿐이었다.
#    선 하나 = (재료, 장) 한 쌍이고, 그 쌍에는 갈 자리가 **딱 하나**다.
#    ⇒ 닻을 선마다 그 **선이 가리키는 장**에서 잰다. 같은 책도 장마다 다른 구절에 선다.

def _sec3(pg):
    """그 장의 §3 토막. 사례는 거기 산다 — 머리글이 §3 이면 다음 `## ` 전까지."""
    m = re.search(r"^## §3.*?$", pg, re.M)
    if not m: return ""
    nx = re.search(r"^## ", pg[m.end():], re.M)
    return pg[m.end(): m.end() + (nx.start() if nx else len(pg))]

def _frag(text, lo=9):
    """그 글에서 **브라우저가 한 조각으로 쥐는** 토막 중 가장 긴 것. 짧으면 빈 글자.
       ⚠️ 줄째 쥐고 뒤에서 줄이지 마라 — 뜻이 있는 쪽이 떨어져 나간다."""
    c = [t.strip() for t in _nodes_of(text) if len(t.strip()) >= lo]
    if not c: return ""
    t = re.sub(r"\s+", " ", max(c, key=len)).strip(" .,\u00b7\"'\u201c\u201d\u300c\u300d-")
    return t[:60] if len(t) >= lo else ""

def _line_with(pg, needle):
    """그 글자가 든 **첫 줄**을 닻 꼴로 다듬어 돌려준다. 못 찾으면 빈 글자."""
    for ln in pg.splitlines():
        if needle not in ln: continue
        t = re.sub(r"<!--.*?-->", " ", ln)
        t = re.sub(r"\[\[[^\]]*\]\]|[*`>#|]", " ", t)
        t = re.sub(r"\s+", " ", t).strip(" .,\u00b7\"'\u201c\u201d\u300c\u300d-")
        if len(t) > 8: return t[:60]
    return ""

def _anchor(node, chap, pg):
    """그 점이 **그 장** 원고에서 서는 자리. 못 찾으면 빈 글자."""
    lay = node["layer"]
    if lay in ("example", "knowledge", "symbol"):
        cand = node.get("label", "")
        # 🏭 사례는 **§3 에 산다** — 이름만 닻으로 쓰면 첫 언급(§1·§2)으로 떨어진다.
        #    2026-12-24 실측: 사례 닻 스물둘 중 넷(코닥·세그웨이·후지필름·위워크)이
        #    §1·§2 로 갔다. 스물둘 **전부** §3 에 적어도 한 번 서니 추측할 자리가 없다.
        if lay == "example" and cand:
            _s3 = _sec3(pg)
            for _nm in [cand] + list(_ALIAS.get(cand, [])):
                if not _nm or _nm not in _s3: continue
                # ⚠️ 줄째 쥐고 뒤에서 줄이면 **이름이 떨어져 나간다** — 처음에 그렇게 했더니
                #   「다: 첫째,」·「다: 셋째,」 같은 토막이 닻으로 섰다. 이름이 **든** 조각
                #   중에서 고른다. 조각은 브라우저가 쥐는 그대로라 줄일 일도 없다.
                _fr = [t for t in _nodes_of(_s3) if _nm in t and len(t.strip()) > 8]
                if not _fr:
                    # 이름이 통째로 굵게 박혀 조각이 이름 하나뿐일 때가 있다
                    #   (「**후지필름**은…」). 그때는 **같은 줄의 가장 긴 조각**을 쥔다 —
                    #   이름 옆에 형광이 서니 §3 으로 가는 일은 그대로 된다.
                    for _l3 in _s3.splitlines():
                        if _nm not in _l3: continue
                        _c3 = [t for t in _nodes_of(_l3) if len(t.strip()) > 8]
                        if _c3: _fr = [max(_c3, key=len)]; break
                if not _fr: continue
                _t3 = re.sub(r"\s+", " ", max(_fr, key=len)).strip(
                    " .,\u00b7\"'\u201c\u201d\u300c\u300d-")
                if len(_t3) > 60:                      # 이름 둘레로 창을 낸다
                    _i3 = _t3.find(_nm)
                    _t3 = _t3[max(0, _i3 - 16): _i3 + len(_nm) + 44].strip()
                if len(_t3) > 8: return _t3
        # 🍇 지식은 **제 꼬리표 줄**을 본다 — 일화가 그러듯이. 이름으로만 재면
        #    지면 표기가 다르거나(「세 개의 S」·「검사(檢査)의 역설」) 낱말 <span> 이
        #    쪼개는(「기술」 변곡점 · 폰히펠 「사용자」) 넷이 영영 장 머리까지만 간다.
        if lay == "knowledge" and cand:
            _mk = "<!--지식:%s-->" % cand
            for _lnk in pg.splitlines():
                if _mk not in _lnk: continue
                _t = _frag(_lnk)      # 줄째 쥐면 「세다: 제」 로 깎인다 — 조각으로 쥔다
                if _t: return _t
                break
        if cand and cand in pg: return cand
        # ⚠️ 2026-12-11 — 원고는 「Quibi」라 쓰는데 점 이름은 「퀴비」다. 딴이름 표는
        #   위에 이미 있었는데(_ALIAS) **닻만 그걸 안 읽어** 사례 다섯이 파일까지만 갔다.
        #   자가 틀린 게 아니라 아는 것을 안 쓴 것이다.
        for _al in _ALIAS.get(cand, []):
            if _al and _al in pg: return _al
        if cand and lay == "knowledge":
            tok = [w for w in re.split(r"\s+", cand)
                   if len(w) > 2 and w in pg
                   and (_cite_ok(lay) or not any(b in w for b in _FORBIDDEN))]
            if tok: return max(tok, key=len)
    elif lay == "second_hand":
        try: f2 = parse_fm(os.path.join(GODS_DIR, node["id"] + ".md")) or {}
        except Exception: f2 = {}
        c2 = [p for p in _name_probes(f2, node["id"]) if p in pg]
        if c2: return min(c2, key=lambda p: (pg.count(p), -len(p)))
    elif lay == "first_hand":
        # 🖋️ 원고가 **제 손으로** 가리킨 자리가 가장 센 증거다 (2026-12-11).
        #   §1 에서 그 일화를 쥔 마지막 줄 끝에 `<!--일화:NN-->` 이 붙는다(주춧돌 표 규약).
        #   글자 겹침으로 더듬기 전에 이것부터 본다 — 음화(「되물음이 **없었다**」)는
        #   겹치는 글자가 없어 더듬기로는 영영 안 잡히는데, 표식은 바로 가리킨다.
        _epn = re.sub(r"\D", "", str(node.get("ep") or ""))
        if _epn:
            _mk = "<!--일화:%02d-->" % int(_epn)
            for _ln in pg.splitlines():
                if _mk not in _ln: continue
                _s = re.sub(r"<!--.*?-->", " ", _ln)
                _s = re.sub(r"\[\[[^\]]*\]\]|[*`>#|]", " ", _s)
                _s = re.sub(r"\s+", " ", _s).strip(" .,·\"'\u201c\u201d\u300c\u300d-")
                if len(_s) > 8: return _s[:60]
        epf = None
        for f3 in os.listdir(EPISODES_DIR):
            if unicodedata.normalize("NFC", f3).startswith(node.get("ep", "\0") + "_"):
                epf = os.path.join(EPISODES_DIR, f3); break
        if epf:
            src = unicodedata.normalize("NFC", open(epf, encoding="utf-8").read())
            src = re.sub(r"^---.*?\n---\n", "", src, flags=re.S)
            # ⚠️ 2026-12-15 — 마크다운 링크와 주소를 **먼저** 걷는다.
            #   _longest_shared 는 가장 긴 공통 글자를 무는데, 일화 파일과 지면이 같은
            #   주소를 품고 있으면 **글이 아니라 주소**가 제일 길다. 위키링크 `[[..]]` 는
            #   걷고 있었는데 마크다운 `[글](주소)` 는 안 걷었다. 12-15 에 10장이 바뀌자
            #   ex_ep49 의 닻이 「](https://github.com/hyunjimoon/golden」 이 됐다(🔵인물 실측).
            #   글자는 남기고 주소만 버린다 — 「[글](주소)」 에서 「글」은 본문이다.
            src = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1 ", src)
            src = re.sub(r"https?://\S+", " ", src)
            src = re.sub(r"\[\[[^\]]*\]\]|[*`>#|\-]", " ", src)
            _res = (_longest_shared(src, pg) or "").strip(" .,·\"'\u201c\u201d\u300c\u300d")
            # 그래도 주소가 묻어 오면 닻을 안 세운다 — 틀린 닻보다 빈 닻이 낫다.
            return "" if ("](" in _res or "http" in _res) else _res
    return ""


# 🔗 닻이 **진짜 눌리는가** — reader.html 은 `q` 를 **한 텍스트 노드 안**에서만 찾는다
#    (`markRange` 가 TreeWalker 로 노드마다 indexOf 한다). 그래서 **굵게**·`코드`·
#    [링크]·<sup> 경계를 넘는 구절은 날글자에는 있어도 **브라우저에서 못 찾는다.**
#    2026-12-24 전수검사에서 그렇게 빗나간 닻이 넷이었다 — 셋은 `**` 를 통째로 물고
#    있었고(장 번호 훑기가 날 줄을 그대로 잘라 썼다) 하나는 `<sup>[글](…)` 을 물었다.
# ⚠️ `colorizeKeywords` 가 **낱말 스물**을 <span> 으로 감싼다 — 그것도 노드를 쪼갠다.
#    2026-12-24 브라우저 전수검사에서 이 규칙을 빼고 잰 자가 13건을 멀쩡하다고 말했다
#    (「기술 변곡점」은 「기술」에서, 장↔장 닻들은 「상상」·「확신」·「질서」에서 끊긴다).
#    ⚠️ 자를 고칠 때는 **브라우저에서 눌러 보고** 고친다. 흉내만으로는 이 규칙을 못 본다.
_KEYW = re.compile(r"(사용자|욕망|고통|환상|기술자|기술|상상|품위|작가|투자자|행동|손익"
                   r"|신념|확신|협력자|평가기준|척도|질서|명명)")
# `(?<=^|…)` 는 파이썬에서 못 쓴다(가변 길이) — 앞 글자를 같이 물고 돌려준다.
_KEYW1 = re.compile(r"(^|[\s\(\[\{'\"\u201c])(자|일|빚)(?=$|[\s\)\}\]\.,:;!?'\"\u201d])")
_INLINE = [(re.compile(r"<!--[^>]*-->"), " "), (re.compile(r"<[^>]+>"), "\u0000"),
           (re.compile(r"\[([^\]]+)\]\([^)]+\)"), None),
           (re.compile(r"\*\*([^*]+)\*\*"), None), (re.compile(r"\*([^*]+)\*"), None),
           (re.compile(r"`([^`]+)`"), None)]
def _nodes_of(md):
    """그 장이 브라우저에서 갖는 텍스트 노드들(근사). 쪼개는 것만 맞으면 된다."""
    out = []
    for raw in md.split("\n"):
        t = raw
        for _re, _rep in _INLINE:
            t = _re.sub(_rep, t) if _rep else _re.sub(lambda m: "\u0000" + m.group(1) + "\u0000", t)
        t = re.sub(r"^\s*[>#\-]+\s*", "", t).replace("|", "\u0000")
        t = _KEYW.sub(lambda m: "\u0000" + m.group(0) + "\u0000", t)   # colorizeKeywords
        t = _KEYW1.sub(lambda m: m.group(1) + "\u0000" + m.group(2) + "\u0000", t)
        out += [p for p in t.split("\u0000") if p.strip()]
    return out
_NODEPG = {}
def _in_one_node(c, q):
    if c not in _NODEPG: _NODEPG[c] = _nodes_of(_RDPAGE.get(c, ""))
    ql = q.lower()
    return any(ql in n.lower() for n in _NODEPG[c])
def _trim_to_node(c, q):
    """한 노드에 들 때까지 **뒤에서** 줄인다. 어절 경계에서 끊는다. 못 들면 빈 닻.
       ⚠️ 안 줄이고 드는 닻에는 길이 문턱을 걸지 마라 — 「뒤마」·「페스트」·「1984」 는
          두세 글자지만 멀쩡한 이름 닻이다(처음 6자로 막았다가 예순 개를 날렸다).
          문턱은 **줄여서 만든** 토막에만 건다 — 줄이다 만 토막은 뜻이 없다."""
    q = q.strip()
    if not q: return ""
    if _in_one_node(c, q): return q
    while q:
        cut = q.rfind(" ")
        if cut <= 0: return ""
        q = q[:cut].rstrip()
        if _in_one_node(c, q): return q if len(q) >= 6 else ""
    return ""
def _snap_words(q, c):
    """**앞**이 어절 중간에서 시작하지 않게 민다 — 「지 않았더니 / 눈 기약」 같은 닻을 막는다.
       ⚠️ 뒤는 안 민다. 한국어는 조사가 붙어서(「코닥이」·「제록스는」) 이름 닻이 거의 다
          뒤가 붙는다 — 뒤까지 밀면 멀쩡한 이름 닻 예순 몇 개가 통째로 날아간다(실측).
       ⚠️ 앞도 **글자**일 때만 민다. 따옴표·마침표·괄호는 멀쩡한 경계다 — 「공백이 아니면」
          으로 재니 「i don't think…」 가 「don't…」 로, 「M. Butterfly」 가 「Butterfly」 로 깎였다."""
    if not q: return q
    for n in _NODEPG.get(c, []):
        i = n.lower().find(q.lower())
        if i < 0: continue
        if i > 0 and (n[i-1].isalnum() or "\uac00" <= n[i-1] <= "\ud7a3"):
            k = q.find(" ")
            if k < 0: return q            # 한 어절뿐이면 그대로 둔다(이름 닻)
            cand = q[k+1:].strip()
            return cand if len(cand) >= 6 else q
        return q
    return q

_byid = {n["id"]: n for n in nodes}
for _n in nodes:                      # 장의 점만 제 닻을 쥔다 (그 장 머리)
    if _n["layer"] == "chapter" and (_n.get("chap") or 0) in _RD:
        _n["rd"] = _RD[_n["chap"]]
_rd_hit = _rd_miss = 0
_rd_why = []
for _e in edges:
    _c = None; _mat = None
    for _a, _b in ((_e["s"], _e["t"]), (_e["t"], _e["s"])):
        if isinstance(_b, str) and _b.startswith("ch") and _b[2:].isdigit() and int(_b[2:]) in _RD:
            _c, _mat = int(_b[2:]), _byid.get(_a)
    if _c is None or _mat is None or _mat["layer"] == "root":
        continue
    if _mat["layer"] == "chapter":
        # 장↔장 선(거울짝) — 「원고가 저 장을 번호로 부른 줄」이 닻이다.
        # ⚠️ 날 줄을 그대로 쓰면 `**` 와 `<sup>` 를 통째로 물어 브라우저가 못 찾는다.
        # ⚠️ 열쇠는 (불린 장, 부른 장)이다. 줄은 **부른 장**에 있으니 그 장으로 보낸다 —
        #    위 짝풀이에서 `_c` 가 뒤집히므로 여기서 방향을 다시 집는다.
        _b2 = int(_mat["id"][2:])
        if (_c, _b2) in _num_rd: _raw, _host = _num_rd[(_c, _b2)], _b2
        elif (_b2, _c) in _num_rd: _raw, _host = _num_rd[(_b2, _c)], _c
        else: _raw, _host = "", _c
        for _re2, _rep2 in _INLINE:
            _raw = _re2.sub(_rep2, _raw) if _rep2 else _re2.sub(lambda m: m.group(1), _raw)
        _raw = re.sub(r"^\s*[>#\-]+\s*", "", _raw.replace("\u0000", " ")).strip()[:60]
        _q2 = _snap_words(_trim_to_node(_host, _raw), _host) if _raw else ""
        _e["rd"] = _RD[_host] + ("|" + _q2 if _q2 else "")
        _rd_hit += bool(_q2); _rd_miss += (not _q2)
        continue
    _q = _anchor(_mat, _c, _RDPAGE.get(_c, ""))
    _q = _snap_words(_trim_to_node(_c, _q), _c) if _q else ""
    _e["rd"] = _RD[_c] + ("|" + _q if _q else "")
    _rd_hit += bool(_q); _rd_miss += (not _q)
    if not _q: _rd_why.append((_mat["layer"], _e.get("kind", ""), _mat["id"], _c))
print("   🔗 닻(선마다) — 구절까지 %d · 장 머리까지만 %d / 재료→장 선 %d"
      % (_rd_hit, _rd_miss, _rd_hit + _rd_miss))
# ── 🌗 빈 닻을 **까닭별로 센다** (2026-12-29) ──────────────────────────────
#   왜 — 빈 닻 하나는 「원고에 없다」일 수도 「자가 못 찾았다」일 수도 「공개면이 아직
#   안 실었다」일 수도 있다. 수 하나로 두면 셋이 섞여 아무도 안 운다 — 그 수가 늙는
#   방식이 바로 그것이다. 📜 는 위 검문이 이미 **작업본** 기준으로 잘랐으므로, 여기
#   남은 📜 빈 닻은 정의상 **작업본엔 있고 공개면엔 아직 없는** 자리다(sync 대기).
from collections import Counter as _RC
_rc = _RC((l, k) for l, k, _i, _c in _rd_why)
print("      🌗 빈 닻 까닭 — " + " · ".join("%s/%s %d" % (l, k, v) for (l, k), v in _rc.most_common()))
# 📜 는 선 검문과 **같은 면**에서 재므로 「원고에 없다」로 빈 닻이 설 수 없다. 남는 까닭은 둘뿐:
#   ⑴ 청구 명부(의도된 빈 닻) ⑵ 글자는 있는데 **굵게·<span> 이 쪼개** 브라우저가 한
#   노드 안에서 못 찾는다(`_trim_to_node`). 둘을 갈라 적는다 — 섞어 두면 ⑵가 숨는다.
_split = [(i, c) for l, k, i, c in _rd_why
          if l == "second_hand" and k != "ask" and c in _god_say.get(i, set())]
_other = [(i, c, k) for l, k, i, c in _rd_why
          if l == "second_hand" and k != "ask" and c not in _god_say.get(i, set())]
if _split:
    print("      ✂️ 글자는 있는데 **노드가 쪼개져** 못 집는 닻 %d — %s"
          % (len(_split), " · ".join("%s→%d장" % (i.replace("📜", ""), c) for i, c in _split)))
if _other:
    print("      🚨 까닭이 안 적히는 📜 빈 닻 %d — %s  (같은 면에서 쟀는데 비면 자를 의심하라)"
          % (len(_other), " · ".join("%s→%d장(%s)" % (i.replace("📜", ""), c, k) for i, c, k in _other)))

# 🚫 실명 문지기 — 공개 저장소에 쓰기 전에 **낼 것 전부**를 층으로 가려 훑는다.
#    인용 층(📜읽은 것·🧩지식)은 이름이 서야 빚이 0이라 통과시키고 적어만 둔다.
#    나머지 층에 이름이 서면 **안 내고 멈춘다** — 거기 선 이름은 동의받은 적이 없다.
_block, _cited = [], []
for _n2 in nodes:
    _hit2 = _silmyeong(json.dumps(_n2, ensure_ascii=False))
    if not _hit2: continue
    (_cited if _cite_ok(_n2["layer"]) else _block).append((_n2, _hit2))
if _cited:
    print("   📎 인용 층에 선 이름 %d — 통과시킨다(인용은 이름이 있어야 빚이 0)" % len(_cited))
    for _n2, _h in _cited:
        print("      · %-12s %s" % (",".join(_h), _n2.get("label", _n2["id"])[:34]))
if _block:
    print("   🚨 실명 문지기 — **안 내고 멈춘다.** 인용 아닌 층에 이름이 섰다:", file=sys.stderr)
    for _n2, _h in _block:
        print("      · %-12s %-10s %s" % (",".join(_h), _n2["layer"],
                                          _n2.get("label", _n2["id"])[:34]), file=sys.stderr)
    sys.exit(1)

# ── 📏 원고가 이 이름을 부르나 (2026-11-23 신설) ────────────────────────────
#    이 그래프의 덮개는 **frontmatter 의 `chapter`** 로 장을 덮는다. 그래서 한 점가
#    「3·5·7장」이라 적어 두기만 하면, 원고가 그 이름을 **한 번도 안 불러도** 살아남는다.
#
#    ⚠️ 이 자가 답하는 것은 **이름을 부르나** 하나뿐이다. 「쓸모가 있나」가 아니다.
#       생각원소(g…)는 원고가 이름이 아니라 **산문으로** 나르므로 이 자에 안 건다 —
#       걸면 전부 0 이 나오고, 0 은 발견이 아니라 자가 틀린 신호다(#117).
#       📜 간접경험만 잰다. 책은 이름으로 불리는 것이 정상이기 때문이다.
#
#    실측 11-23 — 📜 넷 중 둘이 이름 0 이다.
#       caillois 『Les Jeux et les Hommes』 : 카유아·카이와·Caillois·놀이와 인간 전부 0
#       hyde 『Trickster Makes This World』 : 하이드·Hyde·Trickster 0 — 다만 「트릭스터」는 4회.
#       그래서 꼬리표를 「안 쓴다」가 아니라 **「이름 안 부름」**으로 적는다. 생각은 설 수 있다.
#    🌗 지우지 않고 찍는다. 내릴지 이름을 적을지는 룰링이다.


# 📏 「글자째 인용」 자는 뗐다 (2026-11-27) — 표가 이미 **원고에 든 것만** 담으므로
#    같은 것을 두 번 재는 일이 된다. 자 하나 원칙.

# ── 인물 띠 넷 (2026-11-25 · /reader 8:0) ──────────────────────────────────
#   인물은 **점이 아니라 구간**이다. 다·세·세다는 한 장에 사는 게 아니라 몇 장에
#   걸쳐 있다가 교대한다 — 점으로 찍으면 그 교대가 안 보이고 띠로 그으면 그게 전부다.
#   점로 세우면 장 줄을 가로지르는 선이 10 → 26 이 되어 거미줄이 된다(/reader 실측).
#   ⚠️ 자를 두 벌 만들지 않는다 — 감정은 `scripts/09_rotor_stator.py` 가 지고
#   여기서는 그 **장부를 읽기만** 한다. 장부가 없으면 lead 를 비운다(0 이 아니라 빈칸).
_CHDIR = os.path.join(TOLZUL_DIR, "4차소통/원고")
_CHF = {1:"1🪞_거울새장",2:"2🔭_망원경새장",3:"3💒_색유리새장",4:"4⏱️_시계새장",
        5:"5🐀_101",6:"6🦋_나비사용자",7:"7🌷_튤립기술자",8:"8🌫️_안개투자자",
        9:"9🐦‍⬛_까마귀협력자",10:"10🧫_101"}
# ⚠️ 원고가 입을 준 화자는 **열**이다 (2026-12-07 실측). 셋만 세니 둥지 넷에서
#   62블록·화자 여덟이 통째로 안 보였다 — 작가 넷(황·뒤마·우나무노·일연)과
#   극 넷(사용자·기술자·투자자·협력자). 띠는 셋 그대로 두고 **수는 다 센다**:
#   안 세면 지도가 「이 장의 입은 둘뿐」이라 말하는 꼴이 된다.
_SPK = re.compile(r'^\*\*([^*:]{1,14}):\*\*', re.M)
_BAND3 = ("다", "세", "세다")
_say = {c: {} for c in _CHF}
_book = {}
for _c, _f in _CHF.items():
    _fp = os.path.join(_CHDIR, _f + ".md")
    if not os.path.exists(_fp): continue
    _t = open(_fp, encoding="utf-8").read()
    for _m in _SPK.finditer(_t):
        _k = _m.group(1); _say[_c][_k] = _say[_c].get(_k, 0) + 1
    _book[_c] = _t.count("📕") > 0 or ("일기장" in _t)

# 장부에서 장별 1위 화자를 읽는다 (없으면 빈칸)
_lead = {}
_ledger = os.path.join(GCB_SCRIPTS, "09_rotor_stator_장부.tsv")   # 입력 — 출력을 안 따라간다
if os.path.exists(_ledger):
    for _ln in open(_ledger, encoding="utf-8"):
        _p = _ln.rstrip("\n").split("\t")
        if len(_p) >= 3 and _p[0] == "1위" and _p[2] in ("다","세","세다"):
            _lead[int(_p[1])] = _p[2]

_PCOL = {"다":"#F08A3C", "세":"#C9B99A", "세다":"#E07AC8"}   # 09_rotor_stator 와 같은 색

# ── 👥 인물 셋이 제 소개를 들고 선다 (2026-12-02 신설) ────────────────────────
#  왜 — 띠 셋이 색과 장 범위만 들고 있어 **누구인지는 지도 밖에 있었다.** 다·세·세다는
#  장이 아니라 책 전체를 가로지르는 상징인데, 집으면 아무 말도 안 했다.
#  ⚠️ 글자를 여기 베끼지 않는다 — 원고 `0_인물소개.md` 를 읽는다. SSOT 는 원고다.
_CAST_PAGE = "0_인물소개"
_CAST_RD = "ch0_characters"        # reader.html 의 같은 면 (interactive/reader.html:742)
def _cast():
    pg = _pages.get(_CAST_PAGE, "")
    if not pg:
        print("   🚨 0_인물소개 를 못 읽었다 — 인물 띠가 소개 없이 선다")
        return {}
    out = {}
    # 질문지 둘 — 「다:」·「세:」 로 받아 적힌 자리. 세다는 질문지에 없다(5장에서 태어나므로).
    def _qa(head):
        m = re.search(r"\*\*Q\.\s*" + head + r".*?\*\*\n(.*?)\n\s*\n", pg, re.S)
        if not m: return {}
        d = {}
        for ln in m.group(1).split("\n"):
            k = re.match(r"^(세다|다|세):\s*(.+)$", ln.strip())
            if k: d[k.group(1)] = k.group(2).strip()
        return d
    want, fear = _qa("What do you desire\\?"), _qa("What do you fear\\?")
    for who in ("다", "세", "세다"):
        m = re.search(r"^##\s*" + who + r"\s*$\n(.*?)(?=^##\s|\n---)", pg, re.S | re.M)
        if not m: continue
        body = m.group(1)
        first = next((l.strip() for l in body.split("\n") if l.strip()), "")
        g = lambda k: (re.search(r"\*\*" + k + r"\*\*\s*:\s*(.+)$", body, re.M) or [None, ""])[1].strip()
        d = {"one": first, "strong": g("강점"), "debt": g("빚")}
        if want.get(who): d["want"] = want[who]
        if fear.get(who): d["fear"] = fear[who]
        # 닻은 **재서** 단다 — 못 재면 면 머리로 보낸다(생성기 전체와 같은 규약)
        d["rd"] = _CAST_RD + ("|" + first.rstrip(".") if first.rstrip(".") in pg else "")
        out[who] = d
    return out
_CAST = _cast()

# ── 🫀 인물 띠에 장별 감정 (2026-12-07) ─────────────────────────────────────
#  자를 새로 세우지 않는다 — **정본 감정 자**를 부른다.
#  SSOT = golden-cage-book/scripts/09_rotor_stator_배정.py (ASSIGN=배정 · cells()=실측).
#  배정만 적으면 신고이고 실측만 적으면 무엇을 재려 했는지가 사라진다 — **둘을 같이** 적는다.
#  ⚠️ 0 을 숨기지 마라. 6장 다 「절망·수치」 0 이 지금 가장 비싼 빈칸이고, 5장 세의
#     「영감」은 자의 묶음 열넷에 없어 **못 잰다**(0 이 아니다 — None 으로 보낸다).
_EMO = {}
try:
    import importlib.util as _ilu
    _SCR = GCB_SCRIPTS                                   # 입력 — 출력을 안 따라간다
    _sp = _ilu.spec_from_file_location("rs_bj", os.path.join(_SCR, "09_rotor_stator_배정.py"))
    _bj = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_bj)
    _cs = _bj.cells()
    for _c in range(1, 11):
        _k = str(_c); _da, _ot, _ow, _lit = _bj.ASSIGN[_k]
        for _w, _kk in (("다", _da), (_ow, _ot)):
            _cell = _cs.get((_k, _w))
            _EMO.setdefault(_w, {})[_k] = [_kk, None if not _cell else _cell[0]]
    print("   🫀 장별 감정을 띠에 싣는다 — %s"
          % " · ".join("%s %d장" % (w, len(v)) for w, v in _EMO.items()))
except Exception as _e:
    print("   ⚠️ 감정 자를 못 불렀다(%s) — 띠는 감정 없이 간다" % type(_e).__name__)

bands = []
for _who in ("세", "다", "세다"):
    _ch = sorted(c for c in _CHF if _say[c].get(_who, 0) > 0)
    bands.append({"id": _who, "label": _who, "color": _PCOL[_who], "chaps": _ch,
                  "say": {str(c): _say[c][_who] for c in _ch},
                  "lead": sorted(c for c, w in _lead.items() if w == _who),
                  "emo": _EMO.get(_who, {}),
                  **_CAST.get(_who, {})})
bands.append({"id": "📕", "label": "붉은 일기장", "color": "#B4443A",
              "chaps": sorted(c for c in _CHF if _book.get(c)),
              "say": {}, "lead": [],
              "mark": [5, 10],      # 대사가 아니라 물건으로 서는 두 장 = 주탑
              # 📕 은 **넷째 인물이 아니라 셋을 꿰는 실**이다 (룰링 2026-11-26).
              #   세가 쓰고(1~4) → 다가 품고 나가고(5) → 세다의 몸이 되고(6~9) → 10 에서 갈린다.
              #   세·다·세다 옆에 나란한 레인으로 깔면 「넷째 입」으로 읽힌다. 실은 층을 **건너간다**.
              #   그래서 띠가 아니라 레인을 옮겨 다니는 한 줄로 그린다(그리기는 reference_graph.html).
              # ⚠️ 2026-12-08 — 10 칸을 「찢」에서 **「당김」**으로 갈았다. 원고가 이긴다.
              #   원고 10장 §結 은 「당긴다」를 다섯 번 쓰고(193·215·219·225·229행), 세다는
              #   찢기지 않고 **스스로 손을 거둔다**. CLAUDE.md 인물 표도 10 장을
              #   「다가 세다를 당긴다 · 세다가 스스로 손을 거둔다(거둠=교환 ○ · 찢김=이동 ✗)」로
              #   못 박았다. 「찢」은 문체 설계도 상변화 표에만 남은 쪽이고 원고와 어긋나 있다
              #   (원고가 그 어긋남을 238·243행에 열어 적어 두었다).
              "thread": {**{c: "세" for c in (1, 2, 3, 4)}, 5: "다",
                         **{c: "세다" for c in (6, 7, 8, 9)}, 10: "당김"},
              # 「제본선」은 열다섯째 상징이 아니라 📕 의 **마지막 몸**이다 (gcb #81 열넷 유지).
              #   종이(1~4) → 품은 것(5) → 살(6~9) → 갈린 제본선(10). 그 낱말이 띠에 없어
              #   공개면에서 찾는 사람이 「아직 안 들어갔다」고 읽었다 (2026-11-26).
              "note": "5·10 은 물건으로 선다 — 실로 묶인 채 품고 나가고, 거기서 제본선이 갈린다"})
# ⚠️ 2026-12-08 — **손으로 박지 않는다. 센 값이 0 인 장만 「대사 없음」이다.**
#   전에는 {"5","10"} 을 상수로 박아, 같은 파일의 `say` 가 10 장에 다 6 · 세다 3 을
#   이미 세어 두고도 그림은 「대사 없음」이라 적고 있었다 — 한 입으로 둘을 말한 자리다.
#   원고 10장 §1 에 대사 블록 9 개가 섰다(2026-12-07, 자장 룰링 대기).
# ── 🤚 넘겨받음을 띠가 **직접** 말한다 (2026-12-08) ────────────────────────────
#  문제 — 세의 띠는 4장에서 멎고 세다의 띠는 6장에서 돋는다. 레인이 달라서 눈은
#  이것을 「끝남 + 시작」, 곧 남남으로 읽는다. **이어짐은 지금 📕 혼자 지고 있고**
#  빨간 실을 눈으로 따라간 사람만 「세가 세다로 넘어갔다」를 본다(2026-12-08 자장 관측).
#  고침 — 레인은 셋 그대로 두고, **비는 칸에 원고가 쓴 손짓을 낱말로 박는다.**
#  ⚠️ 낱말을 새로 짓지 않는다. 자가 원고보다 앞서 가면 다음 사람이 자를 보고 원고를
#     고친다. 그래서 CLAUDE.md 인물 표의 문장에서 **그대로** 떼 온다 —
#       5 장 「다가 세를 쏜다 — 세다가 생긴다」      → 쏘임 → 생김
#       10장 「세다가 스스로 손을 거둔다(거둠=교환 ○)」 → 거둠
#  ⚠️ 한 줄에 합치지 않는다 — 합치면 「세다는 세의 다음 모습」이라는, 원고에 없는
#     주장을 그림이 대신 하게 된다(세다는 품이되 임시고 끝에는 다·세가 직접 센다).
HANDOFF = {"5": "쏘임 → 생김", "10": "거둠"}

SILENT = {str(c): "대사 없음 — 이 장의 감정은 임자가 안 적힌 1인칭 문장에 있다"
          for c in _CHF if not sum(_say.get(c, {}).values())}
_other = {c: {k: v for k, v in _say[c].items() if k not in _BAND3} for c in _CHF}
for _n in nodes:
    if _n["layer"] == "chapter" and _n.get("chap") in _other and _other[_n["chap"]]:
        _n["voice"] = _other[_n["chap"]]
print("   🗣️ 띠 밖 입 %d블록 · 화자 %d — %s"
      % (sum(sum(v.values()) for v in _other.values()),
         len({k for v in _other.values() for k in v}),
         " · ".join("%d장 %s" % (c, " ".join("%s %d" % kv for kv in sorted(v.items())))
                    for c, v in sorted(_other.items()) if v)))
print("   🎭 인물 띠 — " + " · ".join(
    f"{b['label']} {len(b['chaps'])}장" + (f"(1위 {len(b['lead'])})" if b['lead'] else "")
    for b in bands))

# ── 잰 값을 글자로 내보낸다 (2026-12-17) ─────────────────────────────────────
#  왜 — 여태 이 자는 **합계만 찍었다.** 계기판(artifact)이 그 줄을 손으로 베껴 박았고,
#  12-09 의 「84회·짝 33」이 오늘 「91회·짝 40」인데도 계기판에는 옛 수가 서 있었다.
#  수가 늙은 것이 아니라 **잰 값이 자를 떠날 길이 없었다.** 그리고 합계는 방향을 지운다 —
#  `_num_n` 은 (부른 장 → 불린 장) 유향인데 `_fold` 가 무향으로 접는다. 오염이 한 방향인지
#  (다→세) 묻는 자리에서 방향을 잃으면 그 물음 자체를 못 센다.
_CM = os.path.join(os.path.dirname(GRAPH_HTML) or ".", "call_matrix.json")
with io.open(_CM, "w", encoding="utf-8") as _fh:
    json.dump({"asof": datetime.date.today().isoformat(),
               "ruler": "gen_graph_data.py · _CHNUM",
               "total": sum(_num_n.values()), "pairs": len(_num_n),
               "directed": {"%d>%d" % k: v for k, v in sorted(_num_n.items())},
               # 극 셋의 입 — 다(E 세기) · 세(B 세기) · 세다(둘의 결합). 외적 자의 재료.
               "say": {str(c): {k: _say[c].get(k, 0) for k in _BAND3} for c in sorted(_CHF)},
               "voice": {str(c): v for c, v in sorted(_other.items()) if v}},
              _fh, ensure_ascii=False, indent=1)
print("   📄 유향 호출표 → %s" % _CM)

data_json = json.dumps({"nodes": nodes, "edges": edges, "bands": bands, "silent": SILENT,
                        "handoff": HANDOFF,
                        "asof": datetime.date.today().isoformat()}, ensure_ascii=False)

# 🪞 동형 SSOT — 행렬면(references.html)이 같은 점·선을 읽게 곁에 둔다.
#    두 면이 「지식 형식 (Isomorphism)」으로 묶여 있는데(reader.html 사이드바)
#    여태 서로 다른 자료를 읽어 점이 83 대 31 로 갈려 있었다. 2026-12-13.
#    ⚠️ 이 파일을 손으로 고치지 마라 — 고칠 것은 이 생성기다.
GRAPH_JSON = os.path.join(os.path.dirname(GRAPH_HTML), "graph_data.json")
with open(GRAPH_JSON, "w", encoding="utf-8") as f:
    f.write(data_json)

if os.path.exists(GRAPH_HTML):
    html_txt = open(GRAPH_HTML, encoding="utf-8").read()
    # Replace const DATA = {...};
    new_html = re.sub(r'const DATA = \{.*?\};', f'const DATA = {data_json};', html_txt, flags=re.DOTALL)
    
    # Also update role colors in GRAPH_HTML
    role_json = 'const ROLE = {0:"#efe3c0", 1:"#b5a3f8", 2:"#7cb0db", 3:"#c5a55a"};'
    new_html = re.sub(r'const ROLE = \{.*?\};', role_json, new_html)
    
    with open(GRAPH_HTML, "w", encoding="utf-8") as f:
        f.write(new_html)
    # 🚧 멈춤선 — 실측 2026-12-05 점 83 · 선 111. 15% 아래로 떨어지면 멈춘다.
    #    왜 — 폴더 하나가 끊겨도 이 자는 그림을 멀쩡히 그린다. 소리를 내는 것은 이 두 줄뿐이다.
    #    원고가 자라 수가 오르면 아래 두 수를 **올려** 적는다(내려 적으면 자가 죽는다).
    _FLOOR_N, _FLOOR_E = 70, 94
    if len(nodes) < _FLOOR_N or len(edges) < _FLOOR_E:
        raise SystemExit(f"❌ 멈춤선 — 점 {len(nodes)}(바닥 {_FLOOR_N}) · 선 {len(edges)}(바닥 {_FLOOR_E}). "
                         "폴더가 끊겼는지 `python3 .claude/vault_paths.py --check` 로 먼저 본다.")
    print(f"✅ Successfully updated {GRAPH_HTML} with {len(nodes)} nodes and {len(edges)} edges!")
