# 전후 비교 보고 — 완료 조건에 왔는가

작성 2026-12-14. **확인만 했고 아무것도 고치지 않았다.** 근거는 이 보고를 쓰려고 실행한 명령과 그 출력이다. 실행하지 못했거나 직접 봐야 하는 것은 「미확인」으로 적고, 보는 방법을 §6에 모았다.

## 0. 결론

| 완료 조건(request.md §5) | 판정 | 한 줄 이유 |
|---|---|---|
| ① Wagtail 8.1 · Django 6 · Python 3.12로 돈다 | **참** | `.venv312`가 Wagtail 8.1.1 · Django 6.1.4 · Python 3.12.16, 충돌 없음 |
| ② 기능 중심 테스트가 모두 통과하고 화면이 원본과 같다 | **테스트는 참, 화면은 일부 미확인** | 21개 통과(건너뜀 0 · 개수 그대로). 브라우저로 보는 줄은 아직 한 줄도 못 봄 |
| ③ API 응답과 DB 데이터(페이지 31 · 이미지 37)가 그대로다 | **복사본에서만 참, 실 DB는 아직** | 실 DB(`bakerydemodb`)는 올리지 않았다. 올린 것은 복사본이다 |
| ④ 기준점과 올린 결과가 커밋되어 있다 | **거짓** | 기준점은 커밋됨. 올린 결과(앱 코드 등 28개 항목)는 미커밋 |

**끝났다고 말할 수 없다.** 남은 것: 실 DB 올리기, 올린 결과 커밋, 화면 확인. `notes/decisions.md`는 아직 없다(§5).

## 1. 판 (원본 ↔ 지금)

| 항목 | 원본(`.venv`) | 지금(`.venv312`) | 근거 명령 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | `./.venv/bin/python --version` · `./.venv312/bin/python --version` |
| Django | 4.0.10 | 6.1.4 | `python3 ../setup/kituv.py pip list -p <환경>` |
| Wagtail | 2.16.3 | 8.1.1 | 같음 |
| Pillow | 9.5.0 | 13.0.0 | 같음 |
| DRF · taggit · modelcluster · treebeard · filter · Willow | 3.15.1 · 2.1.0 · 5.3 · 4.7.1 · 21.1 · 1.4.1 | 3.18.3 · 6.1.0 · 6.5.1 · 5.3.1 · 26.2 · 1.12.0 | 같음 |
| 새로 생긴 것 | - | `wagtail-modeladmin` 2.5.0, `setuptools` 80.10.2(지금은 쓰이지 않음) | 같음 |
| 의존성 충돌 | - | 없음: `uv pip check` → `All installed packages are compatible` | `../.tools/bootstrap/bin/uv pip check --python .venv312/bin/python` |
| 시스템 점검 | - | `System check identified no issues (0 silenced).` | `./.venv312/bin/python manage.py check` |

달라진 줄: 모두 목표대로 올라갔다. 유저가 보는 결과와 직접 관계 없음.
참고: `CLAUDE.md` · `CONTRACT.md`는 새 환경 이름을 `.venv-new`로 적었지만 실제로는 `.venv312`다.

## 2. 기능 중심 테스트

| 항목 | 원본(고정 시점) | 지금 | 근거 명령과 출력 |
|---|---|---|---|
| 개수 | 21 | 21 | `grep -c "    def test_" tests/test_keep_features.py` → 21, `git show baseline-tests:tests/test_keep_features.py \| grep -c …` → 21 |
| 결과 | `Ran 21 tests … OK` | `Ran 21 tests … OK` | 원본: `legacy-start` 코드를 `git archive`로 스크래치에 풀고 `.venv`로 실행. 지금: `./.venv312/bin/python manage.py test -v 2` |
| 건너뜀 · 예상 실패 | 0 | 0 | `skipped` 출력 없음, `grep -nE "skip\|xfail\|expectedFailure" tests/*.py` 결과 없음 |
| 기준점 대비 `tests/` | - | **2개 파일이 다름(사용자 결정)** | `git diff --stat baseline-tests -- tests/` → `tests/expected/search.json 10 ----------`, `tests/test_keep_features.py 6 +++++-` |

