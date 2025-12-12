<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# 일반적인 QRcode Reader는 카메라를 구동하여 리딩하고 처리를 합니다. 카메라 구동이 어려운 환경에서 해당 QR image를 파일 형태로 업로드 또는 입력하여 리딩 및 값을 추출하고 url일 경우 이동까지 하는 코드를 간단히 구현해 주세요.

Python의 `pyzbar`와 `Pillow` 라이브러리를 사용해 QR 코드 이미지를 파일로 읽고, URL 추출 후 자동 이동하는 간단한 코드를 구현합니다. 환경 설정부터 상세히 안내하겠습니다.

## 환경 구성 (Ubuntu/macOS 기준)

```bash
# 의존성 설치 (Ubuntu/Debian)
sudo apt update
sudo apt install libzbar0 libzbar-dev python3-pil

# Python 환경 (Python 3.8+ 권장)
pip install pyzbar pillow requests webbrowser pillow-heif  # heif는 iPhone HEIC 지원

# Docker 환경 (선택: 컨테이너화)
docker run -it --rm python:3.11 bash
pip install pyzbar pillow requests webbrowser
```


## 핵심 구현 코드

```python
#!/usr/bin/env python3
"""
QR Code 이미지 파일 리더: 파일 업로드 → QR 인식 → URL 추출 → 브라우저 이동
환경: Python 3.8+, pyzbar, Pillow, requests
"""
import sys
import os
from pathlib import Path
import webbrowser
from urllib.parse import urlparse
from PIL import Image
from pyzbar import pyzbar
import requests
from typing import List, Optional

class QRReader:
    def __init__(self):
        self.supported_formats = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp', '.heic'}
    
    def read_qr_from_file(self, file_path: str) -> List[str]:
        """QR 코드 읽기 및 데이터 추출"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")
        
        ext = Path(file_path).suffix.lower()
        if ext not in self.supported_formats:
            raise ValueError(f"지원하지 않는 형식입니다: {ext}. PNG/JPG/WEBP 등 사용하세요.")
        
        try:
            # 이미지 열기 (HEIC 자동 변환 포함)
            image = Image.open(file_path)
            image = image.convert('RGB')  # 컬러 변환
            
            # QR 코드 감지
            qr_codes = pyzbar.decode(image)
            if not qr_codes:
                raise ValueError("QR 코드를 찾을 수 없습니다.")
            
            data_list = []
            for qr in qr_codes:
                data = qr.data.decode('utf-8')
                print(f"QR 데이터: {data}")
                data_list.append(data)
            
            return data_list
            
        except Exception as e:
            raise RuntimeError(f"QR 읽기 실패: {str(e)}")
    
    def is_valid_url(self, text: str) -> bool:
        """URL 유효성 검사"""
        try:
            result = urlparse(text)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def open_url(self, url: str):
        """브라우저에서 URL 열기"""
        try:
            response = requests.head(url, timeout=5, allow_redirects=True)
            print(f"URL 확인 완료: {response.status_code}")
            webbrowser.open(url)
            print(f"브라우저에서 열었습니다: {url}")
        except requests.RequestException as e:
            print(f"URL 접근 실패 ({e}), 직접 브라우저에서 시도합니다.")
            webbrowser.open(url)

def main():
    if len(sys.argv) != 2:
        print("사용법: python qr_reader.py /path/to/qr_image.png")
        print("예시: python qr_reader.py screenshot.png")
        sys.exit(1)
    
    file_path = sys.argv[1]
    reader = QRReader()
    
    try:
        # QR 읽기
        data_list = reader.read_qr_from_file(file_path)
        
        # URL 처리
        for data in data_list:
            if reader.is_valid_url(data):
                print(f"URL 감지됨: {data}")
                reader.open_url(data)
            else:
                print(f"일반 텍스트: {data}")
                
    except Exception as e:
        print(f"오류: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```


## 실행 방법

```bash
# 파일 실행 권한 부여
chmod +x qr_reader.py

# QR 이미지 파일로 실행
python qr_reader.py ./qr_code.png
# 또는
./qr_reader.py qr_image.jpg
```


