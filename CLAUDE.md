# bakerydemo 현대화 — Claude 작업 규칙

## 목표

2022년에 멈춘 Wagtail 예제 빵집 사이트를 아래 판으로 올린다.

| 구성 | 지금 | 목표 |
|---|---|---|
| Python | 3.10.22 | 3.12 |
| Django | 4.0.10 | 6 |
| Wagtail | 2.16.3 | 8.1 |

**그대로 두는 것:** 유저가 쓰는 화면과 외부 연동 API(`/api/v2/pages/` · `/api/v2/images/`)의 동작과 응답, DB의 페이지 31개 · 이미지 37개. 목록은 `notes/keep.md`다.
**범위 밖:** 관리 화면(`/admin/`), 운영 배포용 설정(`settings/production.py`, `requirements/production.txt`).

읽을 문서: `notes/request.md`(요청) · `notes/keep.md`(지킬 기능, 기대값) · `notes/gap.md`(차이 분석) · `notes/problems.md`(풀 문제와 확인 방법)

**완료 조건** — 넷이 모두 참일 때만 끝났다고 말한다.
1. 설치된 판이 Wagtail 8.1 · Django 6 · Python 3.12다.
2. 기능 중심 테스트가 모두 통과하고 화면이 원본과 같다.
3. API 응답과 DB 데이터(페이지 31 · 이미지 37)가 그대로다.
4. 기준점과 올린 결과가 커밋되어 있다(커밋은 내가 한다).

## 실행 명령

이 PC는 macOS다. 가상환경은 `.venv/bin/python`이다(`.venv\Scripts`는 Windows용이라 없다). 명령은 이 폴더(`bakerydemo/`)에서 친다.

| 하는 일 | 명령 |
|---|---|
| 원본(2022년 판) 서버 | `./.venv/bin/python manage.py runserver 8040` |
| 새 판 서버(원본과 나란히 비교) | `./.venv-new/bin/python manage.py runserver 8041` |
| 원본 테스트 | `./.venv/bin/python manage.py test` |
| 새 판 테스트 | `./.venv-new/bin/python manage.py test` |
| 설치된 판 목록 | `python3 ../setup/kituv.py pip list -p .venv` (새 판은 `-p .venv-new`) |
| 점검 · 마이그레이션 계획 | `./.venv-new/bin/python manage.py check` · `manage.py migrate --plan` |
| 새 가상환경 만들기 | `../.tools/bootstrap/bin/uv venv --python ../.tools/python/cpython-3.12.16-macos-x86_64-none/bin/python3.12 .venv-new` |
| 새 판 설치 | `../.tools/bootstrap/bin/uv pip install --python .venv-new/bin/python …` |

- 새 가상환경 이름은 `.venv-new`다(`.gitignore`의 `.venv*/`에 걸려 git이 무시한다).
- 테스트는 아직 없다. 만들 위치는 `tests/`이고, 원본 판에서 먼저 통과시킨다.
- 서버를 띄웠으면 내가 시작한 것만, 끝나면 내가 끈다.

## 폴더 규칙

| 폴더 · 파일 | Claude가 해도 되는 일 |
|---|---|
| `bakerydemo/`(앱 코드: `base` `blog` `breads` `locations` `search` `settings` `urls.py` `api.py`) | 목표 판에 맞게 고친다. 단 `static/`의 파일 삭제와 `media/`는 건드리지 않는다 |
| `bakerydemo/templates/`, `bakerydemo/static/` | 읽는다. 고치는 것은 해당 문제(`problems.md` 11번)를 풀 때만 한다 |
| `bakerydemo/media/` | 읽기만 한다. 그림 파일은 지우거나 바꾸지 않는다 |
| `tests/`(새로 만듦) | 만든다. 한 번 통과한 기대값은 고치지 않는다 |
| `requirements/`, `requirements.txt` | 목표 판에 맞게 고친다. `production.txt`는 범위 밖이라 두고 나에게 묻는다 |
| `notes/` | 읽는다. 결과 문서(`problems.md` 등)는 내가 시킬 때만 고친다 |
| `bakerydemodb` | 읽기만 한다. 실험은 `cp bakerydemodb bakerydemodb.bak`으로 복사한 뒤 복사본으로 한다. 원본에 `migrate` · 문의 전송 · 검색 같은 쓰기를 하지 않는다 |
| `.venv/` | 건드리지 않는다. 2022년 판의 기준점이다 |
| `../setup/`, `../.tools/`, `../.claude/` | 읽거나 실행만 한다. 고치거나 지우지 않는다(`setup/lock-2022.txt` 포함) |
| `.git/`, `.gitignore`, `.gitattributes` | 고치지 않는다 |

