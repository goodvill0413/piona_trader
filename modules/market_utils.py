"""
시장 시간 및 거래일 체크 유틸리티
"""
from datetime import datetime, time
from .logger import main_logger


# 한국 주식시장 공휴일 (2025년)
HOLIDAYS_2025 = [
    "2025-01-01",  # 신정
    "2025-01-28",  # 설날 연휴
    "2025-01-29",  # 설날
    "2025-01-30",  # 설날 연휴
    "2025-03-01",  # 삼일절
    "2025-03-03",  # 대체공휴일 (삼일절)
    "2025-05-05",  # 어린이날
    "2025-05-06",  # 대체공휴일 (어린이날)
    "2025-06-06",  # 현충일
    "2025-08-15",  # 광복절
    "2025-09-06",  # 추석 연휴
    "2025-09-07",  # 추석 연휴
    "2025-09-08",  # 추석
    "2025-09-09",  # 추석 연휴
    "2025-10-03",  # 개천절
    "2025-10-09",  # 한글날
    "2025-12-25",  # 성탄절
]


def is_market_open(check_time=None):
    """
    시장 개장 여부 확인

    Args:
        check_time: 확인할 시간 (None이면 현재 시간)

    Returns:
        (is_open, reason) 튜플
        - is_open: 개장 여부 (bool)
        - reason: 개장/폐장 이유 (str)
    """
    if check_time is None:
        check_time = datetime.now()

    # 요일 확인 (0=월요일, 6=일요일)
    weekday = check_time.weekday()
    if weekday >= 5:  # 토요일(5) 또는 일요일(6)
        reason = f"주말 ({['월','화','수','목','금','토','일'][weekday]}요일)"
        main_logger.info(f"시장 폐장: {reason}")
        return False, reason

    # 공휴일 확인
    date_str = check_time.strftime("%Y-%m-%d")
    if date_str in HOLIDAYS_2025:
        reason = "공휴일"
        main_logger.info(f"시장 폐장: {reason} ({date_str})")
        return False, reason

    # 거래 시간 확인
    current_time = check_time.time()
    market_open_time = time(9, 0)   # 09:00
    market_close_time = time(15, 30)  # 15:30

    if current_time < market_open_time:
        reason = f"개장 전 (개장: 09:00, 현재: {current_time.strftime('%H:%M')})"
        main_logger.info(f"시장 폐장: {reason}")
        return False, reason

    if current_time > market_close_time:
        reason = f"폐장 후 (폐장: 15:30, 현재: {current_time.strftime('%H:%M')})"
        main_logger.info(f"시장 폐장: {reason}")
        return False, reason

    # 정규 거래 시간
    reason = f"정규 거래 시간 (현재: {current_time.strftime('%H:%M')})"
    main_logger.info(f"시장 개장: {reason}")
    return True, reason


def is_trading_hours(check_time=None):
    """
    거래 시간 여부만 확인 (간편 버전)

    Args:
        check_time: 확인할 시간 (None이면 현재 시간)

    Returns:
        bool: 거래 가능 여부
    """
    is_open, _ = is_market_open(check_time)
    return is_open


def get_next_trading_day():
    """
    다음 거래일 예측

    Returns:
        str: 다음 거래일 날짜 (YYYY-MM-DD 형식)
    """
    from datetime import timedelta

    current = datetime.now()
    next_day = current + timedelta(days=1)

    # 최대 7일 검색
    for _ in range(7):
        if is_trading_hours(next_day.replace(hour=10, minute=0)):
            return next_day.strftime("%Y-%m-%d")
        next_day += timedelta(days=1)

    return None


def wait_until_market_open(check_interval=60):
    """
    시장 개장까지 대기 (백그라운드 스케줄러용)

    Args:
        check_interval: 확인 간격 (초)

    Returns:
        bool: 시장이 개장되었는지 여부
    """
    import time

    main_logger.info("시장 개장 대기 중...")
    print("시장 개장 대기 중...")

    while True:
        is_open, reason = is_market_open()
        if is_open:
            main_logger.info(f"시장 개장 확인: {reason}")
            print(f"시장 개장: {reason}")
            return True

        main_logger.info(f"폐장 상태: {reason} - {check_interval}초 후 재확인")
        print(f"폐장: {reason} - {check_interval}초 후 재확인")
        time.sleep(check_interval)
