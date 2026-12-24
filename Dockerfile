FROM python:3.11-slim

# 시스템 의존성 설치
RUN apt-get update && apt-get install -y \
    libzbar0 \
    libzbar-dev \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# 작업 디렉토리 설정
WORKDIR /app

# Python 패키지 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드 복사
COPY src/ ./src/

# 포트 노출 (기본값, docker-compose에서 오버라이드 가능)
EXPOSE 8501 7860 8050

# 기본 명령어 (docker-compose에서 오버라이드됨)
CMD ["streamlit", "run", "src/gui/streamlit_app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]

