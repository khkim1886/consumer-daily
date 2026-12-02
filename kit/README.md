# 하나캐피탈 팀 데일리 키트 (AX추진TFT) — v1.0.0

교육생이 Claude 데스크톱 앱에서 `/daily-start` 한 줄로 시작하면, Claude가 이 키트의 스킬을 따라
팀 맞춤 뉴스 사이트(GitHub Pages)와 평일 08:00 카카오톡 '나와의 채팅' 배포까지 만듭니다. AX Daily Report(axdaily.site)를 일반화했습니다.

## 배포
- 이 폴더(`kit/`)가 Claude 플러그인 **hana-daily-kit**입니다. 조직 동기화는 비공개 저장소만 받으므로, 비공개 저장소 `ingstats/hana-axile-plugins`의
  `.claude-plugin/marketplace.json`이 이 폴더를 가리킵니다(git-subdir). 조직 설정 › Plugins & skills › Add › Sync from GitHub로 그 저장소를 등록합니다.
- **키트 배포**: 비공개 저장소의 marketplace.json `sha`에 이 저장소의 배포할 커밋을 적어 푸시하면 조직 동기화가 자동으로 돌아 교육생에게 반영됩니다.
  이 저장소에 푸시만 해서는 교육생 플러그인이 바뀌지 않습니다(고정된 커밋을 씀).
- 스킬 description(맨 위 설명)에는 꺾쇠(< >)를 쓰지 않습니다(claude.ai 경고).
- 교육 자료(교육 가이드, 시작 문장): AXile Crew 게시판 https://my-own-data.com/hana_axile/board/5

| 폴더 | 내용 |
|---|---|
| skills/ | 스킬 9종 — daily-start(전체 진행), daily-design, daily-github, daily-kakao, daily-market, daily-run, daily-schedule, daily-domain(고유 주소, 선택), daily-extend(시연) |
| scripts/ | build.py(발행 검사), kakao.py(카톡 문구 점검), publish.py(커밋·푸시·Pages 확인), market.py(지표 수집) |
| apps-script/ | Code.gs(카톡 발송) — 설치 때 Claude가 교육생의 새 Apps Script 프로젝트에 그대로 붙여넣음 |
| schema/ | 발행물 규격 v2 |

- 템플릿 저장소: https://github.com/ingstats/daily-template — 교육생 사이트는 이 템플릿으로 만듭니다.
- Apps Script는 TFT 공유 템플릿 없이, 교육생 저장소에 복사된 `kit/apps-script/Code.gs`를 원본으로 씁니다(코드가 한 곳에만 있음).
- 플러그인 스킬은 조직 설정이 바뀌면 모든 교육생에게 바로 반영됩니다. scripts/와 .github/는 교육생 저장소에 복사된 것을 쓰므로, 고치면 교육생 저장소에 따로 반영해야 합니다.

## 평일 흐름
| 시각 | 누가 | 하는 일 |
|---|---|---|
| 06:20 | GitHub Actions | 지표 수집 → data/market.json 커밋 (실패 시 07:50 재시도) |
| 07:10 | Claude 예약 작업 | 기사 검색·선정·요약 → 검사 → 사이트 저장소에 바로 커밋 → Pages 반영 확인 |
| 08:00 | Apps Script | 사이트의 오늘 호를 읽어 구독자 카톡 '나와의 채팅'으로 발송, 실패 시 담당자에게 한 줄 알림 |

## v1.0에서 바뀐 점 (v0.2 대비)
- Gmail 초안 통로 삭제: Claude가 GitHub에 직접 커밋(Claude의 GitHub 연결). Gmail 커넥터·Site.gs·bundle.py 삭제.
- GitHub 토큰 삭제: 지표 수집을 Apps Script(Market.gs)에서 GitHub Actions(market.py)로 옮김.
- Apps Script는 카톡 발송만: Gmail 권한 없음, 교육생이 붙여넣는 키 3개 → 2개.
- 예약 작업 2개 → 1개(08:05 결과 확인 삭제).
- Apps Script 공유 템플릿 폐지: 새 프로젝트에 저장소의 Code.gs를 붙여넣음.
- 프롬프트 카드 → 플러그인 `/daily-start`. 팀 정보는 Claude가 선택지로 묻습니다.
