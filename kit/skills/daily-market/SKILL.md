---
name: daily-market
description: 팀 데일리 사이트의 주요 시장 지표를 정하고 모을 때 쓴다 — 기본 6종을 보여 주고 팀·관심 주제에 맞는 지표를 추천해 추가·삭제하며, 설치 때 1년치를 Claude가 원천(한국은행 ECOS·미국 연준 FRED)에서 직접 읽어 넣는다. "○○ 지표 추가해 줘", "○○은 빼 줘", "우리 팀에 맞는 지표 추천해 줘".
---

# 주요 시장 지표 — 기본값·추천·추가·삭제·수집

값은 **Claude가 공식 공개 원천을 직접 읽어** 모은다. 별도 API 키·자동 실행·PC가 필요 없다.
- 매일: 예약 발행(daily-run 2-1절)이 최근 2주치를 다시 읽어 합친다.
- 설치 때: 아래 5절로 1년치를 채운다.
- `kit/scripts/market.py`는 네트워크를 쓰지 않는다. 읽을 주소를 만들고(`urls`), 읽은 값을 검사해 data/market.json에 합치고(`merge`), 현황을 보여 준다(`status`).

## 1. 기본 6종 (템플릿 indicators.json에 이미 들어 있음)
| 칸 | id | 지표 | 원천 |
|---|---|---|---|
| 금리 | kr3y | 국고채 3년 | 한국은행 ECOS |
| 금리 | cd91 | CD 91일 | 한국은행 ECOS |
| 환율 | usdkrw | 원/달러 환율 | 한국은행 ECOS |
| 주가 | kospi | KOSPI | 한국은행 ECOS |
| 주가 | kosdaq | KOSDAQ | 한국은행 ECOS |
| 주가 | nasdaq | NASDAQ | 미국 연준 FRED(NASDAQCOM) |
- 기본 6종은 시험에서 값을 확인한 원천이라 대조 없이 그대로 둔다.
- 금융투자협회 원천(여전채 AA-·여전채 스프레드·하나캐피탈 발행금리)은 해외 서버 접속을 막아 Claude가 자동으로 읽을 수 없어 넣지 않는다.
- Yahoo Finance·네이버 금융은 Claude의 자동 읽기를 막아 쓰지 않는다.

## 2. 추천 → 고르기 (기획 대화 7번)
1. 기본 6종을 표로 보여 준다.
2. 팀(프리셋)과 '이 뉴스레터가 답할 질문'에 맞춰 **추가 후보 2~4개와 빼도 되는 지표**를 `sources.md` 3절 추천표에서 골라 한 줄씩 이유와 함께 제안한다. 예: "자동차금융 수요를 보신다면 WTI 유가를 추가하고, NASDAQ은 빼도 됩니다."
3. AskUserQuestion이 있으면 추가할 것(여러 개 선택)·뺄 것(여러 개 선택)을 선택지로 묻는다. 표에 없는 지표를 말하면 3절로 원천을 찾는다.
4. 화면 칸 배치: group `금리`는 왼쪽 칸, 나머지(`환율`·`주가`·`원자재`·`물가` 등)는 오른쪽 칸. 목록 순서 = 화면 순서. 전체 12개 이내.

## 3. 새 지표 원천 찾기
1. `sources.md` 2절(추가 후보)에 있으면 그 줄을 쓴다. 상태가 '미확인'이면 4절 대조를 꼭 한다.
2. 없으면 한국은행 ECOS 통계(통계표·항목 코드) 또는 FRED 시리즈 기호를 찾는다. ECOS 항목 코드는 `https://ecos.bok.or.kr/api/StatisticItemList/sample/json/kr/1/10/<통계표>`로 확인한다.
3. ECOS·FRED에 없는 지표는 넣지 않고 "자동으로 읽을 원천이 없어 지금은 넣을 수 없음"으로 알린다.

## 4. 값 대조 (새로 넣는 지표만, 교육생과 함께)
`python3 kit/scripts/market.py urls`가 보여 주는 그 지표의 주소를 WebFetch로 읽어 최근 값·기준일을 보여 주고, ECOS 웹 화면이나 FRED 시리즈 화면의 값과 같은지 "맞나요?"라고 묻는다. 원천을 열지 못하면 넣지 않는다.

## 5. indicators.json 고치기 → 1년치 채우기
- 추가: `sources.md`의 JSON 한 줄을 `indicators` 배열의 알맞은 자리(같은 group끼리)에 넣는다. `sources`에 원천 이름·주소가 없으면 함께 넣는다.
  change: 금리 `bp`, 지수·가격 `pct`, 환율 `abs`. 월간 지표는 `note`에 "월 기준". 검사 한도(lo·hi·jump·jump_pct)는 sources.md 값을 따른다.
- 삭제: 그 항목 한 줄을 지운다. 다음 merge 때 market.json에서도 빠진다.
- **1년치 채우기** (설치 때, 또는 지표를 추가했을 때 그 지표만):
  - 설치 때는 **반드시 6종 모두 1년치를 새로 읽는다.** 템플릿의 data/market.json은 화면 예시용 샘플(`"sample": true`)이라 날짜가 오래됐고 출처도 다르다. 값이 맞아 보여도 이어 쓰지 않는다. `merge`는 샘플 파일에 `--fresh` 없이 합치는 것을 거절한다.
  1. `python3 kit/scripts/market.py urls --days 370` → 주소마다 WebFetch(한 번에 여러 개씩 불러도 된다). 프롬프트와 줄 수 확인은 daily-run 2-1절과 같다.
     주소는 market.py가 만든 것을 그대로 쓴다(기간을 임의로 바꾸지 않는다). 기준금리처럼 주말에도 값이 있는 지표는 market.py가 10일씩 나눠 준다(fetch `"calendar": true`).
     설치 때는 기본 6종 기준 약 147번(ECOS 지표당 27번, FRED 12번), 10분 안팎.
  2. 값을 `work/market-in.json`에 `{"<id>": [["YYYY-MM-DD", 값], ...]}`로 적는다.
  3. 설치 때는 `python3 kit/scripts/market.py merge work/market-in.json --fresh`(템플릿 샘플 값을 버리고 새로 만듦), 지표 추가 때는 `--fresh` 없이.
  4. '문제:' 줄이 있으면 그 주소를 다시 읽어 고친다. `python3 kit/scripts/market.py status`로 지표별 일수(약 250일)와 **빠진 날짜**를 확인하고, 빠진 날짜가 있으면 그 구간 주소를 다시 읽어 합친다. 다른 지표 값으로 빈칸을 채우지 않는다.
  5. WebFetch가 승인을 요청하면 교육생에게 "한국은행·미국 연준 자료를 읽으려면 승인이 필요해요. 허용해 주세요"라고 부탁한다. 답이 없어 건너뛴 지표가 있으면 마지막 정리에 적는다.
- 올리기: `python3 kit/scripts/publish.py --message "지표 변경" indicators.json data/market.json`
- 확인 기준: 사이트 '주요 시장 지표'에 고른 지표와 1년 추이가 보임.
