"""기능 중심 테스트의 공통 도구.

규칙(CLAUDE.md · harness/CONTRACT.md):
- 판이 바뀌어도 이 파일을 고치지 않고 돌아야 한다. `wagtail.core` · `wagtail.models` 같은
  판에 따라 이름이 바뀌는 import를 쓰지 않고, 모델은 앱 라벨로만 꺼낸다.
- 확인은 유저가 보는 글 · 순서 · 링크로 한다. HTML 태그 · 클래스 이름에 기대지 않는다.
- 원본 DB(bakerydemodb)는 건드리지 않는다. 테스트용 DB와 임시 MEDIA_ROOT만 쓴다.
"""
import atexit
import json
import os
import re
import shutil
import tempfile
from datetime import datetime
from unittest import mock

from bs4 import BeautifulSoup, NavigableString
from django.apps import apps
from django.conf import settings
from django.core.management import call_command

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED_DIR = os.path.join(HERE, 'expected')
FIXTURE_DIR = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')

_MEDIA_TMP = None


def expected(name):
    """tests/expected/<name>.json 을 읽는다. 원본이 낸 출력이다."""
    with open(os.path.join(EXPECTED_DIR, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


def media_root():
    """그림 파일을 담는 임시 폴더. 저장소의 media/ 에는 쓰지 않는다."""
    global _MEDIA_TMP
    if _MEDIA_TMP is None:
        _MEDIA_TMP = tempfile.mkdtemp(prefix='bakery-test-media-')
        shutil.copytree(os.path.join(FIXTURE_DIR, 'media'), _MEDIA_TMP, dirs_exist_ok=True)
        atexit.register(shutil.rmtree, _MEDIA_TMP, True)
    return _MEDIA_TMP


def load_bakery_data():
    """원본 서버와 같은 예제 데이터를 테스트 DB에 넣는다.

    base/management/commands/load_initial_data.py 가 하는 일(기본 사이트 · 환영 페이지 지우기,
    fixture 읽기, 색인 만들기)을 앱 코드와 상관없이 그대로 한다.
    """
    Site = apps.get_model('wagtailcore', 'Site')
    Page = apps.get_model('wagtailcore', 'Page')
    Site.objects.filter(hostname='localhost').delete()
    Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
    call_command('loaddata', os.path.join(FIXTURE_DIR, 'bakerydemo.json'), verbosity=0)
    call_command('update_index', verbosity=0)


def soup(response):
    return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')


def _norm(text):
    return re.sub(r'\s+', ' ', text).strip()


_BLOCKS = ['p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'section', 'article',
           'header', 'footer', 'nav', 'table', 'tr', 'dl', 'dt', 'dd', 'form', 'fieldset', 'label',
           'blockquote', 'figure', 'figcaption', 'button', 'select', 'option', 'textarea']


def main_lines(response):
    """본문(<main>)에 보이는 글을 줄 단위로.

    줄은 블록(문단 · 제목 · 목록 항목…)이 바뀔 때만 나뉜다. span · a · strong 같은 한 줄 안의
    태그는 줄을 나누지 않으므로, 태그를 바꿔도 같은 글이면 같은 결과다.
    """
    main = soup(response).find('main')
    for tag in main.find_all(['script', 'style']):
        tag.decompose()
    # 템플릿의 들여쓰기 줄바꿈은 줄 나눔이 아니다. 글자 사이의 공백은 모두 한 칸으로 만든다.
    for s in main.find_all(string=True):
        if type(s) is NavigableString:
            s.replace_with(re.sub(r'\s+', ' ', str(s)))
    for br in main.find_all('br'):
        br.replace_with('\n')
    for tag in main.find_all(_BLOCKS):
        tag.insert_before('\n')
        tag.insert_after('\n')
    text = main.get_text('')
    return [_norm(line) for line in text.split('\n') if _norm(line)]


def nav_links(response):
    """상단 메뉴의 (글자, 주소) 목록."""
    nav = soup(response).select_one('#main-navigation')
    return [[_norm(a.get_text()), a['href']] for a in nav.find_all('a', href=True)]


def links_in_main(response):
    main = soup(response).find('main')
    return [[_norm(a.get_text()), a['href']] for a in main.find_all('a', href=True)]


def freeze_time(year, month, day, hour, minute=0):
    """locations.models 가 쓰는 datetime.now() 를 고정한다(영업 상태는 시각에 따라 바뀐다)."""
    fixed = datetime(year, month, day, hour, minute)

    class FrozenDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    return mock.patch('bakerydemo.locations.models.datetime', FrozenDatetime)


# 2022-04-11 은 월요일, 04-10 은 일요일. 문 여는 시간 안 · 문 열기 전 · 쉬는 날을 하나씩 본다.
MONDAY_NOON = (2022, 4, 11, 12, 0)
MONDAY_EARLY = (2022, 4, 11, 3, 0)  # 평일이지만 모든 매장이 문 열기 전(가장 이른 곳이 새벽 5시)
SUNDAY_NIGHT = (2022, 4, 10, 3, 0)
