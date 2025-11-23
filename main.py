# D:\piona_trader\main.py
# 피오나트레이더 최종 실전본 — 분할매수 + 재진입 + 점수 기반 종목 선택
from datetime import datetime
from modules.kis_wrapper import KISWrapper
from modules.universe import UniverseManager
from modules.strategy import StrategyRunner
from modules.trader import Trader
from modules.portfolio import PortfolioManager
from modules.market_utils import is_market_open
from modules.logger import main_logger
from modules.risk_manager import RiskManager
from modules.config import get_config

print("="*80)
print("        피오나트레이더 실전 시스템 — 완전 가동 v2025.11.23")
print("        분할매수 3회 | 재진입 허용 | 점수 기반 종목 선택")
print("        리스크 관리 강화 | 병렬 처리 | 구조화된 로깅")
print("="*80)

# 설정 로드
config = get_config()

# 모듈 초기화
kis = KISWrapper()
universe = UniverseManager()
strategy = StrategyRunner(kis)
trader = Trader(kis=kis)
portfolio = PortfolioManager(kis=kis)
risk_manager = RiskManager(kis)

def full_cycle():
    print(f"\n{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} — 풀 사이클 시작")
    print("-" * 80)

    # 시장 개장 확인
    is_open, reason = is_market_open()
    if not is_open:
        main_logger.warning(f"시장 폐장: {reason} - 사이클 중단")
        print(f"⚠️  시장 폐장: {reason}")
        print("사이클을 건너뜁니다.")
        return
    else:
        main_logger.info(f"시장 개장 확인: {reason}")
        print(f"✅ 시장 개장: {reason}")

    # 계좌 리스크 체크
    can_trade, risk_reasons = risk_manager.can_trade()
    if not can_trade:
        main_logger.error(f"리스크 한도 초과: {'; '.join(risk_reasons)}")
        print(f"🚨 거래 차단: {'; '.join(risk_reasons)}")
        return
    elif risk_reasons:
        main_logger.warning(f"리스크 경고: {'; '.join(risk_reasons)}")
        print(f"⚠️  리스크 경고: {'; '.join(risk_reasons)}")

    # 1. 매도 (리스크 관리)
    try:
        portfolio.update_positions()
        sells = portfolio.execute_risk_management(strategy)
        print(f"매도 완료 → {len(sells)}개" if sells else "매도 대상 없음")
    except Exception as e:
        print(f"매도 오류: {e}")

    # 2. 점수 기반 종목 선택 (최소 점수 기준 적용)
    MIN_SCORE_THRESHOLD = config.get('strategy.min_score_threshold', 60)
    MAX_STOCKS = config.get('strategy.max_stocks', 3)
    print(f"\n점수 기반 종목 선택 (최소 {MIN_SCORE_THRESHOLD}점 이상, 최대 {MAX_STOCKS}개)")
    candidates = []
    try:
        symbols = universe.get_symbols_only()
        all_scored = strategy.screen_universe(symbols, min_score=MIN_SCORE_THRESHOLD)
        candidates = all_scored[:MAX_STOCKS]
        print(f"선택 완료 → {len(candidates)}개 (기준: {MIN_SCORE_THRESHOLD}점 이상)")
        for i, c in enumerate(candidates, 1):
            print(f"  {i}. {c['symbol']} | 점수 {c['score']:.1f} | {c['reason']}")
        if len(all_scored) == 0:
            print(f"  경고: 최소 점수 {MIN_SCORE_THRESHOLD}점을 넘는 종목이 없습니다.")
    except Exception as e:
        print(f"스크리닝 실패: {e}")

    # 3. 실제 매수 (분할매수 + 재진입 허용)
    print("\n실제 시장가 매수 실행 — 최대 3회 분할 + 재진입 허용")
    try:
        if candidates and kis.access_token:
            to_buy = []
            for c in candidates:
                can, reason = portfolio.can_buy(c["symbol"])
                if can:
                    to_buy.append(c)
                else:
                    print(f"   매수 차단: {c['symbol']} | {reason}")
            
            if to_buy:
                results = trader.execute_buy_orders(to_buy, portfolio_manager=portfolio)
                success = [r for r in results if r.get("type") == "BUY"]
                for r in success:
                    portfolio.record_buy(r['symbol'], r.get('price', 0), r.get('quantity', 1))
                print(f"매수 성공 → {len(success)}건 체결")
            else:
                print("   매수 가능한 종목 없음")
        else:
            print("매수 불가 → 토큰 없음")
    except Exception as e:
        print(f"매수 오류: {e}")

    # 4. 포트폴리오 상태
    try:
        portfolio.print_portfolio_status(strategy)
    except Exception as e:
        print(f"상태 출력 실패: {e}")

    print(f"\n{datetime.now().strftime('%H:%M:%S')} — 사이클 종료")
    print("="*80)

if __name__ == "__main__":
    full_cycle()