# 응급실 접근성 격차 분석 에이전트

시·도별 응급의료기관, 구급차, 응급실 가용병상을 인구 10만 명당으로 비교해 응급 접근성이 상대적으로 취약한 지역을 보여주는 대시보드입니다.

## 출처
- 국립중앙의료원, 전국 응급의료기관 정보 조회 서비스: https://www.data.go.kr/data/15000563/openapi.do
- 국립중앙의료원, 전국 병·의원 찾기 서비스: https://www.data.go.kr/data/15000736/openapi.do
- 보건복지부, 구급차 현황_시도별: https://www.data.go.kr/data/15065413/fileData.do

## 구성
- `index.html` 대시보드 (GitHub Pages로 배포)
- `data/data.json` 대시보드가 읽는 데이터 (현재는 **예시 데이터**)
- `fetch_data.py` 공공데이터포털 API로 실제 데이터를 받아 `data/data.json`을 만드는 스크립트

## 실제 데이터로 바꾸기
1. 공공데이터포털에서 응급의료기관 정보 조회 서비스를 활용신청하고 인증키를 받습니다.
2. 구급차 현황 CSV를 `data/ambulance.csv`로 저장합니다.
3. (선택) `data/population.csv`에 `시도,인구` 형식으로 실제 인구를 넣습니다. 없으면 대략값을 씁니다.
4. `DATA_GO_KR_KEY=인증키 python fetch_data.py`

## 로컬에서 보기
`python -m http.server` 실행 후 http://localhost:8000 접속 (파일을 직접 열면 데이터가 안 불러와져요).
