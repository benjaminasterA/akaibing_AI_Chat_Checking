import streamlit as st
import requests
from components.sidebar import render_sidebar
API_BASE_URL = "http://localhost:8000/api/v1"

st.set_page_config(page_title="무한상사 회의 거버넌스 시스템 - 회의 이력", layout="wide", initial_sidebar_state="expanded")
render_sidebar()

# ---------------------------------------------------------
# Custom Enterprise CSS
# ---------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;900&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,1,0');
    
    .stApp { background-color: #0B0F19; font-family: 'Noto Sans KR', sans-serif; color: #F8FAFC; }

    /* Top Section */
    .page-title { font-size: 30px; font-weight: 900; color: #FFFFFF; margin-bottom: 8px; letter-spacing: -0.5px; }
    .subtitle-text { font-size: 14px; color: #94A3B8; margin-bottom: 25px; font-weight: 400; }

    /* Filter Box */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #1E293B !important; border: 1px solid #334155 !important;
        border-radius: 8px !important; padding: 15px 24px !important; 
        margin-bottom: 20px !important; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Layout Cards */
    .hist-card { background-color: #1E293B; border: 1px solid #334155; border-radius: 8px; padding: 25px; margin-bottom: 20px; }
    .hist-header { font-size: 16px; font-weight: 700; color: #FFFFFF; border-bottom: 2px solid #334155; padding-bottom: 12px; margin-bottom: 20px; display: flex; align-items: center; gap: 8px; }
    
    /* Summary Elements */
    .sum-purpose { font-size: 15px; font-weight: 700; color: #60A5FA; background-color: rgba(59, 130, 246, 0.1); padding: 15px; border-radius: 6px; margin-bottom: 20px; border-left: 4px solid #3B82F6; }
    .sum-rag { font-size: 13px; color: #CBD5E1; background-color: rgba(255,255,255,0.03); padding: 15px; border-radius: 6px; margin-bottom: 20px; border: 1px dashed #475569; }
    .sum-list { font-size: 14px; color: #E2E8F0; line-height: 1.7; padding-left: 20px; margin-bottom: 20px; }
    
    /* Pros & Cons Box */
    .pc-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }
    .pc-box { border-radius: 6px; padding: 15px; border: 1px solid #334155; background-color: rgba(15, 23, 42, 0.4); }
    .pc-title { font-size: 13px; font-weight: 700; margin-bottom: 10px; }
    
    /* Action Items */
    .action-item { background-color: rgba(255,255,255,0.02); border: 1px solid #334155; border-radius: 6px; padding: 15px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }
    .action-item.overdue { border-left: 4px solid #EF4444; background-color: rgba(239, 68, 68, 0.05); }
    .action-title { font-size: 14px; font-weight: 700; color: #F8FAFC; margin-bottom: 4px; }
    .action-meta { font-size: 12px; color: #94A3B8; }
    .action-badge { font-size: 11px; padding: 4px 8px; border-radius: 4px; font-weight: 700; }
    
    /* Insights */
    .insight-box { background-color: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); border-left: 4px solid #F59E0B; padding: 15px; border-radius: 6px; font-size: 13px; color: #FDE68A; line-height: 1.6; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# Main Content Area
# ---------------------------------------------------------
st.markdown('<div class="page-title">회의 이력 상세 조회</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">AI가 구조화한 회의 요약 및 파생 액션 아이템 트래킹</div>', unsafe_allow_html=True)

# 1️⃣ 상단 검색/필터 바
with st.container(border=True):
    selected_meeting = st.selectbox("조회할 회의 선택", ["주간 제품 전략 회의", "Q4 마케팅 킥오프", "2026년 1분기 경영전략 회의"])

# 2️⃣ 백엔드 API 연동
with st.spinner("AI가 분석한 회의 데이터를 불러오는 중입니다..."):
    try:
        # 회의 제목을 그대로 ID처럼 백엔드에 넘겨 조회를 요청합니다.
        res = requests.get(f"{API_BASE_URL}/meetings/details/{selected_meeting}")
        res.raise_for_status()
        data = res.json()
        
        meta = data.get("meta", {})
        summary = data.get("summary", {})
        actions = data.get("actions", [])
        insights = data.get("insights", {})

        # 메타 정보 렌더링 (회의 날짜, 부서 등)
        st.markdown(f"""
        <div style="background-color: rgba(255,255,255,0.03); border: 1px solid #334155; padding: 15px 20px; border-radius: 8px; margin-bottom: 25px; display: flex; justify-content: space-between; align-items: center;">
            <div style="font-size: 18px; font-weight: 700; color: #FFFFFF;">{meta.get('title', selected_meeting)}</div>
            <div style="font-size: 13px; color: #94A3B8; font-weight: 600;">일시: {meta.get('date', '-')} &nbsp;|&nbsp; 주관: {meta.get('department', '-')} &nbsp;|&nbsp; <span style="color: #4ADE80;">{meta.get('status', '완료')}</span></div>
        </div>
        """, unsafe_allow_html=True)

        # 2단 레이아웃 분할 (좌측: 요약, 우측: 액션 및 리스크)
        col_main, col_side = st.columns([6.5, 3.5], gap="large")

        with col_main:
            # 주요 논의 사항 리스트 HTML 생성
            discussions_html = "".join([f"<li>{item}</li>" for item in summary.get("discussions", [])])
            pros_html = "".join([f"<li style='margin-bottom: 4px;'>{item}</li>" for item in summary.get("pros", [])])
            cons_html = "".join([f"<li style='margin-bottom: 4px;'>{item}</li>" for item in summary.get("cons", [])])

            raw_html = f"""
            <div class="hist-card">
                <div class="hist-header">📋 AI 구조화 회의 요약</div>
                <div class="sum-purpose"><strong>회의 목적:</strong> {summary.get("purpose", "")}</div>
                <div class="sum-rag"><strong>🤖 AI 연계 맥락:</strong><br><span style="margin-top: 5px; display: inline-block;">{summary.get("rag_context", "")}</span></div>
                
                <div style="font-size: 14px; font-weight: 700; color: #F8FAFC; margin-bottom: 10px;">주요 논의 사항</div>
                <ul class="sum-list">{discussions_html}</ul>
                
                <div class="pc-grid">
                    <div class="pc-box">
                        <div class="pc-title" style="color: #4ADE80;">👍 기대 효과 (Pros)</div>
                        <ul style="font-size: 13px; color: #CBD5E1; padding-left: 15px; margin: 0;">{pros_html}</ul>
                    </div>
                    <div class="pc-box">
                        <div class="pc-title" style="color: #EF4444;">👎 우려 사항 (Cons)</div>
                        <ul style="font-size: 13px; color: #CBD5E1; padding-left: 15px; margin: 0;">{cons_html}</ul>
                    </div>
                </div>
            </div>
            """
            # 마크다운 들여쓰기 버그 완벽 차단!
            clean_html = "".join([line.strip() for line in raw_html.splitlines()])
            st.markdown(clean_html, unsafe_allow_html=True)

        with col_side:
            # 액션 아이템 섹션
            st.markdown('<div class="hist-card"><div class="hist-header">🎯 파생 액션 아이템</div>', unsafe_allow_html=True)
            
            for act in actions:
                is_overdue = act.get("is_overdue", False)
                status = act.get("status", "대기")
                
                # 지연 여부에 따른 동적 스타일링
                overdue_class = "overdue" if is_overdue else ""
                if status == "완료":
                    badge_style = "background-color: rgba(16, 185, 129, 0.1); color: #10B981; border: 1px solid #10B981;"
                elif is_overdue:
                    badge_style = "background-color: rgba(239, 68, 68, 0.1); color: #EF4444; border: 1px solid #EF4444;"
                else:
                    badge_style = "background-color: rgba(59, 130, 246, 0.1); color: #60A5FA; border: 1px solid #3B82F6;"

                act_html = f"""
                <div class="action-item {overdue_class}">
                    <div>
                        <div class="action-title">{act.get("title", "")}</div>
                        <div class="action-meta">{act.get("assignee", "")} ({act.get("department", "")}) | 기한: {act.get("deadline", "")}</div>
                    </div>
                    <div class="action-badge" style="{badge_style}">{status}</div>
                </div>
                """
                st.markdown("".join([line.strip() for line in act_html.splitlines()]), unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)

            # AI 인사이트 리스크 섹션
            if insights.get("risk_warning"):
                risk_html = f"""
                <div class="hist-card" style="border-top: 4px solid #F59E0B;">
                    <div class="hist-header" style="color: #F59E0B; border-bottom-color: rgba(245, 158, 11, 0.2);">⚠️ AI 리스크 경고</div>
                    <div class="insight-box">{insights.get("risk_warning")}</div>
                </div>
                """
                st.markdown("".join([line.strip() for line in risk_html.splitlines()]), unsafe_allow_html=True)

    except Exception as e:
        st.error(f"백엔드 API 통신 중 오류가 발생했습니다: {e}")