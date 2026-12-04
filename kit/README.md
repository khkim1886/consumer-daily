# 하나캐피탈 팀 데일리 키트 (AX추진TFT) — v1.4.0

교육생이 Claude 데스크톱 앱에서 `/daily-start` 한 줄로 시작하면, Claude가 이 키트의 스킬을 따라
팀 맞춤 뉴스 사이트(GitHub Pages)와 평일 텔레그램 채널 배포(받는 시각은 팀이 고름, 기본 08:00)까지 만듭니다. AX Daily Report(axdaily.site)를 일반화했습니다.

## 배포
- 이 폴더(`kit/`)가 Claude 플러그인 **hana-daily-kit**입니다. 조직 동기화는 비공개 저장소만 받으므로, 비공개 저장소 `ingstats/hana-axile-plugins`의
  `.claude-plugin/marketplace.json`이 이 폴더를 가리킵니다(git-subdir). 조직 설정 › Plugins & skills › Add › Sync from GitHub로 그 저장소를 등록합니다.
- **키트 배포**: 비공개 저장소의 marketplace.json `sha`에 이 저장소의 배포할 커밋을 적어 푸시하면 조직 동기화가 자동으로 돌아 교육생에게 반영됩니다.
  이 저장소에 푸시만 해서는 교육생 플러그인이 바뀌지 않습니다(고정된 커밋을 씀).
- 스킬 description(맨 위 설명)에는 꺾쇠(< >)를 쓰지 않습니다(claude.ai 경고).
- 교육 자료(교육 가이드, 시작 문장): AXile Crew 게시판 https://my-own-data.com/hana_axile/board/5

| 폴더 | 내용 |
|---|---|
| skills/ | 스킬 10종 — daily-start(전체 진행), daily-record(AXile Crew 작업계획 기록, 커넥터 AXile Crew WBS), daily-github, daily-design, daily-market, daily-telegram, daily-run, daily-schedule, daily-domain(고유 주소, 선택), daily-extend(시연) |
| scripts/ | build.py(발행 검사), publish.py(커밋·푸시·Pages 확인), market.py(지표 주소·검사·병합), telegram.py(채널 게시·점검·미리 보기) |
| schema/ | 발행물 규격 v2 |

- 템플릿 저장소: https://github.com/ingstats/daily-template — 교육생 사이트는 이 템플릿으로 만듭니다.
- 플러그인 스킬은 조직 설정이 바뀌면 모든 교육생에게 바로 반영됩니다. scripts/와 .github/는 교육생 저장소에 복사된 것을 쓰므로, 고치면 교육생 저장소에 따로 반영해야 합니다.

## 교육생이 직접 하는 것 (3가지)
① Claude에 GitHub 연결 승인 ② 텔레그램 웹 로그인(휴대폰으로 QR) ③ 봇 토큰을 GitHub 비밀값 `TELEGRAM_BOT_TOKEN`에 붙여넣기.
사전 준비물: GitHub 계정, 휴대폰 텔레그램 앱(가입).

## 평일 흐름
| 시각 | 누가 | 하는 일 |
|---|---|---|
| 07:10 (받는 시각 50분 전) | Claude 예약 작업 | 지표 읽기(ECOS·FRED) → 기사 검색·선정·요약 → 검사 → 사이트 저장소에 바로 커밋 → Pages 반영 확인 |
| 08:00 (받는 시각) | GitHub Actions(telegram.yml) | 오늘 호가 올라오면 받는 시각까지 기다렸다가 텔레그램 채널에 게시, 실패 시 GitHub 메일 |

받는 시각은 기획 대화에서 묻고 newsletter.yaml `schedule.send_at` 하나로 정합니다(평일 07:00~18:00). 자동 발행(publish_at), 수집 기간, 사이트 문구가 함께 맞춰집니다.

## 주요 시장 지표
- 기본 6종: 국고채 3년, CD 91일, 원/달러, KOSPI, KOSDAQ(한국은행 ECOS), NASDAQ(미국 연준 FRED).
- Claude가 아침 발행 때 원천을 직접 읽고 market.py가 검사·병합합니다. 설치 때 1년치도 Claude가 읽습니다. API 키·자동 실행·PC가 필요 없습니다.
- 금융투자협회 원천(여전채 AA-·여전채 스프레드·하나캐피탈 발행금리)은 해외 서버 접속을 막아 자동 수집이 불가능해 넣지 않았습니다.
- 팀·관심 주제별 추가·삭제 추천: skills/daily-market/sources.md 3절.

## v1.4에서 바뀐 점 (v1.3 대비)
- 팀 선택을 4개(기획·재무·사업·영업)에서 **본부·팀 직접 입력 → 조직표**로 바꿈. `skills/daily-design/presets/조직.md`에 12개 본부·18개 팀(id·이름·업무 유형)을 두고, 업무 유형 프리셋 13종(기획·자금재무·사업마케팅·개인금융영업·자동차금융영업·렌탈·헬스케어금융·리스크·심사·감사준법·인사·IT인프라·정보보호)으로 섹션·키워드·관심 질문·지표 추천을 정한다.
- 팀이 늘면 `조직.md`에 한 줄 추가. 새 업무 성격이면 프리셋 파일을 하나 더 만들고 `daily-market/sources.md` 3절 표에도 넣는다.
- 작업계획 기록의 팀 값은 `<본부> <팀>`.

## v1.3에서 바뀐 점 (v1.2 대비)
- daily-record 스킬 추가: 실습 단계 시작·통과, 기획 내용, 사이트·채널 주소, 막힌 점을 AXile Crew 작업계획(조직 커넥터 **AXile Crew WBS**의 `mark_step`·`update_fields`)에 기록. 교육생마다 커넥터에 한 번 로그인해야 한다(자동 연결 미사용). 운영진이 프로젝트 화면에서 진도·늦어짐·막힘을 본다.
  커넥터가 연결되지 않아도 실습은 그대로 진행된다. 별도 조직 스킬 wbs-plan·wbs-update는 이 스킬로 대체(조직에서 삭제).

## v1.2에서 바뀐 점 (v1.1 대비)
- 지표 수집을 GitHub Actions(market.yml)·AX Daily 저장소 참조에서 Claude 직접 수집(ECOS·FRED)으로 바꿈. market.yml 삭제.
- 기본 지표 9종 → 6종(금융투자협회 3종 제외), NASDAQ 원천 Yahoo → FRED.

## v1.1에서 바뀐 점 (v1.0 대비)
- 배포 수단을 카카오톡에서 텔레그램 채널로 바꿈. Google Apps Script(Code.gs)·카카오 디벨로퍼스 앱·kakao.py·daily-kakao 스킬 삭제.
  교육생 직접 단계 5개 → 3개, 로그인 Google·카카오 디벨로퍼스 삭제, 팀원 구독은 채널 링크 '참여' 한 번.
- 사이트: 카카오 신청 창 삭제, 「텔레그램으로 받기」 버튼(newsletter.yaml telegram이 있을 때만 보임).
- 지표: 템플릿 indicators.json 기본값(빈 목록 → 기본 지표), 팀별·주제별 추천표.
- 받는 시각: 기획 대화에서 묻고(기본 08:00) 게시 시각·자동 발행·사이트 문구에 반영.
