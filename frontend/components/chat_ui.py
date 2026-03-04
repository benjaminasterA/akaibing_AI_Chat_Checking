# components/chat_ui.py
import streamlit as st

def render_chat_interface(chat_history):
    """
    대화 기록 리스트를 순회하며 화면에 채팅 인터페이스를 그립니다.
    매개변수 chat_history 형식 예시:
    [
        {"role": "user", "content": "오늘 회의 결론이 뭐야?"},
        {"role": "assistant", "content": "A프로젝트를 연기하기로 했습니다.", "evidence": "배포는 미루시죠.", "timestamp": "12:05"}
    ]
    """
    
    # 1. 기존 대화 기록 화면에 출력하기
    for message in chat_history:
        with st.chat_message(message["role"]):
            # 대화 본문 렌더링
            st.markdown(message["content"])
            
            # AI의 답변(assistant)인 경우, 근거 데이터 UI 처리
            if message["role"] == "assistant":
                # evidence(근거 문장)나 timestamp(시간대)가 있는지 확인
                has_evidence = message.get("evidence")
                has_timestamp = message.get("timestamp")
                
                # 둘 중 하나라도 있다면 expander(접기/펴기) UI 생성
                if has_evidence or has_timestamp:
                    with st.expander("🔍 답변 근거 및 출처 확인"):
                        if has_timestamp:
                            st.caption(f"⏱️ **관련 시간대:** {message['timestamp']}")
                        if has_evidence:
                            st.info(f"📄 **원본 회의 내용:**\n\n{message['evidence']}")
                            
    # 2. 사용자 입력창 렌더링 및 입력된 문자열 반환
    # 사용자가 메시지를 입력하고 엔터를 치면 prompt 변수에 값이 할당됩니다.
    prompt = st.chat_input("회의 내용에 대해 무엇이든 물어보세요! (예: 15분쯤에 나온 내용 요약해 줘)")
    
    return prompt