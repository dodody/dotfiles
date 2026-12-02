"""선·면 와이어프레임 키트 — 공용 CSS·화면 조각(page·sec·step·detail·home·feed·manage·cmt_base 등) + 차단·신고 흐름 예시. 실행하면 현재 폴더에 block_wireframe.html·report_wireframe.html 생성."""
import pathlib

OUT = pathlib.Path.cwd()  # 실행한 폴더(스크래치패드)에 저장

CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,"Apple SD Gothic Neo","Pretendard",sans-serif;background:#fff;color:#222;padding:4px 12px 16px}

h1{font-size:19px;font-weight:800}
.lead{margin-top:6px;font-size:13px;color:#666;line-height:1.55}
.legend{display:flex;gap:14px;flex-wrap:wrap;margin-top:10px;font-size:12px;color:#666}
.legend span{display:inline-flex;align-items:center;gap:6px}
.dot{width:12px;height:12px;border-radius:50%;border:2px solid #222}
.sec{margin-top:16px;border:1px solid #d3d9e1;border-radius:4px;overflow:hidden}
.sec:first-child{margin-top:0}
.sec>h2{background:#f5f7fa;border-bottom:1px solid #d3d9e1;padding:8px 12px}
.sec>.desc,.sec>.flow,.sec>.notes,.sec>table.t{margin-left:12px;margin-right:12px}
.sec>.notes:last-child,.sec>table.t:last-child,.sec>.flow:last-child{margin-bottom:14px}
.sec h2{font-size:14px;font-weight:800;display:flex;align-items:center;gap:8px}
.badge{font-size:10.5px;font-weight:600;border:1px solid #aab2bd;border-radius:2px;padding:1px 6px;color:#5b6470}
.sec .desc{margin-top:8px;font-size:13px;color:#5b6470;line-height:1.5}
.flow{display:flex;flex-wrap:wrap;align-items:flex-start;gap:18px 8px;margin-top:14px}
.step{width:180px;display:flex;flex-direction:column;gap:7px}
.step.wide{width:300px}
.num{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700}
.num b{min-width:18px;height:18px;padding:0 4px;border-radius:2px;border:1.5px solid #3b424b;font-size:10px;display:inline-flex;align-items:center;justify-content:center}
.cap{font-size:12px;color:#5b6470;line-height:1.45}
.cap em{font-style:normal;font-weight:700;color:#222}
.next{align-self:center;color:#aab2bd;font-size:20px;margin-top:-30px}
.notes{margin-top:12px;font-size:12.5px;color:#2d333b;line-height:1.6;padding-left:2px}
.notes li{margin-left:16px}
table.t{margin-top:14px;border-collapse:collapse;width:100%;font-size:12.5px}
table.t th,table.t td{border:1px solid #d6dce3;padding:6px 8px;text-align:left;vertical-align:top;line-height:1.45}
table.t th{background:#f5f7fa}

/* ---------- 화면: 선과 면만 ---------- */
.ph{width:180px;height:360px;border-radius:6px;background:#fff;border:1.5px solid #3b424b;position:relative;overflow:hidden;color:#333}
.pc{width:300px;height:200px;border-radius:3px;background:#fff;border:1.5px solid #3b424b;position:relative;overflow:hidden;color:#333}
.sb{height:14px}
.hd{height:26px;display:flex;align-items:center;justify-content:space-between;padding:0 10px;font-size:10px;font-weight:700;border-bottom:1px solid #e3e7ec}
.hd .ic{font-size:13px;line-height:1;color:#333}
.logo{font-weight:800;font-size:10px}
.hero{height:110px;background:#edf0f4;position:relative}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(to top right,transparent calc(50% - .5px),#d3d9e1,transparent calc(50% + .5px)),linear-gradient(to top left,transparent calc(50% - .5px),#d3d9e1,transparent calc(50% + .5px))}
.hero.top{position:absolute;top:0;left:0;right:0;height:130px}
.hero-hd{position:absolute;top:0;left:0;right:0;z-index:2}
.hero-hd .hd{border-bottom:none}
.body{padding:8px 10px}
.ttl{font-size:10.5px;font-weight:700;line-height:1.3}
.meta{font-size:7px;color:#aab2bd;margin-top:3px}
.tags{display:flex;gap:3px;margin-top:5px}
.tag{font-size:6.5px;color:#7d8692;border:1px solid #d6dce3;border-radius:3px;padding:1px 4px}
.chips{display:flex;gap:3px;margin-top:8px;flex-wrap:wrap}
.chip{height:16px;display:inline-flex;align-items:center;font-size:7px;font-weight:600;border:1px solid #aab2bd;border-radius:3px;padding:0 4px;color:#333;position:relative;background:#fff}
.txt{height:5px;border-radius:3px;background:#edf0f4;margin-top:6px}
.cta{position:absolute;left:10px;right:10px;bottom:10px;height:24px;border-radius:3px;background:#dfe4ea;color:#333;font-size:8px;font-weight:700;display:flex;align-items:center;justify-content:center}
.tap{position:absolute;width:34px;height:34px;border-radius:50%;background:radial-gradient(circle,rgba(166,255,0,.55) 0%,rgba(166,255,0,.38) 30%,rgba(166,255,0,.14) 55%,rgba(166,255,0,0) 72%);transform:translate(-50%,-50%);z-index:20;pointer-events:none}
.dim{position:absolute;inset:0;background:rgba(25,35,50,.18);z-index:5}
.modal{position:absolute;left:12px;right:12px;top:50%;transform:translateY(-50%);background:#fff;border:1.5px solid #3b424b;border-radius:3px;padding:12px 10px 10px;z-index:6}
.modal .mt{font-size:9.5px;font-weight:700;text-align:center}
.modal .md{font-size:7px;color:#9aa3ae;text-align:center;line-height:1.5;margin-top:5px}
.btns{display:flex;gap:5px;margin-top:9px}
.btn{flex:1;height:22px;border-radius:3px;font-size:8px;font-weight:700;display:flex;align-items:center;justify-content:center;position:relative}
.btn.gray,.btn.line,.btn.light{border:1px solid #aab2bd;color:#333;background:#fff}
.btn.red{background:#2d333b;color:#fff}
.sheet{position:absolute;left:0;right:0;bottom:0;background:#fff;border-top:1.5px solid #3b424b;border-radius:4px 4px 0 0;padding:9px 10px 10px;z-index:6}
.sheet .grab{width:24px;height:3px;border-radius:2px;background:#d3d9e1;margin:0 auto 7px}
.sheet .st{font-size:9.5px;font-weight:700}
.sheet .sd{font-size:6.8px;color:#aab2bd;margin-top:3px;line-height:1.45}
.opt{display:flex;justify-content:space-between;align-items:center;font-size:7.6px;padding:4px 0;border-bottom:1px solid #eef1f4}
.cb{width:9px;height:9px;border:1.2px solid #aab2bd;border-radius:2px}
.cb.on{background:#2d333b;border-color:#2d333b}
.ta{height:26px;border:1px solid #d6dce3;border-radius:3px;font-size:6.5px;color:#a3acb7;padding:4px 5px;margin-top:5px}
.done{text-align:center;padding:6px 0 2px}
.chk{width:26px;height:26px;border-radius:50%;border:1.5px solid #3b424b;font-size:13px;font-weight:700;display:inline-flex;align-items:center;justify-content:center}
.done .st{margin-top:6px}
.done .sd{white-space:pre-line}
.toast{position:absolute;left:10px;right:10px;top:20px;z-index:9;background:#2d333b;color:#fff;font-size:7.2px;border-radius:3px;padding:6px 7px;text-align:center;line-height:1.4}
.toast.bottom{top:auto;bottom:14px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:6px 10px}
.card{height:84px;border-radius:3px;background:#edf0f4;position:relative;overflow:hidden}
.card.b,.card.c{background:#edf0f4}
.card .nm{position:absolute;left:5px;bottom:20px;font-size:6.5px;font-weight:700;color:#5b6470}
.card .ub{position:absolute;left:5px;right:5px;bottom:5px;height:13px;border-radius:3px;border:1px solid #9aa3ae;background:#fff;font-size:6.5px;font-weight:700;display:flex;align-items:center;justify-content:center}
.hc{display:flex;gap:5px;padding:4px 10px;overflow:hidden}
.hc .card{width:56px;flex-shrink:0;height:76px}
.sh{font-size:8px;font-weight:700;padding:8px 10px 2px}
.menu-sheet .item{font-size:8.5px;padding:7px 2px;font-weight:700;position:relative}
.dd{position:absolute;z-index:8;background:#fff;border:1.5px solid #3b424b;border-radius:3px;padding:2px 0;min-width:64px}
.dd div{font-size:7.5px;padding:5px 9px;font-weight:700;position:relative}
.post{padding:7px 10px;border-bottom:1px solid #edf0f4}
.prow{display:flex;align-items:center;gap:5px}
.av{width:14px;height:14px;border-radius:50%;background:#dfe4ea;flex-shrink:0}
.pn{font-size:7.5px;font-weight:700}.pt{font-size:6px;color:#aab2bd}
.more{margin-left:auto;font-size:10px;color:#5b6470;line-height:1}
.pimg{height:62px;border-radius:3px;margin-top:5px;background:#edf0f4}
.ptxt{font-size:7px;margin-top:4px;color:#5b6470}
.prof{display:flex;align-items:center;gap:7px;padding:9px 10px}
.prof .av{width:26px;height:26px}
.mrow{display:flex;justify-content:space-between;font-size:8px;padding:7px 11px;border-bottom:1px solid #eef1f4}
.mrow.hl{background:#f5f7fa}
.sec-t{font-size:6.5px;color:#aab2bd;padding:8px 11px 2px}
.cmt-sheet{position:absolute;left:0;right:0;bottom:0;top:62px;background:#fff;border-top:1.5px solid #3b424b;border-radius:4px 4px 0 0;z-index:6;padding:7px 9px}
.sort{display:inline-block;font-size:6.5px;border:1px solid #aab2bd;border-radius:3px;padding:1px 4px}
.input{height:18px;border-radius:3px;border:1px solid #d6dce3;font-size:6.5px;color:#a3acb7;display:flex;align-items:center;padding:0 6px;margin:7px 0}
.cmt{display:flex;gap:5px;padding:5px 0}
.cmt .c{flex:1}.cmt .cn{font-size:7px;font-weight:700}.cmt .cc{font-size:7px;color:#5b6470;margin-top:2px}
.ghost{opacity:.4;border-style:dashed!important}
.pc .side{position:absolute;left:0;top:0;bottom:0;width:54px;border-right:1px solid #e3e7ec;padding:9px 6px;font-size:6.5px;color:#9aa3ae;line-height:2}
.pc .main{position:absolute;left:62px;right:10px;top:12px;display:flex;gap:10px}
.pc .pimg2{width:78px;height:104px;border-radius:3px;background:#edf0f4;flex-shrink:0}
.pc .modal{left:50%;right:auto;width:176px;transform:translate(-50%,-50%)}
"""

def page(title, lead, sections):
    """제목·설명·범례 없이 섹션만 — 설명은 Notion 본문에 쓴다(title·lead는 <title>에만)."""
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>
{''.join(sections)}
</body></html>"""

def sec(title, badges, desc, flow, notes=""):
    b = "".join(f'<span class="badge {k}">{v}</span>' for k, v in badges)
    return f'<section class="sec"><h2>{title} {b}</h2><p class="desc">{desc}</p><div class="flow">{flow}</div>{notes}</section>'

def step(n, label, screen, cap, wide=False):
    return f'<div class="step{" wide" if wide else ""}"><div class="num"><b>{n}</b>{label}</div>{screen}<p class="cap">{cap}</p></div>'

NEXT = '<div class="next">›</div>'
SB = '<div class="sb"></div>'

def detail(chips_tap=None, header_more=False, extra="", app=False):
    chips = [("좋아요", "like"), ("공유", "share"), ("저장", "save"), ("차단", "block")] + ([] if app else [("신고", "report")])
    ch = ""
    for label, key in chips:
        tap = '<i class="tap" style="left:50%;top:50%"></i>' if key == chips_tap else ""
        ch += f'<span class="chip">{label}{tap}</span>'
    more = '<span class="ic">⋮</span>' if header_more else '<span class="ic"></span>'
    return f"""<div class="ph"><div class="hero top"></div><div class="hero-hd">{SB}<div class="hd"><span class="ic">‹</span>{more}</div></div>
<div style="position:absolute;top:150px;left:0;right:0" class="body"><div class="ttl">피투성이 짐승의 순애</div><div class="meta">출시일 2026.6.12 · 최근 업데이트 2026.11.27</div>
<div class="tags"><span class="tag">로맨스</span><span class="tag">1:1 롤플레잉</span></div><div class="chips">{ch}</div>
<div class="txt" style="width:90%;margin-top:12px"></div><div class="txt" style="width:70%"></div><div class="txt" style="width:80%"></div></div>
<div class="cta">대화하기</div>{extra}</div>"""

def home(extra=""):
    return f"""<div class="ph">{SB}<div class="hd"><span class="logo">crushpop</span><span class="ic">⌕</span></div>
<div class="sh">지금 뜨는 캐릭터</div><div class="hc"><div class="card"></div><div class="card b"></div><div class="card c"></div></div>
<div class="sh">새로 나온 작품</div><div class="hc"><div class="card c"></div><div class="card"></div><div class="card b"></div></div>{extra}</div>"""

# ============================ 차단 ============================
block_modal = f"""<div class="dim"></div><div class="modal"><div class="mt">이 캐릭터를 차단할까요?</div>
<div class="md">차단하면 홈·검색·대화 목록에서 보이지 않아요.<br>프로필 &gt; 차단 관리에서 해제할 수 있어요.</div>
<div class="btns"><span class="btn gray">취소</span><span class="btn red" style="position:relative">차단하기<i class="tap" style="left:50%;top:50%"></i></span></div></div>"""

creator_page = f"""<div class="ph">{SB}<div class="hd"><span class="ic">‹</span><span>작가</span><span class="ic"></span></div>
<div class="prof"><div class="av"></div><div><div class="pn" style="font-size:10px">김먼지</div><div class="pt">팔로워 120 · 작품 6</div></div></div>
<div style="display:flex;gap:14px;padding:0 12px;font-size:8px;font-weight:700"><span style="color:#878a93">게시물</span><span style="border-bottom:2px solid #f7f7f8;padding-bottom:3px">캐릭터 6</span></div>
<div class="grid" style="margin-top:6px"><div class="card" style="position:relative"><span class="nm">차단한 캐릭터</span><i class="tap" style="left:50%;top:45%"></i></div><div class="card b"></div><div class="card c"></div><div class="card"></div></div>
EXTRA</div>"""

profile_menu = f"""<div class="ph">{SB}<div class="hd"><span>프로필</span><span class="ic">⚙</span></div>
<div class="prof"><div class="av"></div><div><div class="pn" style="font-size:10px">강민정67</div><div class="pt">팔로워 0 · 팔로잉 2</div></div></div>
<div class="sec-t">개인</div><div class="mrow"><span>대화 프로필</span><span>›</span></div><div class="mrow"><span>앨범 보관함</span><span>›</span></div>
<div class="mrow"><span>성인 콘텐츠 설정</span><span>›</span></div><div class="mrow hl" style="position:relative"><span>차단 관리</span><span>›</span><i class="tap" style="left:30%;top:50%"></i></div></div>"""

def manage(extra="", tap=True):
    t = '<i class="tap" style="left:50%;top:50%"></i>' if tap else ""
    first = f'<div class="card"><span class="nm">피투성이 짐승의 순애</span><span class="ub" style="position:absolute">차단 해제{t}</span></div>'
    return f"""<div class="ph">{SB}<div class="hd"><span class="ic">‹</span><span>차단 관리</span><span class="ic"></span></div>
<div class="grid">{first}<div class="card b"><span class="nm">밤의 기사</span><span class="ub">차단 해제</span></div><div class="card c"><span class="nm">마법사 루카</span><span class="ub">차단 해제</span></div></div>{extra}</div>"""

block_sections = [
    sec("① 캐릭터 상세에서 차단하기", [("web", "웹"), ("app", "앱")],
        "캐릭터 상세의 칩 줄(좋아요·공유·저장 옆)에 있는 <b>차단</b>을 누르면 확인 모달이 뜨고, 차단하면 상세가 닫혀요.",
        step(1, "칩 줄의 차단", detail(chips_tap="block"), "본인 캐릭터에는 차단 칩이 없어요. 로그인하지 않았으면 로그인 화면으로 가요.")
        + NEXT + step(2, "확인 모달", detail(extra=block_modal), "<b>차단하기</b>를 누르면 바로 차단돼요. 취소하면 그대로 상세에 남아요.")
        + NEXT + step(3, "이전 화면 + 토스트", home('<div class="toast">캐릭터를 차단했어요</div>'),
                      "상세가 닫히고, 이전 화면에 도착한 뒤 위에서 토스트가 내려와요.<br><em>외부 링크로 바로 들어왔으면 홈으로</em> 가요."),
        '<ul class="notes"><li>앱: 대화방 → 상세에서 차단하면 같은 캐릭터 대화방까지 함께 닫혀요.</li>'
        '<li>차단한 캐릭터는 홈·검색·대화 목록에서 보이지 않아요.</li>'
        '<li>500개까지 차단할 수 있어요. 넘으면 "차단은 최대 500개까지 할 수 있어요" 토스트가 뜨고 상세에 남아요.</li></ul>'),
    sec("② 차단한 캐릭터에 다시 들어가려고 하면", [("web", "웹"), ("app", "앱")],
        "작가 페이지·찜 목록·공유 링크처럼 차단한 캐릭터가 아직 보이는 곳에서 누르면, 상세 대신 안내 토스트가 떠요.",
        step(1, "작가 페이지에서 누름", creator_page.replace("EXTRA", ""), "작가 페이지 캐릭터 탭에는 차단한 캐릭터도 보여요(서버가 숨기지 않음).")
        + NEXT + step(2, "들어가지 않고 안내", creator_page.replace("EXTRA", '<div class="toast">차단한 캐릭터예요. 프로필 &gt; 차단 관리에서 해제할 수 있어요.</div>').replace('<i class="tap" style="left:50%;top:45%"></i>', ""),
                      "상세가 잠깐 로딩됐다가 누른 화면으로 돌아와요. 링크로 들어왔으면 이전 화면(없으면 홈)으로 가요."),
        '<ul class="notes"><li>푸시 알림·딥링크로 대화방에 들어가려 할 때도 대화방 대신 같은 토스트가 떠요.</li>'
        '<li>이미 열려 있던 대화방 안에서 메시지 보내기는 막지 않아요.</li></ul>'),
    sec("③ 차단 해제하기", [("app", "앱")],
        "프로필 &gt; 개인 &gt; <b>차단 관리</b>에서 차단한 캐릭터를 보고 해제할 수 있어요. (리스트형 디자인은 추후 반영 예정)",
        step(1, "프로필 > 차단 관리", profile_menu, "로그인한 사용자에게만 메뉴가 보여요.")
        + NEXT + step(2, "차단 해제 누름", manage(), "차단한 캐릭터가 최근 차단 순으로 보여요.")
        + NEXT + step(3, "목록에서 빠지고 토스트", manage('<div class="toast bottom">차단을 해제했어요</div>', tap=False).replace('<div class="card"><span class="nm">피투성이 짐승의 순애</span><span class="ub" style="position:absolute">차단 해제</span></div>', ""),
                      "해제한 캐릭터는 목록에서 빠지고, 다시 홈·검색에 보여요."),
        ""),
]

block_html = page("캐릭터 차단 흐름", "웹(PR #1199)·앱(PR #929) 구현 기준으로 선과 면만 써서 그렸어요. 화면 안 문구는 실제 문구예요.", block_sections)
(OUT / "block_wireframe.html").write_text(block_html, encoding="utf-8")

# ============================ 신고 ============================
def reason_sheet(title, reasons, selected, tap_submit=True, other=False):
    rows = "".join(f'<div class="opt"><span>{r}</span><span class="cb{" on" if r == selected else ""}"></span></div>' for r in reasons)
    t = '<i class="tap" style="left:50%;top:50%"></i>' if tap_submit else ""
    return f"""<div class="dim"></div><div class="sheet"><div class="st">{title}</div><div class="sd">신고 사유를 선택해 주세요. 검토 후 운영 정책에 따라 조치해요.</div>
<div style="margin-top:6px">{rows}</div><div class="ta">신고 사유를 입력해 주세요.</div>
<div class="btns"><span class="btn line">취소하기</span><span class="btn red" style="position:relative">신고하기{t}</span></div></div>"""

DONE = """<div class="dim"></div><div class="sheet"><div class="grab"></div><div class="done"><span class="chk">✓</span><div class="st">신고가 접수되었어요</div>
<div class="sd">검토 후 운영 정책에 따라 조치해요.
알려주셔서 감사해요.</div></div><div class="btns"><span class="btn light">확인</span></div></div>"""

CHAR_REASONS = ["다른 캐릭터·작품 도용", "유해한 내용의 콘텐츠", "명예훼손·모욕", "외부 IP 저작권 침해", "스팸·광고", "기타"]
POST_REASONS = ["욕설·혐오 표현", "스팸·도배성 내용", "개인정보 노출", "성적인 내용", "기타"]

app_menu = """<div class="dim"></div><div class="sheet menu-sheet"><div class="grab"></div><div class="item" style="position:relative">신고하기<i class="tap" style="left:30%;top:50%"></i></div></div>"""

sliding = """<div class="dim" style="opacity:.4"></div><div class="sheet ghost" style="bottom:-120px"><div class="st">캐릭터 신고하기</div><div class="sd">신고 사유를 선택해 주세요.</div></div>
<div style="position:absolute;left:50%;bottom:70px;transform:translateX(-50%);z-index:9;font-size:9px;color:#c2c4c8;text-align:center;line-height:1.6">↓ 사유 시트가 내려가고<br>↑ 완료 시트가 올라와요</div>"""

feed = lambda extra="", tap=True: f"""<div class="ph">{SB}<div class="hd"><span class="ic">‹</span><span>피드</span><span class="ic"></span></div>
<div class="post"><div class="prow"><div class="av"></div><div><div class="pn">도라방스1</div><div class="pt">22시간 전</div></div><span class="more" style="position:relative">⋯{'<i class="tap" style="left:50%;top:50%"></i>' if tap else ''}</span></div>
<div class="ptxt">오늘 새 캐릭터 공개했어요!</div><div class="pimg"></div></div>
<div class="post"><div class="prow"><div class="av"></div><div><div class="pn">밤산책</div><div class="pt">1일 전</div></div><span class="more">⋯</span></div><div class="ptxt">업데이트 소식</div></div>{extra}</div>"""

post_dd = '<div class="dd" style="right:14px;top:70px"><div class="red" style="position:relative">신고하기<i class="tap" style="left:40%;top:50%"></i></div></div>'

cmt_base = lambda inner="": f"""<div class="ph">{SB}<div class="hero" style="height:70px"></div><div class="dim" style="z-index:5;background:rgba(0,0,0,.45)"></div>
<div class="cmt-sheet"><div class="grab" style="width:28px;height:3.5px;border-radius:2px;background:#46474c;margin:0 auto 6px"></div>
<div style="display:flex;justify-content:space-between;align-items:center"><span class="sort">좋아요순 ▾</span><span style="font-size:10px">✕</span></div>
<div class="input">댓글을 남겨보세요</div>
<div class="cmt"><div class="av"></div><div class="c"><div class="cn">앞 뒤</div><div class="cc">이 캐릭터 너무 좋아요</div></div><span class="more" style="position:relative;font-size:10px">⋮</span></div>
<div class="cmt"><div class="av"></div><div class="c"><div class="cn">밤산책</div><div class="cc">다음 업데이트 기대돼요</div></div><span class="more" style="font-size:10px">⋮</span></div></div>{inner}</div>"""

cmt_dd = '<div class="dd" style="right:16px;top:146px;z-index:8"><div class="red" style="position:relative">신고하기<i class="tap" style="left:40%;top:50%"></i></div></div>'

pc = lambda inner: f"""<div class="pc"><div class="side">홈<br>채팅 리스트<br>작업실<br>스토어</div>
<div class="main"><div style="flex:1"><div class="ttl" style="font-size:11px">피투성이 짐승의 순애</div><div class="meta">출시일 2026.6.12</div>
<div class="chips" style="margin-top:10px"><span class="chip">좋아요</span><span class="chip">공유</span><span class="chip">저장</span><span class="chip">차단</span><span class="chip">신고</span></div>
<div class="txt" style="width:90%;margin-top:10px"></div><div class="txt" style="width:70%"></div></div><div class="pimg2"></div></div>{inner}</div>"""

pc_reason = """<div class="dim"></div><div class="modal" style="padding:12px"><div class="st" style="font-size:10px;font-weight:800">캐릭터 신고하기</div>
<div class="opt"><span>다른 캐릭터·작품 도용</span><span class="cb"></span></div><div class="opt"><span>유해한 내용의 콘텐츠</span><span class="cb"></span></div><div class="opt"><span>스팸·광고</span><span class="cb on"></span></div><div class="opt"><span>기타</span><span class="cb"></span></div>
<div class="btns"><span class="btn line">취소하기</span><span class="btn red">신고하기</span></div></div>"""
pc_done = """<div class="dim"></div><div class="modal"><div class="done"><span class="chk">✓</span><div class="st" style="font-size:10px;font-weight:800;margin-top:8px">신고가 접수되었어요</div>
<div class="sd" style="font-size:7px;color:#878a93;margin-top:4px">검토 후 운영 정책에 따라 조치해요.<br>알려주셔서 감사해요.</div></div><div class="btns"><span class="btn light">확인</span></div></div>"""

report_sections = [
    sec("① 캐릭터 신고 — 모바일", [("web", "웹 MO"), ("app", "앱")],
        "진입점만 웹과 앱이 다르고, 그 뒤 사유 선택 → 접수 완료 흐름은 같아요.",
        step("1a", "웹: 칩 줄의 신고", detail(chips_tap="report"), "웹 모바일은 칩 줄 끝 <b>신고</b> 칩.")
        + step("1b", "앱: 헤더 ⋮ → 신고하기", detail(header_more=True, extra=app_menu, app=True), "앱은 칩 줄에 신고 칩이 없고, 상세 오른쪽 위 <b>⋮</b> → 메뉴 시트의 <b>신고하기</b>.")
        + NEXT + step(2, "사유 고르고 신고하기", detail(extra=reason_sheet("캐릭터 신고하기", CHAR_REASONS, "스팸·광고")),
                      "사유는 하나만 골라요. <b>기타</b>를 고르면 입력칸에 쓸 수 있어요(300자).")
        + NEXT + step(3, "시트 전환", detail(extra=sliding), "신고에 성공하면 사유 시트가 아래로 내려가요.")
        + NEXT + step(4, "접수 완료", detail(extra=DONE), "완료 시트가 올라와요. <b>확인</b>·바깥 누르기·아래로 끌기로 닫혀요.<br><em>실패하면 사유 시트가 그대로 남고 실패 토스트가 떠요.</em>"),
        '<ul class="notes"><li>로그인하지 않았으면 시트 대신 로그인 화면으로 가요. 본인 캐릭터에는 신고 진입점이 없어요.</li>'
        '<li>시트를 닫아도 고른 사유·입력 내용은 남아 있고, 신고에 성공한 뒤 다시 열면 비워져요.</li></ul>'),
    sec("② 캐릭터 신고 — PC", [("web", "웹 PC")],
        "PC(1024px 이상)에서는 바텀시트 대신 가운데 모달로 열리고, 같은 모달이 완료 화면으로 바뀌어요.",
        step(1, "사유 선택 모달", pc(pc_reason), "칩 줄의 <b>신고</b>를 누르면 열려요.", wide=True)
        + NEXT + step(2, "같은 모달이 완료로", pc(pc_done), "확인을 누르거나 바깥을 누르면 닫혀요.", wide=True)),
    sec("③ 피드 게시물 신고", [("web", "웹"), ("app", "앱")],
        "다른 사람 게시물의 <b>⋯</b> 메뉴에 신고하기가 있어요. 사유는 게시물·댓글용 5개예요.",
        step(1, "게시물 ⋯", feed(), "내 게시물에는 수정·삭제만 있어요.")
        + NEXT + step(2, "신고하기", feed(post_dd, tap=False), "메뉴에서 <b>신고하기</b>.")
        + NEXT + step(3, "사유 고르고 신고하기", feed(reason_sheet("게시물 신고하기", POST_REASONS, "스팸·도배성 내용"), tap=False), "캐릭터와 같은 시트, 사유만 달라요.")
        + NEXT + step(4, "접수 완료", feed(DONE, tap=False), "캐릭터 신고와 같은 완료 시트.")),
    sec("④ 댓글 신고", [("web", "웹"), ("app", "앱")],
        "댓글 시트 안에서 다른 사람 댓글의 <b>⋮</b> → 신고하기. 신고 시트는 댓글 시트 위에 열려요.",
        step(1, "댓글 ⋮ → 신고하기", cmt_base(cmt_dd), "삭제된 댓글·내 댓글에는 메뉴가 없어요.")
        + NEXT + step(2, "댓글 시트 위 신고 시트", cmt_base(reason_sheet("댓글 신고하기", POST_REASONS, "욕설·혐오 표현").replace('<div class="dim"></div>', '<div class="dim" style="z-index:7"></div>').replace('class="sheet"', 'class="sheet" style="z-index:8"', 1)), "뒤의 댓글 시트는 그대로 있어요.")
        + NEXT + step(3, "접수 완료 → 확인", cmt_base(DONE.replace('<div class="dim"></div>', '<div class="dim" style="z-index:7"></div>').replace('class="sheet"', 'class="sheet" style="z-index:8"', 1)), "<b>확인</b>을 누르면 댓글 시트로 돌아와요."),
        '<table class="t"><tr><th>대상</th><th>사유 (서버로는 화면 언어와 관계없이 한국어 문구 그대로)</th></tr>'
        '<tr><td>캐릭터</td><td>다른 캐릭터·작품 도용 · 유해한 내용의 콘텐츠 · 명예훼손·모욕 · 외부 IP 저작권 침해 · 스팸·광고 · 기타("기타: 입력 내용")</td></tr>'
        '<tr><td>게시물·댓글</td><td>욕설·혐오 표현 · 스팸·도배성 내용 · 개인정보 노출 · 성적인 내용 · 기타("기타: 입력 내용")</td></tr></table>'),
]

report_html = page("캐릭터·게시물·댓글 신고 흐름", "웹(PR #1199)·앱(PR #929) 구현 기준으로 선과 면만 써서 그렸어요. 화면 안 문구는 실제 문구예요.", report_sections)
(OUT / "report_wireframe.html").write_text(report_html, encoding="utf-8")
print(len(block_html), len(report_html))
