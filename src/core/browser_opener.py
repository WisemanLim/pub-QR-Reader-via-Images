"""
브라우저 자동 열기 모듈
"""
import webbrowser
import threading
import requests
from typing import Optional


def open_url(url: str, verify: bool = True, timeout: int = 5) -> None:
    """
    브라우저에서 URL 열기
    
    Args:
        url: 열 URL
        verify: URL 접근 가능 여부 사전 확인 여부
        timeout: URL 확인 타임아웃 (초)
    """
    if verify:
        try:
            # HEAD 요청으로 URL 접근 가능 여부 확인
            response = requests.head(
                url, 
                timeout=timeout, 
                allow_redirects=True
            )
            print(f"URL 확인 완료: {response.status_code}")
        except requests.RequestException as e:
            print(f"URL 접근 확인 실패 ({e}), 직접 브라우저에서 시도합니다.")
    
    # 브라우저에서 열기
    webbrowser.open(url)
    print(f"브라우저에서 열었습니다: {url}")


def open_url_async(url: str, delay: float = 0.5) -> None:
    """
    비동기로 브라우저에서 URL 열기 (스레드 사용)
    
    Args:
        url: 열 URL
        delay: 열기 전 대기 시간 (초)
    """
    def _open():
        import time
        time.sleep(delay)
        open_url(url, verify=True)
    
    thread = threading.Thread(target=_open, daemon=True)
    thread.start()

