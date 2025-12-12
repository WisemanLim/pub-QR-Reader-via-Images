#!/usr/bin/env python3
"""
QR 코드 리더 핵심 모듈
"""
import os
from pathlib import Path
from typing import List
from PIL import Image
from pyzbar import pyzbar


class QRReader:
    """QR 코드 이미지 파일 리더 클래스"""
    
    def __init__(self):
        """초기화: 지원하는 이미지 형식 정의"""
        self.supported_formats = {
            '.png', '.jpg', '.jpeg', '.gif', 
            '.bmp', '.tiff', '.webp', '.heic'
        }
    
    def _validate_file(self, file_path: str) -> None:
        """
        파일 존재 여부 및 형식 검증
        
        Args:
            file_path: 이미지 파일 경로
            
        Raises:
            FileNotFoundError: 파일이 존재하지 않을 때
            ValueError: 지원하지 않는 형식일 때
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")
        
        ext = Path(file_path).suffix.lower()
        if ext not in self.supported_formats:
            raise ValueError(
                f"지원하지 않는 형식입니다: {ext}. "
                f"지원 형식: {', '.join(self.supported_formats)}"
            )
    
    def read_qr_from_file(self, file_path: str) -> List[str]:
        """
        파일에서 QR 코드 읽기 및 데이터 추출
        
        Args:
            file_path: 이미지 파일 경로
            
        Returns:
            QR 코드에서 추출된 데이터 리스트
            
        Raises:
            FileNotFoundError: 파일이 존재하지 않을 때
            ValueError: 지원하지 않는 형식이거나 QR 코드를 찾을 수 없을 때
            RuntimeError: QR 읽기 실패 시
        """
        # 파일 검증
        self._validate_file(file_path)
        
        try:
            # 이미지 열기
            image = Image.open(file_path)
            
            # RGB로 변환 (일부 형식은 RGBA 등일 수 있음)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # QR 코드 디코딩
            qr_codes = pyzbar.decode(image)
            
            if not qr_codes:
                raise ValueError("QR 코드를 찾을 수 없습니다.")
            
            # 데이터 추출
            data_list = []
            for qr in qr_codes:
                try:
                    data = qr.data.decode('utf-8')
                    data_list.append(data)
                except UnicodeDecodeError:
                    # UTF-8 디코딩 실패 시 다른 인코딩 시도
                    try:
                        data = qr.data.decode('latin-1')
                        data_list.append(data)
                    except Exception as e:
                        print(f"경고: QR 코드 데이터 디코딩 실패: {e}")
                        continue
            
            return data_list
            
        except ValueError:
            # ValueError는 그대로 전달 (의도된 에러)
            raise
        except Exception as e:
            raise RuntimeError(f"QR 읽기 실패: {str(e)}")
    
    def read_qr_from_image(self, image: Image.Image) -> List[str]:
        """
        PIL Image 객체에서 QR 코드 읽기 및 데이터 추출
        
        Args:
            image: PIL Image 객체
            
        Returns:
            QR 코드에서 추출된 데이터 리스트
            
        Raises:
            ValueError: QR 코드를 찾을 수 없을 때
            RuntimeError: QR 읽기 실패 시
        """
        try:
            # RGB로 변환
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # QR 코드 디코딩
            qr_codes = pyzbar.decode(image)
            
            if not qr_codes:
                raise ValueError("QR 코드를 찾을 수 없습니다.")
            
            # 데이터 추출
            data_list = []
            for qr in qr_codes:
                try:
                    data = qr.data.decode('utf-8')
                    data_list.append(data)
                except UnicodeDecodeError:
                    try:
                        data = qr.data.decode('latin-1')
                        data_list.append(data)
                    except Exception as e:
                        print(f"경고: QR 코드 데이터 디코딩 실패: {e}")
                        continue
            
            return data_list
            
        except ValueError:
            raise
        except Exception as e:
            raise RuntimeError(f"QR 읽기 실패: {str(e)}")

