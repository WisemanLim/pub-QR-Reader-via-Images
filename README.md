# QR 코드 리더 애플리케이션

카메라 없이 이미지 파일만으로 QR 코드를 읽고, URL인 경우 자동으로 브라우저에서 여는 웹 애플리케이션입니다.

## 주요 기능

- 📸 **이미지 파일 업로드**: PNG, JPG, WEBP, HEIC 등 다양한 형식 지원
- 🔍 **QR 코드 자동 인식**: 업로드된 이미지에서 QR 코드 자동 감지 및 디코딩
- 🔗 **URL 열기**: QR 코드에서 http/https URL을 감지하면 링크로 표시 (Gradio/Dash를 로컬에서 직접 실행한 경우 자동으로 열기)
- 🎨 **다중 GUI 지원**: Streamlit, Gradio, Dash 중 선택 가능
- 🐳 **Docker 지원**: Docker Compose로 간편하게 실행

## 지원 이미지 형식

- PNG, JPG, JPEG
- WEBP, GIF, BMP
- TIFF, HEIC (iPhone 이미지)

## 빠른 시작

### 사전 요구사항

- Docker 및 Docker Compose 설치 (Docker 사용 시)
- Python 3.11 이상 (로컬 실행 시)
- 시스템 의존성: `libzbar` (로컬 실행 시)

### 방법 1: Docker Compose 사용 (권장)

가장 간단한 방법입니다. 모든 앱을 한 번에 실행하거나 개별적으로 실행할 수 있습니다.

#### 모든 앱 동시 실행

```bash
# 모든 앱 실행 (Streamlit, Gradio, Dash)
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 서비스 중지
docker-compose down
```

실행 후 다음 주소로 접속:
- **Streamlit**: http://localhost:8501
- **Gradio**: http://localhost:7860
- **Dash**: http://localhost:8050

#### 개별 앱 실행

```bash
# Streamlit만 실행
docker-compose up -d qr-streamlit

# Gradio만 실행
docker-compose up -d qr-gradio

# Dash만 실행
docker-compose up -d qr-dash
```

### 방법 2: 로컬 환경에서 실행

#### 1. 시스템 요구사항

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install -y libzbar0 libzbar-dev python3-pil
```

**macOS:**
```bash
# Homebrew 설치 확인
brew --version

# zbar 설치
brew install zbar

# 설치 확인
which zbarimg

# Apple Silicon Mac (M1/M2)의 경우 환경변수 설정이 필요할 수 있음
# ~/.zshrc 또는 ~/.bash_profile에 추가:
# export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"
```

**Windows:**
- [zbar DLL 다운로드](https://github.com/mchehab/zbar/releases) 후 시스템 PATH에 추가

#### 2. Python 가상환경 설정

**방법 A: uv 사용 (권장, 빠른 설치)**

```bash
# uv 설치 (아직 설치하지 않은 경우)
# macOS/Linux:
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows:
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# 가상환경 생성 (Python 3.12)
uv venv --python 3.12

# 가상환경 활성화
# Linux/macOS:
source .venv/bin/activate
# Windows:
# .venv\Scripts\activate

# 패키지 설치
uv pip install -r requirements.txt

# 또는 pip 사용 시
pip install -r requirements.txt
```

**방법 B: 표준 venv 사용**

```bash
# 가상환경 생성
python3 -m venv venv

# 가상환경 활성화
# Linux/macOS:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt
```

#### 3. 앱 실행

**중요**: 프로젝트 루트 디렉토리에서 실행해야 합니다.

**방법 A: 실행 스크립트 사용 (macOS 권장)**

macOS에서 `zbar` 라이브러리 경로 문제를 자동으로 해결하는 스크립트를 제공합니다:

```bash
# Streamlit 실행
./run_streamlit.sh

# Gradio 실행
./run_gradio.sh

# Dash 실행
./run_dash.sh
```

**방법 B: 직접 실행**

**Streamlit 실행:**
```bash
# macOS에서 zbar 라이브러리 경로 설정 후 실행
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"  # Apple Silicon
# 또는
export DYLD_LIBRARY_PATH="/usr/local/lib:$DYLD_LIBRARY_PATH"     # Intel Mac

