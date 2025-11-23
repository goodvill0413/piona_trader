# D:\piona_trader\modules\strategy.py
import pandas as pd, numpy as np, time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from .logger import strategy_logger

class Real4IndicatorStrategy:
    def __init__(self, kis_api):
        self.kis = kis_api

    def analyze(self, code):
        """종목 기술적 분석 (4대 지표)"""
        try:
            df = self.kis.get_ohlcv(code, days=100)
            if len(df) < 50:
                strategy_logger.debug(f"{code}: 데이터 부족 (길이: {len(df)})")
                return {"code": code, "score": 0, "reason": "DATA<50"}

            c, h, l, v = df['close'], df['high'], df['low'], df['volume']
            cur, prev = c.iloc[-1], c.iloc[-2]
            change = round((cur / prev - 1) * 100, 2)

            score = 0
            flags = []

            # EMA10 > EMA30
            if c.ewm(span=10, adjust=False).mean().iloc[-1] > c.ewm(span=30, adjust=False).mean().iloc[-1]:
                score += 30; flags.append("EMA")

            # Donchian 20 상단 근접
            if cur >= h.rolling(20).max().iloc[-1] * 0.995:
                score += 30; flags.append("DON")

            # ATR14 변동성 확대 + 거래량 증가
            tr = pd.DataFrame({'a':h-l, 'b':(h-c.shift()).abs(), 'c':(l-c.shift()).abs()}).max(axis=1)
            atr14 = tr.rolling(14).mean().iloc[-1]
            atr_hist = tr.rolling(14).mean().iloc[-20:-1].mean()
            vol_ratio = v.iloc[-1] / v.iloc[-10:-1].mean() if v.iloc[-10:-1].mean() > 0 else 0
            if atr14 > atr_hist * 1.2 and vol_ratio >= 1.5:
                score += 20; flags.append("ATR")

            # LRL30 상승 (정규화된 기울기)
            pct_change = (c.iloc[-1] - c.iloc[-30]) / c.iloc[-30]
            if pct_change / 30 > 0.003:  # 일평균 0.3% 이상 상승
                score += 20; flags.append("LRL")

            if change >= 7.0:
                score = min(100, score + 25)
                flags.append(f"R{change:+.1f}")

            reason = "|".join(flags) if flags else "NONE"
            result = {"code": code, "score": min(100, round(score,1)), "price": int(cur), "change": change, "reason": reason}

            if result["score"] >= 60:
                strategy_logger.info(f"{code}: 점수 {result['score']} - {reason}")

            return result

        except Exception as e:
            strategy_logger.error(f"{code}: 분석 오류 - {e}")
            return {"code": code, "score": 0, "reason": "ERROR"}

class StrategyRunner:
    def __init__(self, kis_api, max_workers=10):
        """
        Args:
            kis_api: KISWrapper 인스턴스
            max_workers: 병렬 스레드 수 (기본 10개)
        """
        self.strategy = Real4IndicatorStrategy(kis_api)
        self.max_workers = max_workers
        strategy_logger.info(f"실전용 4대 지표 전략 엔진 활성화 (병렬 스레드: {max_workers}개)")
        print("실전용 4대 지표 전략 엔진 활성화")

    def _analyze_symbol(self, symbol):
        """단일 종목 분석 (병렬 처리용)"""
        try:
            time.sleep(0.05)  # API 제한 고려
            return self.strategy.analyze(symbol)
        except Exception as e:
            strategy_logger.error(f"{symbol}: 분석 실패 - {e}")
            return {"code": symbol, "score": 0, "reason": "ERROR"}

    def screen_universe(self, symbols, min_score=80, use_parallel=True):
        """
        종목 스크리닝

        Args:
            symbols: 종목 코드 리스트
            min_score: 최소 점수 기준
            use_parallel: 병렬 처리 사용 여부

        Returns:
            점수 순으로 정렬된 상위 20개 종목 리스트
        """
        total = len(symbols)
        strategy_logger.info(f"스크리닝 시작: {total}개 종목, 최소 점수: {min_score}")
        print(f"   전체 종목: {total}개 → 스캔 시작 (병렬: {use_parallel})")

        results = []

        if use_parallel:
            # 병렬 처리
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = {executor.submit(self._analyze_symbol, sym): sym for sym in symbols}

                completed = 0
                for future in as_completed(futures):
                    completed += 1
                    if completed % 20 == 0:
                        print(f"      진행: {completed}/{total} ({completed/total*100:.1f}%)")

                    try:
                        r = future.result(timeout=15)
                        if r["score"] >= min_score:
                            results.append({"symbol": r["code"], "score": r["score"], "reason": r["reason"]})
                    except Exception as e:
                        symbol = futures[future]
                        strategy_logger.error(f"{symbol}: Future 처리 오류 - {e}")
                        continue
        else:
            # 순차 처리 (기존 방식)
            for i, sym in enumerate(symbols):
                if i % 20 == 0 and i > 0:
                    print(f"      진행: {i}/{total} ({i/total*100:.1f}%)")
                try:
                    r = self.strategy.analyze(sym)
                    if r["score"] >= min_score:
                        results.append({"symbol": sym, "score": r["score"], "reason": r["reason"]})
                except Exception as e:
                    strategy_logger.error(f"{sym}: 순차 분석 오류 - {e}")
                    continue
                time.sleep(0.11)

        results.sort(key=lambda x: x["score"], reverse=True)
        top_results = results[:20]

        strategy_logger.info(f"스크리닝 완료: {len(results)}개 종목이 기준 통과, 상위 {len(top_results)}개 반환")
        print(f"   스크리닝 완료: {len(results)}개 종목 선정")

        return top_results