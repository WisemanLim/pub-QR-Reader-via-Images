#!/usr/bin/env python3
"""
Dash 기반 QR 코드 리더 앱 (FastAPI 통합)
"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import base64
from io import BytesIO
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from starlette.middleware.wsgi import WSGIMiddleware
import dash
from dash import Dash, dcc, html, Input, Output
from PIL import Image
from src.core.qr_reader import QRReader
from src.core.url_validator import is_valid_url
from src.core.browser_opener import enable_for_host, open_url_if_local
import uvicorn
import os
import dash_bootstrap_components as dbc

# QRReader 인스턴스 생성
reader = QRReader()

# Dash 앱 생성
# FastAPI mount는 경로를 제거하고 전달하므로:
# - routes_pathname_prefix: 백엔드 라우트 경로 (FastAPI가 제거한 후의 경로)
# - requests_pathname_prefix: 프론트엔드 요청 경로 (브라우저에서 사용하는 경로)
dash_app = Dash(
    __name__, 
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    routes_pathname_prefix="/",
    requests_pathname_prefix="/dash/"
)

dash_app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("📱 QR 코드 리더 (Dash)", className="text-center mb-4")
        ])
    ]),
    dbc.Row([
        dbc.Col([
            dcc.Upload(
                id="upload-image",
                children=html.Div([
                    'QR 이미지 드래그&드롭 또는 ',
                    html.A('파일 선택', style={'color': '#007bff'})
                ]),
                style={
                    "width": "100%", 
                    "height": "200px", 
                    "lineHeight": "200px",
                    "borderWidth": "2px", 
                    "borderStyle": "dashed", 
                    "borderRadius": "10px",
                    "textAlign": "center", 
                    "margin": "10px",
                    "cursor": "pointer"
                },
                multiple=False,
            )
        ], width=6),
        dbc.Col([
            html.Div(id="output-image", style={"textAlign": "center"})
        ], width=6)
    ]),
    dbc.Row([
        dbc.Col([
            html.H4("결과", className="mt-4"),
            html.Div(id="qr-results"),
            html.Div(id="url-result")
        ])
    ])
], fluid=True)


def _parse_contents(contents: str) -> Image.Image:
    """Base64 인코딩된 이미지 파싱"""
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
    """업로드된 이미지 처리 및 QR 코드 디코딩"""
    if contents is None:
        return "이미지 업로드 대기중...", "", ""
    
    try:
        image = _parse_contents(contents)
        qr_codes_data = reader.read_qr_from_image(image)
        
        if not qr_codes_data:
            return (
                "QR 코드 없음", 
                dbc.Alert("❌ QR 코드를 찾을 수 없습니다.", color="danger"), 
                ""
            )
        
        results = []
        urls = []
        for data in qr_codes_data:
            results.append(
                dbc.Card([
                    dbc.CardBody([
                        html.P(f"📄 {data}", className="mb-0")
                    ])
                ], className="mb-2")
            )
            if is_valid_url(data):
                urls.append(data)
        
        url_div = ""
        if urls:
            opened = open_url_if_local(urls[0])
            url_div = html.Div([
                html.H5("🔗 자동 열린 URL:" if opened else "🔗 감지된 URL (클릭하여 열기):", className="mt-3"),
                dbc.Button(
                    urls[0], 
                    href=urls[0], 
                    target="_blank",
                    color="primary",
                    className="mt-2"
                ),
            ])
        
        return (
            html.Img(src=contents, style={"maxWidth": "100%", "maxHeight": "400px"}), 
            results, 
            url_div
        )
        
    except ValueError as e:
        return (
            "오류", 
            dbc.Alert(f"❌ {str(e)}", color="danger"), 
            ""
        )
    except Exception as e:
        return (
            "오류", 
            dbc.Alert(f"오류 발생: {str(e)}", color="danger"), 
            ""
        )


# FastAPI 앱 생성
fastapi_app = FastAPI(title="QR Code Reader Dash")


@fastapi_app.get("/", response_class=HTMLResponse)
async def index():
    return """
    <html>
      <head>
        <title>QR Reader Dash</title>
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
        <h1>QR Reader Dash</h1>
        <p>Dash 기반 QR 코드 리더 애플리케이션</p>
        <a href="/dash/">Dash UI로 이동</a>
      </body>
    </html>
    """


# Dash(WSGI)를 /dash 경로로 마운트
# trailing slash를 포함하여 마운트
fastapi_app.mount("/dash/", WSGIMiddleware(dash_app.server))


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8050"))
    # 외부 공개가 필요할 때만 HOST=0.0.0.0 (이 경우 서버측 브라우저 열기는 비활성화됨)
    host = os.getenv("HOST", "127.0.0.1")
    enable_for_host(host)
    uvicorn.run(
        fastapi_app,
        host=host,
        port=port,
    )

