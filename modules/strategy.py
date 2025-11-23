# D:\piona_trader\modules\strategy.py
import pandas as pd, numpy as np, time
from datetime import datetime

class Real4IndicatorStrategy:
    def __init__(self, kis_api):
        self.kis = kis_api

    def analyze(self, code):
        try:
            df = self.kis.get_ohlcv(code, days=100)
            if len(df) < 50: return {"code": code, "score": 0, "reason": "DATA<50"}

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
            return {"code": code, "score": min(100, round(score,1)), "price": int(cur), "change": change, "reason": reason}

        except: return {"code": code, "score": 0, "reason": "ERROR"}

class StrategyRunner:
    def __init__(self, kis_api):
        self.strategy = Real4IndicatorStrategy(kis_api)
        print("실전용 4대 지표 전략 엔진 활성화")

    def screen_universe(self, symbols, min_score=80):
        results = []
        total = len(symbols)
        print(f"   전체 종목: {total}개 → 스캔 시작")

        for i, sym in enumerate(symbols):
            if i % 20 == 0 and i > 0:
                print(f"      진행: {i}/{total} ({i/total*100:.1f}%)")
            try:
                r = self.strategy.analyze(sym)
                if r["score"] >= min_score:
                    results.append({"symbol": sym, "score": r["score"], "reason": r["reason"]})
            except: continue
            time.sleep(0.11)

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:20]