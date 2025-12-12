#!/usr/bin/env python3
"""
Streamlit 기반 QR 코드 리더 앱
"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
import io
from PIL import Image
from src.core.qr_reader import QRReader
from src.core.url_validator import is_valid_url
from src.core.browser_opener import open_url_async

# 페이지 설정
st.set_page_config(
    page_title="QR 코드 리더",
    page_icon="📱",
    layout="wide"
)

st.title("📱 QR 코드 리더 (파일 업로드)")

# QRReader 인스턴스 생성
@st.cache_resource
def get_qr_reader():
    return QRReader()

reader = get_qr_reader()

# 2열 레이아웃
col1, col2 = st.columns([1, 2])

with col1:
    uploaded_file = st.file_uploader(
        "QR 코드 이미지를 업로드하세요",
        type=['png', 'jpg', 'jpeg', 'webp', 'heic', 'tiff', 'gif', 'bmp'],
        help="지원 형식: PNG, JPG, JPEG, WEBP, HEIC, TIFF, GIF, BMP"
    )
    
    # 파일 내용을 한 번만 읽어서 저장 (파일 객체는 한 번만 읽을 수 있음)
    image_data = None
    if uploaded_file:
        # 파일 크기 확인 (10MB 제한)
        if uploaded_file.size > 10 * 1024 * 1024:
            st.error("파일 크기는 10MB 이하여야 합니다.")
        else:
            try:
                # 파일 내용을 한 번만 읽기
                contents = uploaded_file.read()
                # BytesIO로 변환하여 여러 번 사용 가능하도록 함
                image_data = io.BytesIO(contents)
                # 파일 포인터를 처음으로 되돌림
                image_data.seek(0)
                
                # 이미지 열기 및 표시
                image = Image.open(image_data)
                # use_container_width는 Streamlit 1.12.0+ 에서 사용 가능
                # 호환성을 위해 파라미터 제거 또는 조건부 사용
                try:
                    st.image(image, caption="업로드된 이미지", use_container_width=True)
                except TypeError:
                    # 구버전 Streamlit 호환
                    st.image(image, caption="업로드된 이미지")
                
                # 파일 포인터를 다시 처음으로 되돌림 (col2에서 사용하기 위해)
                image_data.seek(0)
            except Exception as e:
                st.error(f"이미지 로드 오류: {str(e)}")
                image_data = None

with col2:
    if image_data is not None:
        with st.spinner("QR 코드 분석 중..."):
            try:
                # 저장된 이미지 데이터 사용
                image_data.seek(0)  # 파일 포인터를 처음으로
                image = Image.open(image_data)
                
                # QR 코드 디코딩
                data_list = reader.read_qr_from_image(image)
            
            except ValueError as e:
                st.error(f"❌ {str(e)}")
                data_list = []
            except Exception as e:
                st.error(f"오류 발생: {str(e)}")
                data_list = []
        
        if data_list:
            st.success(f"✅ {len(data_list)}개 QR 코드 발견!")
            
            for i, data in enumerate(data_list, 1):
                st.write(f"**QR #{i}:** `{data}`")
                
                if is_valid_url(data):
                    col_url, col_btn = st.columns([3, 1])
                    with col_url:
                        st.info(f"🔗 URL 감지됨: {data}")
                    with col_btn:
                        if st.button(f"브라우저에서 열기", key=f"open_{i}"):
                            st.balloons()
                            open_url_async(data, delay=0.5)
                            st.success("브라우저가 자동으로 열립니다.")
                else:
                    st.info("📄 일반 텍스트 데이터")
        elif uploaded_file:
            st.info("이미지를 업로드하고 분석을 시작하세요.")