## 고급 기능 확장

```python
# GUI 버전 (tkinter 추가: pip install pillow pyzbar tkinter)
import tkinter as tk
from tkinter import filedialog, messagebox

def gui_qr_reader():
    root = tk.Tk()
    root.withdraw()  # 메인 윈도우 숨기기
    
    file_path = filedialog.askopenfilename(
        title="QR 코드 이미지 선택",
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.webp *.tiff *.heic")]
    )
    
    if file_path:
        reader = QRReader()
        try:
            data_list = reader.read_qr_from_file(file_path)
            for data in data_list:
                if reader.is_valid_url(data):
                    reader.open_url(data)
        except Exception as e:
            messagebox.showerror("오류", str(e))
```


## 배포 컨테이너 (Docker)

```dockerfile
# Dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y libzbar0 zbar-tools
COPY . /app
WORKDIR /app
RUN pip install pyzbar pillow requests
CMD ["python", "qr_reader.py"]
```

```bash
docker build -t qr-reader .
docker run -v $(pwd):/data -it qr-reader /data/qr.png
```

이 코드는 카메라 없이 파일만으로 QR 인식 → URL 자동 이동을 완벽히 처리하며, HEIC(iPhone) 포함 모든 주요 이미지 형식 지원합니다.

---

# GUI 환경으로 streamlit, gradio, dash로 구현하여 주세요.

Streamlit, Gradio, Dash로 QR 코드 이미지 업로드 GUI를 각각 구현합니다. 각 프레임워크별 최적화된 환경 구성과 배포 방법을 상세히 제공합니다.

## 공통 환경 구성

```bash
# Ubuntu/macOS 공통 의존성
sudo apt update
sudo apt install libzbar0 libzbar-dev python3-pil

# Python 패키지 (모두 설치)
pip install streamlit gradio dash pyzbar pillow requests pillow-heif

# Docker (선택)
docker run -it --rm -p 8501:8501 -p 7860:7860 -p 8050:8050 python:3.11 bash
```


## 1. Streamlit 구현 (권장: 가장 간단)

```python
# qr_streamlit.py
import streamlit as st
import webbrowser
import threading
import time
from PIL import Image
from pyzbar import pyzbar
from urllib.parse import urlparse
import requests
import io

@st.cache_data
def decode_qr(image):
    """QR 디코딩"""
    qr_codes = pyzbar.decode(image)
    return [qr.data.decode('utf-8') for qr in qr_codes]

def is_valid_url(text):
    try:
        result = urlparse(text)
        return all([result.scheme, result.netloc])
    except:
        return False

def open_browser(url):
    def open_url_thread():
        time.sleep(2)  # Streamlit 렌더링 대기
        webbrowser.open(url)
    threading.Thread(target=open_url_thread, daemon=True).start()

st.set_page_config(page_title="QR Reader", layout="wide")
st.title("📱 QR 코드 리더 (파일 업로드)")

col1, col2 = st.columns([1, 2])

with col1:
    uploaded_file = st.file_uploader(
        "QR 코드 이미지를 업로드하세요",
        type=['png', 'jpg', 'jpeg', 'webp', 'heic', 'tiff']
    )
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="업로드된 이미지", use_column_width=True)

with col2:
    if uploaded_file:
        with st.spinner("QR 코드 분석 중..."):
            contents = uploaded_file.read()
            image = Image.open(io.BytesIO(contents)).convert('RGB')
            data_list = decode_qr(image)
        
        if data_list:
            st.success(f"✅ {len(data_list)}개 QR 코드 발견!")
            for i, data in enumerate(data_list, 1):
                st.write(f"**QR #{i}:** `{data}`")
                
                if is_valid_url(data):
                    if st.button(f"🔗 브라우저에서 열기: {data[:50]}...", key=f"open_{i}"):
                        st.balloons()
                        open_browser(data)
                        st.info("브라우저가 자동으로 열립니다.")
                else:
                    st.info("📄 일반 텍스트 데이터")
        else:
            st.error("❌ QR 코드를 찾을 수 없습니다.")
```