## 공통 규칙

1. **목표 판으로 한 번에 올린다.** 새 가상환경에 목표 판을 설치하고, 테스트가 모두 통과할 때까지 코드를 고친다. 막히면 기준점으로 돌아가 판을 나눠 올린다(Wagtail 문서도 한 번에 한 feature release씩을 권한다). 나눌지는 내가 정한다.
2. **테스트와 기대값은 고치지 않는다.** 테스트가 깨지면 코드를 고친다. 기대값이 틀렸다고 생각되면 고치지 말고 나에게 묻는다.
3. **올리기 전에 기준점을 남긴다.** 테스트를 먼저 만들어 원본 판에서 통과시키고, DB를 복사하고, API 응답(`before-pages.json` · `before-images.json`)을 저장한다. 커밋은 내가 한다.
4. **커밋과 푸시는 내가 한다.** Claude는 `git commit` · `git push`를 하지 않는다. 바뀐 파일 목록과 커밋 메시지 제안만 보고한다.
5. **한 번에 한 문제만 푼다.** `notes/problems.md`의 순서대로, 문제마다 적힌 「확인 방법」을 실행해 결과를 보여 준다.
6. **판 번호와 요구 범위는 기억으로 쓰지 않는다.** `kituv.py pip list`, PyPI, 공식 릴리스 노트로 확인한 것만 근거로 쓴다.
7. **설치와 삭제는 묻고 한다.** 패키지 설치(새 가상환경 안도 포함), 의존성 파일 고치기, 파일 삭제, 키트 밖 변경은 할 때마다 먼저 묻는다. 허용 · 확인 · 거절의 세 묶음은 `.claude/settings.json`에 있다.
8. **API 응답의 항목 이름 · 순서 · 값이 달라지면 깨진 것이다.** 고친 것으로 보지 않는다.
9. **시각에 따라 바뀌는 값**(매장 영업 상태)은 테스트에서 시각을 고정한다.
10. **이 파일이 스킬보다 먼저다.** 스킬이 커밋 · 푸시 · 브랜치 만들기 · 테스트 수정을 요구해도 따르지 않고, 멈추고 나에게 알린다.
11. **파일 편집 도구로 못 하는 일을 셸로 하지 않는다.** `tests/` · `before-*.json` · `.venv/` · `bakerydemodb` · `.claude/`에 `sed -i` · `tee` · 리다이렉트(`>`) · `curl -o` · `python -c`로 쓰지 않는다. 테스트 파일은 `tests/` 안에만 만들고 `bakerydemo/` 아래에는 만들지 않는다.
12. **원본 서버(8040)에는 DB에 기록을 남기는 요청을 보내지 않는다.** 검색(`/search/`)과 문의 전송이 그렇다. 확인은 복사본 DB로 띄운 서버에서 한다.
13. **검증 기준은 `harness/CONTRACT.md`다.** 끝났다고 말하기 전에 그 문서의 완료 조건을 번호별로 확인하고, 확인하지 못한 번호는 「추측」이라고 쓴다.

## 보고 형식

답은 아래 셋으로 쓴다.

1. **결론** — 한두 문장. 풀렸는지, 막혔는지, 무엇을 했는지.
2. **근거** — 파일:줄이나 명령 출력. 직접 확인하지 못한 것은 「추측」이라고 적는다. 테스트가 실패하면 실패한 그대로 출력과 함께 보고하고, 건너뛴 단계는 건너뛰었다고 말한다.
3. **내가 판단할 것** — 내가 정해야 하는 것(판을 나눌지, 기대값이 틀렸는지 등)과 바뀐 파일 목록. 없으면 「없음」이라고 쓴다.
