"""추가 기획 제안 와이어프레임 — build.py 의 선·면 스타일과 화면 조각을 그대로 쓴다."""
import pathlib
import wireframe_kit as b

EXTRA_CSS = r"""
.prop{font-size:11px;font-weight:700;color:#222;border:1.5px dashed #222;border-radius:3px;padding:1px 6px;margin-left:4px}
.memo{height:34px;border:1px solid #aab2bd;border-radius:3px;font-size:6.8px;color:#a3acb7;padding:5px 6px;margin-top:7px;text-align:left;position:relative}
.memo .cnt{position:absolute;right:5px;bottom:3px;font-size:6px;color:#a3acb7}
.tabs{display:flex;border-bottom:1px solid #e3e7ec;padding:0 10px}
.tabs span{flex:1;text-align:center;font-size:8px;padding:6px 0;color:#aab2bd}
.tabs span.on{color:#222;font-weight:700;border-bottom:2px solid #222}
.lrow{display:flex;align-items:center;gap:6px;padding:7px 10px;border-bottom:1px solid #eef1f4;position:relative}
.lrow .th{width:30px;height:30px;border-radius:3px;background:#edf0f4;flex-shrink:0}
.lrow .th.round{border-radius:50%}
.lrow .info{flex:1;min-width:0}
.lrow .n{font-size:7.6px;font-weight:700}
.lrow .m{font-size:6.6px;color:#5b6470;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lrow .d{font-size:6px;color:#a3acb7;margin-top:2px}
.lrow .ub{font-size:6.6px;font-weight:700;border:1px solid #9aa3ae;border-radius:3px;padding:3px 5px;flex-shrink:0;position:relative}
.folded{margin:4px 0;border:1px dashed #a3acb7;border-radius:3px;padding:7px 8px;font-size:7px;color:#7d8692;display:flex;justify-content:space-between}
.folded b{color:#222}
.opt-label{font-size:11px;font-weight:800;margin-bottom:2px}
"""

def lrow(name, memo, date, round_=False, tap=False):
    t = '<i class="tap" style="left:50%;top:50%"></i>' if tap else ""
    m = f'<div class="m">메모: {memo}</div>' if memo else ""
    return f'<div class="lrow"><div class="th{" round" if round_ else ""}"></div><div class="info"><div class="n">{name}</div>{m}<div class="d">{date} 차단</div></div><span class="ub">차단 해제{t}</span></div>'

def manage_list(tab, rows, extra=""):
    tabs = "".join(f'<span class="{"on" if t == tab else ""}">{t}</span>' for t in ["캐릭터", "사용자"])
    return f"""<div class="ph"><div class="sb"></div><div class="hd"><span class="ic">‹</span><span>차단 관리</span><span class="ic"></span></div>
<div class="tabs">{tabs}</div>{rows}{extra}</div>"""

memo_modal = """<div class="dim"></div><div class="modal"><div class="mt">이 캐릭터를 차단할까요?</div>
<div class="md">차단하면 홈·검색·대화 목록에서 보이지 않아요.</div>
<div class="memo">차단 이유를 메모해 두세요 (선택)<span class="cnt">0/50</span></div>
<div class="btns"><span class="btn gray">취소</span><span class="btn red">차단하기<i class="tap" style="left:50%;top:50%"></i></span></div></div>"""

user_modal = """<div class="dim"></div><div class="modal"><div class="mt">도라방스1님을 차단할까요?</div>
<div class="md">이 사용자의 캐릭터·게시물·댓글이<br>보이지 않아요.</div>
<div class="memo">차단 이유를 메모해 두세요 (선택)<span class="cnt">0/50</span></div>
<div class="btns"><span class="btn gray">취소</span><span class="btn red">차단하기</span></div></div>"""

creator_page = lambda inner="": f"""<div class="ph"><div class="sb"></div><div class="hd"><span class="ic">‹</span><span>작가</span><span class="ic" style="position:relative">⋯{'' if inner else '<i class="tap" style="left:50%;top:50%"></i>'}</span></div>
<div class="prof"><div class="av"></div><div><div class="pn" style="font-size:9.5px">도라방스1</div><div class="pt">팔로워 120 · 작품 6</div></div></div>
<div class="grid"><div class="card"></div><div class="card"></div><div class="card"></div><div class="card"></div></div>{inner}</div>"""

creator_menu = """<div class="dim"></div><div class="sheet menu-sheet"><div class="grab"></div><div class="item">공유하기</div><div class="item">신고하기</div><div class="item">사용자 차단하기<i class="tap" style="left:40%;top:50%"></i></div></div>"""