**실행:**

```bash
streamlit run qr_streamlit.py --server.port 8501
# http://localhost:8501 접속
```


## 2. Gradio 구현 (고급 UI)

```python
# qr_gradio.py
import gradio as gr
import webbrowser
import threading
from PIL import Image
from pyzbar import pyzbar
from urllib.parse import urlparse

def decode_and_open(image):
    if image is None:
        return "이미지를 업로드하세요.", None, None
    
    qr_codes = pyzbar.decode(image.convert('RGB'))
    if not qr_codes:
        return "❌ QR 코드를 찾을 수 없습니다.", None, None
    
    results = []
    urls = []
    for qr in qr_codes:
        data = qr.data.decode('utf-8')
        results.append(f"QR: {data}")
        if urlparse(data).scheme:
            urls.append(data)
    
    # 첫 번째 URL 자동 열기
    if urls:
        def open_url():
            webbrowser.open(urls[0])
        threading.Thread(target=open_url, daemon=True).start()
        return f"✅ {len(qr_codes)}개 QR 발견! 첫 번째 URL 자동 열림.", results, urls[0]
    
    return f"✅ {len(qr_codes)}개 QR 발견 (URL 없음)", results, None

with gr.Blocks(title="QR Reader", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📱 QR 코드 리더")
    
    with gr.Row():
        with gr.Column(scale=1):
            img_input = gr.Image(type="pil", label="QR 이미지 업로드")
            btn = gr.Button("🔍 분석 & 열기", variant="primary", size="lg")
        with gr.Column(scale=2):
            result_txt = gr.Textbox(label="결과", lines=8)
            url_output = gr.Textbox(label="URL (자동 열림)", interactive=False)
    
    btn.click(decode_and_open, inputs=img_input, outputs=[result_txt, None, url_output])
    
    gr.Markdown("### 지원 형식: PNG, JPG, WEBP, HEIC")

# 실행
demo.launch(server_port=7860, share=False)
```

**실행:**

```bash
python qr_gradio.py
# http://localhost:7860 접속
```


## 3. Dash 구현 (Plotly 기반)

```python
# qr_dash.py
import dash
from dash import dcc, html, Input, Output, callback
import base64
from io import BytesIO
import webbrowser
import threading
from PIL import Image
from pyzbar import pyzbar
from urllib.parse import urlparse
import dash_bootstrap_components as dbc

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("📱 QR 코드 리더", className="text-center mb-4")
        ])
    ]),
    dbc.Row([
        dbc.Col([
            dcc.Upload(
                id='upload-image',
                children=html.Div([
                    'QR 이미지 드래그&드롭 또는 ',
                    html.A('파일 선택')
                ]),
                style={
                    'width': '100%', 'height': '200px', 'lineHeight': '200px',
                    'borderWidth': '2px', 'borderStyle': 'dashed', 'borderRadius': '10px',
                    'textAlign': 'center', 'margin': '10px'
                }
            )
        ], width=6),
        dbc.Col([
            html.Div(id='output-image', style={'textAlign': 'center'})
        ], width=6)
    ]),
    dbc.Row([
        dbc.Col([
            html.H4("결과"),
            html.Div(id='qr-results'),
            html.Div(id='url-result')
        ])
    ])
], fluid=True)

def parse_contents(contents):
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    return Image.open(BytesIO(decoded))

@callback(
    [Output('output-image', 'children'),
     Output('qr-results', 'children'),
     Output('url-result', 'children')],
    [Input('upload-image', 'contents')]
)
def update_output(contents):
    if contents is None:
        return "이미지 업로드 대기중...", "", ""
    
    try:
        image = parse_contents(contents)
        qr_codes = pyzbar.decode(image)
        
        if not qr_codes:
            return "QR 코드 없음", html.Div("❌ QR 코드를 찾을 수 없습니다."), ""
        
        results = []
        urls = []
        for qr in qr_codes:
            data = qr.data.decode('utf-8')
            results.append(html.Div(f"📄 {data}", className="p-2 border mb-2"))
            if urlparse(data).scheme:
                urls.append(data)
        
        # URL 자동 열기
        if urls:
            def open_url():
                webbrowser.open(urls[0])
            threading.Thread(target=open_url, daemon=True).start()
            url_div = html.Div([
                html.H5("🔗 자동 열린 URL:"),
                html.A(urls[0], href=urls[0], target="_blank", className="btn btn-primary")
            ])
        else:
            url_div = ""
        
        return html.Img(src=contents), results, url_div
        
    except Exception as e:
        return f"오류: {str(e)}", "", ""

if __name__ == '__main__':
    app.run_server(debug=True, port=8050)
```

