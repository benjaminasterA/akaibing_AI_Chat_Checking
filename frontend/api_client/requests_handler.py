# api_client/requests_handler.py
import requests
import streamlit as st

# FastAPI 백엔드 기본 주소 설정
BASE_URL = "http://localhost:8000/api/v1"
TIMEOUT_UPLOAD = 60  # 비디오 업로드 및 분석 대기 시간 (60초)
TIMEOUT_CHAT = 30    # 챗봇 응답 대기 시간 (30초)

def upload_video(file):
    """
    비디오 파일을 multipart/form-data 형식으로 전송하고 분석을 요청합니다.
    """
    url = f"{BASE_URL}/upload"
    
    # Streamlit의 UploadedFile 객체에서 데이터를 읽어와 requests 양식에 맞춤
    files = {"file": (file.name, file.getvalue(), file.type)}
    
    try:
        response = requests.post(url, files=files, timeout=TIMEOUT_UPLOAD)
        response.raise_for_status()  # 400, 500번대 에러 발생 시 예외 발생
        
        # 성공 시 {"video_id": "...", "status": "..."} 형태의 JSON 반환 예상
        return response.json()
        
    except requests.exceptions.Timeout:
        st.error("🚨 서버 응답 시간이 초과되었습니다. 영상 용량이 크거나 서버가 바쁠 수 있습니다.")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"🚨 서버 통신 중 오류가 발생했습니다: {e}")
        return None

def Messages(video_id, message):
    """
    특정 회의 영상 컨텍스트를 기반으로 RAG 챗봇에게 메시지를 보냅니다.
    """
    url = f"{BASE_URL}/chat"
    payload = {
        "video_id": video_id,
        "message": message
    }
    
    try:
        response = requests.post(url, json=payload, timeout=TIMEOUT_CHAT)
        response.raise_for_status()
        
        # 성공 시 {"answer": "...", "evidence": "...", "timestamp": "..."} 형태 반환 예상
        return response.json()
        
    except requests.exceptions.Timeout:
        st.error("🚨 AI가 답변을 생성하는 데 시간이 너무 오래 걸립니다. 잠시 후 다시 시도해 주세요.")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"🚨 채팅 메시지 전송 중 오류가 발생했습니다: {e}")
        return None