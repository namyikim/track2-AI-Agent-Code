# 차이 분석 — 올리기를 막는 것과 깨질 위험

목표: Wagtail 8.1 · Django 6 · Python 3.12. 지금: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22(`bakerydemo/.venv`). 작성 2026-12-14. 저장소 파일은 고치지 않았다.

## 읽은 것과 확인 방법

| 표기 | 뜻 |
|---|---|
| 코드 | 저장소 파일을 읽음(`파일:줄`). 경로는 `bakerydemo/` 기준 |
| 문서 | 공식 문서를 읽음. Wagtail: `docs.wagtail.org/en/stable/releases/<판>.html`, `…/upgrading.html`. Django: `docs.djangoproject.com/en/dev/releases/<판>/` |
| PyPI | 패키지 메타데이터(`pypi.org/pypi/<패키지>/<판>/json`의 `requires_dist` · `requires_python`) |
| 목록 | `python3 ../setup/kituv.py pip list -p .venv` 출력(설치된 판) |
| 시험 | 임시 가상환경에서 Wagtail 8.1 · Django 6.1.4 · Python 3.12.16으로 import를 실행해 봄(아래 「알려 둘 일」 참고) |
| **추측** | 직접 확인하지 못했다. 확인 방법을 같은 줄에 적었다 |

**알려 둘 일:** 이번 지침은 「설치하지 말 것」인데, 앞서 저장소 밖 임시 폴더(`/private/tmp/claude-501/s/214459375192/scratchpad/probe312`)에 새 판을 설치해 「시험」 근거를 만들었다. 저장소의 `.venv`와 파일은 건드리지 않았다. 「시험」 칸은 그 결과이고, 문서와 PyPI 확인은 설치 없이 했다.

**문서가 사용자 계획과 어긋나는 점:** Wagtail 「Upgrading Wagtail」은 「한 번에 한 feature release씩」 올리라고 하고, Django · Python 올리기는 Wagtail과 「별도 단계」로 하라고 하며, 「한꺼번에 스키마 변경이 많으면 `makemigrations`가 실패할 수 있다」고 한다(`…/releases/upgrading.html`). 요청의 「한 번에 올린다」는 이 권고와 반대이고, 막힐 때 판을 나눠 올린다는 기준점 계획이 그 대비책이다. (문서)

## 표

