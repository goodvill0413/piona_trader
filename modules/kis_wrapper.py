# D:\piona_trader\modules\kis_wrapper.py
# 2025-11-22 최종 실전용 — 3축 시스템 전용
import os
import json
import time
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
from .logger import api_logger

load_dotenv()

class KISWrapper:
    def __init__(self):
        # 환경 변수 검증
        self.app_key = os.getenv("KIS_APP_KEY")
        self.app_secret = os.getenv("KIS_APP_SECRET")
        self.mode = os.getenv("KIS_MODE", "PAPER").upper()
        self.account_no = os.getenv("KIS_ACCOUNT_NO")

        # 필수 환경 변수 검증
        missing_vars = []
        if not self.app_key:
            missing_vars.append("KIS_APP_KEY")
        if not self.app_secret:
            missing_vars.append("KIS_APP_SECRET")
        if not self.account_no:
            missing_vars.append("KIS_ACCOUNT_NO")

        if missing_vars:
            error_msg = f"필수 환경 변수가 누락되었습니다: {', '.join(missing_vars)}"
            api_logger.error(error_msg)
            raise ValueError(
                f"{error_msg}\n"
                f".env 파일을 확인하거나 환경 변수를 설정해주세요."
            )

        # 계좌번호 형식 검증 (XXXX-XX 또는 XXXXXXXX)
        if "-" not in self.account_no and len(self.account_no) != 8:
            error_msg = f"계좌번호 형식이 올바르지 않습니다: {self.account_no}"
            api_logger.error(error_msg)
            raise ValueError(
                f"{error_msg}\n"
                f"올바른 형식: '12345678-01' 또는 '1234567801'"
            )

        self.base_url = (
            "https://openapivts.koreainvestment.com:29443" if self.mode == "PAPER"
            else "https://openapi.koreainvestment.com:9443"
        )

        api_logger.info(f"KISWrapper 초기화 완료 - 모드: {self.mode}, URL: {self.base_url}")

        self.access_token = self._load_token()
        if not self.access_token:
            api_logger.warning("access_token 없음 → 주문 불가 (데이터 조회는 가능)")
            print("경고: access_token 없음 → 주문 불가 (데이터 조회는 가능)")

    def _load_token(self):
        try:
            with open("access_token.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                token = data.get("access_token")
                expires = data.get("expires_at", "")

                # 문자열 기반 날짜 비교를 datetime 객체 비교로 수정
                if expires:
                    try:
                        # 다양한 날짜 형식 지원
                        expires_dt = None
                        for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"]:
                            try:
                                expires_dt = datetime.strptime(expires, fmt)
                                break
                            except ValueError:
                                continue

                        if expires_dt and datetime.now() > expires_dt:
                            api_logger.info("토큰 만료됨")
                            print("토큰 만료됨")
                            return None
                    except Exception as e:
                        api_logger.error(f"토큰 만료 시간 파싱 오류: {e}")
                        print(f"토큰 만료 시간 파싱 오류: {e}")
                        return None

                api_logger.info("토큰 로드 성공")
                return token
        except FileNotFoundError:
            api_logger.warning("access_token.json 파일이 없습니다.")
            print("access_token.json 파일이 없습니다.")
            return None
        except json.JSONDecodeError as e:
            api_logger.error(f"access_token.json 파일 형식 오류: {e}")
            print("access_token.json 파일 형식이 올바르지 않습니다.")
            return None
        except Exception as e:
            api_logger.error(f"토큰 로드 오류: {e}", exc_info=True)
            print(f"토큰 로드 오류: {e}")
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
                    api_logger.error("401 토큰 오류 감지 → 주문 불가 상태")
                    print("401 토큰 오류 감지 → 주문 불가 상태")
                    self.access_token = None
                    return None
                if r.status_code == 429:
                    api_logger.warning(f"API 요청 제한 (429) - 재시도 {i+1}/{retry}")
                    time.sleep(1)
                    continue
                if r.status_code == 200:
                    api_logger.debug(f"API 요청 성공: {method} {endpoint}")
                    return r.json()
                api_logger.warning(f"API 응답 코드 {r.status_code} - 재시도 {i+1}/{retry}")
                time.sleep(0.6)
            except requests.exceptions.Timeout:
                api_logger.error(f"API 요청 타임아웃 - 재시도 {i+1}/{retry}: {endpoint}")
                if i == retry - 1:
                    print(f"요청 최종 실패 (타임아웃) {endpoint}")
                time.sleep(0.6)
            except Exception as e:
                api_logger.error(f"API 요청 오류 - 재시도 {i+1}/{retry}: {endpoint} - {e}", exc_info=(i == retry - 1))
                if i == retry - 1:
                    print(f"요청 최종 실패 {endpoint}: {e}")
                time.sleep(0.6)

        api_logger.error(f"API 요청 최종 실패: {method} {endpoint}")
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