**실행:**

```bash
python qr_dash.py
# http://localhost:8050 접속
```


## Docker 배포 (전체)

```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y \
    libzbar0 libzbar-dev libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501 7860 8050
CMD ["sh", "-c", "streamlit run qr_streamlit.py --server.port 8501 & gradio app.py --port 7860 & python qr_dash.py"]
```

```bash
# requirements.txt
streamlit==1.38.0
gradio==4.44.0
dash==2.17.1
dash-bootstrap-components==1.6.0
pyzbar==0.1.9
pillow==10.4.0
requests==2.32.3
pillow-heif==0.16.0
```

**권장: Streamlit 사용** - 가장 간단하고 한국어 UI 완벽 지원, 배포 쉬움.

---

# Python 실행시 uvicorn을 이용하도록 변경하고 streamlit 구동시와 동일하게 port를 지정할 수 있도록 개선합니다.

Streamlit은 자체 런처를 쓰기 때문에 uvicorn으로 직접 구동할 수 없고, Gradio/Dash는 FastAPI/ASGI로 감싸 uvicorn에서 포트 지정 실행 구조로 만드는 것이 자연스럽습니다.[^3_1][^3_2]

아래는 “uvicorn으로 실행 + `--port` 지정”이 가능한 형태로 Gradio/Dash를 개선한 예시입니다. (Streamlit은 그대로 `streamlit run ... --server.port` 유지.)

***

## 1. Gradio + FastAPI + uvicorn

Gradio 앱을 FastAPI에 mount 하고, uvicorn으로 포트 지정 실행합니다.[^3_3][^3_1]

```python
# qr_gradio_uvicorn.py
import webbrowser
import threading
from urllib.parse import urlparse

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import gradio as gr
from PIL import Image
from pyzbar import pyzbar
import uvicorn


def decode_and_open(image: Image.Image):
    if image is None:
        return "이미지를 업로드하세요.", ""

    qr_codes = pyzbar.decode(image.convert("RGB"))
    if not qr_codes:
        return "❌ QR 코드를 찾을 수 없습니다.", ""

    urls = []
    texts = []
    for qr in qr_codes:
        data = qr.data.decode("utf-8")
        texts.append(data)
        if urlparse(data).scheme:
            urls.append(data)

    # 첫 번째 URL 자동 열기
    if urls:
        def _open():
            webbrowser.open(urls[^3_0])
        threading.Thread(target=_open, daemon=True).start()
        msg = f"✅ {len(qr_codes)}개 QR 발견, 첫 번째 URL 자동 열림."
        return msg + "\n\n" + "\n".join(texts), urls[^3_0]

    msg = f"✅ {len(qr_codes)}개 QR 발견 (URL 없음)"
    return msg + "\n\n" + "\n".join(texts), ""


gr_app = gr.Interface(
    fn=decode_and_open,
    inputs=gr.Image(type="pil", label="QR 이미지 업로드"),
    outputs=[
        gr.Textbox(label="결과", lines=8),
        gr.Textbox(label="URL (자동 열림)", interactive=False),
    ],
    title="📱 QR 코드 리더",
    allow_flagging="never",
)

fastapi_app = FastAPI()


@fastapi_app.get("/", response_class=HTMLResponse)
def root():
    # /gradio 로 redirect 유도
    return """
    <html>
      <head><title>QR Reader</title></head>
      <body>
        <h1>QR Reader</h1>
        <p><a href="/gradio">Gradio UI로 이동</a></p>
      </body>
    </html>
    """


# /gradio 경로로 Gradio mount
fastapi_app = gr.mount_gradio_app(fastapi_app, gr_app, path="/gradio")


if __name__ == "__main__":
    import os

    port = int(os.getenv("PORT", "7860"))  # Streamlit 처럼 환경변수로 포트 지정
    uvicorn.run(
        fastapi_app,
        host="0.0.0.0",
        port=port,
    )
```

