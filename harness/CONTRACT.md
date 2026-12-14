# 검증 기준 (CONTRACT)

버전을 올리는 동안 「올린 것이 맞는가」를 판단하는 기준 한 장이다. Claude는 이 기준으로만 완료를 말한다. 충돌하면 우선순위는 `CLAUDE.md` > 이 문서 > 스킬이다.

풀 문제: `notes/problems.md`. 이 문서는 올리는 동안 사용자만 고친다(Claude는 고치지 않는다).

## 목표 — 올리기가 끝나면 참이 되는 것

| 구성 | 지금 | 목표(설치된 판 목록에서 읽는 값) |
|---|---|---|
| Python | 3.10.22 | 3.12.x |
| Django | 4.0.10 | 6.x |
| Wagtail | 2.16.3 | 8.1 |
| 그 밖 | Pillow 9.5.0 · djangorestframework 3.15.1 · django-taggit 2.1.0 | Wagtail 8.1이 요구하는 범위 안(`notes/gap.md` 1장) |

가상환경은 새 `.venv-new`이고, 원본 `.venv`는 그대로다. 유저가 쓰는 기능과 외부 연동 API는 아래 「유지할 기능」 그대로여야 한다. 관리 화면(`/admin/`)은 범위 밖이다.

## 유지할 기능

기준은 2022년 원본이 실제로 내는 결과다(값과 근거는 `notes/keep.md`). 4부에서 줄마다 테스트가 붙고, 아래 「테스트」 칸에 테스트 이름을 적는다.

| # | 유저가 하는 일 → 보이는 결과 | 테스트 |
|---|---|---|
| L1 | 홈에서 위 메뉴를 누른다 → `/about/` `/blog/` `/breads/` `/contact-us/` `/gallery/` `/locations/`가 모두 열린다 | (4부) |
| L2 | 좁은 화면에서 ☰를 누른다 → 메뉴가 열린다(jQuery · bootstrap.js) | (4부, 화면 확인) |
| L3 | 블로그 목록을 연다 → 글 6개가 Icelandic → Desserts → Bread and Circuses → Joy of Soda → Sliced Bread → Wild Yeast 순서다 | (4부) |
| L4 | 블로그에서 태그 yeast를 누른다 → `/blog/tags/yeast/`에 bread-circuses · joy-baking-soda · wild-yeast 3개만 남는다 | (4부) |
| L5 | 빵을 연다 → 원산지와 종류가 보인다(예: `/breads/anadama-bread/`는 United States (New England), Yeast bread). 빵은 11개다 | (4부) |
| L6 | 매장을 연다 → 영업시간(예: `MON: 08:00 - 18:00 UTC`)과 영업 상태 문구가 보인다. 매장은 6개다 | (4부, 시각 고정) |
| L7 | `/search/?q=bread`로 검색한다 → 글 4개(bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread)와 빵 2개(bagel · black-bread)가 나온다. 없는 단어는 「No results found」 | (4부) |
| L8 | 매장 이름으로 검색한다 → 맞는 매장이 나온다(원본에서 아직 확인하지 못함 — 4부에서 먼저 확인) | (4부) |
| L9 | `/contact-us/`에서 필수 항목을 채워 보낸다 → 「Thanks!」 감사 화면이 뜬다. 비우면 폼이 다시 나온다 | (4부, 테스트용 DB) |
| L10 | 외부 시스템이 `/api/v2/pages/`를 읽는다 → 항목 이름(`id` · `meta` · `title`)과 값이 그대로이고 `meta.total_count`가 30이다 | (4부) |
| L11 | 외부 시스템이 `/api/v2/images/` · `/api/v2/documents/`를 읽는다 → 이미지 37개, 문서 0개이고 `limit`이 20을 넘으면 오류다 | (4부) |
| L12 | DB를 조회한다 → 페이지 31 · 이미지 37 · 문의 제출 1건 | (4부) |

## 1. 기준점

| 이름 | 언제 · 누가 | 뜻 |
|---|---|---|
| `harness-v1` | 하네스(CLAUDE.md · 권한 · 이 문서)를 커밋할 때, 사용자 | 규칙의 기준 |
| `baseline-tests` | 테스트가 원본 판에서 모두 통과한 뒤, 올리기 전에, 사용자 | 올린 결과를 견줄 기준 |

태그 이름은 사용자가 바꿔도 된다. 바꾸면 아래 `baseline-tests`를 같이 바꾼다. 커밋과 태그는 사용자가 한다.
`baseline-tests` 때 함께 저장한다: `before-pages.json` · `before-images.json`(API 응답), `harness/venv-baseline.txt`(`python3 ../setup/kituv.py pip list -p .venv` 출력), 테스트 개수 N, `shasum bakerydemodb`의 값.

## 2. 완료 조건 — 아래가 모두 참일 때만 끝났다고 말한다

