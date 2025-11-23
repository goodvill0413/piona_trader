# D:\piona_trader\modules\kis_wrapper.py
# 2025-11-22 최종 실전용 — 3축 시스템 전용
import os
import json
import time
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class KISWrapper:
    def __init__(self):
        self.app_key = os.getenv("KIS_APP_KEY")
        self.app_secret = os.getenv("KIS_APP_SECRET")
        self.mode = os.getenv("KIS_MODE", "PAPER").upper()
        self.account_no = os.getenv("KIS_ACCOUNT_NO")

        self.base_url = (
            "https://openapivts.koreainvestment.com:29443" if self.mode == "PAPER"
            else "https://openapi.koreainvestment.com:9443"
        )

        self.access_token = self._load_token()
        if not self.access_token:
            print("경고: access_token 없음 → 주문 불가 (데이터 조회는 가능)")

    def _load_token(self):
        try:
            with open("access_token.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                token = data.get("access_token")
                expires = data.get("expires_at", "")
                if expires and datetime.now().strftime("%Y-%m-%d %H:%M:%S") > expires:
                    print("토큰 만료됨")
                    return None
                return token
        except:
            return None

    def _request(self, method, endpoint, headers=None, params=None, json=None, retry=3):
        url = self.base_url + endpoint          # 오타 완전 제거
        hd = {
            "appkey": self.app_key,
            "appsecret": self.app_secret,
            "tr_id": headers.get("tr_id", "FHKST03010100") if headers else "FHKST03010100",
            "content-type": "application/json; charset=utf-8"
        }
        if self.access_token:
            hd["authorization"] = f"Bearer {self.access_token}"
        if headers:
            hd.update(headers)

        for i in range(retry):
            try:
                r = requests.request(method, url, headers=hd, params=params, json=json, timeout=12)
                if r.status_code == 401:
                    print("401 토큰 오류 감지 → 주문 불가 상태")
                    self.access_token = None
                    return None
                if r.status_code == 429:
                    time.sleep(1)
                    continue
                if r.status_code == 200:
                    return r.json()
                time.sleep(0.6)
            except Exception as e:
                if i == retry - 1:
                    print(f"요청 최종 실패 {endpoint}: {e}")
                time.sleep(0.6)
        return None

    # ────────────────────── 실제 일봉 OHLCV (완전 복구) ──────────────────────
    def get_ohlcv(self, symbol, days=100):
        end_date = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
        params = {
            "fid_cond_mrkt_div_code": "J",
            "fid_input_iscd": symbol.zfill(6),
            "fid_input_date_1": "00000000",
            "fid_input_date_2": end_date,
            "fid_period_div_code": "D",
            "fid_org_adj_prc": "1"
        }
        data = self._request("GET", "/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice",
                             {"tr_id": "FHKST03010100"}, params)
        if not data or data.get("rt_cd") != "0" or not data.get("output2"):
            return pd.DataFrame()

        df = pd.DataFrame(data["output2"])
        df = df[['stck_bsop_date','stck_oprc','stck_hgpr','stck_lwpr','stck_clpr','acml_vol']]
        df.columns = ['date','open','high','low','close','volume']
        df['date'] = pd.to_datetime(df['date'])
        df[['open','high','low','close','volume']] = df[['open','high','low','close','volume']].astype(float)
        return df.sort_values('date').tail(days).reset_index(drop=True)

    # ────────────────────── 현재가 ──────────────────────
    def get_price(self, symbol):
        data = self._request("GET", "/uapi/domestic-stock/v1/quotations/inquire-price",
                            {"tr_id": "FHKST01010100"},
                            {"fid_cond_mrkt_div_code": "J", "fid_input_iscd": symbol.zfill(6)})
        return data["output"] if data and data.get("rt_cd") == "0" else None

    # ────────────────────── 계좌 잔고 및 보유종목 ──────────────────────
    def get_holdings(self):
        tr_id = "VTTC8434R" if self.mode == "PAPER" else "TTTC8434R"
        params = {
            "CANO": self.account_no.split("-")[0],
            "ACNT_PRDT_CD": self.account_no.split("-")[1],
            "INQR_DVSN": "02", "UNPR_DVSN": "01",
            "FNCG_AMT_AUTO_RDPT_YN": "N", "PRCS_DVSN": "01"
        }
        data = self._request("GET", "/uapi/domestic-stock/v1/trading/inquire-balance", {"tr_id": tr_id}, params)
        if not data or data.get("rt_cd") != "0":
            return {"holdings": [], "cash": 0, "total": 0}

        holdings = []
        for h in (data.get("output1") or []):
            qty = int(h.get("hldg_qty", "0") or 0)
            if qty > 0:
                holdings.append({
                    "symbol": h["pdno"],
                    "name": h.get("prdt_name", ""),
                    "quantity": qty,
                    "avg_price": float(h.get("pchs_avg_pric", "0") or 0),
                    "current_price": float(h.get("prpr", "0") or 0),
                    "profit_rate": float(h.get("evlu_pfls_rt", "0") or 0)
                })
        cash = int(data.get("output2", [{}])[0].get("dnca_tot_amt", "0") or 0)
        total = int(data.get("output2", [{}])[0].get("tot_evlu_amt", "0") or 0)
        return {"holdings": holdings, "cash": cash, "total": total}

    # ────────────────────── 시장가 매수 ──────────────────────
    def place_market_buy(self, symbol, qty=1):
        if not self.access_token:
            print(f"{symbol} 매수 불가 → 토큰 없음")
            return None
        tr_id = "VTTC0802U" if self.mode == "PAPER" else "TTTC0802U"
        return self._request("POST", "/uapi/domestic-stock/v1/trading/order-cash", {"tr_id": tr_id}, json={
            "CANO": self.account_no.split("-")[0],
            "ACNT_PRDT_CD": self.account_no.split("-")[1],
            "PDNO": symbol.zfill(6),
            "ORD_DVSN": "01",
            "ORD_QTY": str(qty),
            "ORD_UNPR": "0"
        })

    # ────────────────────── 시장가 매도 ──────────────────────
    def place_market_sell(self, symbol, qty):
        if not self.access_token:
            print(f"{symbol} 매도 불가 → 토큰 없음")
            return None
        tr_id = "VTTC0801U" if self.mode == "PAPER" else "TTTC0801U"
        return self._request("POST", "/uapi/domestic-stock/v1/trading/order-cash", {"tr_id": tr_id}, json={
            "CANO": self.account_no.split("-")[0],
            "ACNT_PRDT_CD": self.account_no.split("-")[1],
            "PDNO": symbol.zfill(6),
            "ORD_DVSN": "01",
            "ORD_QTY": str(qty),
            "ORD_UNPR": "0"
        })