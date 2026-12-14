# 풀 문제

`notes/gap.md`(차이 분석)와 `notes/keep.md`(지킬 기능)에서 골랐다. 문제 하나에 넷을 적었다: **문제 · 근거 · 완료 상태 · 확인 방법**.
목표는 Wagtail 8.1 · Django 6 · Python 3.12다. 아래 명령의 `<새 py>`는 새 가상환경의 `bin/python`이다. 시작하기 전에 `cp bakerydemodb bakerydemodb.bak`으로 DB를 복사해 둔다.
순서는 풀어야 하는 차례다. 1번이 안전망이고, 2~5번이 서버를 뜨게 하고, 6~11번이 기능을 지킨다.

## 1. 기능을 지킬 테스트가 없다

- **문제:** 테스트가 하나도 없어서 올리다 깨져도 무엇이 깨졌는지 모른다. 올리기 전에 `keep.md`의 기능을 현재 판에서 통과하는 테스트로 고정해야 한다. 외부 연동 API 응답은 올리기 전에 저장해 둔다.
- **근거:** `notes/request.md` 3장 「테스트 0개」. 저장소에 `tests*.py` · `test_*.py`가 없다(`find . -path ./.venv -prune -o -name "test*.py" -print`의 결과가 비어 있다). `notes/keep.md` 표 전체가 기대값이다
- **완료 상태:** `keep.md`의 줄마다 테스트가 있고, 현재(2022년) 판에서 모두 통과한 상태로 커밋되어 있다. `before-pages.json` · `before-images.json`이 저장되어 있다
- **확인 방법:** `.venv/bin/python manage.py test`가 「OK」를 내고 테스트 개수가 0이 아니다. `git log --oneline`에 테스트 커밋이 보인다. `ls before-pages.json before-images.json`

## 2. 판 범위가 목표 밖이다 (Python · Django · Wagtail · 의존 패키지)

- **문제:** Python 3.10, Django 4.0.10, Wagtail 2.16.3과 의존 패키지 8개가 Wagtail 8.1이 요구하는 범위 밖이다: modelcluster `>=6.5,<7`, taggit `>=5,<7`, treebeard `>=4.8,<6`, DRF `>=3.18,<4`, django-filter `>=23.3`, draftjs-exporter `>=7.3,<8`, beautifulsoup4 `>=4.13.3,<5`, Willow `>=1.11,<2`. laces · modelsearch · django-tasks 등은 새로 필요하다. Pillow 9.5는 Python 3.12용 설치 파일이 없다
- **근거:** `gap.md` 「패키지」 줄 전체. `requirements/base.txt:1,3`, `runtime.txt:1`. 지금 판은 `python3 ../setup/kituv.py pip list -p .venv`. 요구 범위는 PyPI `wagtail/8.1`의 `requires_dist`와 Wagtail 지원 표(`docs.wagtail.org/en/stable/releases/upgrading.html`)
- **완료 상태:** 새 가상환경이 Python 3.12.x · Django 6.x · wagtail 8.1이고, 위 패키지가 요구 범위 안이며 `pip check`에 충돌이 없다
- **확인 방법:** `python3 ../setup/kituv.py pip list -p <새 가상환경>`에서 판 번호를 읽는다. `<새 py> --version`이 3.12.x다. `uv pip check --python <새 py>`가 「All installed packages are compatible」다

## 3. 옛 import 경로와 옛 패널을 쓴다

- **문제:** `wagtail.core`는 5.0에서, `edit_handlers`와 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`은 5.0에서 제거되었다. 코드 9개 파일과 앱 목록이 아직 옛 이름을 쓴다
- **근거:** `gap.md` 「코드」 첫 세 줄. `urls.py:9`, `blog/models.py:13-18`, `breads/models.py:7-14`, `locations/models.py:9-13`, `base/models.py:8-19`, `base/blocks.py:3`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`. 문서: `…/releases/3.0.html`, `…/releases/5.0.html`
- **완료 상태:** 마이그레이션을 뺀 코드에서 옛 이름이 한 줄도 없고, 앱 목록이 `'wagtail'`이다
- **확인 방법:** `grep -rn "wagtail\.core" bakerydemo --include="*.py" | grep -v migrations`와 `grep -rnE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo --include="*.py"`가 둘 다 비어 있다. `grep -n "'wagtail'" bakerydemo/settings/base.py`에 줄이 나온다

## 4. 마이그레이션 8개가 옛 경로를 import한다

- **문제:** `base` · `blog` · `breads` · `locations`의 마이그레이션 8개(36곳)가 `wagtail.core`를 직접 import해서 옛 경로가 사라지면 `migrate`와 테스트용 DB 만들기가 막힌다. 고치는 방법은 아직 정하지 못했다(추측)
- **근거:** `gap.md` 「코드」 마이그레이션 줄. `base/migrations/0001_initial.py:8-9`, `0002_auto_20170329_0055.py`, `blog/migrations/0001_initial.py` · `0003_auto_20170329_0055.py`, `breads/migrations/` 같은 2개, `locations/migrations/` 같은 2개
- **완료 상태:** 새 판에서 복사본 DB로 `migrate`가 오류 없이 끝나고, 모든 마이그레이션이 적용된 상태다
- **확인 방법:** `<새 py> manage.py migrate --plan`이 오류 없이 계획을 낸다. 복사본 DB에서 `<새 py> manage.py migrate` 뒤 `<새 py> manage.py showmigrations`에 `[ ]`(미적용)이 없다

