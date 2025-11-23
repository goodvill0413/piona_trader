# D:\piona_trader\main.py
# 피오나트레이더 최종 실전본 — 분할매수 + 재진입 + 강제 3종목
from datetime import datetime
from modules.kis_wrapper import KISWrapper
from modules.universe import UniverseManager
from modules.strategy import StrategyRunner
from modules.trader import Trader
from modules.portfolio import PortfolioManager

print("="*80)
print("        피오나트레이더 실전 시스템 — 완전 가동 v2025.11.22")
print("        분할매수 3회 | 재진입 허용 | 강제 3종목 매수")
print("="*80)

kis = KISWrapper()
universe = UniverseManager()
strategy = StrategyRunner(kis)
trader = Trader()
portfolio = PortfolioManager(kis=kis)

def full_cycle():
    print(f"\n{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} — 풀 사이클 시작")
    print("-" * 80)

    # 1. 매도 (리스크 관리)
    try:
        portfolio.update_positions()
        sells = portfolio.execute_risk_management(strategy)
        print(f"매도 완료 → {len(sells)}개" if sells else "매도 대상 없음")
    except Exception as e:
        print(f"매도 오류: {e}")

    # 2. 강제 3종목 선택 (점수 무관)
    print("\n강제 3종목 선택 실행 (점수 상관없이 상위 3개)")
    candidates = []
    try:
        symbols = universe.get_symbols_only()
        all_scored = strategy.screen_universe(symbols, min_score=0)
        candidates = all_scored[:3]
        print(f"선택 완료 → {len(candidates)}개")
        for i, c in enumerate(candidates, 1):
            print(f"  {i}. {c['symbol']} | 점수 {c['score']:.1f} | {c['reason']}")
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
                results = trader.execute_buy_orders(to_buy)
                success = [r for r in results if r.get("success")]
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