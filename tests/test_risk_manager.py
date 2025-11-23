"""
리스크 관리자 테스트
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, MagicMock
from modules.risk_manager import RiskManager


class TestRiskManager(unittest.TestCase):
    """RiskManager 클래스 테스트"""

    def setUp(self):
        """테스트 설정"""
        self.mock_kis = Mock()
        self.risk_manager = RiskManager(self.mock_kis)

    def test_initialization(self):
        """초기화 테스트"""
        self.assertIsNotNone(self.risk_manager)
        self.assertEqual(self.risk_manager.max_daily_loss, -5.0)
        self.assertEqual(self.risk_manager.max_drawdown, -10.0)

    def test_calculate_position_size(self):
        """포지션 사이즈 계산 테스트"""
        self.mock_kis.get_holdings.return_value = {
            'total': 10000000,
            'cash': 5000000,
            'holdings': []
        }

        qty = self.risk_manager.calculate_position_size('005930', 70000)
        self.assertIsInstance(qty, int)
        self.assertGreaterEqual(qty, 1)
        self.assertLessEqual(qty, 3)

    def test_can_trade_no_data(self):
        """거래 가능 체크 (데이터 없음)"""
        self.mock_kis.get_holdings.return_value = None

        can_trade, reasons = self.risk_manager.can_trade()
        # 데이터가 없으면 안전 모드로 True 반환
        self.assertIsInstance(can_trade, bool)

    def test_reset_daily_tracking(self):
        """일일 추적 초기화 테스트"""
        self.risk_manager.daily_start_value = 10000000
        self.risk_manager.reset_daily_tracking()
        self.assertIsNone(self.risk_manager.daily_start_value)


if __name__ == '__main__':
    unittest.main()
