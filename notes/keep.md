# 지킬 기능 체크리스트

한 줄은 「유저가 하는 일 → 보이는 결과」다. 기준은 2022년 원본(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)을 `http://127.0.0.1:8040`에서 돌려 얻은 값이고, 올린 뒤에도 같아야 한다. 이 값이 테스트의 기대값이 된다.

**확인 상태:** 「서버 확인」은 `curl`로 응답과 HTML을 읽거나 DB를 조회한 것이다. 「화면 확인」은 브라우저에서 눌러 본 것인데, 브라우저 확장이 연결되지 않아 아직 한 줄도 하지 못했다(☐). 화면 확인이 끝나기 전에는 이 문서를 「화면에서 확인함」으로 보면 안 된다.

## 요청의 「유지할 기능」 8줄

| # | 유저가 하는 일 | 보이는 결과 | 서버 확인 | 화면 확인 |
|---|---|---|---|---|
| 1 | 홈에서 위 메뉴의 항목을 누른다 | 메뉴에서 `/about/` `/blog/` `/breads/` `/contact-us/` `/gallery/` `/locations/`로 간다. 이 주소는 모두 200으로 열린다 | ☑ 링크와 200 | ☐ |
| 1 | 좁은 화면에서 ☰ 단추를 누른다 | 메뉴가 열린다. 단추는 `navbar-toggle`(`data-toggle="collapse"`, `data-target="#main-navigation"`)이고, 열림은 jQuery 1.12.4와 bootstrap.js 3.3.7이 한다 | ☑ 단추 마크업만 | ☐ 열림 |
| 2 | 블로그 목록을 연다 | 글 6개가 이 순서로 나온다: The Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast | ☑ | ☐ |
| 2 | 블로그에서 태그 yeast를 누른다 | `/blog/tags/yeast/`로 가서 그 태그의 글(bread-circuses · joy-baking-soda · wild-yeast) 3개만 남는다. 주소는 `?tag=`가 아니라 `/blog/tags/<태그>/`다 | ☑ 주소와 결과 | ☐ 클릭 |
| 3 | 빵 목록에서 빵을 연다 | 빵마다 원산지(Origin)와 종류가 보인다. 예: `/breads/anadama-bread/` → 원산지 United States (New England), 종류 Yeast bread. 빵은 11개다 | ☑ | ☐ |
| 4 | 매장을 연다 | 영업시간(예: `MON: 08:00 - 18:00 UTC`)과 영업 상태 문구(예: `This location is currently open`)가 보인다. 문구는 시각에 따라 바뀐다. 매장은 6개다 | ☑ | ☐ |
| 5 | 검색창에 bread를 넣고 검색한다 | `/search/?q=bread`로 가서 글(bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread)과 빵(bagel · black-bread)이 나온다. 주소는 `?q=`다 | ☑ 글 · 빵 | ☐ 입력과 결과 |
| 5 | 매장 이름으로 검색한다 | 맞는 매장이 나온다 | ☐ 아직 안 봄 | ☐ |
| 6 | `/contact-us/`에서 문의를 보낸다 | 감사 화면이 뜬다: `Thanks!` `We've received your message and will get back to you shortly.` 항목은 Subject · Your Name · Your Email · Purpose(드롭다운) · Body이고 모두 필수다 | 항목은 ☑, 문구는 DB 값. 실제 전송 안 함(DB가 바뀜) | ☐ 전송 |
| 7 | 외부 시스템이 `/api/v2/pages/`를 읽는다 | 항목 이름은 `id` · `meta`(`type` `detail_url` `html_url` `slug` `first_published_at` `locale`) · `title`이고, `meta.total_count`는 30이다. 첫 항목은 `id` 60 `base.HomePage` `Welcome to the Wagtail Bakery!`, 둘째는 `id` 3 `breads.BreadsIndexPage` `Breads`다 | ☑ | (화면 아님) |
| 7 | 외부 시스템이 이미지 · 문서 API를 읽는다 | `/api/v2/images/`는 200, `/api/v2/documents/`는 `total_count` 0이다. `limit`이 20을 넘으면 `limit cannot be higher than 20` 오류다 | ☑ | (화면 아님) |
| 8 | (데이터) DB를 조회한다 | 페이지 31개(루트 1 + 사이트 30), 이미지 37개 | ☑ DB | (화면 아님) |

## 기준 수치

| 항목 | 값 |
|---|---|
| 페이지 종류 | 빵 11 · 매장 6 · 블로그 글 6 · 홈 1 · 빵 목록 1 · 매장 목록 1 · 블로그 목록 1 · 갤러리 1 · 문의 폼 1 · 소개 1 · 루트 1(합 31) |
| 이미지 | 37 |
| 블로그 태그 | wild-yeast(yeast, fermentation) · bread-circuses(yeast, fire) · icelandic-baking(grain, fermentation) · joy-baking-soda(grain, soda, yeast) · sliced-bread(sandwich, baking) · desserts-benefits(dessert) |

## 테스트가 알아야 할 점

- API의 `detail_url` `html_url`은 `http://127.0.0.1:8000/…`로 나온다. 사이트 레코드가 `127.0.0.1:8000`이라서 서버를 8040으로 띄워도 같다.
- 매장의 영업 상태 문구는 현재 시각에 따라 바뀌므로 테스트에서 시각을 고정해야 한다.
- 문의 전송 테스트는 테스트용 DB에서만 한다(운영 DB에 제출이 저장된다).

## 남은 일

- ☐ 위 표의 「화면 확인」 칸 전부(브라우저 연결 후, 또는 직접). 특히 ☰ 열림, 태그 클릭, 검색 입력, 문의 전송
- ☐ 매장 검색 결과 확인
- ☐ 화면 모양 비교용 스크린샷(홈 · 좁은 창 ☰)
- ☐ 화면에서 안 되는 줄이 나오면 이 문서에서 뺀다(가이드: 실제로 그렇게 되는 줄만 남긴다)
