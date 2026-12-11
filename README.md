# 인기글 모음 (나만 보는 광고 없는 커뮤니티 모음)

9개 커뮤니티의 인기글 **제목과 링크만** 모아서 폰에서 보는 개인용 페이지입니다.
글을 누르면 원래 커뮤니티의 모바일 페이지로 이동합니다. 본문은 복사하지 않습니다.

| 어디서 수집? | 커뮤니티 | 갱신 |
|---|---|---|
| GitHub 서버 (자동, PC 꺼져도 됨) | 루리웹, 보배드림, 클리앙, 디시 실베, 인스티즈, 네이트판 | 20분마다 |
| 내 PC (선택) | 에펨코리아, 더쿠, 뽐뿌 | PC 켜져 있을 때 30분마다 |

> 에펨·더쿠·뽐뿌는 보안 검사로 서버 접속을 막아서, 집 PC에서 대신 수집해 올리는 방식입니다.
> 4단계(PC 설정)를 안 해도 나머지 6곳은 정상 작동합니다.

---

## 1단계. GitHub 가입 (5분)

1. https://github.com/signup 에서 이메일로 가입합니다. 무료 플랜이면 충분해요.
2. 아이디는 페이지 주소에 들어가요. 예를 들어 아이디가 `minsu`면 주소는 `https://minsu.github.io/hotlist/`가 됩니다.

## 2단계. 저장소 만들고 파일 올리기 (10분)

1. 오른쪽 위 **+** → **New repository**를 누릅니다.
   - Repository name: `hotlist` (원하는 이름 아무거나)
   - **Public** 선택 (무료로 페이지를 띄우려면 Public이어야 해요. 제목과 링크뿐이라 공개돼도 문제없고, 검색엔진에는 안 잡히게 설정돼 있어요.)
   - **Create repository**
2. 만들어진 화면에서 **uploading an existing file** 링크를 누릅니다.
3. 받은 zip을 풀고, `community-hub` 폴더 **안에 있는 것 전부**(`collector`, `docs`, `README.md`, `requirements.txt` 등)를 드래그해서 올리고 **Commit changes**를 누릅니다.
4. **⚠️ `.github` 폴더 확인**: 점(.)으로 시작하는 폴더는 숨김 폴더라 끌어다 놓을 때 빠지는 경우가 많아요.
   저장소 첫 화면에 `.github` 폴더가 안 보이면 이렇게 하세요:
   - **Add file → Create new file**
   - 파일 이름 칸에 `.github/workflows/collect.yml`을 그대로 입력합니다 (`/`를 치면 폴더가 생겨요)
   - 내용 칸에 zip 안의 `.github/workflows/collect.yml` 내용을 메모장으로 열어 전부 복사해 붙여넣고 → **Commit changes**

## 3단계. 자동 수집 켜기 + 페이지 열기 (5분)

1. 저장소 **Settings → Actions → General** 맨 아래 **Workflow permissions**에서
   **Read and write permissions**를 선택하고 **Save**합니다.
2. 저장소 위쪽 **Actions** 탭 → (안내가 뜨면 초록 버튼으로 활성화) → 왼쪽 **인기글 수집** → **Run workflow** 버튼을 누릅니다.
   1분쯤 뒤 초록 체크가 뜨면 성공이에요. 이후로는 20분마다 알아서 돌아갑니다.
3. **Settings → Pages**
   - Source: **Deploy from a branch**
   - Branch: **main**, 폴더: **/docs** → **Save**
4. 1~2분 뒤 같은 화면 위쪽에 주소(`https://아이디.github.io/hotlist/`)가 뜹니다.

### 폰 홈 화면에 앱처럼 추가
- **아이폰**: Safari로 주소 열기 → 공유 버튼 → **홈 화면에 추가**
- **안드로이드**: 크롬으로 주소 열기 → ⋮ 메뉴 → **홈 화면에 추가** (또는 앱 설치)

---

