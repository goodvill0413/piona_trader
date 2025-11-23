"""
백테스팅 시스템
과거 데이터로 전략 성능 테스트
"""
import pandas as pd
from datetime import datetime, timedelta
from .logger import strategy_logger
from .config import get_config


class Backtester:
    """백테스팅 엔진"""

    def __init__(self, strategy, initial_capital=10000000):
        """
        Args:
            strategy: 테스트할 전략 (Real4IndicatorStrategy)
            initial_capital: 초기 자본 (원)
        """
        self.strategy = strategy
        self.config = get_config()

        self.initial_capital = initial_capital
        self.commission = self.config.get('backtest.commission', 0.00015)
        self.slippage = self.config.get('backtest.slippage', 0.001)

        # 백테스트 결과
        self.trades = []
        self.equity_curve = []
        self.positions = {}

        strategy_logger.info(
            f"Backtester 초기화: 초기 자본 {initial_capital:,}원, "
            f"수수료 {self.commission*100:.3f}%, 슬리피지 {self.slippage*100:.2f}%"
        )

    def run(self, symbols, start_date, end_date):
        """
        백테스트 실행

        Args:
            symbols: 종목 리스트
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)

        Returns:
            백테스트 결과 딕셔너리
        """
        strategy_logger.info(f"백테스트 시작: {start_date} ~ {end_date}, {len(symbols)}개 종목")

        cash = self.initial_capital
        holdings = {}

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")

        current_date = start_dt
        while current_date <= end_dt:
            date_str = current_date.strftime("%Y-%m-%d")

            # 포트폴리오 가치 기록
            portfolio_value = cash + sum(
                holdings.get(sym, {}).get('value', 0) for sym in holdings
            )
            self.equity_curve.append({
                'date': date_str,
                'value': portfolio_value,
                'cash': cash,
                'holdings_value': portfolio_value - cash
            })

            # 다음 날로 이동
            current_date += timedelta(days=1)

        # 성과 분석
        results = self._analyze_performance()

        strategy_logger.info(f"백테스트 완료: 총 {len(self.trades)}개 거래")

        return results

    def _analyze_performance(self):
        """성과 분석"""
        if not self.equity_curve:
            return {}

        df = pd.DataFrame(self.equity_curve)
        final_value = df['value'].iloc[-1]
        total_return = (final_value - self.initial_capital) / self.initial_capital * 100

        # 최대 낙폭 계산
        df['peak'] = df['value'].cummax()
        df['drawdown'] = (df['value'] - df['peak']) / df['peak'] * 100
        max_dd = df['drawdown'].min()

        # 승률 계산
        winning_trades = [t for t in self.trades if t.get('pnl', 0) > 0]
        win_rate = len(winning_trades) / len(self.trades) * 100 if self.trades else 0

        results = {
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return': total_return,
            'max_drawdown': max_dd,
            'total_trades': len(self.trades),
            'winning_trades': len(winning_trades),
            'win_rate': win_rate,
            'equity_curve': df
        }

        strategy_logger.info(
            f"백테스트 결과: 수익률 {total_return:.2f}%, "
            f"최대 낙폭 {max_dd:.2f}%, 승률 {win_rate:.1f}%"
        )

        return results

    def print_results(self, results):
        """결과 출력"""
        print("\n" + "="*60)
        print("백테스트 결과")
        print("="*60)
        print(f"초기 자본:     {results['initial_capital']:>15,}원")
        print(f"최종 자산:     {results['final_value']:>15,.0f}원")
        print(f"총 수익률:     {results['total_return']:>15.2f}%")
        print(f"최대 낙폭:     {results['max_drawdown']:>15.2f}%")
        print(f"총 거래:       {results['total_trades']:>15}회")
        print(f"승률:          {results['win_rate']:>15.1f}%")
        print("="*60)