def cmt_sheet(inner="", rows=None, tap_more=True):
    rows = rows or [
        ("앞 뒤", "이 캐릭터 너무 좋아요", True),
        ("밤산책", "다음 업데이트 기대돼요", False),
    ]
    body = ""
    for name, text, has_tap in rows:
        t = '<i class="tap" style="left:50%;top:50%"></i>' if (has_tap and tap_more) else ""
        body += f'<div class="cmt"><div class="av"></div><div class="c"><div class="cn">{name}</div><div class="cc">{text}</div></div><span class="more" style="position:relative;font-size:10px">⋮{t}</span></div>'
    return f"""<div class="ph"><div class="sb"></div><div class="hero" style="height:62px"></div><div class="dim" style="z-index:5"></div>
<div class="cmt-sheet"><div style="width:24px;height:3px;border-radius:2px;background:#d3d9e1;margin:0 auto 6px"></div>
<div style="display:flex;justify-content:space-between;align-items:center"><span class="sort">좋아요순 ▾</span><span style="font-size:9px">✕</span></div>
<div class="input">댓글을 남겨보세요</div>{body}</div>{inner}</div>"""

cmt_menu = '<div class="dd" style="right:16px;top:132px"><div>신고하기</div><div>이 사용자 차단하기<i class="tap" style="left:30%;top:50%"></i></div></div>'

folded_cmt = """<div class="ph"><div class="sb"></div><div class="hero" style="height:62px"></div><div class="dim" style="z-index:5"></div>
<div class="cmt-sheet"><div style="width:24px;height:3px;border-radius:2px;background:#d3d9e1;margin:0 auto 6px"></div>
<div style="display:flex;justify-content:space-between;align-items:center"><span class="sort">좋아요순 ▾</span><span style="font-size:9px">✕</span></div>
<div class="input">댓글을 남겨보세요</div>
<div class="folded"><span>신고한 댓글이에요</span><b>보기</b></div>
<div class="cmt"><div class="av"></div><div class="c"><div class="cn">밤산책</div><div class="cc">다음 업데이트 기대돼요</div></div><span class="more" style="font-size:10px">⋮</span></div></div></div>"""

as_is_cmt = cmt_sheet(tap_more=False)

done_with_block = """<div class="dim"></div><div class="sheet"><div class="grab"></div><div class="done"><span class="chk">✓</span><div class="st">신고가 접수되었어요</div>
<div class="sd">이 사용자의 댓글을 더 보고 싶지 않다면
차단할 수 있어요.</div></div><div class="btns"><span class="btn line">확인</span><span class="btn red">사용자 차단하기</span></div></div>"""

sec = b.sec
step = b.step
NEXT = b.NEXT

def tag(t):
    return f'<span class="prop">{t}</span>'

