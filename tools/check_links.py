"""Check the two public sites. Only link checks with --online make network requests."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

HOME = Path(__file__).resolve().parents[1]
BASE = 'https://efan-cui.github.io/'
PROJECT = BASE + 'TangentQuant/'


class Page(HTMLParser):
    def __init__(self, path, base):
        super().__init__()
        self.ids, self.links = set(), set()
        self.base = base
        self.html = (path / 'index.html').read_text(encoding='utf8')
        self.feed(self.html)
        self.close()
        for src in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S):
            json.loads(src)
        for css in path.glob('*.css'):
            self.css(css.read_text(encoding='utf8'))
        self.css(self.html)

    def css(self, source):
        for ref in re.findall(r"url\(['\"]?([^'\"\)]+)",source):
            if not ref.startswith('data:'):
                self.links.add(urljoin(self.base, ref))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                raise ValueError('Duplicate id: ' + attrs['id'])
            self.ids.add(attrs['id'])
        for key in ['href', 'src', 'poster']:
            if key in attrs and not attrs[key].startswith(('mailto:', 'data:')):
                self.links.add(urljoin(self.base, attrs[key]))
        for item in attrs.get('srcset', '').split(','):
            if item.strip():
                self.links.add(urljoin(self.base, item.split()[0]))
        if attrs.get('property') == 'og:image':
            self.links.add(attrs['content'])


def probe(url):
    for method in ('HEAD', 'GET'):
        try:
            request = Request(url, method=method, headers={'User-Agent':'AcademicHomepageLinkCheck/1.0'})
            with urlopen(request, timeout=15) as response:
                return 'OK', f'{response.status} {url}'
        except HTTPError as error:
            if method == 'GET':
                return ('WARN' if error.code in (401,403,405,429) or error.code>=500 else 'FAIL',
                        f'HTTP {error.code} {url}')
        except OSError as error:
            if method == 'GET':
                return 'WARN', f'{error} {url}'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--online', action='store_true')
    parser.add_argument('--deployed', action='store_true', help='Probe live links on both sites as well')
    args = parser.parse_args()
    pages = {BASE: Page(HOME,BASE), PROJECT: Page(args.project,PROJECT)}
    links = set.union(*(p.links for p in pages.values()))
    dynamic = (HOME/'profile-data.js').read_text(encoding='utf8')
    for href in re.findall(r"""(?:url|pdf|scholar|orcid|dblp|cv):\s*['"]([^'"]+)['"]""",dynamic):
        links.add(urljoin(BASE,href))
    for loc in ElementTree.parse(HOME/'sitemap.xml').iterfind('.//{*}loc'):
        links.add(loc.text)
    broken, remote = set(), set()
    for href in links:
        parsed = urlsplit(href)
        if parsed.scheme != 'https':
            broken.add(href)
            continue
        if parsed.netloc != urlsplit(BASE).netloc:
            if args.online:
                remote.add(href)
            continue
        if args.deployed:
            remote.add(href.split('#')[0])
        path = unquote(parsed.path)
        if path.startswith('/TangentQuant/'):
            folder, base, rel = args.project, PROJECT, path[len('/TangentQuant/'):]
        else:
            folder, base, rel = HOME, BASE, path.lstrip('/')
        if not (folder/(rel or 'index.html')).is_file():
            broken.add(href)
        if not rel and parsed.fragment and parsed.fragment not in pages[base].ids:
            broken.add(href)
    print(f'Checked {len(links)} references, {len(remote)} network probes.')
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result, detail in pool.map(probe, sorted(remote)):
            print(result,detail)
            if result=='FAIL':
                broken.add(detail)
            if result=='WARN':
                print('::warning::Could not verify ' + detail)
    if broken:
        print('Broken references:', *sorted(broken), sep='\n', file=sys.stderr)
        sys.exit(1)


if __name__=='__main__':
    main()
