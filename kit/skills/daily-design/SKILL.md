---
name: daily-design
description: 팀 데일리 뉴스의 기획 대화 — 독자·소식·관심사와 고민('이 뉴스레터가 답할 질문')·키워드·제외 대상·시사점 관점·지표를 묻고 newsletter.yaml·editorial.md·indicators.json을 만들거나, "○○ 기사는 줄이고 ○○를 늘려라"처럼 소식 구성을 바꿀 때 쓴다.
---

# 기획 대화 → 설정 파일

## 1. 프리셋 고르기
교육생 팀에 맞는 `presets/<팀>.md`를 연다(기획팀·재무팀·사업팀·영업팀). 없으면 가장 가까운 것.

## 2. 질문 (관련된 것은 묶어서 물어도 된다. 카드에 이미 적힌 값은 확인만 한다. 프리셋 값을 '예시'로 보여 주고 고르게 한다)
1. 누가 읽나요? (독자)
2. 매일 보고 싶은 소식 2~4가지는? → 섹션
3. **관심사·고민 구체화** (2번 다음에 꼭 한다)
   - 이 소식을 보고 무엇을 판단하거나 준비하나요?
   - 매일 아침 이 뉴스레터가 답해 줬으면 하는 질문 2~3개는? (프리셋 '관심 질문'을 예시로)
   - 답이 막연하면: 최근 업무에 도움이 됐던 기사나, 놓쳐서 아쉬웠던 소식은?
   → '이 뉴스레터가 답할 질문' 1~3개로 정리해 확인받는다. 4~7번은 이 질문에서 먼저 제안한다.
4. 섹션마다 꼭 들어가야 할 회사·제도·단어는? → 검색 키워드
5. 빼고 싶은 기사는? (하나캐피탈 자사 기사 포함 여부를 꼭 묻는다) → 제외
6. 시사점은 어떤 관점으로? → 시사점 관점
7. 매일 보고 싶은 숫자 3~6개는? → daily-market 스킬로 원천 확인

## 3. 파일 만들기 (작업 폴더 = daily-github 3절에서 clone한 사이트 저장소)
- `newsletter.yaml`: id(영문 소문자, 예 `finance-daily`, 1단계 저장소 이름과 같게), name(예 `재무팀 데일리`), cover_word, description, team(`하나캐피탈 ○○팀`), news_title, guardrails.exclude_terms.
  site_url·github_repo는 1단계 값, kakao_api는 카톡 연결 단계에서 채운다.
- `editorial.md`: 템플릿의 1~2절만 채운다(1절 '이 뉴스레터가 답할 질문' 포함, 3~5절 공통 규칙은 그대로). 섹션 id는 영문 소문자(`funding`, `rates` 등).
- `indicators.json`: daily-market 스킬로 확인한 지표만 넣는다.

## 4. 보여 주고 확인 → 사이트에 올리기
아래 표와 지표 목록을 짧게 보여 주고 "이대로 갈까요?"를 묻는다. 고칠 점을 반영한 뒤:
`python3 kit/scripts/build.py --meta` → `python3 kit/scripts/publish.py --message "팀 맞춤 설정" newsletter.yaml editorial.md indicators.json data/meta.json`
사이트 제목이 팀 이름으로 바뀌고, 약 1분 뒤 GitHub Actions가 지표를 채운다.

| 답할 질문 | 섹션 | 대표 키워드 | 시사점 관점 |
|---|---|---|---|

## 소식 구성 바꾸기 (교육 이후)
1. 사이트 저장소를 붙여(`add_repo` access "push") clone하고 최근 3개 호와 editorial.md를 읽는다.
2. 요청을 답할 질문·키워드·섹션·기사 수·제외 규칙 변경안으로 바꿔 **먼저 보여 주고** 승인을 받는다.
3. 승인되면 editorial.md(필요하면 newsletter.yaml → `build.py --meta`)를 고쳐 `python3 kit/scripts/publish.py --message "편집 지침 변경" editorial.md`(newsletter.yaml·data/meta.json도 고쳤으면 함께). 다음 날 아침 호부터 반영.
