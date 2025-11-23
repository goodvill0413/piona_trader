"""
설정 모듈 테스트
"""
import unittest
import sys
import os

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.config import Config


class TestConfig(unittest.TestCase):
    """Config 클래스 테스트"""

    def setUp(self):
        """테스트 설정"""
        self.config = Config()

    def test_config_load(self):
        """설정 로드 테스트"""
        self.assertIsNotNone(self.config.data)
        self.assertIsInstance(self.config.data, dict)

    def test_strategy_config(self):
        """전략 설정 테스트"""
        strategy = self.config.strategy
        self.assertIsInstance(strategy, dict)
        self.assertIn('min_score_threshold', strategy)
        self.assertIn('max_stocks', strategy)

    def test_risk_config(self):
        """리스크 설정 테스트"""
        risk = self.config.risk
        self.assertIsInstance(risk, dict)
        self.assertIn('stop_loss', risk)
        self.assertIn('take_profit', risk)

    def test_get_method(self):
        """get 메서드 테스트"""
        min_score = self.config.get('strategy.min_score_threshold')
        self.assertIsNotNone(min_score)
        self.assertIsInstance(min_score, int)

        # 존재하지 않는 키
        value = self.config.get('nonexistent.key', 'default')
        self.assertEqual(value, 'default')


if __name__ == '__main__':
    unittest.main()
