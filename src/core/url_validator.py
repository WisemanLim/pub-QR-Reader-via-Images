"""
URL 유효성 검증 모듈
"""
from urllib.parse import urlparse
from typing import List


def is_valid_url(text: str) -> bool:
    """
    문자열이 유효한 URL인지 검증
    
    Args:
        text: 검증할 문자열
        
    Returns:
        유효한 URL이면 True, 아니면 False
    """
    try:
        result = urlparse(text)
        # scheme와 netloc가 모두 있어야 유효한 URL
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def extract_urls(data_list: List[str]) -> List[str]:
    """
    데이터 리스트에서 URL만 추출
    
    Args:
        data_list: QR 코드에서 추출된 데이터 리스트
        
    Returns:
        URL 리스트
    """
    urls = []
    for data in data_list:
        if is_valid_url(data):
            urls.append(data)
    return urls

