"""1.1 차단/신고 위치와 노출 조건 — 진입점별 위치 와이어프레임 (build.py 선·면 스타일 재사용)."""
import pathlib
import wireframe_kit as b

EXTRA_CSS = r"""
.cond{margin-top:2px;font-size:11.5px;line-height:1.5;color:#2d333b}
.cond div{display:flex;gap:5px}
.cond .k{flex-shrink:0;font-size:10px;font-weight:700;border:1px solid #aab2bd;border-radius:3px;padding:0 4px;height:16px;line-height:14px;color:#5b6470}
.cond .k.now{border-color:#222;color:#222;border-width:1.5px}
.hl{position:absolute;border:2px dashed #222;border-radius:3px;z-index:15;pointer-events:none}
"""

def cond(before, after):
    return f'<div class="cond"><div><span class="k">기존</span><span>{before}</span></div><div style="margin-top:3px"><span class="k now">이번 작업 후</span><span>{after}</span></div></div>'

# 캐릭터 상세 — 기존(칩 줄 끝 ⋯) 위치를 점선으로
old_detail_more = """<span class="chip">⋯</span>"""
detail_old = b.detail().replace('<span class="chip">신고</span>', '<span class="chip">⋯</span>').replace('<span class="chip">차단</span>', "")
detail_old = detail_old.replace('<span class="chip">⋯</span>', '<span class="chip" style="position:relative">⋯<i class="tap" style="left:50%;top:50%"></i></span>')

feed_more = b.feed()
cmt = b.cmt_base('')
# 댓글 ⋮ 에 표시
cmt = cmt.replace('<span class="more" style="position:relative;font-size:10px">⋮</span>', '<span class="more" style="position:relative;font-size:10px">⋮<i class="tap" style="left:50%;top:50%"></i></span>', 1)

blocked_enter = b.home('<div class="toast">차단한 캐릭터예요. 프로필 &gt; 차단 관리에서 해제할 수 있어요.</div>')

steps = (
    b.step(1, "캐릭터 차단·신고", detail_old,
           "캐릭터 상세 > 좋아요·공유·저장 칩 줄 끝 ⋯ → 차단 / 신고<br>"
           + cond("OFFblank + iOS + 본인 캐릭터 아님. 게스트는 누르면 로그인 안내",
                  "전 브랜드·iOS·Android·웹. ⋯ 대신 칩 줄에 <b>차단</b> 칩, 신고는 웹 <b>신고</b> 칩 / 앱 헤더 ⋮"))
    + b.step(2, "게시물 신고", feed_more,
             "피드 게시물 카드 ⋯ → 신고하기<br>"
             + cond("OFFblank + iOS + 다른 사람 게시물. 내 카드는 수정·삭제 그대로", "전 브랜드·iOS·Android·웹. 위치 같음, 사유 선택 시트 추가"))
    + b.step(3, "댓글 신고", cmt,
             "댓글 ⋮ → 신고하기<br>"
             + cond("OFFblank + iOS + 서버 <code>can_report</code> true(다른 사람의 활성 댓글)", "전 브랜드·iOS·Android·웹. 조건 같음, 사유 선택 시트 추가"))
    + b.step(4, "차단 관리", b.profile_menu,
             "프로필 > 개인 섹션 마지막 \"차단 관리\"<br>"
             + cond("OFFblank + iOS + 로그인 사용자", "앱 전 브랜드·iOS·Android. <b>웹에는 화면 없음</b>"))
    + b.step(5, "차단한 캐릭터 진입", blocked_enter,
             "상세·대화방·대화 시작·마케팅 링크로 들어가려 할 때<br>"
             + cond("OFFblank 전 플랫폼(iOS 제한 없음)", "전 브랜드·iOS·Android·웹. 이전 화면(없으면 홈) + 안내 토스트"))
)

sections = [b.sec("진입점 위치와 노출 조건", [("web", "웹"), ("app", "앱")],
                  "위 표(1.1)의 다섯 진입점이 화면 어디에 있는지 그렸어요. 검은 원이 진입점 위치예요. 1번은 기존 위치(⋯)를 그렸고, 이번 작업에서 바뀐 점은 \"이번 작업 후\"에 적었어요.",
                  steps)]

html = b.page("1.1 차단/신고 위치와 노출 조건 — 와이어프레임",
              "기존 구현(OFFblank iOS 전용) 기준 위치와, 이번 작업(앱 PR #929·웹 PR #1199) 뒤 노출 범위를 함께 적었어요.",
              sections).replace("</style>", EXTRA_CSS + "</style>", 1)
html = html.replace('<span><i class="dot"></i>누르는 곳</span>', '<span><i class="dot"></i>진입점 위치</span>')
(pathlib.Path.cwd() / "entry_wireframe.html").write_text(html, encoding="utf-8")
print(len(html))
