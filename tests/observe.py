"""기능마다 「유저가 보는 결과」를 뽑는 함수.

테스트는 이 함수의 출력이 tests/expected/*.json(원본이 낸 값)과 같은지 본다.
tests/expected/ 는 원본(.venv, 태그 legacy-start)에서 한 번 뽑아 써 둔 것이다.
"""
import json

from django.apps import apps

from . import helpers as h

MENU_PAGES = ['/about/', '/blog/', '/breads/', '/contact-us/', '/gallery/', '/locations/']
BREAD_SLUGS = [
    'anadama-bread', 'anpan', 'appam-hoppers', 'arepa', 'bagel',
    'baguette-french-stick-french-bread', 'bammy', 'bazin', 'bhakri', 'black-bread', 'bolani',
]
LOCATION_SLUGS = ['akranes', 'hofn', 'london', 'new-york', 'reykjavik', 'wellington']
BLOG_SLUGS = [
    'icelandic-baking', 'desserts-benefits', 'bread-circuses', 'joy-baking-soda',
    'sliced-bread', 'wild-yeast',
]
# 매장의 제목은 Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik 이다(주소의 slug 는 new-york · london ·
# wellington 인 것도 있다. 원본 데이터가 그렇다). 제목 · slug 로 모두 검색해 본다.
SEARCH_TERMS = ['bread', 'zzzzqq', 'akranes', 'hof', 'höfn', 'hofn', 'reykjavik', 'selfoss', 'vik',
                'new york', 'london', 'wellington']


def _page(client, url, **kw):
    r = client.get(url, **kw)
    return r.status_code, r


def menu(client):
    status, home = _page(client, '/')
    links = h.nav_links(home)
    return {
        'home_status': status,
        'nav_links': links,
        'status_of_menu_pages': {u: client.get(u).status_code for u in MENU_PAGES},
    }


def burger(client):
    """☰ 단추와 메뉴를 여는 스크립트가 화면에 실려 있는가(열림 자체는 화면 확인)."""
    s = h.soup(client.get('/'))
    btn = s.select_one('button[data-target="#main-navigation"]')
    scripts = [t['src'] for t in s.find_all('script', src=True)]
    return {
        'button_found': btn is not None,
        'button_toggle': btn.get('data-toggle') if btn else None,
        'button_text': h._norm(btn.get_text()) if btn else None,
        'menu_target_exists': s.select_one('#main-navigation') is not None,
        'scripts': scripts,
    }


def blog_list(client):
    status, r = _page(client, '/blog/')
    return {'status': status, 'lines': h.main_lines(r), 'links': h.links_in_main(r)}


def blog_tag(client, tag):
    status, r = _page(client, '/blog/tags/%s/' % tag)
    if status == 200:
        return {'status': status, 'lines': h.main_lines(r), 'links': h.links_in_main(r)}
    return {'status': status, 'location': r.get('Location')}


def blog_tags(client):
    return {t: blog_tag(client, t) for t in
            ['yeast', 'fermentation', 'fire', 'grain', 'soda', 'sandwich', 'baking', 'dessert',
             'no-such-tag']}


def breads(client):
    status, r = _page(client, '/breads/')
    out = {'list': {'status': status, 'lines': h.main_lines(r), 'links': h.links_in_main(r)}}
    for slug in BREAD_SLUGS:
        s, rr = _page(client, '/breads/%s/' % slug)
        out[slug] = {'status': s, 'lines': h.main_lines(rr)}
    return out


def locations(client):
    """매장마다, 시각을 고정한 두 때(월요일 낮 · 일요일 새벽)의 화면 글."""
    out = {}
    s, r = _page(client, '/locations/')
    out['list'] = {'status': s, 'lines': h.main_lines(r), 'links': h.links_in_main(r)}
    for label, when in (('monday_noon', h.MONDAY_NOON), ('monday_early', h.MONDAY_EARLY),
                        ('sunday_night', h.SUNDAY_NIGHT)):
        with h.freeze_time(*when):
            for slug in LOCATION_SLUGS:
                s, rr = _page(client, '/locations/%s/' % slug)
                out.setdefault(label, {})[slug] = {'status': s, 'lines': h.main_lines(rr)}
    return out