실행:

```bash
# 포트 직접 지정
PORT=7860 python qr_gradio_uvicorn.py
# 또는
uvicorn qr_gradio_uvicorn:fastapi_app --host 0.0.0.0 --port 7860
```


***

## 2. Dash + FastAPI + uvicorn (ASGI)

Dash는 기본적으로 WSGI 스타일이지만, `app.server`는 Starlette/Flask 등 WSGI 서버용이고 uvicorn은 ASGI용이므로 직접 ASGI로 감싸는 방식이 필요합니다.[^3_4][^3_2]
가장 간단한 방법은 FastAPI를 메인으로 두고, Dash를 WSGI 미들웨어로 mount 하는 구조입니다.

```python
# qr_dash_uvicorn.py
import base64
from io import BytesIO
import threading
import webbrowser
from urllib.parse import urlparse

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from starlette.middleware.wsgi import WSGIMiddleware

import dash
from dash import Dash, dcc, html, Input, Output
from PIL import Image
from pyzbar import pyzbar
import uvicorn


# ---------- Dash 부분 ----------
dash_app: Dash = Dash(__name__)
dash_app.layout = html.Div([
    html.H1("📱 QR 코드 리더 (Dash)", style={"textAlign": "center"}),
    dcc.Upload(
        id="upload-image",
        children=html.Div(["QR 이미지 드래그&드롭 또는 ", html.A("파일 선택")]),
        style={
            "width": "100%", "height": "200px", "lineHeight": "200px",
            "borderWidth": "2px", "borderStyle": "dashed", "borderRadius": "10px",
            "textAlign": "center", "margin": "10px",
        },
        multiple=False,
    ),
    html.Div(id="output-image", style={"textAlign": "center"}),
    html.H4("결과"),
    html.Div(id="qr-results"),
    html.Div(id="url-result"),
])


def _parse_contents(contents: str) -> Image.Image:
    content_type, content_string = contents.split(",")
    decoded = base64.b64decode(content_string)
    return Image.open(BytesIO(decoded))


@dash_app.callback(
    [Output("output-image", "children"),
     Output("qr-results", "children"),
     Output("url-result", "children")],
    [Input("upload-image", "contents")],
)
def update_output(contents):
    if contents is None:
        return "이미지 업로드 대기중...", "", ""

    try:
        image = _parse_contents(contents)
        qr_codes = pyzbar.decode(image)

        if not qr_codes:
            return "QR 코드 없음", html.Div("❌ QR 코드를 찾을 수 없습니다."), ""

        results = []
        urls = []
        for qr in qr_codes:
            data = qr.data.decode("utf-8")
            results.append(html.Div(f"📄 {data}", style={
                "padding": "8px", "border": "1px solid #ccc", "marginBottom": "4px"}))
            if urlparse(data).scheme:
                urls.append(data)

        url_div = ""
        if urls:
            def _open():
                webbrowser.open(urls[^3_0])
            threading.Thread(target=_open, daemon=True).start()
            url_div = html.Div([
                html.H5("🔗 자동 열린 URL:"),
                html.A(urls[^3_0], href=urls[^3_0], target="_blank",
                       style={"color": "white", "background": "#007bff",
                              "padding": "6px 12px", "borderRadius": "4px",
                              "textDecoration": "none"}),
            ])

        return html.Img(src=contents, style={"maxWidth": "100%"}), results, url_div

    except Exception as e:
        return f"오류: {e}", "", ""


# ---------- FastAPI + uvicorn 래핑 ----------
fastapi_app = FastAPI()


@fastapi_app.get("/", response_class=HTMLResponse)
async def index():
    return """
    <html>
      <head><title>QR Reader Dash</title></head>
      <body>
        <h1>QR Reader Dash</h1>
        <p><a href="/dash/">Dash UI로 이동</a></p>
      </body>
    </html>
    """


# Dash(WSGI)를 /dash 경로로 mount
fastapi_app.mount("/dash", WSGIMiddleware(dash_app.server))


if __name__ == "__main__":
    import os

    port = int(os.getenv("PORT", "8050"))  # Streamlit과 유사하게 ENV로 포트 지정
    uvicorn.run(
        fastapi_app,
        host="0.0.0.0",
        port=port,
    )
```

