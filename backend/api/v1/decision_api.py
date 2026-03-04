from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
import asyncio

router = APIRouter(prefix="/decisions", tags=["Decision History"])

class DecisionFilter(BaseModel):
    meeting_title: str
    statuses: List[str]
    start_date: Optional[str] = None
    end_date: Optional[str] = None

@router.post("/filter")
async def get_filtered_decisions(filters: DecisionFilter, simulate_empty: bool = False):
    """[Mock] 의사결정 이력 및 우측 사이드 패널 인사이트 데이터 반환"""
    await asyncio.sleep(0.5)
    
    if simulate_empty:
        return {"decisions": [], "insights": {}}

    return {
        "decisions": [
            {
                "decision_id": "DEC-2023-1024",
                "title": "4분기 소셜 미디어 마케팅 예산 조정",
                "department": "마케팅 본부",
                "status": "수정됨" if "수정됨" in filters.statuses else "확정",
                "approver": "CMO 김마케팅",
                "impact_area": "4분기 전사 광고 예산",
                "versions": {
                    "prev_version": "V1.0",
                    "prev_text": "링크드인 및 트위터 중심의 소셜 미디어 캠페인에 4분기 예산의 20%를 할당한다.",
                    "new_version": "V1.1",
                    "new_text": "링크드인 및 트위터 중심의 소셜 미디어 캠페인에 4분기 예산의 35%를 할당한다."
                },
                "change_logs": [
                    {
                        "log_type": "예산 할당량 증가 (+15%p)",
                        "reason": "3분기 테스트 캠페인의 높은 ROI 달성 및 경쟁사 연말 광고 단가 상승 방어 목적",
                        "modifier": "Sarah Jenkins (Product Lead)",
                        "modified_at": "2023-10-26 • 10:42 AM"
                    }
                ]
            }
        ],
        # 원래 UI의 우측 패널(사이드바)을 채워줄 데이터입니다!
        "insights": {
            "risk_decisions": [
                {
                    "title": "마케팅 예산 조정 건",
                    "impact": "4분기 전사 예산안",
                    "risk": "재무팀의 최종 예산 승인 절차가 아직 완료되지 않아 초기 캠페인 집행에 병목이 발생할 수 있습니다."
                }
            ],
            "revoked_decisions": [
                {
                    "title": "시니어 백엔드 추가 채용",
                    "reason": "전사 4분기 채용 동결 지침",
                    "impact": "신규 결제 시스템 론칭 일정 (2주 지연 예상)"
                }
            ],
            "delayed_actions": [
                {
                    "title": "광고 집행 지연 (2건)",
                    "reason": "'소셜 미디어 예산 35% 증액' 결정이 수정됨에 따라, 디자인팀의 소재 제작 및 매체 송출 예약 액션이 보류 상태에 있습니다."
                }
            ]
        }
    }