| 구분 | 막는 것 / 깨질 위험 | 근거 | 확인 | 걸리는 keep.md 기능 |
|---|---|---|---|---|
| 패키지 | Python 3.10이 목표 판 범위 밖. Wagtail 8.1 지원 Python은 3.11~3.15, Django 6.0 · 6.1은 Python 3.12 이상 | `runtime.txt:1`(`python-3.10.2`), `.venv` 3.10.22, 목록. Wagtail 지원 표 `…/upgrading.html`, Django 6.0 · 6.1 릴리스 노트 | 문서 | 전부 |
| 패키지 | Django 4.0.10이 범위 밖. Wagtail 8.1은 Django 5.2 · 6.0 · 6.1을 지원. 지금 Wagtail 2.16은 Django 3.2 · 4.0만 지원 | `requirements/base.txt:1`(`>=4.0,<4.1`), 목록, `…/upgrading.html` 지원 표 | 문서 | 전부 |
| 패키지 | Wagtail 묶음 `>=2.16,<2.17` | `requirements/base.txt:3` | 코드 | 전부 |
| 패키지 | django-modelcluster 5.3, Wagtail 8.1은 `>=6.5,<7.0` 요구 | 목록, PyPI `wagtail/8.1` `requires_dist` | PyPI | 블로그(태그), 빵(재료) |
| 패키지 | django-taggit 2.1.0, Wagtail 8.1은 `>=5.0,<7` 요구 | 목록, PyPI `wagtail/8.1` | PyPI | 블로그(태그) |
| 패키지 | django-treebeard 4.7.1, Wagtail 8.1은 `>=4.8,<6.0` 요구 | 목록, PyPI `wagtail/8.1` | PyPI | 메뉴, 데이터(페이지 트리) |
| 패키지 | djangorestframework 3.15.1, Wagtail 8.1은 `>=3.18.0,<4.0` 요구 | 목록, PyPI `wagtail/8.1` | PyPI | 외부 연동 API |
| 패키지 | django-filter 21.1, Wagtail 8.1은 `>=23.3` 요구 | 목록, PyPI `wagtail/8.1` | PyPI | 외부 연동 API |
| 패키지 | draftjs-exporter 2.1.7, Wagtail 8.1은 `>=7.3.0,<8.0` 요구 | 목록, PyPI `wagtail/8.1` | PyPI | 본문 표시 |
| 패키지 | beautifulsoup4 4.9.3, Wagtail 8.1은 `>=4.13.3,<5` 요구 | 목록, PyPI `wagtail/8.1` | PyPI | 본문 표시 |
| 패키지 | Willow 1.4.1, Wagtail 8.1은 `>=1.11.0,<2` 요구(`heif` 추가 기능 포함) | 목록, PyPI `wagtail/8.1` | PyPI | 그림 표시 |
| 패키지 | Pillow 9.5.0은 Wagtail 8.1의 `>=9.1.0` 범위 안이지만 Python 3.12용 설치 파일이 없어 올려야 한다. Pillow 13.0.0은 Python 3.11 이상 | 목록, 1부 「묶인 의존성」 설명, PyPI `pillow/13.0.0` `requires_python` | PyPI(Pillow 9.5의 3.12 설치 파일 부재는 1부 설명 인용) | 그림 표시 |
| 패키지 | 지금 없는 패키지가 새로 필요: laces `>=0.1,<0.2`, modelsearch `>=1.3.2,<1.4`, django-tasks `>=0.9,<0.13`, swapper `>=1.4,<2`, pydantic `>=2,<3`, django-ninja `>=1.6.3,<2.0` | 목록(없음), PyPI `wagtail/8.1` | PyPI | 전부 |
| 패키지 | `wagtail.contrib.modeladmin`이 6.0에서 제거되고 별도 패키지 `wagtail-modeladmin`으로 옮겨짐(이 패키지 2.5.0은 `Wagtail>=7.0` 요구). 앱 목록과 훅 파일이 쓰고 있어 서버 시작이 막힌다 | `settings/base.py:57`, `base/wagtail_hooks.py:1-2`, `…/releases/6.0.html`(「Removal of ModelAdmin app」), PyPI `wagtail-modeladmin` | 문서 · PyPI · 시험(`No module named 'wagtail.contrib.modeladmin'`) | 서버 시작(관리 화면용이지만 시작을 막음) |
| 패키지 | django-debug-toolbar 3.8.1 묶음 `>=3.2,<4`. 최신 9.0.0은 `django>=5.2` 요구. 3.x가 Django 6에서 도는지는 **추측** → `manage.py check`로 확인 | `requirements/base.txt:5`, `settings/base.py:66,78`, `urls.py:5,24`, PyPI `django-debug-toolbar/9.0.0` | PyPI(3.x 동작은 추측) | 서버 시작 |
| 패키지 | wagtailfontawesome 1.1.4 묶음 `>=1.1.3,<1.2`. 1.2.1은 `pkg_resources`가 필요한데 Python 3.12 새 환경에는 없다. 지금도 실행 때 폐기 경고가 난다 | `requirements/base.txt:4`, `settings/base.py:65`, 실행 로그 `wagtailfontawesome/wagtail_hooks.py:2 from pkg_resources import parse_version`, 목록(`setuptools 81.0.0`) | 시험(`No module named 'pkg_resources'`), 실행 로그 | 아이콘 표시, 서버 시작 |
| 패키지 | (운영 배포용) Elasticsearch 5가 6.0에서 제거됨. `elasticsearch==5.5.3`과 백엔드 `elasticsearch5`가 쓸 수 없다 | `requirements/production.txt:2`, `settings/production.py:54`, `…/releases/6.0.html`(「Support for Elasticsearch 5 and 6 dropped」) | 문서 | 검색(운영만) |
| 패키지 | (운영 배포용) 2019년 판 묶음(`boto3==1.9.189`, `whitenoise<5.1`, `dj-database-url==0.4.1`, `uwsgi`, `psycopg2`, `django-redis==5.2.0`)이 새 Django와 맞는지는 **추측** → 새 환경에서 설치해 본다 | `requirements/production.txt:4-8,12,14` | 추측 | 없음(개발 서버 범위 밖) |
| 코드 | `wagtail.core` 경로가 3.0에서 `wagtail`로 옮겨지고 5.0에서 제거됨. 9개 파일이 옛 경로를 쓴다 | `urls.py:9`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/models.py:16-17`, `base/blocks.py:3`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `…/releases/3.0.html`(「Changes to module paths」), `…/5.0.html` | 문서 · 시험(`No module named 'wagtail.core'`) | 전부 |
| 코드 | 앱 목록의 `'wagtail.core'` | `settings/base.py:60` | 코드 · 문서(5.0 제거) | 서버 시작 |
| 코드 | `wagtail.admin.edit_handlers`(3.0에서 `panels`로 이름 변경, 5.0 제거)와 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`(3.0에서 폐기, 5.0 제거. `FieldPanel`로 통합) | `blog/models.py:13,16,18`, `breads/models.py:7,14`, `locations/models.py:10,13`, `base/models.py:8,19`, `…/3.0.html`, `…/5.0.html` | 문서 · 시험(세 패널 ImportError) | 전부 |
| 코드 | 마이그레이션 8개가 `wagtail.core`를 직접 import해, 옛 경로가 사라지면 `migrate`와 테스트용 DB 만들기가 막힌다. 파일을 고쳐야 할 것으로 **추측**(대안은 확인하지 못함) | `base/migrations/0001_initial.py:8-9`, `0002_auto_20170329_0055.py`, `blog/migrations/0001_initial.py` · `0003_auto_20170329_0055.py`, `breads/migrations/` 같은 2개, `locations/migrations/` 같은 2개(`grep -c "wagtail.core"` 합계 36) | 코드 · 시험(모듈 없음). 고치는 방법은 추측 | 데이터, 테스트 |
| 코드 | `Query`가 5.0에서 `wagtail.search.models`에서 `wagtail.contrib.search_promotions.models`로 옮겨짐. 검색마다 `Query.get(...).add_hit()`를 부른다 | `search/views.py:6,38-41`, `settings/base.py:44`(`search_promotions`는 이미 앱 목록에 있음), `…/5.0.html` | 문서 · 시험(`ImportError`) | 검색 |
| 코드 | 검색 설정의 `'INDEX': 'bakerydemo'`는 7.2에서 폐기(`INDEX_PREFIX`로 대체), 8.0에서 제거됨. database 백엔드에서 이 키가 무시되는지 오류인지는 **추측** → 새 환경에서 `manage.py check` | `settings/base.py:179-184`, `…/7.2.html`, `…/8.0.html` | 문서(database 백엔드의 동작은 추측) | 검색 |
| 코드 | 검색이 7.2에서 외부 라이브러리 `modelsearch`로 옮겨짐. 문서는 대부분의 프로젝트에 설정 변경이 필요 없다고 한다. 색인 필드 선언(`search_fields`)과 `index.SearchField`가 그대로 되는지는 시험에서 import만 확인 | `base/models.py:20,63-66`, `blog/models.py:17,91-93`, `breads/models.py:12,143-145`, `locations/models.py:159-163`, `search/views.py:26-36`, `…/7.2.html` | 문서 · 시험(import OK). 검색 결과 동일성은 **추측** | 검색 |
| 코드 | `USE_L10N`은 Django 5.0에서 설정이 제거됨. 남아 있으면 무시될 것으로 **추측**(문서에 동작이 없다) → 새 환경에서 `manage.py check` | `settings/base.py:152`, Django `…/releases/5.0/` | 문서(제거) · 추측(무시) | 전부 |
| 코드 | `STATICFILES_STORAGE`는 Django 5.1에서 제거됨. `STORAGES["staticfiles"]`로 바꿔야 한다(운영 설정) | `settings/production.py:92`, Django `…/releases/5.1/`, `…/releases/4.2/` | 문서 | 정적 파일(운영만) |
| 코드 | Django 6.0에서 `DEFAULT_AUTO_FIELD` 기본값이 `BigAutoField`가 되지만, 이 프로젝트는 값을 명시해 영향이 없다 | `settings/base.py:91`, Django `…/releases/6.0/` | 문서 | 영향 없음 |
| 코드 | Django 변경 중 sitemaps · messages · `Paginator` · `render`/`redirect` · `RegexValidator` · `path`는 해당 릴리스 노트에서 영향이 확인되지 않았다 | `urls.py:8,21`(`sitemap`), `includes/messages.html`, `breads/models.py:195-204`(`Paginator`), `search/views.py:48-54`, `locations/models.py:151-156`(`RegexValidator`). Django `…/releases/5.0/` `…/6.0/` | 문서(6.1의 「제거된 기능」 절은 끝까지 읽지 못함 → 6.1 항목은 **추측**) | 블로그, 빵, 검색, 매장 |
| 코드 | 외부 연동 API: DRF가 3.15.1에서 3.18로 오르고 Wagtail API가 3.0~8.1을 거친다. 문서에는 기본 응답 항목의 변경이 적혀 있지 않지만(2.16 기준 문서는 읽지 않음), 4.0에서 이미지 변환 출력에 `full_url`이 추가되고 8.0에서 리치 텍스트 직렬화가 추가되었다. 응답의 항목 이름이 그대로일지는 **추측** → 올리기 전에 응답을 저장해 두고 올린 뒤 같은 요청과 비교 | `bakerydemo/api.py:1-14`, `…/4.0.html`, `…/8.0.html`, `…/8.1.html`(v2 변경 없음) | 문서(변경 없음 기술) · 추측(실제 응답) | 외부 연동 API |
| 코드 | 블로그 태그 화면은 라우팅과 태그 라이브러리를 쓴다. taggit이 2.1.0에서 `>=5.0`으로 크게 오르므로 태그 테이블 마이그레이션 뒤에도 같은 글이 남는지는 **추측** | `blog/models.py:7,10,42-48,74,181-198,213-219` | 시험(import OK). 동작은 추측 | 블로그(태그) |
| 코드 | 빵의 원산지 · 종류(외래키 2개)와 재료(다대다)가 마이그레이션을 거친다. 값이 그대로 남는지는 **추측** | `breads/models.py:104-123`, `breads/breads_index_page.html:27-32`(`templates/breads/`) | 추측 | 빵 |
| 코드 | 매장 영업 상태는 현재 시각에 따라 결정된다. 판 올림과는 무관하지만, 테스트가 시각을 고정하지 않으면 올린 뒤 결과가 달라 보인다 | `locations/models.py:185-197`, `settings/base.py:148,154` | 코드 | 매장 |
| 코드 | 문의 폼: `AbstractEmailForm`이 새 판에서도 import 되는 것은 확인했지만, 제출 저장과 감사 화면이 같은지는 **추측** → 테스트용 DB에서 전송해 확인 | `base/models.py:330-367`, `settings/dev.py:5` | 시험(import OK). 동작은 추측 | 문의 |
| 템플릿 | 템플릿의 `self` 변수가 사라졌는지: 문서에는 적혀 있지 않다. 새 판의 소스는 `self`를 계속 컨텍스트에 넣는다 | `templates/base.html:7`, `includes/header.html:12`, `blog/blog_page.html:6`, `locations/location_page.html:14`, `base/gallery_page.html:5`, 새 판 `wagtail/models/pages.py:1334` | 시험(소스 확인) · 문서(언급 없음) | 메뉴, 블로그, 매장, 갤러리 |
| 템플릿 | 템플릿 태그 라이브러리(`wagtailcore_tags` · `wagtailimages_tags` · `wagtailuserbar`)와 `navigation_tags`가 쓰는 `Site.find_for_request` · `in_menu` · `ancestor_of` · `url_path`가 새 판에 있다 | `templates/base.html:1,8`, `base/templatetags/navigation_tags.py:17,42,48,86` | 시험(모두 OK) | 메뉴 |
| 템플릿 | `{% load static %}`과 `{% image %}`가 Django 6 · Pillow 13에서 같은 파일을 내는지는 **추측**(Django 릴리스 노트에 `static` 변경 언급 없음, 변환 파일 이름 규칙은 확인하지 못함) → 올린 뒤 `/media/images/…`의 이름과 응답 비교 | `templates/base.html:41-43`, `templates/base/home_page.html:7,31,49,87,112`, `templates/breads/breads_index_page.html:20` | 추측 | 그림 표시 |
| 프런트 | ☰ 단추는 jQuery 1.12.4와 bootstrap.js 3.3.7이 연다. Wagtail 문서는 관리 화면의 jQuery 제거만 다루고 유저 화면은 다루지 않는다. 따라서 판 올림 자체로는 영향이 없을 것으로 **추측**하고, 이 JS를 걷어낼 때에만 깨진다 | `templates/base.html:42-43`, `templates/includes/header.html:8-13`, `…/5.0.html`·`…/6.0.html`·`…/8.1.html`(관리 화면 jQuery 변경) | 문서 · 추측(유저 화면 영향) | 메뉴(☰) |
| 프런트 | 아이콘이 FontAwesome 글꼴 CSS에 기댄다. CSS는 `wagtailfontawesome`이 내 주므로 이 패키지가 막히면(위 패키지 줄) 아이콘도 함께 잃는다 | `templates/includes/head.html:30-31`, `templates/includes/footer.html:10-27`, `templates/tags/breadcrumbs.html:11` | 코드 | 푸터, 경로 표시 |
| 프런트 | IE8용 `html5shiv` · `respond`는 지원이 끝난 JS지만 판 올림과 무관하게 동작한다 | `templates/includes/head.html:46-47` | 코드 | 없음 |
| 데이터 | 본문(StreamField) 열이 2.16에서는 텍스트이고 새 판에서는 JSON이다. 문서는 3.0에서 마이그레이션으로 변환하라고 하고 5.0에서 이를 필수로 하며 6.0부터 항상 JSON이라고 한다. 2.16 DB를 8.1로 곧바로 올릴 때 이 변환이 어떻게 되는지는 문서에 적혀 있지 않아 **추측** → `bakerydemodb` 복사본으로 `migrate`를 돌리고 본문을 비교 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, `base/migrations/0002_auto_20170329_0055.py`(`use_json_field` 없는 선언), `…/3.0.html`, `…/5.0.html`, `…/6.0.html` | 문서(절차) · 추측(한 번에 올릴 때) | 데이터, 블로그, 빵, 매장 |
| 데이터 | 문서는 여러 판을 한 번에 올릴 때 `makemigrations`가 실패할 수 있다고 하고, 올리기 전에 DB를 백업하라고 한다. DB는 sqlite 파일 `bakerydemodb`(git이 무시함) | `settings/base.py:116-118`, `.gitignore:15`, `…/releases/upgrading.html` | 문서 | 데이터 |
| 데이터 | 검색 기록 `Query`가 옛 테이블에서 `search_promotions`로 옮겨졌고, 문서는 기록을 옮기는 명령 `copy_daily_hits_from_wagtailsearch`를 안내한다. 지금 DB에 검색어 4개(chocolate, london, circus, bread)와 일별 횟수 4건이 있다 | `search/views.py:38-41`, `…/5.0.html`, DB 조회(`Query.objects.all()`) | 문서 · 코드 · DB | 데이터(검색 통계) |
| 데이터 | 검색 색인: 문서는 Elasticsearch · OpenSearch 쓰는 경우만 올린 뒤 `update_index`를 안내한다. database 백엔드에서 색인을 다시 만들어야 하는지는 문서에 없어 **추측** → 올린 뒤 `/search/?q=bread` 결과를 비교 | `settings/base.py:179-184`, `…/7.2.html` | 문서(ES만) · 추측(database) | 검색 |
| 데이터 | Django 6.1은 SQLite 3.37.0 이상을 요구한다. 이 PC의 Python 3.12(키트)는 3.54.1이다 | Django `…/releases/6.1/`, 명령 출력 `.tools/python/cpython-3.12.16…/bin/python3.12 -c "import sqlite3;print(sqlite3.sqlite_version)"` → 3.54.1 | 문서 · 명령 출력 | 데이터 |
| 데이터 | 기존 이미지 37개와 변환 파일, 문의 제출 1건(2019-02-15)이 마이그레이션 뒤에도 그대로인지는 **추측** → 복사본에서 `Image.objects.count()`, `FormSubmission.objects.count()` 비교 | DB 조회(이미지 37, 제출 1), `bakerydemo/media/images/` | 추측 | 데이터, 문의 |

## 한눈에 보는 정리

- **막는 것(기계적으로 고칠 수 있음):** Python · Django · Wagtail 판 범위, 의존 패키지 8개의 범위, `wagtail.core` · `edit_handlers` · 옛 패널 import, 마이그레이션 8개, `modeladmin`, `Query`, `wagtailfontawesome`, `debug-toolbar`.
- **가장 큰 위험(문서에도 답이 없음):** 2.16 DB를 8.1로 한 번에 마이그레이션할 수 있는가, 본문 열 변환 뒤 본문이 그대로인가. 문서의 권고와 요청의 「한 번에」가 어긋난다.
- **오른 뒤 비교가 필요한 것(추측):** API 응답 항목, 검색 결과, 그림 변환 파일, 태그 · 재료 · 폼 데이터.