def search(client):
    out = {}
    for q in SEARCH_TERMS:
        s, r = _page(client, '/search/', data={'q': q})
        out[q] = {'status': s, 'lines': h.main_lines(r), 'links': h.links_in_main(r)}
    s, r = _page(client, '/search/')
    out['(no q)'] = {'status': s, 'lines': h.main_lines(r)}
    return out


def contact_form(client):
    s, r = _page(client, '/contact-us/')
    page = h.soup(r)
    fields = []
    for label in page.find('main').find_all('label'):
        target = page.find(id=label.get('for'))
        fields.append({
            'label': h._norm(label.get_text()),
            'name': target.get('name') if target else None,
            'tag': target.name if target else None,
            'options': [h._norm(o.get_text()) for o in target.find_all('option')] if target and target.name == 'select' else None,
        })
    return {'status': s, 'lines': h.main_lines(r), 'fields': fields}


def contact_submit(client):
    """문의를 보낸다(테스트용 DB에서만). 모두 채우면 감사 화면, 하나라도 빼면 폼이 다시 나온다."""
    Submission = apps.get_model('wagtailforms', 'FormSubmission')
    form = contact_form(client)
    base = {}
    for f in form['fields']:
        if f['tag'] == 'select':
            base[f['name']] = f['options'][-1] if f['options'] else ''
            # 드롭다운 값은 선택지 글자 그대로 쓴다(원본 폼이 그렇게 받는다)
            for opt in f['options']:
                if opt:
                    base[f['name']] = opt
                    break
        elif f['label'] == 'Your Email':
            base[f['name']] = 'tester@example.com'
        else:
            base[f['name']] = 'Test ' + f['label']
    out = {'fields': [f['label'] for f in form['fields']]}
    before = Submission.objects.count()
    r = client.post('/contact-us/', base)
    out['valid'] = {
        'status': r.status_code, 'lines': h.main_lines(r),
        'submissions_added': Submission.objects.count() - before,
    }
    for f in form['fields']:
        data = {k: v for k, v in base.items() if k != f['name']}
        before = Submission.objects.count()
        r = client.post('/contact-us/', data)
        out['without ' + f['label']] = {
            'status': r.status_code,
            'shows_thanks': any(l.startswith('Thanks') for l in h.main_lines(r)),
            'submissions_added': Submission.objects.count() - before,
        }
    return out


def api(client):
    def get(url):
        r = client.get(url)
        return {'status': r.status_code, 'json': json.loads(r.content.decode('utf-8'))}

    out = {
        'pages': get('/api/v2/pages/'),
        'pages_limit20': get('/api/v2/pages/?limit=20'),
        'pages_offset20': get('/api/v2/pages/?limit=20&offset=20'),
        'page_60': get('/api/v2/pages/60/'),
        'pages_limit100': get('/api/v2/pages/?limit=100'),
        'images': get('/api/v2/images/'),
        'images_limit100': get('/api/v2/images/?limit=100'),
        'documents': get('/api/v2/documents/'),
        'documents_limit100': get('/api/v2/documents/?limit=100'),
    }
    first_image = out['images']['json']['items'][0]['id']
    out['image_detail'] = get('/api/v2/images/%s/' % first_image)
    return out


def data_counts(client):
    def count(app, model, **kw):
        return apps.get_model(app, model).objects.filter(**kw).count()

    Page = apps.get_model('wagtailcore', 'Page')
    per_type = {}
    for p in Page.objects.all():
        key = p.content_type.app_label + '.' + p.content_type.model
        per_type[key] = per_type.get(key, 0) + 1
    return {
        'pages': count('wagtailcore', 'Page'),
        'images': count('wagtailimages', 'Image'),
        'pages_per_type': dict(sorted(per_type.items())),
        'form_submissions': count('wagtailforms', 'FormSubmission'),
        'tags': count('taggit', 'Tag'),
        'breads': count('breads', 'BreadPage'),
        'locations': count('locations', 'LocationPage'),
        'blog_posts': count('blog', 'BlogPage'),
    }
