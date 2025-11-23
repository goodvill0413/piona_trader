"""
시장 유틸리티 테스트
"""
import unittest
import sys
import os
from datetime import datetime, time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.market_utils import is_market_open, is_trading_hours


class TestMarketUtils(unittest.TestCase):
    """시장 유틸리티 테스트"""

    def test_weekend_check(self):
        """주말 체크 테스트"""
        # 토요일
        saturday = datetime(2025, 11, 22, 10, 0)  # 2025-11-22는 토요일
        is_open, reason = is_market_open(saturday)
        self.assertFalse(is_open)
        self.assertIn("주말", reason)

    def test_weekday_trading_hours(self):
        """평일 거래 시간 테스트"""
        # 평일 정규 거래 시간 (10:00)
        weekday = datetime(2025, 11, 24, 10, 0)  # 2025-11-24는 월요일
        is_open, reason = is_market_open(weekday)
        # 공휴일이 아니면 개장
        self.assertTrue(is_open)

    def test_before_open(self):
        """개장 전 테스트"""
        # 평일 08:00 (개장 전)
        before_open = datetime(2025, 11, 24, 8, 0)
        is_open, reason = is_market_open(before_open)
        self.assertFalse(is_open)
        self.assertIn("개장 전", reason)

    def test_after_close(self):
        """폐장 후 테스트"""
        # 평일 16:00 (폐장 후)
        after_close = datetime(2025, 11, 24, 16, 0)
        is_open, reason = is_market_open(after_close)
        self.assertFalse(is_open)
        self.assertIn("폐장 후", reason)

    def test_is_trading_hours(self):
        """거래 시간 간편 체크 테스트"""
        weekday = datetime(2025, 11, 24, 10, 0)
        result = is_trading_hours(weekday)
        self.assertIsInstance(result, bool)


if __name__ == '__main__':
    unittest.main()
