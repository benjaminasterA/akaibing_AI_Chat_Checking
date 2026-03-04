from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import asyncio
import datetime

router = APIRouter(prefix="/workflow", tags=["Execution & Distribution"])

# 서버 메모리 내 승인 상태 저장 (전역 상태)
APPROVAL_STATE = {"M-2026-001": False}

class HITLRequest(BaseModel):
    document_type: str
    current_text: str
    prompt: str

class ApproveRequest(BaseModel):
    meeting_id: str
    approver: str

class DistributeRequest(BaseModel):
    meeting_id: str
    target_departments: List[str]

@router.post("/hitl-edit")
async def hitl_agent_edit(request: HITLRequest):
    """[Mock] Human-in-the-loop 에이전트 문서 수정 모방"""
    await asyncio.sleep(2.0) # 에이전트가 문서를 읽고 수정하는 시간
    return {
        "updated_text": f"[AI 자동 수정 완료 - 반영 지시어: {request.prompt}]\n\n" + request.current_text,
        "agent_reply": f"'{request.prompt}' 지시를 반영하여 문서를 공식적인 어조로 업데이트했습니다."
    }

@router.post("/approve")
async def approve_distribution(request: ApproveRequest):
    """[Mock] 배포 승인 처리"""
    await asyncio.sleep(1.0)
    # [원칙 3] 상태 변경
    APPROVAL_STATE[request.meeting_id] = True
    return {
        "status": "success",
        "approved_by": request.approver,
        "approved_at": datetime.datetime.now().isoformat()
    }

@router.post("/distribute")
async def execute_distribution(request: DistributeRequest, simulate_error: bool = False):
    """[Mock] 공식 배포 실행 (권한 체크 및 SMTP 에러 시뮬레이션)"""
    
    # 승인되지 않은 경우 배포 거부 (보안/거버넌스 로직 테스트)
    if not APPROVAL_STATE.get(request.meeting_id, False):
        raise HTTPException(status_code=403, detail="결재권자의 승인이 완료되지 않아 배포할 수 없습니다.")
        
    # [원칙 2] 이메일 서버 발송 실패 에러 테스트
    if simulate_error:
        await asyncio.sleep(2.5)
        raise HTTPException(status_code=503, detail="[테스트 에러] 사내 메일 서버(SMTP) 연결 지연으로 배포 실패")

    await asyncio.sleep(2.0)
    
    # 성공 응답
    return {
        "status": "success",
        "sent_count": len(request.target_departments),
        "new_log": {
            "type": "배포", 
            "title": f"공식 문서 배포 완료 ({len(request.target_departments)}개 부서)", 
            "time": datetime.datetime.now().strftime("%H:%M KST"), 
            "color": "#16A34A"
        }
    }