# D:\piona_trader\modules\portfolio.py
from datetime import datetime
import json, os

class PortfolioManager:
    def __init__(self, kis=None):
        self.kis = kis or __import__("kis_wrapper").KISWrapper()
        self.positions_file = "data/positions.json"
        self.max_buys_per_stock = 3
        os.makedirs("data", exist_ok=True)
        self.stop_loss = -3.0
        self.take_profit = 7.0
        self.max_hold_days = 5

    def can_buy(self, symbol):
        positions = self._load_positions()
        pos = positions.get(symbol, {})
        buy_count = pos.get("buy_count", 0)
        if buy_count >= self.max_buys_per_stock:
            return False, f"분할매수 한도 도달 ({buy_count}/3)"
        return True, "매수 가능"

    def record_buy(self, symbol, price, quantity):
        positions = self._load_positions()
        if symbol not in positions or positions[symbol].get("status") == "CLOSED":
            positions[symbol] = {
                "symbol": symbol,
                "entry_date": datetime.now().strftime("%Y-%m-%d"),
                "entry_price": price,
                "quantity": quantity,
                "buy_count": 1,
                "status": "OPEN"
            }
        else:
            positions[symbol]["quantity"] += quantity
            positions[symbol]["buy_count"] = positions[symbol].get("buy_count", 0) + 1
            positions[symbol]["entry_date"] = datetime.now().strftime("%Y-%m-%d")
        self._save_positions(positions)

    def execute_risk_management(self, strategy_runner=None):
        sells = []
        try:
            result = self.kis.get_holdings()
            holdings = {h["symbol"]: h for h in result.get("holdings", [])}
            positions = self._load_positions()

            for sym, pos in list(positions.items()):
                if pos.get("status") == "CLOSED" or sym not in holdings:
                    continue
                h = holdings[sym]
                profit_rate = h["profit_rate"]
                hold_days = (datetime.now() - datetime.strptime(pos["entry_date"], "%Y-%m-%d")).days

                reason = None
                if profit_rate <= self.stop_loss:
                    reason = f"손절({profit_rate:+.2f}%)"
                elif profit_rate >= self.take_profit:
                    reason = f"익절({profit_rate:+.2f}%)"
                elif hold_days >= self.max_hold_days:
                    reason = f"기간만료({hold_days}일)"

                if reason:
                    resp = self.kis.place_market_sell(sym, h["quantity"])
                    if resp and resp.get("rt_cd") == "0":
                        positions[sym]["status"] = "CLOSED"
                        positions[sym]["exit_date"] = datetime.now().strftime("%Y-%m-%d")
                        self._save_positions(positions)
                        sells.append({"symbol": sym, "reason": reason})
                        print(f"   매도: {sym} | {reason}")
        except Exception as e:
            print(f"리스크 관리 오류: {e}")
        return sells

    def update_positions(self):
        try:
            result = self.kis.get_holdings()
            active = {h["symbol"] for h in result.get("holdings", [])}
            positions = self._load_positions()
            for sym in positions:
                if positions[sym].get("status") == "OPEN" and sym not in active:
                    positions[sym]["status"] = "CLOSED"
                    positions[sym]["exit_date"] = datetime.now().strftime("%Y-%m-%d")
            self._save_positions(positions)
        except: pass

    def print_portfolio_status(self, strategy_runner=None):
        try:
            result = self.kis.get_holdings()
            holdings = result.get("holdings", [])
            positions = self._load_positions()
            print(f"\n보유 종목: {len(holdings)}개 | 총자산: {result.get('total',0):,}원")
            if holdings:
                print("   종목   | 수량 | 수익률 | 분할 | 상태")
                for h in holdings:
                    sym = h["symbol"]
                    pos = positions.get(sym, {})
                    print(f"   {sym} | {h['quantity']:2d}주 | {h['profit_rate']:>+6.2f}% | {pos.get('buy_count',1)}회 | {pos.get('status','OPEN')}")
        except Exception as e:
            print(f"상태 출력 실패: {e}")

    def _load_positions(self):
        try:
            with open(self.positions_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except: return {}

    def _save_positions(self, data):
        try:
            with open(self.positions_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except: pass