sections = [
    sec(f"① 차단할 때 메모 남기기 {tag('제안')}", [("web", "웹"), ("app", "앱")],
        "아이디어: 션·제이. 차단 확인 모달에서 차단 이유를 짧게 적어 두면, 나중에 차단 관리에서 메모를 보고 해제할지 판단할 수 있어요.",
        step(1, "차단 확인 + 메모 입력", b.detail(extra=memo_modal), "메모는 선택 입력. 비워도 차단돼요.")
        + NEXT + step(2, "차단 관리에서 메모 확인", manage_list("캐릭터",
            lrow("피투성이 짐승의 순애", "스토리가 너무 자극적이라서", "2026.12.02")
            + lrow("밤의 기사", "", "2026.11.30")
            + lrow("마법사 루카", "같은 작가 다른 캐릭터 보고 싶지 않음", "2026.11.28")),
            "메모가 있으면 이름 아래에 한 줄로 보여요. 해제는 같은 줄에서."),
        '<ul class="notes"><li>정할 것: 글자 수(예: 50자), 차단 후 메모 수정 가능 여부, 메모를 다른 사람이 볼 수 없다는 안내 필요 여부</li></ul>'),
    sec(f"② 차단 관리를 리스트뷰로 {tag('제안')}", [("app", "앱"), ("web", "웹")],
        "아이디어: 데클란. 지금은 카드 그리드라 이름이 잘리고 해제 버튼이 이미지 위에 겹쳐요. 한 줄에 썸네일·이름·메모·차단일·해제를 두는 리스트로 바꿔요.",
        step(1, "지금 (그리드)", b.manage(tap=False), "이미지 위에 해제 버튼, 차단일 없음.")
        + NEXT + step(2, "제안 (리스트)", manage_list("캐릭터",
            lrow("피투성이 짐승의 순애", "스토리가 너무 자극적이라서", "2026.12.02", tap=True)
            + lrow("밤의 기사", "", "2026.11.30") + lrow("마법사 루카", "", "2026.11.28")
            + lrow("붉은 달의 왕녀", "", "2026.11.20")),
            "최근 차단 순. 해제하면 줄이 빠지고 \"차단을 해제했어요\" 토스트.")
        + NEXT + step(3, "비어 있을 때", manage_list("캐릭터", '<div style="text-align:center;margin-top:90px;font-size:8.5px;font-weight:700">차단한 캐릭터가 없어요</div><div style="text-align:center;margin-top:4px;font-size:7px;color:#aab2bd">캐릭터를 차단하면 여기에 표시돼요</div>'),
            "빈 상태 문구는 지금 문구 그대로.")),
    sec(f"③ 제작자(사용자) 차단 · 댓글에서 작성자 차단 {tag('제안')}", [("web", "웹"), ("app", "앱")],
        "캐릭터 하나가 아니라 <b>사람</b>을 차단해요. 작가 페이지에서 제작자를, 댓글에서 작성자를 차단하면 그 사용자의 캐릭터·게시물·댓글이 모두 안 보이게 해요.",
        step(1, "작가 페이지 ⋯", creator_page(), "작가 페이지 오른쪽 위 ⋯ 메뉴.")
        + NEXT + step(2, "사용자 차단하기", creator_page(creator_menu), "메뉴에 \"사용자 차단하기\" 추가.")
        + NEXT + step(3, "확인 + 메모", creator_page(user_modal), "무엇이 안 보이게 되는지 모달에서 알려줘요.")
        + NEXT + step(4, "댓글 ⋮ → 작성자 차단", cmt_sheet(cmt_menu, tap_more=False), "댓글 메뉴에 \"이 사용자 차단하기\" 추가. 같은 확인 모달로 이어져요."),
        '<ul class="notes"><li>정할 것: 차단한 사용자의 캐릭터와 대화하던 대화방은 어떻게 할지(숨김 / 유지)</li>'
        '<li>정할 것: 차단한 사용자가 내 게시물·캐릭터에 댓글을 쓸 수 있는지(상대에게 차단 사실을 알릴지)</li>'
        '<li>정할 것: 이미 개별로 차단한 그 사람의 캐릭터를 사용자 차단에 합칠지, 따로 둘지</li></ul>'),
    sec(f"④ 차단 관리 확장 — 캐릭터 / 사용자 탭 {tag('제안')}", [("app", "앱"), ("web", "웹")],
        "사용자 차단이 생기면 차단 관리에 탭을 둬요. 두 탭 모두 ②의 리스트 모양을 써요. 웹에는 차단 관리 화면이 아직 없어 같이 만들어야 해요.",
        step(1, "캐릭터 탭", manage_list("캐릭터", lrow("피투성이 짐승의 순애", "스토리가 너무 자극적이라서", "2026.12.02") + lrow("밤의 기사", "", "2026.11.30")), "지금 차단 관리 내용.")
        + NEXT + step(2, "사용자 탭", manage_list("사용자",
            lrow("도라방스1", "댓글로 계속 시비", "2026.12.01", round_=True)
            + lrow("밤산책", "", "2026.11.29", round_=True)), "프로필 사진은 원형. 해제하면 그 사용자의 콘텐츠가 다시 보여요.")),
    sec(f"⑤ 신고한 콘텐츠를 숨길지 {tag('결정 필요')}", [("web", "웹"), ("app", "앱")],
        "지금은 신고해도 아무것도 숨기지 않아요(서버가 신고를 저장만 함). 신고한 사람에게 어떻게 보일지 정해야 해요.",
        step("A", "지금처럼 그대로", as_is_cmt, "신고 후에도 그대로 보여요. 신고했는지 알 수 없어요.")
        + step("B", "신고한 사람에게만 접기", folded_cmt, "<b>추천(게시물·댓글)</b>. \"신고한 댓글이에요\"로 접고 보기를 누르면 펼쳐요.")
        + step("C", "완료 시트에서 차단 권유", b.feed(done_with_block, tap=False), "신고 완료 시트에 \"사용자 차단하기\"를 함께 둬요. B와 같이 쓸 수 있어요."),
        '<ul class="notes"><li>캐릭터 신고는 접기보다 C처럼 "이 캐릭터 차단하기"를 권하는 편이 자연스러워요(이미 차단 기능이 있음).</li>'
        '<li>여러 사람이 신고하면 모두에게 숨기는 자동 블라인드는 운영 정책과 관리자 화면이 먼저 필요해요.</li></ul>'),
]

html = b.page("추가로 필요한 기획 및 디자인 — 제안 와이어프레임",
              "아직 정해지지 않은 제안이에요. 화면 구성은 대략이고, 점선 태그가 붙은 항목은 기획·디자인 결정이 필요해요.",
              sections).replace("</style>", EXTRA_CSS + "</style>", 1)
(pathlib.Path.cwd() / "extra_wireframe.html").write_text(html, encoding="utf-8")
print(len(html))
