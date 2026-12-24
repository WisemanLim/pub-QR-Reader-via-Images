"""
브라우저 자동 열기 모듈

webbrowser.open은 앱을 실행한 서버 PC에서 동작하므로, 앱이 loopback 주소에만
바인드된 경우(사용자와 서버가 같은 PC)에만 허용한다. 기본값은 비활성이다.
"""
import ipaddress
import threading
import webbrowser

from src.core.url_validator import is_valid_url

_local_open_enabled = False


def is_loopback(host: str) -> bool:
    """바인드 주소가 loopback인지 확인"""
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def enable_for_host(host: str) -> None:
    """앱을 직접 실행할 때 호출: loopback 바인드인 경우에만 자동 열기 활성화"""
    global _local_open_enabled
    _local_open_enabled = is_loopback(host)


def open_url_if_local(url: str) -> bool:
    """
    로컬 실행인 경우에만 브라우저에서 URL 열기 (스레드 사용)

    Returns:
        열기를 시도했으면 True, 아니면 False
    """
    if not _local_open_enabled or not is_valid_url(url):
        return False
    threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
    return True
