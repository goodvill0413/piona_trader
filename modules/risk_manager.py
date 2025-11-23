"""
계좌 레벨 리스크 관리 모듈
포트폴리오 전체의 리스크를 모니터링하고 제어
"""
from datetime import datetime, timedelta
from .logger import trading_logger
from .config import get_config


class RiskManager:
    """계좌 레벨 리스크 관리"""

    def __init__(self, kis_api):
        self.kis = kis_api
        self.config = get_config()

        # 리스크 설정
        self.max_daily_loss = self.config.get('account.max_daily_loss', -5.0)
        self.max_drawdown = self.config.get('account.max_drawdown', -10.0)
        self.cash_reserve_ratio = self.config.get('account.cash_reserve_ratio', 0.1)
        self.max_position_size_ratio = self.config.get('risk.max_position_size_ratio', 0.2)

        # 리스크 추적
        self.daily_start_value = None
        self.peak_value = None

        trading_logger.info(
            f"RiskManager 초기화: 일일 손실 한도 {self.max_daily_loss}%, "
            f"최대 낙폭 {self.max_drawdown}%, 현금 보유 {self.cash_reserve_ratio*100}%"
        )

    def check_daily_loss_limit(self):
        """
        일일 손실 한도 체크

        Returns:
            (is_safe, current_loss, message)
        """
        try:
            holdings_data = self.kis.get_holdings()
            if not holdings_data:
                return True, 0.0, "계좌 정보 조회 실패"

            current_total = holdings_data.get('total', 0)

            # 첫 조회시 시작 값 설정
            if self.daily_start_value is None:
                self.daily_start_value = current_total
                trading_logger.info(f"일일 시작 자산: {current_total:,}원")

            # 일일 손실률 계산
            if self.daily_start_value > 0:
                daily_loss = ((current_total - self.daily_start_value) / self.daily_start_value) * 100
            else:
                daily_loss = 0.0

            is_safe = daily_loss >= self.max_daily_loss

            if not is_safe:
                message = f"일일 손실 한도 초과: {daily_loss:.2f}% (한도: {self.max_daily_loss}%)"
                trading_logger.error(message)
            else:
                message = f"일일 손실: {daily_loss:.2f}% (한도: {self.max_daily_loss}%)"
                trading_logger.debug(message)

            return is_safe, daily_loss, message

        except Exception as e:
            trading_logger.error(f"일일 손실 한도 체크 오류: {e}", exc_info=True)
            return True, 0.0, f"체크 오류: {e}"

    def check_drawdown_limit(self):
        """
        최대 낙폭(MDD) 체크

        Returns:
            (is_safe, current_dd, message)
        """
        try:
            holdings_data = self.kis.get_holdings()
            if not holdings_data:
                return True, 0.0, "계좌 정보 조회 실패"

            current_total = holdings_data.get('total', 0)

            # 피크 값 갱신
            if self.peak_value is None or current_total > self.peak_value:
                self.peak_value = current_total
                trading_logger.debug(f"새로운 피크 자산: {current_total:,}원")

            # 낙폭 계산
            if self.peak_value > 0:
                drawdown = ((current_total - self.peak_value) / self.peak_value) * 100
            else:
                drawdown = 0.0

            is_safe = drawdown >= self.max_drawdown

            if not is_safe:
                message = f"최대 낙폭 초과: {drawdown:.2f}% (한도: {self.max_drawdown}%)"
                trading_logger.error(message)
            else:
                message = f"현재 낙폭: {drawdown:.2f}% (한도: {self.max_drawdown}%)"
                trading_logger.debug(message)

            return is_safe, drawdown, message

        except Exception as e:
            trading_logger.error(f"낙폭 체크 오류: {e}", exc_info=True)
            return True, 0.0, f"체크 오류: {e}"

    def check_cash_reserve(self):
        """
        현금 보유 비율 체크

        Returns:
            (is_safe, cash_ratio, message)
        """
        try:
            holdings_data = self.kis.get_holdings()
            if not holdings_data:
                return True, 0.0, "계좌 정보 조회 실패"

            cash = holdings_data.get('cash', 0)
            total = holdings_data.get('total', 0)

            if total > 0:
                cash_ratio = cash / total
            else:
                cash_ratio = 1.0

            is_safe = cash_ratio >= self.cash_reserve_ratio

            if not is_safe:
                message = f"현금 보유 비율 부족: {cash_ratio*100:.1f}% (최소: {self.cash_reserve_ratio*100}%)"
                trading_logger.warning(message)
            else:
                message = f"현금 보유: {cash_ratio*100:.1f}% (최소: {self.cash_reserve_ratio*100}%)"
                trading_logger.debug(message)

            return is_safe, cash_ratio, message

        except Exception as e:
            trading_logger.error(f"현금 보유 체크 오류: {e}", exc_info=True)
            return True, 0.0, f"체크 오류: {e}"

    def calculate_position_size(self, symbol, current_price):
        """
        포지션 사이즈 계산 (리스크 기반)

        Args:
            symbol: 종목 코드
            current_price: 현재가

        Returns:
            권장 매수 수량
        """
        try:
            holdings_data = self.kis.get_holdings()
            if not holdings_data:
                return 1  # 기본값

            total_value = holdings_data.get('total', 0)
            if total_value == 0:
                return 1

            # 종목당 최대 투자 금액 계산
            max_position_value = total_value * self.max_position_size_ratio

            # 매수 가능 수량
            if current_price > 0:
                max_quantity = int(max_position_value / current_price)
            else:
                max_quantity = 1

            # 최소 1주, 최대 3주로 제한
            recommended_qty = max(1, min(3, max_quantity))

            trading_logger.info(
                f"{symbol} 포지션 사이즈 계산: 현재가 {current_price:,}원, "
                f"권장 수량 {recommended_qty}주 (최대 투자액: {max_position_value:,}원)"
            )

            return recommended_qty

        except Exception as e:
            trading_logger.error(f"포지션 사이즈 계산 오류: {e}", exc_info=True)
            return 1

    def can_trade(self):
        """
        거래 가능 여부 종합 체크

        Returns:
            (can_trade, reasons)
        """
        reasons = []
        can_trade = True

        # 일일 손실 한도
        is_safe, daily_loss, msg = self.check_daily_loss_limit()
        if not is_safe:
            can_trade = False
            reasons.append(msg)

        # 최대 낙폭
        is_safe, dd, msg = self.check_drawdown_limit()
        if not is_safe:
            can_trade = False
            reasons.append(msg)

        # 현금 보유 비율
        is_safe, cash_ratio, msg = self.check_cash_reserve()
        if not is_safe:
            reasons.append(msg)  # 경고만, 거래는 허용

        if not can_trade:
            trading_logger.warning(f"거래 차단: {'; '.join(reasons)}")
        else:
            trading_logger.info("거래 가능 상태")

        return can_trade, reasons

    def reset_daily_tracking(self):
        """일일 추적 값 초기화 (매일 시작 시 호출)"""
        self.daily_start_value = None
        trading_logger.info("일일 추적 값 초기화")

    def get_risk_summary(self):
        """
        리스크 요약 정보

        Returns:
            dict: 리스크 지표 딕셔너리
        """
        _, daily_loss, _ = self.check_daily_loss_limit()
        _, drawdown, _ = self.check_drawdown_limit()
        _, cash_ratio, _ = self.check_cash_reserve()

        return {
            'daily_loss': daily_loss,
            'drawdown': drawdown,
            'cash_ratio': cash_ratio,
            'max_daily_loss': self.max_daily_loss,
            'max_drawdown': self.max_drawdown,
            'cash_reserve_ratio': self.cash_reserve_ratio
        }