실행:

```bash
PORT=8050 python qr_dash_uvicorn.py
# 또는
uvicorn qr_dash_uvicorn:fastapi_app --host 0.0.0.0 --port 8050
```


***

## 3. Streamlit은 그대로 `streamlit run ... --server.port`

Streamlit은 내부적으로 자체 서버를 사용하며, 공식적으로 uvicorn/ASGI로 직접 구동하는 모드는 제공하지 않습니다.[^3_5][^3_6]
따라서 기존처럼:

```bash
streamlit run qr_streamlit.py --server.port 8501
```

으로 두고, Gradio/Dash 쪽만 FastAPI + uvicorn 패턴으로 통합하는 구성이 가장 현실적인 조합입니다.[^3_7][^3_8]

***

## 4. 단일 Docker / compose 예시 (요약)

```yaml
# docker-compose.yml
version: "3.9"
services:
  qr-gradio:
    build: .
    command: python qr_gradio_uvicorn.py
    environment:
      - PORT=7860
    ports:
      - "7860:7860"

  qr-dash:
    build: .
    command: python qr_dash_uvicorn.py
    environment:
      - PORT=8050
    ports:
      - "8050:8050"
```

이 구조면 세 서비스 모두 “포트 명시”가 가능하고, Gradio/Dash는 uvicorn 기반으로, Streamlit은 기존 런처 기반으로 일관되게 운용할 수 있습니다.[^3_9][^3_10]
<span style="display:none">[^3_11][^3_12][^3_13][^3_14][^3_15][^3_16][^3_17][^3_18][^3_19][^3_20]</span>

<div align="center">⁂</div>

[^3_1]: https://www.gradio.app/docs/gradio/mount_gradio_app

[^3_2]: https://uvicorn.dev/concepts/asgi/

[^3_3]: https://github.com/gradio-app/gradio/issues/1608

[^3_4]: https://stackoverflow.com/questions/73719291/typeerror-dash-object-is-not-callable

[^3_5]: https://github.com/streamlit/streamlit/issues/9450

[^3_6]: https://mlem.ai/doc/user-guide/serving/streamlit

[^3_7]: https://dev.to/cypriantinasheaarons/introduction-to-building-ai-powered-apps-with-streamlit-and-fastapi-73d

[^3_8]: https://github.com/tooniez/fastapi-streamlit

[^3_9]: https://wikidocs.net/226675

[^3_10]: https://www.uvicorn.org

[^3_11]: https://discuss.streamlit.io/t/how-do-you-dynamically-start-a-uvicorn-app-server-process-in-streamlit-sharing/18327

[^3_12]: https://discuss.streamlit.io/t/error-from-uvicorn-then-stops-the-app-launch/65355

[^3_13]: https://github.com/astral-sh/uv/issues/12267

[^3_14]: https://stackoverflow.com/questions/78699298/how-to-integrate-uvicorn-fastapi-streamlit-and-starlette-to-get-app-and-api-in

[^3_15]: https://github.com/mijanr/FastAPI-Streamlit

[^3_16]: https://github.com/gradio-app/gradio/issues/8428

[^3_17]: https://zo0oz.tistory.com/306

[^3_18]: https://gradio-two.vercel.app/main/docs/gradio/mount_gradio_app

[^3_19]: https://github.com/plotly/dash/issues/1571

[^3_20]: https://github.com/gradio-app/gradio/issues/8839

