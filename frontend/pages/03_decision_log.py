# ---------------------------------------------------------
# [백엔드 연동] 의사결정 거버넌스 API 및 상태 관리
# ---------------------------------------------------------
import streamlit as st
import requests
from components.sidebar import render_sidebar

API_BASE_URL = "http://localhost:8000/api/v1"

st.set_page_config(page_title="무한상사 회의 거버넌스 시스템 - 의사결정 이력", layout="wide", initial_sidebar_state="expanded")
render_sidebar()

# ---------------------------------------------------------
# Custom Enterprise CSS (원래의 오리지널 디자인 복구)
# ---------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;900&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,1,0');
    
    .stApp { background-color: #0B0F19; font-family: 'Noto Sans KR', sans-serif; color: #F8FAFC; }

    /* Top Section */
    .page-title { font-size: 30px; font-weight: 900; color: #FFFFFF; margin-bottom: 8px; letter-spacing: -0.5px; }
    .subtitle-text { font-size: 14px; color: #94A3B8; margin-bottom: 25px; font-weight: 400; }

    /* Filter Box Override */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #1E293B !important; border: 1px solid #334155 !important;
        border-radius: 8px !important; padding: 15px 24px !important; 
        margin-bottom: 25px !important; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .stSelectbox > label, .stMultiSelect > label, .stDateInput > label { color: #94A3B8 !important; font-size: 13px !important; font-weight: 600 !important; }

    /* Main Decision Card (Original Design) */
    .dec-card { background-color: #1E293B; border: 1px solid #334155; border-radius: 8px; padding: 25px; margin-bottom: 25px; }
    .dec-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
    .dec-badge { background-color: rgba(255,255,255,0.05); color: #94A3B8; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-family: monospace; display: inline-block; margin-bottom: 8px; }
    .dec-title { font-size: 20px; font-weight: 700; color: #F8FAFC; letter-spacing: -0.5px; }
    
    /* 4-Column Meta Grid */
    .dec-meta-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 25px; border-bottom: 1px dashed #334155; padding-bottom: 20px; }
    .dec-meta-label { font-size: 11px; color: #94A3B8; font-weight: 700; margin-bottom: 6px; }
    .dec-meta-value { font-size: 13px; color: #F8FAFC; font-weight: 600; }

    /* Section Titles */
    .dec-section-title { font-size: 13px; font-weight: 700; color: #F8FAFC; margin-bottom: 12px; margin-top: 10px; }

    /* Diff Boxes */
    .dec-diff-container { display: flex; gap: 15px; margin-bottom: 25px; }
    .dec-diff-box { flex: 1; border: 1px solid #334155; border-radius: 6px; padding: 16px; background-color: rgba(15, 23, 42, 0.4); }
    .dec-diff-header { font-size: 11px; font-weight: 700; margin-bottom: 10px; }
    .dec-diff-text { font-size: 13.5px; line-height: 1.6; }
    .text-del { color: #EF4444; text-decoration: line-through; font-weight: bold; background-color: rgba(239, 68, 68, 0.1); padding: 0 4px; border-radius: 2px; }
    .text-add { color: #10B981; font-weight: bold; background-color: rgba(16, 185, 129, 0.1); padding: 0 4px; border-radius: 2px; }

    /* Change Log Box */
    .dec-log-box { background-color: rgba(15, 23, 42, 0.6); border-left: 3px solid #F59E0B; padding: 15px; border-radius: 4px; }
    .log-title { font-size: 13px; font-weight: 700; color: #F59E0B; margin-bottom: 6px; }
    .log-reason { font-size: 13px; color: #CBD5E1; margin-bottom: 8px; }
    .log-meta { font-size: 11px; color: #64748B; }

    /* Right Panel Cards */
    .side-section-title { font-size: 14px; font-weight: 700; color: #F8FAFC; margin-bottom: 12px; margin-top: 5px; }
    .side-card { background-color: #1E293B; border: 1px solid #334155; border-radius: 6px; padding: 16px; margin-bottom: 25px; border-left: 3px solid #EF4444; }
    .side-card.yellow { border-left-color: #F59E0B; }
    .side-card.red { border-left-color: #EF4444; }
    .side-card-title { font-size: 13px; font-weight: 700; color: #F8FAFC; margin-bottom: 8px; }
    .side-card-text { font-size: 12px; color: #94A3B8; line-height: 1.5; margin-bottom: 4px; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Main Content Area
# ---------------------------------------------------------
st.markdown('<div class="page-title">의사결정 변경 이력 관리</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">공식 회의 의사결정의 수정 및 철회 기록</div>', unsafe_allow_html=True)

# 1️⃣ 상단 필터 영역
with st.container(border=True):
    col_f1, col_f2, col_f3 = st.columns([2, 3, 2])
    with col_f1:
        selected_meeting = st.selectbox("회의 선택", ["전체 회의", "주간 제품 전략 회의", "Q4 마케팅 킥오프"])
    with col_f2:
        selected_status = st.multiselect("상태 필터", ["확정", "수정됨", "철회됨"], default=["확정", "수정됨", "철회됨"])
    with col_f3:
        date_range = st.date_input("기간 선택 (시작일 - 종료일)", [])

# 2️⃣ 백엔드 연동 및 화면 분할
with st.spinner("의사결정 데이터를 분석 중입니다..."):
    try:
        payload = {"meeting_title": selected_meeting, "statuses": selected_status}
        res = requests.post(f"{API_BASE_URL}/decisions/filter", json=payload)
        res.raise_for_status()
        data = res.json()
        
        decisions_data = data.get("decisions", [])
        insights_data = data.get("insights", {})

        # 오리지널 2단 레이아웃 복구 (7:3 비율)
        col_main, col_side = st.columns([7.5, 2.5], gap="large")

        with col_main:
            if not decisions_data:
                st.info("조건에 맞는 의사결정 이력이 없습니다.")
            else:
                for d in decisions_data:
                    status = d.get("status", "상태")
                    badge_color = "#10B981" if status == "확정" else "#F59E0B" if status == "수정됨" else "#EF4444"
                    badge_bg = f"rgba({'16,185,129' if status=='확정' else '245,158,11' if status=='수정됨' else '239,68,68'}, 0.1)"
                    
                    versions = d.get("versions", {})
                    logs = d.get("change_logs", [{}])
                    latest_log = logs[0] if logs else {}
                    
                    # 마크다운 충돌을 방지하는 완벽한 렌더링 방식
                    raw_html = f"""
                    <div class="dec-card">
                        <div class="dec-header">
                            <div>
                                <div class="dec-badge">{d.get("decision_id", "")}</div>
                                <div class="dec-title">{d.get("title", "")}</div>
                            </div>
                            <span style="background-color: {badge_bg}; color: {badge_color}; border: 1px solid {badge_color}; padding: 4px 12px; border-radius: 4px; font-size: 12px; font-weight: 700;">{status}</span>
                        </div>
                        
                        <div class="dec-meta-grid">
                            <div><div class="dec-meta-label">소속 부서</div><div class="dec-meta-value">{d.get("department", "-")}</div></div>
                            <div><div class="dec-meta-label">승인자</div><div class="dec-meta-value">{d.get("approver", "-")}</div></div>
                            <div><div class="dec-meta-label">영향 범위</div><div class="dec-meta-value">{d.get("impact_area", "-")}</div></div>
                            <div><div class="dec-meta-label">마지막 수정일</div><div class="dec-meta-value">{latest_log.get("modified_at", "-")}</div></div>
                        </div>
                        
                        <div class="dec-section-title">변경 내용 비교</div>
                        <div class="dec-diff-container">
                            <div class="dec-diff-box">
                                <div class="dec-diff-header" style="color:#EF4444;">이전 버전 ({versions.get("prev_version", "")})</div>
                                <div class="dec-diff-text" style="color:#94A3B8;">링크드인 및 트위터 중심의 소셜 미디어 캠페인에 4분기 예산의 <span class="text-del">20%</span> 를 할당한다.</div>
                            </div>
                            <div class="dec-diff-box">
                                <div class="dec-diff-header" style="color:#10B981;">업데이트된 버전 ({versions.get("new_version", "")})</div>
                                <div class="dec-diff-text" style="color:#CBD5E1;">링크드인 및 트위터 중심의 소셜 미디어 캠페인에 4분기 예산의 <span class="text-add">35%</span> 를 할당한다.</div>
                            </div>
                        </div>
                        
                        <div class="dec-section-title">변경 이력 기록</div>
                        <div class="dec-log-box">
                            <div class="log-title">{latest_log.get("log_type", "")}</div>
                            <div class="log-reason">사유: {latest_log.get("reason", "")}</div>
                            <div class="log-meta">수정자: {latest_log.get("modifier", "")} &nbsp;|&nbsp; 일시: {latest_log.get("modified_at", "")}</div>
                        </div>
                    </div>
                    """
                    clean_html = "".join([line.strip() for line in raw_html.splitlines()])
                    st.markdown(clean_html, unsafe_allow_html=True)

        # 오리지널 우측 패널 복구
        with col_side:
            if insights_data:
                # 1. 최근 수정 위험 결정
                st.markdown('<div class="side-section-title">최근 수정 위험 결정</div>', unsafe_allow_html=True)
                for risk in insights_data.get("risk_decisions", []):
                    html = f"""
                    <div class="side-card yellow">
                        <div class="side-card-title">{risk.get("title")}</div>
                        <div class="side-card-text"><strong>영향 범위:</strong> {risk.get("impact")}</div>
                        <div class="side-card-text"><strong>리스크:</strong> {risk.get("risk")}</div>
                    </div>
                    """
                    st.markdown("".join([line.strip() for line in html.splitlines()]), unsafe_allow_html=True)
                
                # 2. 철회된 전략 결정
                st.markdown('<div class="side-section-title">철회된 전략 결정</div>', unsafe_allow_html=True)
                for rev in insights_data.get("revoked_decisions", []):
                    html = f"""
                    <div class="side-card red">
                        <div class="side-card-title">{rev.get("title")}</div>
                        <div class="side-card-text"><strong>철회 사유:</strong> {rev.get("reason")}</div>
                        <div class="side-card-text"><strong>영향 범위:</strong> {rev.get("impact")}</div>
                    </div>
                    """
                    st.markdown("".join([line.strip() for line in html.splitlines()]), unsafe_allow_html=True)
                
                # 3. 연관 액션 지연 현황
                st.markdown('<div class="side-section-title">연관 액션 지연 현황</div>', unsafe_allow_html=True)
                for delay in insights_data.get("delayed_actions", []):
                    html = f"""
                    <div class="side-card red">
                        <div class="side-card-title">{delay.get("title")}</div>
                        <div class="side-card-text">{delay.get("reason")}</div>
                    </div>
                    """
                    st.markdown("".join([line.strip() for line in html.splitlines()]), unsafe_allow_html=True)

    except Exception as e:
        st.error(f"백엔드 API 서버 응답 오류: {e}")