## 5. 서버 시작을 막는 앱 · 패키지 · 설정

- **문제:** (가) `wagtail.contrib.modeladmin`이 6.0에서 제거됨(`wagtail-modeladmin`을 써야 함). (나) `wagtailfontawesome`이 `pkg_resources`를 쓰는데 Python 3.12 새 환경에는 없다. (다) debug-toolbar 3.8.1이 Django 6에서 되는지 모른다(추측). (라) 검색 설정의 `'INDEX'` 키가 8.0에서 제거됨(동작은 추측). (마) `USE_L10N`이 Django 5.0에서 제거됨(무시될 것으로 추측)
- **근거:** `gap.md` 패키지 · 코드의 해당 줄. (가) `settings/base.py:57`, `base/wagtail_hooks.py:1-2`, `…/releases/6.0.html`. (나) `settings/base.py:65`, `templates/includes/head.html:30-31`, 실행 로그 `wagtailfontawesome/wagtail_hooks.py:2`. (다) `requirements/base.txt:5`, `settings/base.py:66,78`, `urls.py:5,24`. (라) `settings/base.py:179-184`, `…/releases/7.2.html`, `…/8.0.html`. (마) `settings/base.py:152`, Django `…/releases/5.0/`
- **완료 상태:** 새 판에서 `manage.py check`가 경고 없이 통과하고 서버가 뜨며 홈이 200이다
- **확인 방법:** `<새 py> manage.py check`가 「System check identified no issues」다. `<새 py> manage.py runserver 8041`이 오류 없이 뜨고 `curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8041/`가 200이다. `grep -rn "contrib.modeladmin" bakerydemo`가 비어 있다

## 6. 검색이 깨질 수 있다 (`Query` 이동 · 색인 · 검색 기록)

- **문제:** `Query`가 5.0에서 `wagtail.contrib.search_promotions.models`로 옮겨졌고, 검색이 7.2에서 `modelsearch`로 옮겨졌다. 옛 import가 막히면 검색 전체가 실패하고, 올린 뒤 결과가 달라지거나 검색 기록(검색어 · 횟수)이 사라질 수 있다
- **근거:** `gap.md` 코드의 `Query` 줄, 검색 줄, 데이터의 검색 기록 · 색인 줄. `search/views.py:6,26-41`, `settings/base.py:44,179-184`, `…/releases/5.0.html`, `…/releases/7.2.html`. `keep.md` 검색 두 줄. DB의 검색어(chocolate · london · circus · bread)
- **완료 상태:** `/search/?q=bread`가 글 4개(bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread)와 빵 2개(bagel · black-bread)를 내고, 없는 단어는 「No results found」이며, 검색 기록 수가 올리기 전과 같다
- **확인 방법:** 브라우저로 `/search/?q=bread`와 `/search/?q=zzzzqq`를 연다. `grep -n "wagtail.search.models import Query" bakerydemo/search/views.py`가 비어 있다. 올리기 전후로 `manage.py shell -c "from wagtail.contrib.search_promotions.models import Query; print(Query.objects.count())"`를 비교한다(올리기 전 값은 옛 경로로 센다)

## 7. DB(페이지 · 이미지 · 본문 · 문의 제출)가 그대로여야 한다