**기준점(`baseline-tests` = `23135b2`)과 달라진 곳은 이것뿐이다.** 기대값 쪽 변경은 삭제만 있다.
- `search.json`: `bread` 결과에서 Bagel(글자 1줄 + 링크 1개), `akranes` 결과에서 Bazin(글자 1줄 + 링크 1개)을 뺐다.
- `test_keep_features.py`: T07의 빵 기대 목록에서 `/breads/bagel/` 제거, 머리말에 B5 기록.

나머지 기대값 파일 10개와 `helpers.py` · `observe.py` · `__init__.py`는 기준점 그대로다(`git diff`에 나타나지 않음).

## 3. 화면 (keep.md 줄마다)

원본은 `tests/expected/`(원본이 낸 출력)이고, 지금은 올린 **복사본 DB**를 `.venv312`로 렌더링한 결과다. 명령은 모두 `./.venv312/bin/python scratchpad/screens.py`(Django 테스트 클라이언트)와 `scratchpad/migrated_check.py`(`tests/expected/`와 10개 묶음 비교)다.

| keep.md 줄 | 원본 | 지금(복사본) | 서버에서 확인 | 화면(브라우저) | 유저가 보는 결과가 달라졌나 |
|---|---|---|---|---|---|
| 1 메뉴 | `/breads/ /locations/ /blog/ /gallery/ /contact-us/ /about/`, 모두 200 | 같음 | 확인 | **미확인** | 아니오 |
| 1 ☰ 단추 | `navbar-toggle`, `data-toggle="collapse"`, jQuery 1.12.4 · bootstrap.min.js | 같음(`True collapse True` + 스크립트 2개) | 마크업만 확인 | **미확인(열림)** | 아니오 |
| 2 블로그 순서 | Icelandic → Desserts → Bread and Circuses → Joy of Soda → Sliced Bread → Wild Yeast | 같음 | 확인 | **미확인** | 아니오 |
| 2 태그 yeast | wild-yeast · bread-circuses · joy-baking-soda 3개 | 같음 | 확인 | **미확인(클릭)** | 아니오 |
| 3 빵 | anadama-bread: Origin United States (New England), Type Yeast bread, 11개 | 같음 | 확인 | **미확인** | 아니오 |
| 4 매장 | `MON: 8 a.m. - 6 p.m. …`, 시각 고정 3종에서 문구 같음 | 같음 | 확인 | **미확인** | 아니오 |
| 5 검색 `bread` | 글 4개 + **빵 2개(Bagel · Black bread)** | 글 4개 + **빵 1개(Black bread)** | 확인 | **미확인** | **예 — Bagel이 사라짐** |
| 5 검색 `akranes` | Location: Akranes + **Bread Bazin** | Location: Akranes | 확인 | 미확인 | **예 — Bazin이 사라짐** |
| 5 매장 이름 검색 | akranes · hof · höfn · reykjavik · selfoss · vik 각각 해당 매장. `new york` · `london` · `wellington`은 「No results found」(원본의 버그 B1) | 같음 | 확인 | **미확인** | 아니오(B1은 원본과 같음) |
| 6 문의 | 항목 5개, 모두 필수, 보내면 `Thanks!` | 같음 | **테스트용 DB로** 확인(T09). 복사본에는 보내지 않음 | **미확인(전송)** | 아니오 |
| 7 API `/api/v2/pages/` | `total_count` 30, 첫 항목 60 HomePage, 둘째 3 BreadsIndexPage, 항목 이름 `id meta title`, meta 키 6개 | 같음(항목 이름 · 순서 · 값 포함) | 확인 | (화면 아님) | 아니오 |
| 7 이미지 · 문서 API | 이미지 37, 문서 0, `limit cannot be higher than 20` | 같음 | 확인 | (화면 아님) | 아니오 |
| 8 데이터 | 페이지 31, 이미지 37 | 31 · 37 | 확인(§4) | (화면 아님) | 아니오 |

