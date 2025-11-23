"""
설정 관리 모듈
config.yaml 파일을 읽어서 설정 객체로 제공
"""
import yaml
import os
from pathlib import Path


class Config:
    """설정 클래스"""

    def __init__(self, config_path="config.yaml"):
        self.config_path = config_path
        self.data = self._load_config()

    def _load_config(self):
        """설정 파일 로드"""
        try:
            config_file = Path(self.config_path)
            if not config_file.exists():
                print(f"경고: 설정 파일 {self.config_path}가 없습니다. 기본값을 사용합니다.")
                return self._get_default_config()

            with open(config_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                print(f"설정 파일 로드 완료: {self.config_path}")
                return data
        except Exception as e:
            print(f"설정 파일 로드 오류: {e}. 기본값을 사용합니다.")
            return self._get_default_config()

    def _get_default_config(self):
        """기본 설정 반환"""
        return {
            'strategy': {
                'min_score_threshold': 60,
                'max_stocks': 3,
                'max_workers': 10,
                'use_parallel': True
            },
            'position': {
                'max_holdings': 7,
                'max_position_per_stock': 3,
                'max_buys_per_stock': 3,
                'position_size': 1
            },
            'risk': {
                'stop_loss': -3.0,
                'take_profit': 7.0,
                'max_hold_days': 5,
                'max_portfolio_risk': 0.02,
                'max_position_size_ratio': 0.2
            },
            'account': {
                'max_daily_loss': -5.0,
                'max_drawdown': -10.0,
                'cash_reserve_ratio': 0.1
            },
            'api': {
                'request_timeout': 12,
                'retry_count': 3,
                'rate_limit_delay': 0.05
            },
            'logging': {
                'level': 'INFO',
                'file_rotation_size': 10485760,
                'backup_count': 5
            },
            'backtest': {
                'start_date': '2024-01-01',
                'end_date': '2025-11-23',
                'initial_capital': 10000000,
                'commission': 0.00015,
                'slippage': 0.001
            }
        }

    def get(self, key_path, default=None):
        """
        점(.)으로 구분된 키 경로로 설정값 조회

        Args:
            key_path: 설정 키 경로 (예: "strategy.min_score_threshold")
            default: 기본값

        Returns:
            설정값 또는 기본값
        """
        keys = key_path.split('.')
        value = self.data

        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default

    @property
    def strategy(self):
        """전략 설정"""
        return self.data.get('strategy', {})

    @property
    def position(self):
        """포지션 설정"""
        return self.data.get('position', {})

    @property
    def risk(self):
        """리스크 관리 설정"""
        return self.data.get('risk', {})

    @property
    def account(self):
        """계좌 리스크 관리 설정"""
        return self.data.get('account', {})

    @property
    def api(self):
        """API 설정"""
        return self.data.get('api', {})

    @property
    def logging(self):
        """로깅 설정"""
        return self.data.get('logging', {})

    @property
    def backtest(self):
        """백테스팅 설정"""
        return self.data.get('backtest', {})


# 싱글톤 인스턴스
_config_instance = None


def get_config():
    """설정 인스턴스 반환 (싱글톤)"""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config()
    return _config_instance
