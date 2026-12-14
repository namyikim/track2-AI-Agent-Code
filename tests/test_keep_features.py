"""기능 중심 테스트 — notes/keep.md 의 한 줄이 테스트 하나다.

지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 기대값은 원본(.venv · 태그 legacy-start)이 낸 출력을
tests/expected/*.json 에 한 번 써 둔 것이고, 이 파일의 글자(리터럴)는 keep.md 에 적힌 값이다.
통과한 뒤에는 이 파일도 tests/expected/ 도 고치지 않는다(CLAUDE.md 공통 규칙 2).

【원본의 버그 · 이상한 점】 — 고치지 않고 그대로 지킨다. 표시는 「ORIGINAL BUG」다.
  B1. 매장 제목과 주소(slug)가 어긋난다: /locations/new-york/ 의 제목은 Hof, /locations/london/ 은 Vik,
      /locations/wellington/ 은 Selfoss 다. 그래서 「new york」 「london」 「wellington」 으로 검색하면
      결과가 없다(제목으로 검색해야 나온다).
  B2. 검색은 한 번 할 때마다 검색 기록(Query)을 DB에 쌓는다. 화면에는 보이지 않는다(테스트용 DB에서만 일어난다).
  B3. 문의에서 Purpose(드롭다운)를 빼고 보내도 감사 화면이 뜨지 않고 폼으로 돌아간다 — 필수 항목이라서 정상이다.
      (이상한 점이 아니라 지킬 동작이다.)
  B5. (기준점 baseline-tests 뒤에 기대값을 고친 유일한 곳) Wagtail 2.16 의 DB 검색은 결과를 이을 때 종류를 보지 않고
      object_id 만 봐서, id 가 같은 「이미지」에 속아 엉뚱한 빵을 돌려줬다. 「bread」 검색에 Bagel(빵 id 39 =
      이미지 「Rye Bread」 id 39), 「akranes」 검색에 Bazin(빵 id 49 = 이미지 「Akranes」 id 49)이 나왔다.
      새 판은 이 버그가 고쳐져 두 빵이 나오지 않는다. 버그를 되살리지 않고 기대값에서 두 줄을 뺐다(사용자 결정).
  B4. keep.md 의 `MON: 08:00 - 18:00 UTC` 는 화면 글자가 아니라 보이지 않는 속성(<time datetime="…">)의 값이다.
      화면에 보이는 글자는 `MON: 8 a.m. - 6 p.m.` 이다. 둘 다 지킨다.
"""
import json

from django.test import TestCase, override_settings

from . import helpers as h
from . import observe as ob


