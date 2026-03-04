-- ==============================================================================
-- 무한상사 회의 거버넌스 시스템 - SQLite 데이터베이스 스키마 (버전 1.0)
-- ==============================================================================

-- 외래키(Foreign Key) 제약 조건을 활성화하여 데이터 무결성을 유지합니다.
PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------
-- 1. Meetings (회의 마스터 테이블)
-- 모든 회의의 기본 정보와 AI가 분석한 전체 요약(Summary)을 저장합니다.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS meetings (
    meeting_id VARCHAR(50) PRIMARY KEY,      -- 예: 'Q4 마케팅 킥오프' 또는 'MEET-2026-001'
    title VARCHAR(200) NOT NULL,
    meeting_date DATE NOT NULL,
    department VARCHAR(100) NOT NULL,
    status VARCHAR(50) DEFAULT '완료',        -- '분석 중', '완료', '승인 대기'
    purpose TEXT,
    rag_context TEXT,                        -- 과거 회의와 연결된 AI 분석 맥락
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------
-- 2. Decisions (의사결정 관리 테이블)
-- 회의에서 파생된 의사결정의 상태(확정, 수정, 철회)와 이전/이후 버전을 저장합니다.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS decisions (
    decision_id VARCHAR(50) PRIMARY KEY,     -- 예: 'DEC-2026-1024'
    meeting_id VARCHAR(50) NOT NULL,         -- 어떤 회의에서 나온 결정인지 연결 (FK)
    title VARCHAR(200) NOT NULL,
    department VARCHAR(100),
    status VARCHAR(50) DEFAULT '승인 대기',   -- '확정', '수정됨', '철회됨', '승인 대기'
    approver VARCHAR(100),                   -- 예: 'David Chen (CMO)'
    impact_area VARCHAR(200),
    prev_version VARCHAR(20),                -- 예: 'V1.0'
    prev_text TEXT,                          -- 수정 전 내용
    new_version VARCHAR(20),                 -- 예: 'V1.1'
    new_text TEXT,                           -- 수정 후 내용
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 3. Actions (파생 액션 아이템 테이블)
-- 회의 결과로 누군가 실행해야 할 업무와 기한, 지연 여부를 관리합니다.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS actions (
    action_id VARCHAR(50) PRIMARY KEY,       -- 예: 'ACT-1001'
    meeting_id VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    assignee VARCHAR(100) NOT NULL,
    department VARCHAR(100),
    deadline DATE NOT NULL,
    status VARCHAR(50) DEFAULT '대기',        -- '완료', '대기', '지연'
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 4. Change_Logs (의사결정 변경 이력 테이블)
-- 결정 사항이 "왜, 누구에 의해" 바뀌었는지 추적하는 Audit Log (감사 로그)입니다.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS change_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    decision_id VARCHAR(50) NOT NULL,
    log_type VARCHAR(100) NOT NULL,          -- 예: '예산 할당량 증가 (+15%p)'
    reason TEXT,                             -- 변경 사유
    modifier VARCHAR(100) NOT NULL,          -- 변경자
    modified_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (decision_id) REFERENCES decisions(decision_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 5. Workflow_Logs (배포 및 승인 워크플로우 타임라인)
-- Action & Reports 화면 우측에 뜨는 AI 에이전트와 사람(HITL)의 협업 기록입니다.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS workflow_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id VARCHAR(50) NOT NULL,
    log_type VARCHAR(50) NOT NULL,           -- '대기', '생성', '수정', '승인', '배포'
    title VARCHAR(200) NOT NULL,
    assignee VARCHAR(100) DEFAULT 'System',
    color_code VARCHAR(20) DEFAULT '#3B82F6',-- UI 렌더링용 색상 코드
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 6. AI_Insights (대시보드 리스크 알림 테이블)
-- AI가 회의록을 분석하여 도출한 잠재적 리스크나 지연 경고를 저장합니다.
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai_insights (
    insight_id INTEGER PRIMARY KEY AUTOINCREMENT,
    insight_type VARCHAR(50) NOT NULL,       -- 'warning', 'error', 'delay'
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);