"""
종목 유니버스 관리 모듈 (하드코딩 버전)
코스피 100개 + 코스닥 100개 = 총 200개 주요 종목
"""
import json
from datetime import datetime

class UniverseManager:
    def __init__(self):
        self.universe_file = "data/universe.json"
        print("✅ 유니버스 매니저 초기화 (하드코딩 200개 종목)")
    
    def get_universe(self):
        """하드코딩된 코스피 100개 + 코스닥 100개 종목 반환"""
        
        # 코스피 100개 주요 종목
        kospi_stocks = [
            {"symbol": "005930", "name": "삼성전자", "market_cap": 500000000, "market": "KOSPI"},
            {"symbol": "000660", "name": "SK하이닉스", "market_cap": 400000000, "market": "KOSPI"},
            {"symbol": "207940", "name": "삼성바이오로직스", "market_cap": 350000000, "market": "KOSPI"},
            {"symbol": "005380", "name": "현대차", "market_cap": 300000000, "market": "KOSPI"},
            {"symbol": "006400", "name": "삼성SDI", "market_cap": 250000000, "market": "KOSPI"},
            {"symbol": "051910", "name": "LG화학", "market_cap": 240000000, "market": "KOSPI"},
            {"symbol": "000270", "name": "기아", "market_cap": 230000000, "market": "KOSPI"},
            {"symbol": "105560", "name": "KB금융", "market_cap": 220000000, "market": "KOSPI"},
            {"symbol": "055550", "name": "신한지주", "market_cap": 210000000, "market": "KOSPI"},
            {"symbol": "033780", "name": "KT&G", "market_cap": 200000000, "market": "KOSPI"},
            {"symbol": "003670", "name": "포스코홀딩스", "market_cap": 190000000, "market": "KOSPI"},
            {"symbol": "096770", "name": "SK이노베이션", "market_cap": 180000000, "market": "KOSPI"},
            {"symbol": "000810", "name": "삼성화재", "market_cap": 170000000, "market": "KOSPI"},
            {"symbol": "034730", "name": "SK", "market_cap": 160000000, "market": "KOSPI"},
            {"symbol": "003550", "name": "LG", "market_cap": 150000000, "market": "KOSPI"},
            {"symbol": "017670", "name": "SK텔레콤", "market_cap": 140000000, "market": "KOSPI"},
            {"symbol": "034020", "name": "두산에너빌리티", "market_cap": 130000000, "market": "KOSPI"},
            {"symbol": "018260", "name": "삼성에스디에스", "market_cap": 125000000, "market": "KOSPI"},
            {"symbol": "009540", "name": "HD한국조선해양", "market_cap": 120000000, "market": "KOSPI"},
            {"symbol": "015760", "name": "한국전력", "market_cap": 115000000, "market": "KOSPI"},
            {"symbol": "028260", "name": "삼성물산", "market_cap": 110000000, "market": "KOSPI"},
            {"symbol": "090430", "name": "아모레퍼시픽", "market_cap": 105000000, "market": "KOSPI"},
            {"symbol": "086790", "name": "하나금융지주", "market_cap": 100000000, "market": "KOSPI"},
            {"symbol": "011200", "name": "HMM", "market_cap": 95000000, "market": "KOSPI"},
            {"symbol": "012330", "name": "현대모비스", "market_cap": 90000000, "market": "KOSPI"},
            {"symbol": "010130", "name": "고려아연", "market_cap": 85000000, "market": "KOSPI"},
            {"symbol": "066570", "name": "LG전자", "market_cap": 80000000, "market": "KOSPI"},
            {"symbol": "032830", "name": "삼성생명", "market_cap": 75000000, "market": "KOSPI"},
            {"symbol": "068270", "name": "셀트리온", "market_cap": 70000000, "market": "KOSPI"},
            {"symbol": "000720", "name": "현대건설", "market_cap": 65000000, "market": "KOSPI"},
            {"symbol": "047050", "name": "포스코인터내셔널", "market_cap": 60000000, "market": "KOSPI"},
            {"symbol": "161390", "name": "한국타이어앤테크놀로지", "market_cap": 58000000, "market": "KOSPI"},
            {"symbol": "024110", "name": "기업은행", "market_cap": 56000000, "market": "KOSPI"},
            {"symbol": "000880", "name": "한화", "market_cap": 54000000, "market": "KOSPI"},
            {"symbol": "071050", "name": "한국금융지주", "market_cap": 52000000, "market": "KOSPI"},
            {"symbol": "016360", "name": "삼성증권", "market_cap": 50000000, "market": "KOSPI"},
            {"symbol": "011070", "name": "LG이노텍", "market_cap": 48000000, "market": "KOSPI"},
            {"symbol": "032640", "name": "LG유플러스", "market_cap": 46000000, "market": "KOSPI"},
            {"symbol": "030200", "name": "KT", "market_cap": 44000000, "market": "KOSPI"},
            {"symbol": "005830", "name": "DB손해보험", "market_cap": 42000000, "market": "KOSPI"},
            {"symbol": "004020", "name": "현대제철", "market_cap": 40000000, "market": "KOSPI"},
            {"symbol": "009830", "name": "한화솔루션", "market_cap": 38000000, "market": "KOSPI"},
            {"symbol": "000120", "name": "CJ대한통운", "market_cap": 36000000, "market": "KOSPI"},
            {"symbol": "029780", "name": "삼성카드", "market_cap": 34000000, "market": "KOSPI"},
            {"symbol": "180640", "name": "한진칼", "market_cap": 32000000, "market": "KOSPI"},
            {"symbol": "003490", "name": "대한항공", "market_cap": 30000000, "market": "KOSPI"},
            {"symbol": "010950", "name": "S-Oil", "market_cap": 28000000, "market": "KOSPI"},
            {"symbol": "004990", "name": "롯데지주", "market_cap": 26000000, "market": "KOSPI"},
            {"symbol": "011780", "name": "금호석유", "market_cap": 24000000, "market": "KOSPI"},
            {"symbol": "138040", "name": "메리츠금융지주", "market_cap": 22000000, "market": "KOSPI"},
            {"symbol": "078930", "name": "GS", "market_cap": 20000000, "market": "KOSPI"},
            {"symbol": "005940", "name": "NH투자증권", "market_cap": 19000000, "market": "KOSPI"},
            {"symbol": "001570", "name": "금양", "market_cap": 18000000, "market": "KOSPI"},
            {"symbol": "008770", "name": "호텔신라", "market_cap": 17000000, "market": "KOSPI"},
            {"symbol": "139480", "name": "이마트", "market_cap": 16000000, "market": "KOSPI"},
            {"symbol": "004170", "name": "신세계", "market_cap": 15000000, "market": "KOSPI"},
            {"symbol": "001040", "name": "CJ", "market_cap": 14000000, "market": "KOSPI"},
            {"symbol": "011790", "name": "SKC", "market_cap": 13000000, "market": "KOSPI"},
            {"symbol": "002790", "name": "아모레G", "market_cap": 12000000, "market": "KOSPI"},
            {"symbol": "036570", "name": "엔씨소프트", "market_cap": 11000000, "market": "KOSPI"},
            {"symbol": "006360", "name": "GS건설", "market_cap": 10000000, "market": "KOSPI"},
            {"symbol": "000100", "name": "유한양행", "market_cap": 9500000, "market": "KOSPI"},
            {"symbol": "012450", "name": "한화에어로스페이스", "market_cap": 9000000, "market": "KOSPI"},
            {"symbol": "097950", "name": "CJ제일제당", "market_cap": 8500000, "market": "KOSPI"},
            {"symbol": "282330", "name": "BGF리테일", "market_cap": 8000000, "market": "KOSPI"},
            {"symbol": "021240", "name": "코웨이", "market_cap": 7500000, "market": "KOSPI"},
            {"symbol": "001450", "name": "현대해상", "market_cap": 7000000, "market": "KOSPI"},
            {"symbol": "000670", "name": "영풍", "market_cap": 6800000, "market": "KOSPI"},
            {"symbol": "006800", "name": "미래에셋증권", "market_cap": 6600000, "market": "KOSPI"},
            {"symbol": "018880", "name": "한온시스템", "market_cap": 6400000, "market": "KOSPI"},
            {"symbol": "035250", "name": "강원랜드", "market_cap": 6200000, "market": "KOSPI"},
            {"symbol": "047810", "name": "한국항공우주", "market_cap": 6000000, "market": "KOSPI"},
            {"symbol": "005490", "name": "POSCO홀딩스", "market_cap": 5800000, "market": "KOSPI"},
            {"symbol": "004000", "name": "롯데정밀화학", "market_cap": 5600000, "market": "KOSPI"},
            {"symbol": "023530", "name": "롯데쇼핑", "market_cap": 5400000, "market": "KOSPI"},
            {"symbol": "010620", "name": "현대미포조선", "market_cap": 5200000, "market": "KOSPI"},
            {"symbol": "051600", "name": "한전KPS", "market_cap": 5000000, "market": "KOSPI"},
            {"symbol": "267250", "name": "HD현대", "market_cap": 4800000, "market": "KOSPI"},
            {"symbol": "000150", "name": "두산", "market_cap": 4600000, "market": "KOSPI"},
            {"symbol": "450080", "name": "에코프로머티", "market_cap": 4400000, "market": "KOSPI"},
            {"symbol": "003230", "name": "삼양식품", "market_cap": 4200000, "market": "KOSPI"},
            {"symbol": "014680", "name": "한솔케미칼", "market_cap": 4000000, "market": "KOSPI"},
            {"symbol": "001740", "name": "SK네트웍스", "market_cap": 3800000, "market": "KOSPI"},
            {"symbol": "000240", "name": "한국앤컴퍼니", "market_cap": 3600000, "market": "KOSPI"},
            {"symbol": "005850", "name": "에스엘", "market_cap": 3400000, "market": "KOSPI"},
            {"symbol": "002350", "name": "넥센타이어", "market_cap": 3200000, "market": "KOSPI"},
            {"symbol": "012750", "name": "에스원", "market_cap": 3000000, "market": "KOSPI"},
            {"symbol": "005180", "name": "빙그레", "market_cap": 2800000, "market": "KOSPI"},
            {"symbol": "000080", "name": "하이트진로", "market_cap": 2600000, "market": "KOSPI"},
            {"symbol": "005090", "name": "SGC에너지", "market_cap": 2400000, "market": "KOSPI"},
            {"symbol": "001680", "name": "대상", "market_cap": 2200000, "market": "KOSPI"},
            {"symbol": "007070", "name": "GS리테일", "market_cap": 2000000, "market": "KOSPI"},
            {"symbol": "004800", "name": "효성", "market_cap": 1800000, "market": "KOSPI"},
            {"symbol": "003000", "name": "부광약품", "market_cap": 1600000, "market": "KOSPI"},
            {"symbol": "000500", "name": "가온전선", "market_cap": 1400000, "market": "KOSPI"},
            {"symbol": "008930", "name": "한미사이언스", "market_cap": 1200000, "market": "KOSPI"},
            {"symbol": "002380", "name": "KCC", "market_cap": 1000000, "market": "KOSPI"},
            {"symbol": "001120", "name": "LX인터내셔널", "market_cap": 900000, "market": "KOSPI"},
            {"symbol": "026960", "name": "동서", "market_cap": 800000, "market": "KOSPI"},
            {"symbol": "000990", "name": "DB하이텍", "market_cap": 700000, "market": "KOSPI"},
            {"symbol": "009150", "name": "삼성전기", "market_cap": 600000, "market": "KOSPI"},
            {"symbol": "004430", "name": "송원산업", "market_cap": 500000, "market": "KOSPI"},
            {"symbol": "000640", "name": "동아쏘시오홀딩스", "market_cap": 400000, "market": "KOSPI"},
            {"symbol": "003580", "name": "HLB글로벌", "market_cap": 300000, "market": "KOSPI"},
            {"symbol": "002600", "name": "조비", "market_cap": 200000, "market": "KOSPI"},
            {"symbol": "001430", "name": "세아베스틸지주", "market_cap": 100000, "market": "KOSPI"}
        ]
        
        # 코스닥 100개 주요 종목
        kosdaq_stocks = [
            {"symbol": "035420", "name": "NAVER", "market_cap": 280000000, "market": "KOSDAQ"},
            {"symbol": "035720", "name": "카카오", "market_cap": 260000000, "market": "KOSDAQ"},
            {"symbol": "128940", "name": "한미약품", "market_cap": 240000000, "market": "KOSDAQ"},
            {"symbol": "272210", "name": "한화시스템", "market_cap": 220000000, "market": "KOSDAQ"},
            {"symbol": "251270", "name": "넷마블", "market_cap": 200000000, "market": "KOSDAQ"},
            {"symbol": "091990", "name": "셀트리온헬스케어", "market_cap": 180000000, "market": "KOSDAQ"},
            {"symbol": "196170", "name": "알테오젠", "market_cap": 160000000, "market": "KOSDAQ"},
            {"symbol": "039490", "name": "키움증권", "market_cap": 140000000, "market": "KOSDAQ"},
            {"symbol": "263750", "name": "펄어비스", "market_cap": 120000000, "market": "KOSDAQ"},
            {"symbol": "112040", "name": "위메이드", "market_cap": 100000000, "market": "KOSDAQ"},
            {"symbol": "357780", "name": "솔브레인", "market_cap": 95000000, "market": "KOSDAQ"},
            {"symbol": "068760", "name": "셀트리온제약", "market_cap": 90000000, "market": "KOSDAQ"},
            {"symbol": "078600", "name": "대주전자재료", "market_cap": 85000000, "market": "KOSDAQ"},
            {"symbol": "058470", "name": "리노공업", "market_cap": 80000000, "market": "KOSDAQ"},
            {"symbol": "141080", "name": "레고켐바이오", "market_cap": 75000000, "market": "KOSDAQ"},
            {"symbol": "214150", "name": "클래시스", "market_cap": 70000000, "market": "KOSDAQ"},
            {"symbol": "095660", "name": "네오위즈", "market_cap": 65000000, "market": "KOSDAQ"},
            {"symbol": "293490", "name": "카카오게임즈", "market_cap": 60000000, "market": "KOSDAQ"},
            {"symbol": "240810", "name": "원익IPS", "market_cap": 55000000, "market": "KOSDAQ"},
            {"symbol": "067310", "name": "하나마이크론", "market_cap": 50000000, "market": "KOSDAQ"},
            {"symbol": "322510", "name": "제이엘케이", "market_cap": 48000000, "market": "KOSDAQ"},
            {"symbol": "145020", "name": "휴젤", "market_cap": 46000000, "market": "KOSDAQ"},
            {"symbol": "043150", "name": "바텍", "market_cap": 44000000, "market": "KOSDAQ"},
            {"symbol": "066970", "name": "엘앤에프", "market_cap": 42000000, "market": "KOSDAQ"},
            {"symbol": "131970", "name": "두산테스나", "market_cap": 40000000, "market": "KOSDAQ"},
            {"symbol": "035900", "name": "JYP Ent.", "market_cap": 38000000, "market": "KOSDAQ"},
            {"symbol": "047770", "name": "이브자리", "market_cap": 36000000, "market": "KOSDAQ"},
            {"symbol": "214320", "name": "이노션", "market_cap": 34000000, "market": "KOSDAQ"},
            {"symbol": "096530", "name": "씨젠", "market_cap": 32000000, "market": "KOSDAQ"},
            {"symbol": "214370", "name": "케어젠", "market_cap": 30000000, "market": "KOSDAQ"},
            {"symbol": "189300", "name": "인텔리안테크", "market_cap": 28000000, "market": "KOSDAQ"},
            {"symbol": "086900", "name": "메디톡스", "market_cap": 26000000, "market": "KOSDAQ"},
            {"symbol": "039030", "name": "이오테크닉스", "market_cap": 24000000, "market": "KOSDAQ"},
            {"symbol": "052690", "name": "한전기술", "market_cap": 22000000, "market": "KOSDAQ"},
            {"symbol": "277810", "name": "레인보우로보틱스", "market_cap": 20000000, "market": "KOSDAQ"},
            {"symbol": "123690", "name": "한국유니온제약", "market_cap": 19000000, "market": "KOSDAQ"},
            {"symbol": "183300", "name": "코미코", "market_cap": 18000000, "market": "KOSDAQ"},
            {"symbol": "137400", "name": "피엔티", "market_cap": 17000000, "market": "KOSDAQ"},
            {"symbol": "079550", "name": "LIG넥스원", "market_cap": 16000000, "market": "KOSDAQ"},
            {"symbol": "041510", "name": "에스엠", "market_cap": 15000000, "market": "KOSDAQ"},
            {"symbol": "064260", "name": "다날", "market_cap": 14000000, "market": "KOSDAQ"},
            {"symbol": "060280", "name": "큐렉소", "market_cap": 13000000, "market": "KOSDAQ"},
            {"symbol": "215600", "name": "신라젠", "market_cap": 12000000, "market": "KOSDAQ"},
            {"symbol": "230240", "name": "에치에프알", "market_cap": 11000000, "market": "KOSDAQ"},
            {"symbol": "037560", "name": "LG헬로비전", "market_cap": 10000000, "market": "KOSDAQ"},
            {"symbol": "200670", "name": "휴메딕스", "market_cap": 9500000, "market": "KOSDAQ"},
            {"symbol": "194480", "name": "데브시스터즈", "market_cap": 9000000, "market": "KOSDAQ"},
            {"symbol": "208850", "name": "이비테크", "market_cap": 8500000, "market": "KOSDAQ"},
            {"symbol": "200130", "name": "콜마비앤에이치", "market_cap": 8000000, "market": "KOSDAQ"},
            {"symbol": "166090", "name": "하나머티리얼즈", "market_cap": 7500000, "market": "KOSDAQ"},
            {"symbol": "114120", "name": "갤럭시아에스엠", "market_cap": 7000000, "market": "KOSDAQ"},
            {"symbol": "224110", "name": "에이텍모빌리티", "market_cap": 6800000, "market": "KOSDAQ"},
            {"symbol": "093230", "name": "이룸테크", "market_cap": 6600000, "market": "KOSDAQ"},
            {"symbol": "119860", "name": "커넥트웨이브", "market_cap": 6400000, "market": "KOSDAQ"},
            {"symbol": "298690", "name": "플레이위드", "market_cap": 6200000, "market": "KOSDAQ"},
            {"symbol": "228760", "name": "지노믹트리", "market_cap": 6000000, "market": "KOSDAQ"},
            {"symbol": "101330", "name": "모베이스", "market_cap": 5800000, "market": "KOSDAQ"},
            {"symbol": "089970", "name": "에이피티씨", "market_cap": 5600000, "market": "KOSDAQ"},
            {"symbol": "178320", "name": "서진시스템", "market_cap": 5400000, "market": "KOSDAQ"},
            {"symbol": "089030", "name": "테크윙", "market_cap": 5200000, "market": "KOSDAQ"},
            {"symbol": "099220", "name": "SDN", "market_cap": 5000000, "market": "KOSDAQ"},
            {"symbol": "101160", "name": "우진", "market_cap": 4800000, "market": "KOSDAQ"},
            {"symbol": "067160", "name": "아프리카TV", "market_cap": 4600000, "market": "KOSDAQ"},
            {"symbol": "204320", "name": "만도", "market_cap": 4200000, "market": "KOSDAQ"},
            {"symbol": "008560", "name": "메리츠증권", "market_cap": 4000000, "market": "KOSDAQ"},
            {"symbol": "053800", "name": "안랩", "market_cap": 3800000, "market": "KOSDAQ"},
            {"symbol": "108860", "name": "셀바스AI", "market_cap": 3600000, "market": "KOSDAQ"},
            {"symbol": "068330", "name": "일신바이오", "market_cap": 3400000, "market": "KOSDAQ"},
            {"symbol": "140860", "name": "파크시스템스", "market_cap": 3200000, "market": "KOSDAQ"},
            {"symbol": "033290", "name": "코웰패션", "market_cap": 3000000, "market": "KOSDAQ"},
            {"symbol": "060250", "name": "NHN KCP", "market_cap": 2800000, "market": "KOSDAQ"},
            {"symbol": "064800", "name": "젬백스링크", "market_cap": 2600000, "market": "KOSDAQ"},
            {"symbol": "094170", "name": "동운아나텍", "market_cap": 2400000, "market": "KOSDAQ"},
            {"symbol": "226400", "name": "오스테오닉", "market_cap": 2200000, "market": "KOSDAQ"},
            {"symbol": "229640", "name": "LS전선아시아", "market_cap": 2000000, "market": "KOSDAQ"},
            {"symbol": "054040", "name": "한국컴퓨터", "market_cap": 1800000, "market": "KOSDAQ"},
            {"symbol": "082270", "name": "젬백스", "market_cap": 1600000, "market": "KOSDAQ"},
            {"symbol": "078340", "name": "컴투스", "market_cap": 1400000, "market": "KOSDAQ"},
            {"symbol": "036830", "name": "솔브레인홀딩스", "market_cap": 1200000, "market": "KOSDAQ"},
            {"symbol": "064550", "name": "바이오니아", "market_cap": 1000000, "market": "KOSDAQ"},
            {"symbol": "067630", "name": "HLB생명과학", "market_cap": 900000, "market": "KOSDAQ"},
            {"symbol": "053610", "name": "프로텍", "market_cap": 800000, "market": "KOSDAQ"},
            {"symbol": "040350", "name": "크레온", "market_cap": 700000, "market": "KOSDAQ"},
            {"symbol": "058650", "name": "세아홀딩스", "market_cap": 600000, "market": "KOSDAQ"},
            {"symbol": "052020", "name": "에스티큐브", "market_cap": 500000, "market": "KOSDAQ"},
            {"symbol": "036540", "name": "SFA반도체", "market_cap": 450000, "market": "KOSDAQ"},
            {"symbol": "049950", "name": "미래컴퍼니", "market_cap": 400000, "market": "KOSDAQ"},
            {"symbol": "038540", "name": "상상인", "market_cap": 350000, "market": "KOSDAQ"},
            {"symbol": "123890", "name": "한국자산신탁", "market_cap": 300000, "market": "KOSDAQ"},
            {"symbol": "033500", "name": "동성화인텍", "market_cap": 280000, "market": "KOSDAQ"},
            {"symbol": "215000", "name": "골프존", "market_cap": 260000, "market": "KOSDAQ"},
            {"symbol": "036640", "name": "한국유전자", "market_cap": 240000, "market": "KOSDAQ"},
            {"symbol": "045970", "name": "코아시아", "market_cap": 220000, "market": "KOSDAQ"},
            {"symbol": "317530", "name": "캐리소프트", "market_cap": 200000, "market": "KOSDAQ"},
            {"symbol": "214430", "name": "아이쿠", "market_cap": 180000, "market": "KOSDAQ"},
            {"symbol": "065350", "name": "신성델타테크", "market_cap": 160000, "market": "KOSDAQ"},
            {"symbol": "045340", "name": "디와이", "market_cap": 140000, "market": "KOSDAQ"},
            {"symbol": "031330", "name": "에스에이엠티", "market_cap": 120000, "market": "KOSDAQ"},
            {"symbol": "043590", "name": "케이엔제이", "market_cap": 100000, "market": "KOSDAQ"},
            {"symbol": "036200", "name": "유니셈", "market_cap": 90000, "market": "KOSDAQ"},
            {"symbol": "053270", "name": "구영테크", "market_cap": 80000, "market": "KOSDAQ"},
            {"symbol": "101140", "name": "인바이오젠", "market_cap": 70000, "market": "KOSDAQ"},
            {"symbol": "950140", "name": "잉글우드랩", "market_cap": 60000, "market": "KOSDAQ"},
            {"symbol": "068290", "name": "삼화네트웍스", "market_cap": 50000, "market": "KOSDAQ"},
            {"symbol": "064480", "name": "LX세미콘", "market_cap": 40000, "market": "KOSDAQ"},
            {"symbol": "083450", "name": "GST", "market_cap": 30000, "market": "KOSDAQ"}
        ]
        
        # 전체 200개 종목 결합
        all_stocks = kospi_stocks + kosdaq_stocks
        
        print(f"📚 하드코딩 유니버스 로드: 코스피 {len(kospi_stocks)}개 + 코스닥 {len(kosdaq_stocks)}개 = 총 {len(all_stocks)}개 종목")
        
        # 시가총액 기준 정렬 (큰 순서)
        all_stocks.sort(key=lambda x: x['market_cap'], reverse=True)
        
        return all_stocks
    
    def get_symbols_only(self):
        """종목코드만 리스트로 반환"""
        universe = self.get_universe()
        symbols = [stock['symbol'] for stock in universe]
        print(f"🎯 반환할 종목코드: {len(symbols)}개")
        return symbols
    
    def is_update_needed(self):
        """하드코딩 버전에서는 업데이트 불필요"""
        return False
    
    def update_universe(self):
        """하드코딩 버전에서는 업데이트 불필요"""
        print("📋 하드코딩 유니버스는 업데이트가 필요 없습니다.")
        return self.get_universe()
    
    def force_update(self):
        """하드코딩 버전에서는 강제 업데이트 불필요"""
        return self.get_universe()