| # | 확인하는 것 | 명령 · 방법 | 기대 |
|---|---|---|---|
| 1 | 새 판 번호 | `python3 ../setup/kituv.py pip list -p .venv-new` · `./.venv-new/bin/python --version` | wagtail 8.1 · django 6.x · Python 3.12.x |
| 2 | 의존성 충돌 없음 | `../.tools/bootstrap/bin/uv pip check --python .venv-new/bin/python` | 충돌 없음 |
| 3 | 서버가 뜬다 | `./.venv-new/bin/python manage.py check` | 경고 · 오류 없음 |
| 4 | 테스트 | `./.venv-new/bin/python manage.py test -v 2` | 전부 통과, 개수 = N, `skipped` 0 |
| 5 | **기대값 불변** | `git diff --stat baseline-tests -- tests/` | 출력 없음 |
| 6 | 기준 응답 불변 | `before-pages.json` · `before-images.json`이 `baseline-tests`와 같다(`git diff --stat baseline-tests -- 'before-*.json'`) | 출력 없음 |
| 7 | API 응답 | 새 판 서버(8041)의 `/api/v2/pages/?limit=20` · `/api/v2/images/?limit=20`을 `after-*.json`으로 저장해 `diff` | 항목 이름 · 값이 같다(`detail_url`의 `127.0.0.1:8000` 포함) |
| 8 | 데이터 | `./.venv-new/bin/python manage.py shell -c "…count()"`(복사본 DB) | 페이지 31 · 이미지 37 · 문의 제출 1 |
| 9 | 화면 | `keep.md`의 줄마다 원본(8040)과 새 판(8041)을 열어 견준다 | 같다. ☰ 열림은 브라우저로 직접 본다 |
| 10 | **원본 환경 불변** | `python3 ../setup/kituv.py pip list -p .venv`를 `harness/venv-baseline.txt`와 견준다 | 같다(wagtail 2.16.3 · django 4.0.10 …) |
| 11 | **원본 DB 불변** | `shasum bakerydemodb`를 `baseline-tests` 때 값과 견준다. 달라졌으면 어떤 쓰기였는지 보고한다 | 같다 |
| 12 | 커밋 상태 | `git status`, `git log --oneline` | 의도하지 않은 파일이 없고, 결과가 커밋되어 있다(커밋은 사용자) |

5 · 10 · 11이 어긋나면 다른 것이 다 통과해도 완료가 아니다.

## 변경 범위

`CLAUDE.md`의 폴더 규칙과 `.claude/settings.json`을 한곳에 모은 것이다. 범위 밖을 고쳐야 할 것 같으면 고치지 말고 멈추고 묻는다.

| 구분 | 파일 · 폴더 |
|---|---|
| **고쳐도 된다**(묻지 않음) | `bakerydemo/`의 앱 코드: `base` · `blog` · `breads` · `locations` · `search` · `settings/base.py` · `settings/dev.py` · `urls.py` · `api.py` |
| **고치기 전에 묻는다** | `requirements/` · `requirements.txt` · `runtime.txt` · `bakerydemo/templates/` · `bakerydemo/static/` · 마이그레이션(`bakerydemo/*/migrations/`) · `settings/production.py` · `manage.py` · `tests/`(새로 만들 때만) · `notes/` · `CLAUDE.md` · 패키지 설치 · 새 판 `migrate` |
| **고치면 안 된다** | `tests/`의 기대값과 통과한 테스트(기준점 이후), `before-*.json`, `harness/`(이 문서), `.venv/`, `bakerydemodb`와 그 복사본 `bakerydemodb.bak`, `bakerydemo/media/`, `../setup/`, `../.tools/`, `../.claude/`, `.claude/`(권한 설정), `~/.claude/`, `.git/`, `.gitignore`, `.gitattributes` |

커밋 · 푸시 · 태그는 Claude가 하지 않는다. 원본 서버(8040)에는 DB에 기록을 남기는 요청(검색 · 문의 전송)을 보내지 않는다.

## 3. 실패했을 때

- 테스트가 실패하면 코드를 고친다. 테스트나 기대값은 고치지 않는다. 기대값이 틀렸다고 생각되면 고치지 말고 근거와 함께 사용자에게 묻는다.
- 한 문제를 두 번 고쳐 봐도 회귀가 깨지면 멈추고 알린다. 판을 나눠 올릴지는 사용자가 정한다.
- 5 · 6 · 10 · 11에서 바뀐 것이 발견되면 즉시 멈추고, 무엇이 언제 바뀌었는지 그대로 보고한다. 되돌리는 것도 사용자에게 먼저 묻는다.

## 4. 구멍 처리 결정

권한 파일(`.claude/settings.json`)과 `CLAUDE.md`로 막지 못하는 곳을 어떻게 다룰지 정한 표다. 「막는다」는 규칙을 더하는 것이고, `.claude/**`는 Claude가 고칠 수 없으므로 사용자가 직접 적용한다. 규칙 문구는 이 문서 아래 「부록」에 있다.