`migrated_check.py` 출력: `menu · burger · blog_list · blog_tags · breads · locations · search · contact_form · api · data_counts` 10개 모두 `SAME`(검색은 수정된 기대값 기준).

**HTML이 달라진 곳(유저가 보는 결과는 같을 것으로 보지만 눈으로는 아직 못 봄):**
- 아이콘: 원본의 `{% load wagtailfontawesome %}{% fontawesome_css %}`를 `<link rel="stylesheet" href="{% static 'wagtailfontawesome/css/fontawesome.css' %}">`로 바꿨다. 주소(`/static/wagtailfontawesome/css/fontawesome.css`)와 파일은 같다. 근거: 복사본 홈 HTML에 그 링크가 있고(`True`), 정적 파일 탐색기가 CSS와 글꼴 `woff2`를 찾는다(`True True`). **실제로 아이콘이 그려지는지는 미확인.**

## 4. 데이터

| 항목 | 원본(실 DB `bakerydemodb`, 지금도 옛 상태) | 올린 복사본(`db312.sqlite3`) | 근거 명령 |
|---|---|---|---|
| 페이지 | 31 | 31 | `python3 scratchpad/dbstats.py <DB>`(읽기 전용 sqlite) |
| 이미지 | 37 | 37 | 같음 |
| 문의 제출 | 1 | 1 | 같음 |
| 태그 | 13 | 13 | 같음 |
| 본문(StreamField) 8개 테이블 지문 | (기준) | **모두 같음** | `stats_before.json` ↔ `stats_after.json` → `본문 지문 동일: True` |
| 검색 기록(Query) | 5건 | 옮기는 중 0으로 비었다가 **저장본으로 복원해 5건** → 이후 내가 화면 확인을 하다 9건 늘어 **14건**(복사본에서만) | 아래 |
| 검색 색인 | 72개 | `update_index`로 72개 다시 만듦 | `manage.py update_index --settings=rehearsal312` → `indexed 72 objects` |
| 실 DB 상태 | `shasum` 앞 16자리 `6216107e113d74cd`, `django_migrations` 185줄, wagtailcore 마지막 `0001_squashed_0016…` | - | `shasum -a 256 bakerydemodb`, 읽기 전용 sqlite |

- **실 DB는 처음과 같다(아직 올리지 않음).** 백업 `bakerydemodb.bak`도 없다.
- 검색 기록이 올리는 동안 비는 것은 `gap.md` 66번이 말한 위험이 맞았다. 저장본은 `scratchpad/search_history.json`(10행).
- 실 DB의 검색 기록 5건 중 `bread` · `zzzzqq`는 내가 앞서 원본 서버에서 검색하다 남긴 것이다(전에 알린 내용).
- 권한 이름 중복 4건(`*_pagerevision` ↔ `*_revision`): 복사본 `migrate` 마지막에 `RuntimeError: 4 permission rename conflict(s) detected`가 났고, `migrate`를 한 번 더 하자 「No migrations to apply」로 정리되었다. 참조하는 그룹 권한은 0건. 사용자 화면과 관련 없음(관리 화면 쪽).

## 5. 커밋

| 항목 | 값 | 근거 명령 |
|---|---|---|
| 기준점 | `harness-v1`(`2a099de`) · `baseline-tests`(`23135b2`) · `legacy-start`(`8ffc78e`) | `git show-ref --tags`, `git log --oneline` |
| 올린 결과 | **미커밋**: 수정 25개(앱 코드 · 설정 · 마이그레이션 8개 · 예제 데이터 · `head.html` · `requirements/base.txt` · `tests/` 2개), 새 파일 3개(`base/migrations/0007…`, `blog/migrations/0004…`, `static/wagtailfontawesome/`) | `git status --short` |
| `notes/decisions.md` | **없음** | `ls notes/decisions.md` → No such file |
| `notes/report.md` | 이 문서(새 파일) | - |

