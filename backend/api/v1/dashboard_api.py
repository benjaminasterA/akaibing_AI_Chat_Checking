from fastapi import APIRouter, HTTPException
import sqlite3
import os
from datetime import datetime

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

# ---------------------------------------------------------
# DB 연결 설정 (폴더 구조에 맞춘 상대 경로)
# ---------------------------------------------------------
# backend/ 폴더에서 실행한다고 가정했을 때, 데이터베이스 파일의 위치
DB_PATH = os.path.join(os.path.dirname(__file__), "../../../database/relational/governance.db")

def get_db_connection():
    """DB 연결을 생성하고 반환하는 헬퍼 함수"""
    # 만약 DB 파일이 없다면 에러를 방지하기 위해 빈 dict를 반환하도록 처리할 수도 있지만,
    # 실무 환경에서는 명확한 연결을 위해 sqlite3를 사용합니다.
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row # 결과를 딕셔너리처럼 접근할 수 있게 해줍니다.
        return conn
    except Exception as e:
        print(f"⚠️ 데이터베이스 연결 실패 (Mock 데이터로 대체됩니다): {e}")
        return None

@router.get("/summary")
async def get_dashboard_summary():
    """사내 DB를 직접 쿼리하여 대시보드 통계 및 KPI를 반환합니다."""
    
    conn = get_db_connection()
    
    # ---------------------------------------------------------
    # [1] DB가 연결되지 않았을 때의 방어 코드 (초기 세팅용 Mock 데이터)
    # ---------------------------------------------------------
    if conn is None or not os.path.exists(DB_PATH):
        return _get_mock_fallback_data()

    try:
        cursor = conn.cursor()
        
        # ---------------------------------------------------------
        # [2] Real SQL Queries (실제 KPI 계산)
        # ---------------------------------------------------------
        
        # 1. 총 회의 수 (이번 달 기준)
        cursor.execute("SELECT COUNT(*) FROM meetings WHERE strftime('%Y-%m', meeting_date) = strftime('%Y-%m', 'now')")
        total_meetings = cursor.fetchone()[0] or 0
        
        # 2. 확정된 의사결정 수
        cursor.execute("SELECT COUNT(*) FROM decisions WHERE status = '확정'")
        confirmed_decisions = cursor.fetchone()[0] or 0
        
        # 3. 수정/철회 비율 계산
        cursor.execute("SELECT COUNT(*) FROM decisions")
        total_decisions = cursor.fetchone()[0] or 1 # 0으로 나누기 방지
        cursor.execute("SELECT COUNT(*) FROM decisions WHERE status IN ('수정됨', '철회됨')")
        revised_decisions = cursor.fetchone()[0] or 0
        revision_rate = round((revised_decisions / total_decisions) * 100, 1)
        
        # 4. 기한 초과 액션 수
        cursor.execute("SELECT COUNT(*) FROM actions WHERE status != '완료' AND deadline < date('now')")
        overdue_actions = cursor.fetchone()[0] or 0
        
        # 5. 승인 대기 결정 수
        cursor.execute("SELECT COUNT(*) FROM decisions WHERE status = '승인 대기'")
        pending_approvals = cursor.fetchone()[0] or 0
        
        # 6. 부서별 의사결정 수정 빈도 (Group By 통계)
        cursor.execute("""
            SELECT department, COUNT(*) as cnt 
            FROM decisions 
            WHERE status = '수정됨' 
            GROUP BY department 
            ORDER BY cnt DESC LIMIT 4
        """)
        dept_stats_raw = cursor.fetchall()
        
        colors = ["#F59E0B", "#3B82F6", "#60A5FA", "#94A3B8"]
        dept_stats = []
        for i, row in enumerate(dept_stats_raw):
            dept_stats.append({
                "dept": row['department'],
                "count": row['cnt'],
                "color": colors[i % len(colors)]
            })

    except Exception as e:
        print(f"SQL 실행 중 에러 발생: {e}")
        return _get_mock_fallback_data()
    finally:
        conn.close()

    # ---------------------------------------------------------
    # [3] 최종 JSON 조합 및 반환
    # ---------------------------------------------------------
    # 리스크 알림(Alerts)과 같은 텍스트 데이터는 AI 분석 파이프라인(LLM)이 
    # 별도로 요약해서 DB에 넣어둔 것을 가져오거나, 룰베이스로 생성합니다.
    return {
        "kpis": {
            "total_meetings": total_meetings,
            "confirmed_decisions": confirmed_decisions,
            "revision_rate": revision_rate,
            "overdue_actions": overdue_actions,
            "pending_approvals": pending_approvals
        },
        # AI 텍스트 분석 결과 (DB의 insights 테이블에서 가져온다고 가정)
        "alerts": [
            {"type": "warning", "title": "이번 주 수정된 핵심 전략 결정 (3건)", "content": "Q4 마케팅 예산안 등 부서 간 합의가 지연되며 결정 사항이 번복되고 있습니다."},
            {"type": "error", "title": "철회된 정책/예산 (1건)", "content": "인사팀의 '시니어 백엔드 추가 채용' 건이 전사 예산 동결 지침에 따라 철회되었습니다."},
            {f"type": "delay", "title": f"기한 초과 액션 ({overdue_actions}건)", "content": "IT 개발본부의 스펙 작성이 지연 중입니다. 스프린트 진행에 차질이 예상됩니다."}
        ],
        "flow_status": {
            "video_reg": total_meetings,
            "analysis_done": total_meetings - 3,
            "summary_in_progress": 3,
            "pending_review": pending_approvals,
            "action_overdue": overdue_actions
        },
        "side_analysis": {
            "high_impact": [
                {"title": "Q4 마케팅 예산 전면 수정", "status": "재검토 중", "desc": "재무/마케팅팀 이견. 확정 지연 시 가을 런칭 캠페인 리스크."},
            ],
            # DB에서 Group By로 가져온 실제 부서별 통계를 매핑합니다.
            "dept_revision_stats": dept_stats if dept_stats else [
                {"dept": "데이터 부족", "count": 0, "color": "#94A3B8"}
            ],
            "blockers": [
                {"title": "결제 시스템 API 연동", "assignee": "김개발 책임", "status": "D+4 지연"}
            ]
        }
    }

def _get_mock_fallback_data():
    """DB 파일이 없거나 테이블이 없을 때 UI가 깨지지 않도록 보호하는 방어 코드"""
    return {
        "kpis": {"total_meetings": 142, "confirmed_decisions": 87, "revision_rate": 14.2, "overdue_actions": 18, "pending_approvals": 5},
        "alerts": [
            {"type": "warning", "title": "[DB 연결 필요] 이번 주 수정된 핵심 결정 (3건)", "content": "현재 가짜(Mock) 데이터를 보여주고 있습니다. schema.sql을 이용해 DB를 생성해주세요."},
            {"type": "error", "title": "철회된 정책/예산 (1건)", "content": "인사팀 채용 건 철회됨"}
        ],
        "flow_status": {"video_reg": 142, "analysis_done": 139, "summary_in_progress": 3, "pending_review": 12, "action_overdue": 18},
        "side_analysis": {
            "high_impact": [{"title": "Q4 마케팅 예산 전면 수정", "status": "재검토 중", "desc": "재무팀 이견으로 지연 중."}],
            "dept_revision_stats": [{"dept": "마케팅 본부", "count": 12, "color": "#F59E0B"}, {"dept": "IT 개발본부", "count": 4, "color": "#60A5FA"}],
            "blockers": []
        }
    }