- **문제:** 본문(StreamField) 열이 2.16의 텍스트에서 새 판의 JSON으로 바뀐다. 2.16 DB를 8.1로 한 번에 올릴 때 이 변환이 어떻게 되는지 문서에 없어 모른다(추측). 문서는 한 번에 한 feature release씩 올리라고 하고, 한꺼번에 올리면 `makemigrations`가 실패할 수 있다고 한다. 실패하면 판을 나눠 올린다
- **근거:** `gap.md` 데이터의 본문 · 한 번에 올리기 줄. `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, `base/migrations/0002_auto_20170329_0055.py`, `…/releases/upgrading.html`, `…/releases/3.0.html`, `…/releases/6.0.html`. `keep.md`의 「데이터」 줄과 기준 수치(페이지 31 · 이미지 37)
- **완료 상태:** 페이지 31개, 이미지 37개, 문의 제출 1건이 그대로이고, 블로그 · 빵 · 매장 본문이 비지 않았다
- **확인 방법:** `<새 py> manage.py shell -c "from wagtail.models import Page; from wagtail.images.models import Image; print(Page.objects.count(), Image.objects.count())"`가 `31 37`이다. 블로그 글 하나를 열어 본문이 보이는지 본다. 같은 shell에서 `from wagtail.contrib.forms.models import FormSubmission; print(FormSubmission.objects.count())`가 `1`이다

## 8. 외부 연동 API 응답이 달라질 수 있다

- **문제:** DRF가 3.15.1에서 3.18로, Wagtail API가 3.0~8.1을 거친다. 문서에는 기본 응답 항목의 변경이 적혀 있지 않지만 2.16 기준 문서는 읽지 못했다. 항목 이름과 값이 그대로일지는 추측이다
- **근거:** `gap.md` 코드의 API 줄. `bakerydemo/api.py:1-14`, `…/releases/4.0.html`, `…/releases/8.0.html`, `…/releases/8.1.html`. `keep.md` API 두 줄(첫 항목 `id` 60 `base.HomePage`, `meta.total_count` 30)
- **완료 상태:** 올린 뒤 `/api/v2/pages/`와 `/api/v2/images/` 응답의 항목 이름과 값이 올리기 전에 저장한 응답과 같다(`meta.detail_url`의 `127.0.0.1:8000`도 같다)
- **확인 방법:** 올리기 전에 `curl -s "http://127.0.0.1:8040/api/v2/pages/?limit=20" > before-pages.json`, 올린 뒤 같은 요청을 `after-pages.json`으로 저장해 `diff before-pages.json after-pages.json`이 비어 있다. 이미지도 같다

## 9. 블로그 · 빵 · 매장 화면이 달라질 수 있다

- **문제:** 태그 라이브러리가 2.1.0에서 5.0 이상으로 오르고, 원산지 · 종류 · 재료 · 영업시간 데이터가 마이그레이션을 거친다. 글 순서, 태그 필터, 원산지 · 종류, 영업시간이 달라질 수 있다. 매장 영업 상태 문구는 시각에 따라 바뀌어(판과는 무관) 비교 시각을 맞춰야 한다
- **근거:** `gap.md` 코드의 블로그 태그 · 빵 · 매장 줄. `blog/models.py:7,10,74,172-175,181-198`, `breads/models.py:104-123,182-184,197`, `locations/models.py:70-83,185-197`. `keep.md` 블로그 · 빵 · 매장 줄
- **완료 상태:** `/blog/`의 글 6개가 Icelandic → Desserts → Bread and Circuses → Joy of Soda → Sliced Bread → Wild Yeast 순서이고, `/blog/tags/yeast/`에 bread-circuses · joy-baking-soda · wild-yeast만 남으며, `/breads/anadama-bread/`가 Origin `United States (New England)`와 Type `Yeast bread`를 보이고, `/locations/new-york/`에 영업시간과 영업 상태 문구가 보인다
- **확인 방법:** 브라우저로 위 네 주소를 열어 `keep.md`의 값과 견준다. `/breads/`에 빵이 11개, `/locations/`에 매장이 6개 보인다

## 10. 문의 폼이 달라질 수 있다

- **문제:** 폼 모델과 제출 테이블이 마이그레이션을 거친다. 감사 화면과 제출 저장이 그대로일지는 추측이다. 실제 전송은 DB에 쓰므로 복사본 DB에서만 한다
- **근거:** `gap.md` 코드의 문의 줄. `base/models.py:330-367`, `templates/base/form_page_landing.html:10`, `settings/dev.py:5`. `keep.md` 문의 줄(`Thanks!`)
- **완료 상태:** 필수 항목을 채워 전송하면 「Thanks! We've received your message and will get back to you shortly.」가 뜨고 제출이 1건 늘며, 항목을 비우면 폼이 다시 나온다
- **확인 방법:** 복사본 DB로 서버를 띄운 뒤 브라우저로 `/contact-us/`에서 전송한다. 전송 전후로 `FormSubmission.objects.count()`가 1에서 2가 되는지 본다

## 11. 메뉴 · ☰ · 아이콘 · 그림이 달라질 수 있다

- **문제:** 메뉴 태그와 `self` 변수는 새 판에서 있는 것을 시험했지만 화면에서는 보지 않았다. ☰ 단추는 jQuery 1.12.4와 bootstrap.js 3.3.7이 열며, 판 올림과는 무관하지만 한 번도 화면에서 눌러 본 적이 없다. 아이콘은 `wagtailfontawesome`의 CSS에 기대고, 그림은 Pillow 13 변환 결과가 같을지 모른다(추측)
- **근거:** `gap.md` 템플릿 · 프런트의 줄. `templates/base.html:7,41-43`, `templates/includes/header.html:8-13,12`, `base/templatetags/navigation_tags.py:17,42,48,86`, `templates/includes/head.html:30-31`, `templates/includes/footer.html:10-27`, `templates/base/home_page.html:7,31,49`. `keep.md` 메뉴 두 줄
- **완료 상태:** 홈의 위 메뉴 6개가 모두 열리고, 창을 좁히면 ☰가 메뉴를 열고 닫으며, 푸터 아이콘이 보이고, 깨진 그림이 없다
- **확인 방법:** 브라우저로 메뉴 항목을 하나씩 누른다. 개발자 도구의 창 너비를 줄여 ☰를 누른다. 개발자 도구 「네트워크」에 404가 없다. 원본(8040)과 나란히 놓고 화면을 견준다