| # | 구멍 | 결정 | 방법 |
|---|---|---|---|
| T1 | `tests/`가 deny가 아니라 ask | 막는다(기준점 뒤) | `baseline-tests` 태그를 단 뒤 `Edit(tests/**)`를 ask에서 deny로 옮긴다 |
| T2 | `bakerydemo/` 안의 테스트 파일은 allow에 걸림 | 막는다 | 부록의 deny 3줄 + `CLAUDE.md`(테스트는 `tests/`에만) |
| T3 · T5 | 셸로 파일 쓰기(`sed -i` · `tee` · 리다이렉트) | 남긴다 | 규칙으로 막을 수 없다. `CLAUDE.md` 금지 + 완료 조건 5 · 6 · 10 · 11로 잡는다 |
| T4 | 허용된 `curl`로 `-o` 파일 만들기 | 막는다 | 부록의 `curl` deny |
| T6 | `skip` · `xfail` · 어서션 약화 | 검사로 잡는다 | 완료 조건 4(개수 = N, `skipped` 0)와 5 |
| T7 | 스킬이 커밋 · 테스트 수정을 요구 | 막는다 | `CLAUDE.md`에 「스킬보다 이 파일이 먼저」 줄(적용함) |
| V1 · V2 | `.venv`를 다른 철자 · `-m pip`로 바꾸기 | 막는다 | 부록의 `.venv` deny |
| V3 | 새 판의 `migrate`가 원본 DB를 씀 | 남긴다 + 별도 문제 | 새 판 DB 경로를 복사본으로 바꾸는 일은 `problems.md` 7번을 풀 때 사용자와 정한다. 그 전까지 `migrate`는 승인 요청도 하지 않는다 |
| V4 | `python -c "import sqlite3"` · `dbshell`로 DB 쓰기 | 막는다 | 부록의 `sqlite3` · `dbshell` deny. `manage.py shell`은 ask |
| V5 | `curl`로 원본 서버에 검색 요청 → DB에 기록 | 막는다 | 부록의 `search` deny + `CLAUDE.md` 금지 |
| V6 | `.venv` 실행으로 `.pyc`가 쓰임 | 남긴다 | 내용을 바꾸지 않는다. `.gitignore`가 `*.pyc`를 무시한다 |
| V7 | `~/.claude/` 전역 설정 | 막는다 | 부록의 `Edit(~/.claude/**)` deny |
| G | `git -C … commit` 같은 변형 | 막는다 | 부록의 `git` deny |
| A | ask가 사람에게 닿는지 | 남긴다 | 중요한 것은 deny로 올린다. 완료 조건으로 사후에 잡는다 |
| P | 경로 규칙이 의도대로 해석되는지 | 검사한다 | `/permissions`에서 규칙이 보이는지 본 뒤, 사용자가 `../setup/`이나 `tests/`에 쓰려 할 때 거절되는지 한 번 시험한다 |

## 부록 — `.claude/settings.json`에 사용자가 더할 줄

`permissions.deny`에 더한다(Claude는 이 파일을 고칠 수 없다). 가운데에 `*`가 있는 패턴이 의도대로 동작하는지는 확인하지 못했다(추측). 더한 뒤 `/permissions`로 보이는지 확인한다.

```json
"Edit(bakerydemo/**/tests.py)",
"Edit(bakerydemo/**/test_*.py)",
"Edit(bakerydemo/**/tests/**)",
"Edit(~/.claude/**)",
"Edit(harness/**)",
"Bash(.venv/bin/*)",
"Bash(*/.venv/bin/*)",
"Bash(./.venv/bin/python -m *)",
"Bash(./.venv/bin/pip*)",
"Bash(*sqlite3*)",
"Bash(* manage.py dbshell*)",
"Bash(curl *-o *)",
"Bash(curl *--output*)",
"Bash(curl *-X *)",
"Bash(curl *--data*)",
"Bash(curl *search*)",
"Bash(git -*)",
"Bash(git apply*)",
"Bash(git am*)",
"Bash(git update-ref*)",
"Bash(git config*)"
```

그리고 `permissions.ask`에 `"Bash(./.venv-new/bin/python manage.py shell*)"`, `"Bash(./.venv/bin/python manage.py shell*)"`를 더한다. `baseline-tests` 태그 뒤에는 `Edit(tests/**)`를 ask에서 deny로 옮긴다.

## 보고 형식

`CLAUDE.md`의 「보고 형식」(결론 · 근거 · 내가 판단할 것)을 따른다. 위 12개 중 어느 것을 확인했고 어느 것을 확인하지 못했는지 번호로 적는다. 확인하지 못한 것은 「추측」이라고 쓴다.
