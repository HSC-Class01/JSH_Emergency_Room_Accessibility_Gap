"""공공데이터포털 API로 시·도별 응급의료 데이터를 모아 data.json을 만듭니다.

사용법
  1) 공공데이터포털에서 아래 서비스를 활용신청하고 인증키(일반 인증키, Decoding)를 받습니다.
     - 국립중앙의료원_전국 응급의료기관 정보 조회 서비스 (data.go.kr/data/15000563)
  2) 보건복지부_구급차 현황_시도별 CSV(data.go.kr/data/15065413)를 내려받아 ambulance.csv로 저장합니다.
     (연도별 행, 운영주체별 열 구조이며 가장 최근 연도의 모든 열을 합쳐 시도별 구급차 수로 씁니다.)
  3) population.csv(시도,인구)를 두면 그 값을 쓰고, 없으면 아래 PLACEHOLDER_POP(대략값)을 씁니다.
     제출용이라면 행정안전부 주민등록 인구통계의 실제 값으로 바꾸세요.
  4) 실행:  DATA_GO_KR_KEY=발급받은키 python fetch_data.py
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import date

KEY = os.environ.get("DATA_GO_KR_KEY")
BASE = "http://apis.data.go.kr/B552657/ErmctInfoInqireService"

SIDO = {  # 표시 이름: API용 시도명
    "서울": "서울특별시", "부산": "부산광역시", "대구": "대구광역시", "인천": "인천광역시",
    "광주": "광주광역시", "대전": "대전광역시", "울산": "울산광역시", "세종": "세종특별자치시",
    "경기": "경기도", "강원": "강원특별자치도", "충북": "충청북도", "충남": "충청남도",
    "전북": "전북특별자치도", "전남": "전라남도", "경북": "경상북도", "경남": "경상남도",
    "제주": "제주특별자치도",
}
PLACEHOLDER_POP = {  # 대략값: 실제 통계로 교체 필요
    "서울": 9300000, "부산": 3300000, "대구": 2400000, "인천": 3000000, "광주": 1400000,
    "대전": 1400000, "울산": 1100000, "세종": 390000, "경기": 13700000, "강원": 1500000,
    "충북": 1600000, "충남": 2100000, "전북": 1700000, "전남": 1800000, "경북": 2600000,
    "경남": 3300000, "제주": 670000,
}

def call(op, **params):
    q = urllib.parse.urlencode({"serviceKey": KEY, "pageNo": 1, "numOfRows": 1000, **params},
                               safe="%")  # 키가 이미 인코딩된 경우를 위해 % 유지
    with urllib.request.urlopen(f"{BASE}/{op}?{q}", timeout=30) as r:
        return ET.fromstring(r.read())

def er_count_and_beds(api_name):
    root = call("getEgytListInfoInqire", Q0=api_name)
    count = int(root.findtext(".//totalCount") or 0)
    time.sleep(0.2)
    root = call("getEmrrmRltmUsefulSckbdInfoInqire", STAGE1=api_name)
    beds = 0
    for it in root.iter("item"):
        try:
            beds += max(int(float(it.findtext("hvec") or 0)), 0)  # 음수(초과 수용)는 0으로
        except ValueError:
            pass
    return count, beds

def load_ambulance(path="ambulance.csv"):
    """시도별 구급차 총수(가장 최근 연도, 운영주체별 열 합계)를 읽습니다."""
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp949")  # 한국어 엑셀/공공데이터 CSV 기본 인코딩
    rows = list(csv.DictReader(text.splitlines()))
    c_year = next(c for c in rows[0] if "연도" in c)
    c_sido = next(c for c in rows[0] if "시도" in c)
    latest = max(int(r[c_year]) for r in rows)
    out = {}
    for r in rows:
        if int(r[c_year]) != latest:
            continue
        name = next((k for k in SIDO if r[c_sido].startswith(k)), None)
        if name:
            out[name] = sum(int((v or "0").replace(",", "")) for k, v in r.items() if k not in (c_year, c_sido))
    print("구급차 기준 연도:", latest)
    return out

def load_population():
    pop = dict(PLACEHOLDER_POP)
    if os.path.exists("population.csv"):
        with open("population.csv", encoding="utf-8-sig") as f:
            for name, p in csv.reader(f):
                if name in pop:
                    pop[name] = int(p.replace(",", ""))
    return pop

def main():
    if not KEY:
        sys.exit("DATA_GO_KR_KEY 환경변수에 공공데이터포털 인증키를 넣어 주세요.")
    amb, pop = load_ambulance(), load_population()
    regions = []
    for name, api_name in SIDO.items():
        er, beds = er_count_and_beds(api_name)
        total = amb.get(name, 0)
        regions.append({"name": name, "population": pop[name], "er_count": er,
                        "ambulance_total": total, "avail_beds": beds})
        print(name, er, beds, total)
        time.sleep(0.2)
    json.dump({"meta": {"sample": False, "updated": date.today().isoformat()}, "regions": regions},
              open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("data.json 저장 완료")

if __name__ == "__main__":
    main()