## 4단계 (선택). PC에서 에펨·더쿠·뽐뿌 수집하기 (윈도우 기준 20분)

### 4-1. 프로그램 설치 (한 번만)
- **Python**: https://www.python.org/downloads/ 설치할 때 **"Add python.exe to PATH" 체크** 필수
- **Git**: https://git-scm.com/download/win 기본 설정 그대로 설치

### 4-2. 저장소를 PC로 받기
명령 프롬프트(cmd)를 열고 실행하세요 (`아이디`는 본인 GitHub 아이디로 바꾸기):
```
cd %USERPROFILE%\Documents
git clone https://github.com/아이디/hotlist.git
cd hotlist
pip install -r requirements.txt
git config user.name "아이디"
git config user.email "가입한이메일"
```

### 4-3. 한 번 직접 실행해 보기
```
python collector\local_update.py
```
- 처음 실행할 때 GitHub 로그인 창이 뜨면 로그인합니다 (한 번만 하면 돼요).
- `[OK] 에펨코리아: 20개`처럼 나오고 마지막에 `GitHub에 올림`이 뜨면 성공이에요.
- 만약 `[FAIL]`이 뜨면 아래를 추가로 설치하고 다시 실행하세요 (진짜 브라우저로 여는 예비 방식):
  ```
  pip install playwright
  playwright install chromium
  ```

### 4-4. 30분마다 자동 실행 (작업 스케줄러)
1. 시작 메뉴에서 **작업 스케줄러**를 실행하고 오른쪽 **기본 작업 만들기**를 누릅니다.
2. 이름: `인기글 수집` → 트리거: **매일** → 시작 시간 아무 때나 → 작업: **프로그램 시작**
3. 프로그램/스크립트: `찾아보기`로 `hotlist\collector\run_local.bat` 선택 → 마침
4. 만든 작업을 더블클릭 → **트리거** 탭 → 편집 → **작업 반복 간격: 30분**, 기간: **무기한** → 확인
5. **일반** 탭에서 "사용자가 로그온할 때만 실행"이면 PC 켜져 있을 때 동작합니다.

실행 기록은 `collector\local_log.txt`에 쌓입니다.

> PC가 꺼져 있으면 에펨·더쿠·뽐뿌 탭만 마지막 목록에서 멈춰요 (탭 옆에 노란 점 표시).

---

## 쓰다가 생길 수 있는 일

| 증상 | 원인·해결 |
|---|---|
| 특정 탭에 노란 점 ● | 90분 넘게 갱신이 안 된 상태. 설정(☰) → 수집 상태에서 확인 |
| 한 사이트만 계속 "실패" | 그 사이트 구조가 바뀐 것. `collector/sources.py`에서 해당 사이트 함수만 고치면 됩니다 |
| Actions가 멈춤 | 가끔 GitHub이 몇 분씩 늦게 돌리기도 해요. 오래 멈추면 Actions 탭에서 수동 실행 |
| 커뮤니티 추가·삭제 | `collector/sources.py`의 `SOURCES`와 `docs/index.html`의 `SOURCES` 두 곳을 같이 수정 |

## 화면 기능
- **전체** 탭: 인기글에 새로 올라온 순서 (사이트들이 섞여서 나와요)
- 사이트 탭: 그 사이트의 순위순
- 🔍 제목 검색, ↻ 새로고침 (맨 위에서 아래로 당겨도 돼요)
- 읽은 글은 흐리게 표시, 새 글에는 **N** 표시
- ☰ 설정: 커뮤니티 숨기기, 읽은 글 숨기기, 새 창으로 열기, 수집 상태
- 폰 다크모드 자동 적용

## 지키는 원칙
- 제목과 링크만 가져오고 본문·이미지는 저장하지 않습니다.
- 사이트마다 20~30분에 한 번, 목록 페이지 1장만 읽어서 부담을 주지 않습니다.
- 개인 열람용입니다. 광고를 붙여 공개 서비스로 바꾸면 법적으로 따져볼 게 많아져요.