@override_settings(MEDIA_ROOT=h.media_root())
class BakeryTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(페이지 31 · 이미지 37)가 든 테스트용 DB. 원본 DB는 쓰지 않는다."""

    @classmethod
    def setUpTestData(cls):
        h.load_bakery_data()

    def assertSame(self, got, name, key=None):
        want = h.expected(name)
        if key is not None:
            want = want[key]
        self.assertEqual(got, want)
        # 항목 이름 · 순서까지 같아야 한다(dict 비교는 순서를 보지 않는다)
        self.assertEqual(json.dumps(got, ensure_ascii=False), json.dumps(want, ensure_ascii=False))


class T01_Menu(BakeryTestCase):
    """keep.md 1-①: 홈에서 위 메뉴의 항목을 누른다 → 6개 주소가 열린다."""

    def test_menu_links_and_pages(self):
        got = ob.menu(self.client)
        self.assertSame(got, 'menu')
        self.assertEqual(
            [href for _, href in got['nav_links']],
            ['/breads/', '/locations/', '/blog/', '/gallery/', '/contact-us/', '/about/'])
        for url in ['/about/', '/blog/', '/breads/', '/contact-us/', '/gallery/', '/locations/']:
            self.assertEqual(got['status_of_menu_pages'][url], 200, url)


class T02_Burger(BakeryTestCase):
    """keep.md 1-②: 좁은 화면의 ☰ 단추. 열림 동작은 화면 확인이고, 여기서는 단추와 스크립트가 있는지만 본다."""

    def test_burger_button_and_scripts(self):
        got = ob.burger(self.client)
        self.assertSame(got, 'burger')
        self.assertTrue(got['button_found'])
        self.assertEqual(got['button_toggle'], 'collapse')
        self.assertTrue(got['menu_target_exists'])
        self.assertEqual(got['scripts'], ['/static/js/jquery-1.12.4.min.js', '/static/js/bootstrap.min.js'])


class T03_BlogOrder(BakeryTestCase):
    """keep.md 2-①: 블로그 목록 → 글 6개가 이 순서로."""

    TITLES = [
        'The Great Icelandic Baking Show', 'Desserts with Benefits', 'Bread and Circuses',
        'The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread', 'Tracking Wild Yeast',
    ]

    def test_blog_list_order(self):
        got = ob.blog_list(self.client)
        self.assertSame(got, 'blog_list')
        shown = [l for l in got['lines'] if l in self.TITLES]
        self.assertEqual(shown, self.TITLES)
        self.assertEqual([href for _, href in got['links'] if href.startswith('/blog/') and href.count('/') == 3
                          and not href.startswith('/blog/tags/')],
                         ['/blog/icelandic-baking/', '/blog/desserts-benefits/', '/blog/bread-circuses/',
                          '/blog/joy-baking-soda/', '/blog/sliced-bread/', '/blog/wild-yeast/'])


class T04_BlogTag(BakeryTestCase):
    """keep.md 2-②: 태그 yeast → /blog/tags/yeast/ 에 그 태그의 글 3개만."""

    # keep.md 「기준 수치」의 태그 표
    TAGS = {
        'yeast': ['wild-yeast', 'bread-circuses', 'joy-baking-soda'],
        'fermentation': ['wild-yeast', 'icelandic-baking'],
        'fire': ['bread-circuses'],
        'grain': ['icelandic-baking', 'joy-baking-soda'],
        'soda': ['joy-baking-soda'],
        'sandwich': ['sliced-bread'],
        'baking': ['sliced-bread'],
        'dessert': ['desserts-benefits'],
    }

    def test_tag_pages(self):
        got = ob.blog_tags(self.client)
        self.assertSame(got, 'blog_tags')
        for tag, slugs in self.TAGS.items():
            posts = sorted(href for _, href in got[tag]['links'] if href.startswith('/blog/') and href.count('/') == 3)
            self.assertEqual(posts, sorted('/blog/%s/' % s for s in slugs), tag)

    def test_unknown_tag_goes_back_to_blog(self):
        got = ob.blog_tag(self.client, 'no-such-tag')
        self.assertEqual((got['status'], got['location']), (302, '/blog/'))


class T05_Breads(BakeryTestCase):
    """keep.md 3: 빵을 연다 → 원산지(Origin)와 종류(Type). 빵은 11개."""

    def test_all_breads_origin_and_type(self):
        got = ob.breads(self.client)
        self.assertSame(got, 'breads')
        self.assertEqual(len(ob.BREAD_SLUGS), 11)
        for slug in ob.BREAD_SLUGS:
            self.assertEqual(got[slug]['status'], 200, slug)
            self.assertIn('Origin', got[slug]['lines'], slug)
            self.assertIn('Type', got[slug]['lines'], slug)

    def test_anadama_bread(self):
        lines = ob.breads(self.client)['anadama-bread']['lines']
        i = lines.index('Origin')
        self.assertEqual(lines[i:i + 4], ['Origin', 'United States (New England)', 'Type', 'Yeast bread'])


class T06_Locations(BakeryTestCase):
    """keep.md 4: 매장을 연다 → 영업시간과 영업 상태 문구. 시각은 고정한다. 매장은 6개."""

    def test_locations_at_fixed_times(self):
        got = ob.locations(self.client)
        self.assertSame(got, 'locations')
        self.assertEqual(len(ob.LOCATION_SLUGS), 6)

    def test_open_and_closed_text(self):
        got = ob.locations(self.client)
        for slug in ob.LOCATION_SLUGS:
            self.assertIn('This location is currently open', got['monday_noon'][slug]['lines'], slug)
            self.assertIn('Sorry, this location is currently closed', got['monday_early'][slug]['lines'], slug)
            self.assertIn('Sorry, this location is currently closed', got['sunday_night'][slug]['lines'], slug)

    def test_new_york_hours_visible_and_hidden(self):
        """ORIGINAL BUG B4: 화면에는 `MON: 8 a.m. - 6 p.m.`, keep.md 의 `MON: 08:00 - 18:00 UTC` 는 보이지 않는 속성."""
        lines = ob.locations(self.client)['monday_noon']['new-york']['lines']
        hours = [l for l in lines if l.startswith('MON:')]
        self.assertEqual(len(hours), 1)
        self.assertTrue(hours[0].startswith('MON: 8 a.m. - 6 p.m. TUES: 8 a.m. - 8 p.m.'), hours[0])
        with h.freeze_time(*h.MONDAY_NOON):
            html = self.client.get('/locations/new-york/').content.decode('utf-8')
        self.assertIn('MON: 08:00 - 18:00 UTC', html)

    def test_location_list(self):
        links = [t for t in h.links_in_main(self.client.get('/locations/')) if t[1].startswith('/locations/')]
        self.assertEqual(
            links,
            [['Akranes', '/locations/akranes/'], ['Hof', '/locations/new-york/'], ['Höfn', '/locations/hofn/'],
             ['Reykjavik', '/locations/reykjavik/'], ['Selfoss', '/locations/wellington/'],
             ['Vik', '/locations/london/']])  # ORIGINAL BUG B1: 제목과 slug 가 어긋난다


class T07_SearchBread(BakeryTestCase):
    """keep.md 5-①: bread 검색 → 글 4개와 빵 2개. 주소는 ?q= 다."""

    def test_search_bread(self):
        got = ob.search(self.client)
        self.assertSame(got['bread'], 'search', 'bread')
        found = [href for _, href in got['bread']['links']]
        self.assertEqual(
            sorted(x for x in found if x.startswith('/blog/')),
            ['/blog/bread-circuses/', '/blog/icelandic-baking/', '/blog/joy-baking-soda/', '/blog/sliced-bread/'])
        self.assertEqual(sorted(x for x in found if x.startswith('/breads/')),
                         ['/breads/black-bread/'])  # B5: 원본은 /breads/bagel/ 도 돌려줬다(아래 머리말)

    def test_search_without_result_or_query(self):
        got = ob.search(self.client)
        self.assertSame(got['zzzzqq'], 'search', 'zzzzqq')
        self.assertIn('No results found', got['zzzzqq']['lines'])
        self.assertSame(got['(no q)'], 'search', '(no q)')


class T08_SearchLocations(BakeryTestCase):
    """keep.md 5-②: 매장 이름으로 검색 → 맞는 매장. (keep.md 에 아직 확인 표시가 없던 줄 — 원본 출력을 그대로 지킨다.)"""

    def test_search_by_location_title(self):
        got = ob.search(self.client)
        for title in ['akranes', 'hof', 'höfn', 'reykjavik', 'selfoss', 'vik']:
            self.assertSame(got[title], 'search', title)
        self.assertIn('Location: Reykjavik', got['reykjavik']['lines'])
        self.assertIn('Location: Höfn', got['hofn']['lines'])  # ö 없이 hofn 으로도 찾는다

    def test_original_bug_search_by_slug_name_finds_nothing(self):
        """ORIGINAL BUG B1: 제목이 아닌 slug 이름(new york · london · wellington)으로는 매장이 나오지 않는다."""
        got = ob.search(self.client)
        for term in ['new york', 'london', 'wellington']:
            self.assertSame(got[term], 'search', term)
            self.assertIn('No results found', got[term]['lines'], term)


class T09_Contact(BakeryTestCase):
    """keep.md 6: 문의를 보낸다 → 감사 화면. 항목 5개는 모두 필수."""

    def test_form_fields(self):
        got = ob.contact_form(self.client)
        self.assertSame(got, 'contact_form')
        self.assertEqual([f['label'] for f in got['fields']], ['Subject', 'Your Name', 'Your Email', 'Purpose', 'Body'])
        purpose = [f for f in got['fields'] if f['label'] == 'Purpose'][0]
        self.assertEqual(purpose['options'], ['Comment', 'Question', 'Feedback'])

    def test_submit_valid_and_missing_fields(self):
        got = ob.contact_submit(self.client)
        self.assertSame(got, 'contact_submit')
        self.assertEqual(got['valid']['submissions_added'], 1)
        self.assertEqual(got['valid']['lines'],
                         ['Contact Us', 'Thanks!', "We've received your message and will get back to you shortly."])
        for label in ['Subject', 'Your Name', 'Your Email', 'Purpose', 'Body']:
            self.assertEqual(got['without ' + label]['submissions_added'], 0, label)
            self.assertFalse(got['without ' + label]['shows_thanks'], label)


class T10_ApiPages(BakeryTestCase):
    """keep.md 7-①: /api/v2/pages/ — 항목 이름 · 순서 · 값이 그대로. total_count 30."""

    def test_pages_list_and_detail(self):
        got = ob.api(self.client)
        for key in ['pages', 'pages_limit20', 'pages_offset20', 'page_60', 'pages_limit100']:
            self.assertSame(got[key], 'api', key)

    def test_keep_md_values(self):
        got = ob.api(self.client)['pages']['json']
        self.assertEqual(got['meta'], {'total_count': 30})
        first, second = got['items'][0], got['items'][1]
        self.assertEqual([first['id'], first['meta']['type'], first['title']],
                         [60, 'base.HomePage', 'Welcome to the Wagtail Bakery!'])
        self.assertEqual([second['id'], second['meta']['type'], second['title']],
                         [3, 'breads.BreadsIndexPage', 'Breads'])
        self.assertEqual(list(first), ['id', 'meta', 'title'])
        self.assertEqual(list(first['meta']),
                         ['type', 'detail_url', 'html_url', 'slug', 'first_published_at', 'locale'])
        self.assertEqual(first['meta']['detail_url'], 'http://127.0.0.1:8000/api/v2/pages/60/')


class T11_ApiImagesDocuments(BakeryTestCase):
    """keep.md 7-②: 이미지 · 문서 API. limit 이 20 을 넘으면 오류."""

    def test_images_documents_and_limit(self):
        got = ob.api(self.client)
        for key in ['images', 'images_limit100', 'documents', 'documents_limit100', 'image_detail']:
            self.assertSame(got[key], 'api', key)
        self.assertEqual(got['images']['status'], 200)
        self.assertEqual(got['images']['json']['meta']['total_count'], 37)
        self.assertEqual(got['documents']['json']['meta']['total_count'], 0)
        for key in ['pages_limit100', 'images_limit100', 'documents_limit100']:
            self.assertEqual(got[key]['json'], {'message': 'limit cannot be higher than 20'})


class T12_Data(BakeryTestCase):
    """keep.md 8: 데이터 — 페이지 31 · 이미지 37."""

    def test_counts(self):
        got = ob.data_counts(self.client)
        self.assertSame(got, 'data_counts')
        self.assertEqual((got['pages'], got['images']), (31, 37))
        self.assertEqual((got['breads'], got['locations'], got['blog_posts'], got['form_submissions']),
                         (11, 6, 6, 1))
