"""
매매 실행 모듈
실제 주문 처리 및 체결 관리
"""
import json
import time
from datetime import datetime
from .kis_wrapper import KISWrapper

class Trader:
    def __init__(self):
        self.kis = KISWrapper()
        self.order_log_file = "data/orders.json"
        self.max_holdings = 7  # 최대 보유 종목 수 (5 → 7)
        self.position_size = 1  # 기본 매수 수량
        self.max_position_per_stock = 3  # 종목당 최대 보유 수량
    
    def _log_order(self, order_data):
        """주문 로그 저장"""
        try:
            # 기존 로그 읽기
            try:
                with open(self.order_log_file, 'r', encoding='utf-8') as f:
                    orders = json.load(f)
            except FileNotFoundError:
                orders = []
            
            # 새 주문 추가
            order_data['timestamp'] = datetime.now().isoformat()
            orders.append(order_data)
            
            # 로그 저장
            import os
            os.makedirs("data", exist_ok=True)
            with open(self.order_log_file, 'w', encoding='utf-8') as f:
                json.dump(orders, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"주문 로그 저장 오류: {e}")
    
    def get_current_holdings(self):
        """현재 보유 종목 조회 (안전한 버전)"""
        result = self.kis.get_holdings()
        
        # kis.get_holdings()는 dict를 반환: {"cash": ..., "total": ..., "holdings": [...]}
        if not result or not isinstance(result, dict):
            print("⚠️ 계좌 조회 실패 → 빈 딕셔너리 반환")
            return {}
        
        holdings_list = result.get('holdings', [])
        
        # holdings가 리스트가 아니거나 비어있으면 빈 딕셔너리 반환
        if not isinstance(holdings_list, list):
            print("⚠️ 비정상적인 holdings 타입 → 빈 딕셔너리 반환")
            return {}
        
        # 정상 처리: 리스트를 딕셔너리로 변환
        return {holding['symbol']: holding for holding in holdings_list}
    
    def can_buy_more(self):
        """추가 매수 가능 여부 확인"""
        current_holdings = self.get_current_holdings()
        return len(current_holdings) < self.max_holdings
    
    def can_buy_more_of_stock(self, symbol):
        """특정 종목의 추가 매수 가능 여부 확인"""
        current_holdings = self.get_current_holdings()
        
        if symbol not in current_holdings:
            # 새로운 종목인 경우, 전체 종목 수 제한만 확인
            return len(current_holdings) < self.max_holdings
        else:
            # 기존 종목인 경우, 종목당 최대 보유 수량 확인
            current_quantity = current_holdings[symbol]['quantity']
            return current_quantity < self.max_position_per_stock
    
    def execute_buy_orders(self, candidates):
        """매수 주문 실행 (분할매수 지원)"""
        print(f"🛒 매수 주문 실행 시작: {len(candidates)}개 후보")
        
        current_holdings = self.get_current_holdings()
        successful_orders = []
        
        for candidate in candidates:
            symbol = candidate['symbol']
            
            # 해당 종목의 추가 매수 가능 여부 체크
            if not self.can_buy_more_of_stock(symbol):
                if symbol in current_holdings:
                    current_qty = current_holdings[symbol]['quantity']
                    print(f"⏭️ {symbol}: 최대 보유량 달성 ({current_qty}/{self.max_position_per_stock}주)")
                else:
                    print(f"🚫 최대 보유 종목 수 초과 ({len(current_holdings)}/{self.max_holdings}개)")
                continue
            
            # 현재 보유량 확인 및 출력
            if symbol in current_holdings:
                current_qty = current_holdings[symbol]['quantity']
                print(f"🔄 {symbol}: 추가 매수 시도 (현재 {current_qty}주 → {current_qty + 1}주)")
            else:
                print(f"🆕 {symbol}: 신규 매수 시도 (0주 → 1주)")
            
            # 매수 주문 실행
            try:
                order_result = self.kis.place_market_buy(symbol, self.position_size)
                
                if order_result and order_result.get("rt_cd") == "0":
                    if symbol in current_holdings:
                        print(f"✅ {symbol} 추가 매수 성공!")
                    else:
                        print(f"✅ {symbol} 신규 매수 성공!")
                    
                    # 주문 로그 저장
                    order_data = {
                        'type': 'BUY',
                        'symbol': symbol,
                        'quantity': self.position_size,
                        'order_result': order_result,
                        'candidate_info': candidate,
                        'is_additional': symbol in current_holdings
                    }
                    self._log_order(order_data)
                    successful_orders.append(order_data)
                    
                else:
                    error_msg = order_result.get("msg1", "알 수 없는 오류") if order_result else "응답 없음"
                    print(f"❌ {symbol} 매수 주문 실패: {error_msg}")
                    
                    # 실패 로그도 저장
                    order_data = {
                        'type': 'BUY_FAILED',
                        'symbol': symbol,
                        'quantity': self.position_size,
                        'error': error_msg,
                        'candidate_info': candidate
                    }
                    self._log_order(order_data)
                
                # API 호출 제한 고려
                time.sleep(1)
                
            except Exception as e:
                print(f"❌ {symbol} 매수 주문 예외: {e}")
                order_data = {
                    'type': 'BUY_ERROR',
                    'symbol': symbol,
                    'quantity': self.position_size,
                    'error': str(e),
                    'candidate_info': candidate
                }
                self._log_order(order_data)
        
        print(f"✅ 매수 주문 완료: {len(successful_orders)}개 성공")
        return successful_orders
    
    def execute_sell_order(self, symbol, quantity, reason="수동 매도"):
        """개별 매도 주문 실행"""
        try:
            print(f"🛒 {symbol} 매도 시도 (수량: {quantity}, 사유: {reason})")
            
            order_result = self.kis.place_market_sell(symbol, quantity)
            
            if order_result and order_result.get("rt_cd") == "0":
                print(f"✅ {symbol} 매도 주문 성공")
                
                # 주문 로그 저장
                order_data = {
                    'type': 'SELL',
                    'symbol': symbol,
                    'quantity': quantity,
                    'reason': reason,
                    'order_result': order_result
                }
                self._log_order(order_data)
                return True
                
            else:
                error_msg = order_result.get("msg1", "알 수 없는 오류") if order_result else "응답 없음"
                print(f"❌ {symbol} 매도 주문 실패: {error_msg}")
                
                # 실패 로그 저장
                order_data = {
                    'type': 'SELL_FAILED',
                    'symbol': symbol,
                    'quantity': quantity,
                    'reason': reason,
                    'error': error_msg
                }
                self._log_order(order_data)
                return False
                
        except Exception as e:
            print(f"❌ {symbol} 매도 주문 예외: {e}")
            order_data = {
                'type': 'SELL_ERROR',
                'symbol': symbol,
                'quantity': quantity,
                'reason': reason,
                'error': str(e)
            }
            self._log_order(order_data)
            return False
    
    def get_order_history(self, days=7):
        """주문 히스토리 조회"""
        try:
            with open(self.order_log_file, 'r', encoding='utf-8') as f:
                orders = json.load(f)
            
            # 최근 N일 필터링
            from datetime import timedelta
            cutoff_date = datetime.now() - timedelta(days=days)
            
            recent_orders = []
            for order in orders:
                order_time = datetime.fromisoformat(order['timestamp'])
                if order_time >= cutoff_date:
                    recent_orders.append(order)
            
            return recent_orders
            
        except Exception as e:
            print(f"주문 히스토리 조회 오류: {e}")
            return []
    
    def set_position_size(self, size):
        """매수 수량 설정"""
        self.position_size = size
        print(f"📊 매수 수량 설정: {size}주")
    
    def set_max_holdings(self, max_count):
        """최대 보유 종목 수 설정"""
        self.max_holdings = max_count
        print(f"📊 최대 보유 종목 수 설정: {max_count}개")
    
    def get_account_summary(self):
        """계좌 요약 정보"""
        try:
            balance_data = self.kis.get_account_balance()
            holdings = self.get_current_holdings()
            
            if balance_data and "output2" in balance_data:
                output2 = balance_data["output2"][0]
                
                summary = {
                    'total_assets': float(output2.get('tot_evlu_amt', 0)),
                    'cash_balance': float(output2.get('dnca_tot_amt', 0)),
                    'stock_value': float(output2.get('scts_evlu_amt', 0)),
                    'profit_loss': float(output2.get('evlu_pfls_smtl_amt', 0)),
                    'profit_loss_rate': float(output2.get('tot_evlu_pfls_rt', 0)),
                    'holdings_count': len(holdings),
                    'holdings': holdings
                }
                
                return summary
            
        except Exception as e:
            print(f"계좌 요약 조회 오류: {e}")
        
        return None
    
    def print_account_status(self):
        """계좌 상태 출력 (분할매수 정보 포함)"""
        summary = self.get_account_summary()
        if summary:
            print("\n📊 계좌 현황")
            print(f"총 자산: {summary['total_assets']:,.0f}원")
            print(f"현금: {summary['cash_balance']:,.0f}원")
            print(f"주식: {summary['stock_value']:,.0f}원")
            print(f"손익: {summary['profit_loss']:,.0f}원 ({summary['profit_loss_rate']:.2f}%)")
            print(f"보유 종목: {summary['holdings_count']}/{self.max_holdings}개")
            
            if summary['holdings']:
                print("\n📈 보유 종목 (분할매수 현황):")
                for symbol, holding in summary['holdings'].items():
                    quantity = holding['quantity']
                    max_qty = self.max_position_per_stock
                    can_add = "🔄 추가가능" if quantity < max_qty else "🔒 만량"
                    print(f"  {symbol}: {quantity}/{max_qty}주 ({can_add}), "
                          f"수익률: {holding['profit_loss_rate']:.2f}%")
        else:
            print("❌ 계좌 정보 조회 실패")
    
    def set_max_position_per_stock(self, max_qty):
        """종목당 최대 보유 수량 설정"""
        self.max_position_per_stock = max_qty
        print(f"📊 종목당 최대 보유 수량 설정: {max_qty}주")
