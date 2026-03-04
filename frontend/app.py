# ---------------------------------------------------------
# [백엔드 연동] 무한상사 회의 거버넌스 통합 대시보드
# ---------------------------------------------------------
import streamlit as st
from components.sidebar import render_sidebar
import requests

API_BASE_URL = "http://localhost:8000/api/v1"

st.set_page_config(page_title="무한상사 거버넌스 통제 대시보드", layout="wide", initial_sidebar_state="expanded")

# ---------------------------------------------------------
# Custom Dashboard CSS (오리지널 디자인 완벽 복구)
# ---------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;900&display=swap');
    
    .stApp { background-color: #0B0F19; font-family: 'Noto Sans KR', sans-serif; color: #F8FAFC; }
    
    /* Top Title */
    .dash-title { font-size: 28px; font-weight: 900; color: #FFFFFF; margin-bottom: 5px; }
    .dash-subtitle { font-size: 13px; color: #94A3B8; margin-bottom: 30px; }

    /* KPI Cards */
    .kpi-container { display: grid; grid-template-columns: repeat(5, 1fr); gap: 15px; margin-bottom: 30px; }
    .kpi-card { background-color: #1E293B; border: 1px solid #334155; border-radius: 8px; padding: 20px; border-bottom: 3px solid #334155; }
    .kpi-label { font-size: 11px; color: #94A3B8; font-weight: 700; margin-bottom: 15px; }
    .kpi-value { font-size: 32px; font-weight: 900; color: #FFFFFF; margin-bottom: 5px; }
    .kpi-delta { font-size: 11px; font-weight: 600; }

    /* Alert Boxes */
    .alert-card { background-color: #1E293B; border: 1px solid #334155; border-radius: 8px; padding: 18px; margin-bottom: 12px; display: flex; gap: 15px; align-items: flex-start; }
    .alert-icon { font-size: 20px; }
    .alert-title { font-size: 13.5px; font-weight: 700; margin-bottom: 4px; }
    .alert-content { font-size: 12.5px; color: #94A3B8; line-height: 1.5; }

    /* Side Panel Section */
    .side-section-title { font-size: 14px; font-weight: 700; color: #F8FAFC; margin-bottom: 15px; border-bottom: 1px solid #334155; padding-bottom: 10px; }
    .side-item-card { background-color: #1E293B; border: 1px solid #334155; border-radius: 6px; padding: 15px; margin-bottom: 15px; }

    /* Flow Graph (Simplified) */
    .flow-step { text-align: center; flex: 1; }
    .flow-val { font-size: 24px; font-weight: 900; color: #FFFFFF; }
    .flow-lab { font-size: 10px; color: #94A3B8; margin-top: 5px; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Sidebar (Common Navigation)
# ---------------------------------------------------------
render_sidebar()

# ---------------------------------------------------------
# Main Logic & Data Fetching
# ---------------------------------------------------------
with st.spinner("사내 거버넌스 데이터를 동기화 중입니다..."):
    try:
        res = requests.get(f"{API_BASE_URL}/dashboard/summary")
        res.raise_for_status()
        db = res.json()
    except Exception as e:
        st.error(f"백엔드 통신 실패: {e}")
        db = {"kpis": {}, "alerts": [], "flow_status": {}, "side_analysis": {}}

# 상단 타이틀
st.markdown('<div class="dash-title">무한상사 회의 거버넌스 통제 대시보드</div>', unsafe_allow_html=True)
st.markdown('<div class="dash-subtitle">공식 의사결정 및 리스크 관리 현황 (실시간 DB 연동)</div>', unsafe_allow_html=True)

# 2. KPI Section
k = db.get("kpis", {})
kpi_html = f"""
<div class="kpi-container">
    <div class="kpi-card">
        <div class="kpi-label">이번 달 총 회의 수</div>
        <div class="kpi-value">{k.get('total_meetings', 0)}</div>
        <div class="kpi-delta" style="color:#94A3B8;">전월 대비 +12%</div>
    </div>
    <div class="kpi-card" style="border-bottom-color: #10B981;">
        <div class="kpi-label">확정된 의사결정 수</div>
        <div class="kpi-value" style="color:#10B981;">{k.get('confirmed_decisions', 0)}</div>
        <div class="kpi-delta" style="color:#10B981;">정상 처리 완료</div>
    </div>
    <div class="kpi-card" style="border-bottom-color: #F59E0B;">
        <div class="kpi-label">수정/철회 비율</div>
        <div class="kpi-value" style="color:#F59E0B;">{k.get('revision_rate', 0)}%</div>
        <div class="kpi-delta" style="color:#F59E0B;">주의: 기준치(10%) 초과</div>
    </div>
    <div class="kpi-card" style="border-bottom-color: #EF4444;">
        <div class="kpi-label">기한 초과 액션 수</div>
        <div class="kpi-value" style="color:#EF4444;">{k.get('overdue_actions', 0)}</div>
        <div class="kpi-delta" style="color:#EF4444;">즉각 개입 필요</div>
    </div>
    <div class="kpi-card" style="border-bottom-color: #3B82F6;">
        <div class="kpi-label">승인 대기 결정 수</div>
        <div class="kpi-value" style="color:#3B82F6;">{k.get('pending_approvals', 0)}</div>
        <div class="kpi-delta" style="color:#3B82F6;">경영진 결재 대기 중</div>
    </div>
</div>
"""
st.markdown(kpi_html, unsafe_allow_html=True)

col_main, col_side = st.columns([6.5, 3.5], gap="large")

with col_main:
    # 3. 리스크 알림
    st.markdown('<div style="font-size: 15px; font-weight: 700; color: #FFFFFF; margin-bottom: 15px;">주요 리스크 알림</div>', unsafe_allow_html=True)
    for alert in db.get("alerts", []):
        icon = "⚠️" if alert["type"] == "warning" else "🚨" if alert["type"] == "error" else "⏳"
        color = "#F59E0B" if alert["type"] == "warning" else "#EF4444" if alert["type"] == "error" else "#3B82F6"
        st.markdown(f"""
        <div class="alert-card">
            <div class="alert-icon">{icon}</div>
            <div>
                <div class="alert-title" style="color: {color};">{alert['title']}</div>
                <div class="alert-content">{alert['content']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # 4. 회의 진행 통제 현황 (Flow Graph)
    st.markdown('<div style="font-size: 15px; font-weight: 700; color: #FFFFFF; margin-top: 30px; margin-bottom: 20px;">회의 진행 통제 현황</div>', unsafe_allow_html=True)
    f = db.get("flow_status", {})
    st.markdown(f"""
    <div style="background-color: #1E293B; border-radius: 8px; padding: 30px; display: flex; align-items: center; justify-content: space-between;">
        <div class="flow-step"><div class="flow-val">{f.get('video_reg', 0)}</div><div class="flow-lab">영상 등록</div></div>
        <div style="color:#334155;">➔</div>
        <div class="flow-step"><div class="flow-val">{f.get('analysis_done', 0)}</div><div class="flow-lab">분석 완료</div></div>
        <div style="color:#334155;">➔</div>
        <div class="flow-step"><div class="flow-val" style="color:#3B82F6;">{f.get('summary_in_progress', 0)}</div><div class="flow-lab">요약 진행 중</div></div>
        <div style="color:#334155;">➔</div>
        <div class="flow-step"><div class="flow-val" style="color:#F59E0B;">{f.get('pending_review', 0)}</div><div class="flow-lab">결정 검토 대기</div></div>
        <div style="color:#334155;">➔</div>
        <div class="flow-step"><div class="flow-val" style="color:#EF4444;">{f.get('action_overdue', 0)}</div><div class="flow-lab">액션 지연 발생</div></div>
    </div>
    """, unsafe_allow_html=True)

with col_side:
    sa = db.get("side_analysis", {})
    
    # 전략 영향도 높은 결정
    st.markdown('<div class="side-section-title">전략 영향도 높은 결정</div>', unsafe_allow_html=True)
    for item in sa.get("high_impact", []):
        status_color = "#F59E0B" if "재검토" in item['status'] else "#10B981"
        st.markdown(f"""
        <div class="side-item-card">
            <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                <div style="font-size: 13px; font-weight: 700; color: #F8FAFC;">{item['title']}</div>
                <div style="font-size: 11px; font-weight: 700; color: {status_color};">{item['status']}</div>
            </div>
            <div style="font-size: 12px; color: #94A3B8; line-height: 1.5;">{item['desc']}</div>
        </div>
        """, unsafe_allow_html=True)

    # 부서별 수정 빈도 (Horizontal Bar 시뮬레이션)
    st.markdown('<div class="side-section-title">부서별 의사결정 수정 빈도</div>', unsafe_allow_html=True)
    for stat in sa.get("dept_revision_stats", []):
        width = min(stat['count'] * 8, 100) # 시각적 비율 계산
        st.markdown(f"""
        <div style="margin-bottom: 12px;">
            <div style="display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 4px;">
                <span style="color: #CBD5E1;">{stat['dept']}</span>
                <span style="color: #F8FAFC; font-weight: 700;">{stat['count']}건</span>
            </div>
            <div style="background-color: #334155; height: 6px; border-radius: 3px;">
                <div style="background-color: {stat['color']}; width: {width}%; height: 100%; border-radius: 3px;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