내가 내린 판단 기록(`decisions.md`)이 없어서, 아래 결정은 대화에만 남아 있다. 사용자가 적을 후보:
1. 한 번에 올림을 유지한다(복사본 마이그레이션 성공, 본문 지문 동일).
2. 검색 기대값 2곳(Bagel · Bazin)을 고친다(2.16의 `object_id` 충돌 버그를 새 판이 고침. 버그를 되살리지 않는다).
3. `wagtailfontawesome`을 빼고 CSS · 글꼴을 `static/`으로 옮긴다(1.2.1이 `wagtail.core`를 import해 Wagtail 8에서 안 뜸).
4. 예제 데이터(`bakerydemo.json`)를 새 형식으로 고친다(검색 모델 라벨, 권한 6곳, 페이지 31곳의 `locale`).
5. 검색 기록은 올리기 전에 빼 두었다가 다시 넣는다.

## 6. 확인하지 못한 줄 — 내가 직접 보는 방법

| 확인하지 못한 것 | 이유 | 보는 방법 |
|---|---|---|
| **실 DB(`bakerydemodb`) 올리기** | 시키지 않았고, 올리는 중 난 에러 원문도 못 받았다 | 서버(8040)가 꺼져 있는지 확인 → `cp bakerydemodb bakerydemodb.bak` → `./.venv312/bin/python manage.py migrate` → 끝에 `RuntimeError: …permission rename conflict`가 나면 `migrate`를 한 번 더 → `manage.py loaddata <검색 기록 저장본>` → `manage.py update_index`. 실패하면 `cp bakerydemodb.bak bakerydemodb`로 되돌린다 |
| **화면 전부**(브라우저로 눌러 보기: ☰ 열림, 태그 클릭, 검색 입력, 문의 전송, 아이콘이 그려지는지, 모양 비교) | 브라우저 확장이 연결되지 않았다 | 복사본 DB로 서버를 띄운다: `PYTHONPATH=/private/tmp/claude-501/s/214459375192/scratchpad ./.venv312/bin/python manage.py runserver 8041 --settings=rehearsal312`. 원본(8040)과 `http://127.0.0.1:8041/`을 나란히 열어 keep.md의 줄마다 눌러 본다. 문의 전송은 이 8041(복사본)에서만 한다 |
| 그림 표시 | 테스트는 글자와 링크만 비교한다. Pillow 13의 변환 파일(`/media/images/…`)이 정상인지 못 봤다 | 8041에서 홈 · 빵 · 블로그의 그림이 보이는지 확인한다 |
| 관리 화면(`/admin/`) | 범위 밖 | 필요하면 8041에서 `/admin/`이 열리는지만 본다 |
| 운영 설정(`production.py` · `requirements/production.txt`) | 범위 밖. 2019년 묶음이 새 Django에서 되는지는 시험하지 않았다(추측) | - |
| 올리는 중 난 에러 | 원문이 전달되지 않았다 | 명령과 마지막 `Traceback`까지 붙여 주면 원인부터 본다 |

## 7. 받아들일지 정할 것

1. **검색 결과 2건**(`bread`에서 Bagel, `akranes`에서 Bazin이 사라짐): 유저가 보는 결과가 **달라진다.** 원본이 id가 같은 이미지에 속아 잘못 돌려주던 것이 고쳐진 것이다. 이미 기대값은 수정했다. 받아들이면 `keep.md` 5번 줄(「빵(bagel · black-bread)」)과 `decisions.md`에 이유와 함께 적는다.
2. 올린 결과를 커밋할 때 기준점과 섞이지 않게 `tests/`의 기대값 수정은 별도 커밋으로 하는 것을 권한다.
3. 이 보고서의 ③ 데이터와 ④ 커밋을 참으로 만들려면: 실 DB 올리기 → 올린 결과 커밋 → 화면 확인.