streamlit run src/gui/streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```

**Gradio 실행:**
```bash
# macOS에서 zbar 라이브러리 경로 설정 후 실행
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"  # Apple Silicon
# 또는
export DYLD_LIBRARY_PATH="/usr/local/lib:$DYLD_LIBRARY_PATH"     # Intel Mac

# 환경변수로 포트 지정
PORT=7860 python src/gui/gradio_app.py

# 또는 uvicorn 직접 실행
uvicorn src.gui.gradio_app:fastapi_app --host 127.0.0.1 --port 7860
```

**Dash 실행:**
```bash
# macOS에서 zbar 라이브러리 경로 설정 후 실행
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"  # Apple Silicon
# 또는
export DYLD_LIBRARY_PATH="/usr/local/lib:$DYLD_LIBRARY_PATH"     # Intel Mac

# 환경변수로 포트 지정
PORT=8050 python src/gui/dash_app.py

# 또는 uvicorn 직접 실행
uvicorn src.gui.dash_app:fastapi_app --host 127.0.0.1 --port 8050
```

**참고**: Linux/Windows에서는 환경변수 설정 없이 바로 실행 가능합니다.

## 사용 방법

### Streamlit 앱 사용법

1. 브라우저에서 http://localhost:8501 접속
2. 왼쪽 패널에서 "QR 코드 이미지를 업로드하세요" 클릭
3. QR 코드가 포함된 이미지 파일 선택
4. 자동으로 QR 코드 분석 시작
5. URL이 감지되면 "브라우저에서 열기" 버튼 클릭

### Gradio 앱 사용법

1. 브라우저에서 http://localhost:7860 접속
2. "QR 이미지 업로드" 영역에 이미지 드래그 앤 드롭 또는 클릭하여 선택
3. 자동으로 QR 코드 분석 후 URL 링크 표시 (로컬에서 직접 실행한 경우 자동으로 열림)
4. 결과는 텍스트박스에 표시됨

### Dash 앱 사용법

1. 브라우저에서 http://localhost:8050 접속
2. "QR 이미지 드래그&드롭 또는 파일 선택" 영역에 이미지 업로드
3. 자동으로 QR 코드 분석 후 URL 링크 표시 (로컬에서 직접 실행한 경우 자동으로 열림)
4. 결과는 카드 형태로 표시됨

## 포트 변경

### Docker Compose 사용 시

`docker-compose.yml` 파일을 수정하여 포트를 변경할 수 있습니다:

```yaml
services:
  qr-streamlit:
    ports:
      - "127.0.0.1:원하는포트:8501"  # 예: "127.0.0.1:9001:8501"
```

### 로컬 실행 시

**Streamlit:**
```bash
streamlit run src/gui/streamlit_app.py --server.address 127.0.0.1 --server.port 원하는포트
```

**Gradio/Dash:**
```bash
PORT=원하는포트 python src/gui/gradio_app.py
PORT=원하는포트 python src/gui/dash_app.py
```

## 바인드 주소

모든 앱은 기본적으로 `127.0.0.1`에서만 접속할 수 있습니다. 앱에 인증이 없으므로 신뢰할 수 있는 네트워크에서만 외부에 공개하세요:

- Gradio/Dash: `HOST=0.0.0.0 python src/gui/gradio_app.py` (서버측 브라우저 자동 열기는 비활성화되고 링크만 표시)
- Streamlit: `--server.address 0.0.0.0`
- Docker Compose: `ports`에서 `127.0.0.1:` 제거

## 프로젝트 구조

```
QR-Reader-via-Images/
├── src/
│   ├── core/
│   │   ├── qr_reader.py          # QR 코드 읽기 핵심 모듈
│   │   ├── url_validator.py      # URL 검증 모듈
│   │   └── browser_opener.py    # 브라우저 열기 모듈
│   └── gui/
│       ├── streamlit_app.py      # Streamlit 앱
│       ├── gradio_app.py         # Gradio 앱
│       └── dash_app.py           # Dash 앱
├── run_streamlit.sh              # Streamlit 실행 스크립트 (macOS용)
├── run_gradio.sh                 # Gradio 실행 스크립트 (macOS용)
├── run_dash.sh                   # Dash 실행 스크립트 (macOS용)
├── requirements.txt              # Python 패키지 의존성
├── Dockerfile                    # Docker 이미지 빌드 파일
├── docker-compose.yml            # Docker Compose 설정
└── README.md                     # 이 파일
```

## 문제 해결

### zbar 공유 라이브러리를 찾을 수 없음 (macOS)

**증상:** `ImportError: Unable to find zbar shared library`

**해결:**

1. **zbar 설치 확인 및 설치:**
```bash
# zbar 설치 확인
brew list zbar

