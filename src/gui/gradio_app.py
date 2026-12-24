#!/usr/bin/env python3
"""
Gradio 기반 QR 코드 리더 앱 (FastAPI 통합)
"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import html
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import gradio as gr
from PIL import Image
from src.core.qr_reader import QRReader
from src.core.url_validator import is_valid_url
from src.core.browser_opener import enable_for_host, open_url_if_local
import uvicorn
import os

# QRReader 인스턴스 생성
reader = QRReader()


def _link(url):
    """사용자 브라우저에서 여는 링크"""
    safe_url = html.escape(url, quote=True)
    return f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{safe_url}</a>'


def decode_and_open(image):
    """
    QR 코드 디코딩 및 URL 열기 (자동 열기는 로컬 실행 시에만)
    
    Args:
        image: PIL Image 객체 또는 None
        
    Returns:
        (결과 메시지, URL 링크 HTML) 튜플
    """
    if image is None:
        return "이미지를 업로드하세요.", ""
    
    # PIL Image 객체로 변환
    if not isinstance(image, Image.Image):
        try:
            image = Image.fromarray(image)
        except:
            return "이미지 형식이 올바르지 않습니다.", ""
    
    try:
        # QR 코드 디코딩
        qr_codes_data = reader.read_qr_from_image(image)
        
        if not qr_codes_data:
            return "❌ QR 코드를 찾을 수 없습니다.", ""
        
        urls = []
        texts = []
        for data in qr_codes_data:
            texts.append(data)
            if is_valid_url(data):
                urls.append(data)
        
        if urls:
            opened = open_url_if_local(urls[0])
            msg = f"✅ {len(qr_codes_data)}개 QR 발견, "
            msg += "첫 번째 URL 자동 열림." if opened else "링크를 클릭하여 여세요."
            return msg + "\n\n" + "\n".join(texts), "<br>".join(_link(url) for url in urls)
        
        msg = f"✅ {len(qr_codes_data)}개 QR 발견 (URL 없음)"
        return msg + "\n\n" + "\n".join(texts), ""
    
    except ValueError as e:
        return f"❌ {str(e)}", ""
    except Exception as e:
        return f"오류 발생: {str(e)}", ""


# Gradio 인터페이스 생성
# Gradio 6.x 호환: allow_flagging 파라미터 제거됨
gr_app = gr.Interface(
    fn=decode_and_open,
    inputs=gr.Image(type="pil", label="QR 이미지 업로드"),
    outputs=[
        gr.Textbox(label="결과", lines=8, value=""),
        gr.HTML(label="URL"),
    ],
    title="📱 QR 코드 리더",
    description="QR 코드 이미지를 업로드하여 데이터를 추출하고, URL인 경우 링크를 표시합니다(로컬 실행 시 자동으로 브라우저에서 엽니다).",
)

# FastAPI 앱 생성
fastapi_app = FastAPI(title="QR Code Reader")


@fastapi_app.get("/", response_class=HTMLResponse)
def root():
    return """
    <html>
      <head>
        <title>QR Reader</title>
        <style>
          body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
          }
          h1 { color: #333; }
          a {
            display: inline-block;
            margin-top: 20px;
            padding: 10px 20px;
            background-color: #007bff;
            color: white;
            text-decoration: none;
            border-radius: 5px;
          }
          a:hover { background-color: #0056b3; }
        </style>
      </head>
      <body>
        <h1>QR Code Reader</h1>
        <p>Gradio 기반 QR 코드 리더 애플리케이션</p>
        <a href="/gradio">Gradio UI로 이동</a>
      </body>
    </html>
    """


# Gradio 앱을 /gradio 경로로 마운트
fastapi_app = gr.mount_gradio_app(fastapi_app, gr_app, path="/gradio")


if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    # 외부 공개가 필요할 때만 HOST=0.0.0.0 (이 경우 서버측 브라우저 열기는 비활성화됨)
    host = os.getenv("HOST", "127.0.0.1")
    enable_for_host(host)
    uvicorn.run(
        fastapi_app,
        host=host,
        port=port,
    )

