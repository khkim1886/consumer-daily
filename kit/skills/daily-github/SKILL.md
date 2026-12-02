---
name: daily-github
description: 팀 데일리 사이트를 GitHub에 개설할 때(템플릿으로 저장소 만들기, GitHub Pages 켜기, Claude에 저장소 연결) 쓴다. 브라우저 화면 제어로 진행하며, 교육생은 GitHub 로그인과 Claude의 GitHub 연결 승인만 한다.
---

# GitHub 사이트 개설 (화면 제어)

템플릿 저장소: `https://github.com/ingstats/daily-template` (TFT 공개 템플릿)

## 1. 템플릿으로 저장소 만들기
1. 템플릿 저장소를 연다 → 오른쪽 위 **Use this template** → **Create a new repository**.
2. Owner = 교육생 계정, Repository name = 뉴스레터 id(팀 프리셋 id, 예 `finance-daily`. newsletter.yaml의 id와 같게 한다). **Public** 선택(무료 GitHub Pages는 공개 저장소만 됨).
3. **Create repository**. 확인: `github.com/<아이디>/<id>`에 index.html·data·kit·.github 폴더가 보임.

## 2. GitHub Pages 켜기
1. 저장소 **Settings → Pages**.
2. Build and deployment: Source **Deploy from a branch**, Branch **main**, 폴더 **/(root)** → **Save**.
3. 1~3분 뒤 `https://<아이디>.github.io/<id>/`를 연다. 샘플 호 화면이 보이면 완료(처음엔 404가 잠깐 날 수 있음, 30초 간격으로 다시 연다).

## 3. Claude에 저장소 연결 (발행할 때마다 Claude가 직접 올리기 위해)
1. `add_repo`(owner = 아이디, repo = id, access = "push")를 부른다.
2. 결과가 GitHub 연결이 필요하다고 하면(github_link_required) 결과에 나온 연결 화면을 내장 브라우저로 열고 [직접] 부탁한다:
   "Claude가 내 저장소에 글을 올리려면 GitHub 연결이 필요해요. GitHub로 로그인하고, 저장소 선택에서 '<id>'(또는 All repositories)를 고른 뒤 승인해 주세요."
   끝나면 `add_repo`를 다시 부른다. 거절되면 같은 저장소로 재시도하지 않고 결과 문구를 그대로 교육생에게 보여 준다.
3. 안내대로 clone 한다(예 `/home/claude/<id>`). 이 폴더를 이후 모든 단계의 **작업 폴더**로 쓴다.
4. newsletter.yaml에 `site_url`(`https://<아이디>.github.io/<id>`, 끝 `/` 없이), `github_repo`(`아이디/id`)를 적는다(2단계에서 다른 설정과 함께 올린다).
확인: `git -C <작업 폴더> push --dry-run origin HEAD:main`이 오류 없이 끝남.

## 자동으로 돌아가는 것 (설명용)
- `.github/workflows/market.yml`: 평일 06:20과 indicators.json이 바뀔 때 GitHub Actions가 지표를 받아 커밋한다. GitHub가 주는 내장 권한을 쓰므로 토큰을 만들지 않는다. 실패하면 GitHub가 교육생 메일로 알린다.
- 템플릿으로 만든 저장소는 Actions가 켜져 있다. Actions 탭에 '지표 수집'이 보이지 않으면 **Actions → I understand… enable** 버튼을 눌러 켠다(화면 제어).

## 주의
- 저장소는 공개다. 사내 자료·개인정보는 올리지 않는다.
- index.html·img·fonts는 교육생 요청 없이는 고치지 않는다.