# 설치되지 않은 경우 설치
brew install zbar

# 설치 확인
which zbarimg
```

2. **설치 후에도 문제가 지속되는 경우:**

macOS에서 Homebrew로 설치한 라이브러리 경로를 Python이 찾지 못할 수 있습니다. 다음 방법을 시도하세요:

```bash
# Homebrew 경로 확인
brew --prefix

# 환경변수 설정 (zsh 사용 시)
echo 'export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"' >> ~/.zshrc
source ~/.zshrc

# 또는 Intel Mac의 경우
echo 'export DYLD_LIBRARY_PATH="/usr/local/lib:$DYLD_LIBRARY_PATH"' >> ~/.zshrc
source ~/.zshrc
```

3. **Python에서 직접 경로 지정:**

가상환경 활성화 후 실행:
```bash
# Apple Silicon Mac (M1/M2)
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"
streamlit run src/gui/streamlit_app.py --server.address 127.0.0.1 --server.port 8501

# Intel Mac
export DYLD_LIBRARY_PATH="/usr/local/lib:$DYLD_LIBRARY_PATH"
streamlit run src/gui/streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```

### pyzbar 설치 실패

**증상:** `ERROR: Could not build wheels for pyzbar`

**해결:**
```bash
# Ubuntu/Debian
sudo apt install libzbar0 libzbar-dev

# macOS
brew install zbar

# Windows
# zbar DLL 파일을 시스템 PATH에 추가하거나
# https://github.com/mchehab/zbar/releases 에서 다운로드
```

### 포트가 이미 사용 중

**증상:** `OSError: [Errno 48] Address already in use`

**해결:**
- 다른 포트 사용하거나
- 사용 중인 프로세스 종료:
  ```bash
  # Linux/macOS
  lsof -i :8501
  kill -9 <PID>
  
  # Windows
  netstat -ano | findstr :8501
  taskkill /PID <PID> /F
  ```

### HEIC 파일 처리 실패

**해결:**
```bash
pip install pillow-heif
```

### Gradio 실행 시 huggingface_hub 오류

**증상:** `ImportError: cannot import name 'HfFolder' from 'huggingface_hub'`

**원인:** Gradio가 구버전 `huggingface_hub`의 `HfFolder`를 사용하려고 하지만, 최신 버전에서는 제거됨

**해결 방법:**

**방법 1: huggingface_hub를 호환 버전으로 다운그레이드 (가장 확실한 방법):**
```bash
pip install huggingface-hub==0.23.0
```

**방법 2: Gradio를 최신 버전으로 업그레이드:**
```bash
pip install --upgrade gradio
```

**방법 3: 완전히 재설치:**
```bash
# 기존 패키지 제거 후 재설치
pip uninstall gradio huggingface-hub -y
pip install gradio huggingface-hub==0.23.0
```

**방법 4: 가상환경 재생성 (최후의 수단):**
```bash
# 가상환경 삭제 후 재생성
deactivate
rm -rf .venv
uv venv --python 3.12
source .venv/bin/activate
pip install -r requirements.txt
pip install huggingface-hub==0.23.0
```

**권장:** 방법 1을 먼저 시도하세요. 가장 빠르고 확실합니다.

## 기술 스택

- **Python 3.11+**
- **pyzbar**: QR 코드 디코딩
- **Pillow**: 이미지 처리
- **Streamlit**: 웹 앱 프레임워크
- **Gradio**: 웹 앱 프레임워크
- **Dash**: 웹 앱 프레임워크
- **FastAPI**: API 프레임워크 (Gradio/Dash 통합용)
- **uvicorn**: ASGI 서버

## 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다.

## 기여

버그 리포트나 기능 제안은 이슈로 등록해주세요.

## 참고 자료

- [PRD 문서](doc/.PRD.md): 상세한 제품 요구사항 및 개발 가이드
- 성능 및 구현 요구 만족도 : dash > streamlit > gradio

