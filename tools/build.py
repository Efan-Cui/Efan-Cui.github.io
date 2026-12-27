"""Generate static academic content for GitHub Pages. Python 3.10+, no packages."""
import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from html import escape as esc
import json
from pathlib import Path
import re
import textwrap
from urllib.parse import urljoin, urlsplit

HOME = Path(__file__).resolve().parents[1]
BASE = 'https://efan-cui.github.io/'
NAME = 'Yifan Cui'
DESCRIPTION = ("Yifan Cui is a master's student at the University of Science and Technology Beijing, "
               "focusing on efficient model inference, compression, and quantization.")
DATA = json.loads((HOME / 'site-data/academic.json').read_text(encoding='utf8'))
PAPERS = DATA['publications']
ICONS = {
    'paper': '<path d="M4 2h10l6 6v14H4zM14 2v6h6M8 12h8M8 16h6"/>',
    'code': '<use href="#github-mark" fill="currentColor" stroke="none"/>',
    'project': '<circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.5" ry="10"/><path d="M2 12h20"/>',
    'poster': '<rect x="3" y="3" width="18" height="14" rx="2"/><path d="M7 21h10m-5-4v4M7 7h10M7 11h3m4 0h3"/>',
    'video': '<rect x="2" y="5" width="14" height="14" rx="3"/><path d="m16 10 6-4v12l-6-4z"/>',
    'slides': '<path d="M2 3h20M4 3v13h16V3M12 16v5m-4 0h8M8 12l3-3 2 2 3-4"/>',
    'bibtex': '<path d="M9 4H7a2 2 0 0 0-2 2v4l-3 2 3 2v4a2 2 0 0 0 2 2h2M15 4h2a2 2 0 0 1 2 2v4l3 2-3 2v4a2 2 0 0 1-2 2h-2"/>'
}
LABELS = {'paper': ('Paper', '论文'), 'code': ('Code', '代码'), 'project': ('Project', '项目'),
          'poster': ('Poster', '海报'), 'video': ('Oral video', '报告视频'), 'slides': ('Slides', '幻灯片'),
          'bibtex': ('BibTeX', 'BibTeX')}


def version(path):
    # Normalize line endings so Windows and Linux produce identical URLs.
    content = path.read_bytes()
    if path.suffix in ('.css', '.js', '.svg'):
        content = content.replace(b'\r\n', b'\n')
    return sha256(content).hexdigest()[:10]


def url(value):
    absolute = urljoin(BASE, value)
    if urlsplit(absolute).scheme != 'https' or not urlsplit(absolute).netloc:
        raise ValueError(f'Expected HTTPS or a site path: {value}')
    return esc(value)


def display_name(name):
    return ' '.join(reversed(name.split(', ', 1)))


def bibtex(p):
    # Keep the conference record separate from the date of the arXiv preprint.
    fields = [('title', p['title']), ('author', ' and '.join(p['authors'])),
              ('booktitle', p['booktitle']), ('year', str(p['year']))]
    lines = [f"@inproceedings{{{p['id']},"]
    for key, value in fields:
        line = f'  {key} = {{{value}}}' + (',' if key != 'year' else '')
        lines.append(textwrap.fill(line, width=78, subsequent_indent=' ' * (len(key) + 6),
                                   break_long_words=False, break_on_hyphens=False))
    return '\n'.join(lines + ['}'])


def article(p):
    authors = []
    for raw in p['authors']:
        name = display_name(raw)
        author = {'@type': 'Person', 'name': name}
        if name == NAME:
            author.update({'@id': BASE + '#person', 'url': BASE})
        authors.append(author)
    page = urljoin(BASE, p['project'])
    return {'@type': 'ScholarlyArticle', '@id': page + '#article', 'url': page,
            'headline': p['title'], 'name': p['title'], 'author': authors,
            'datePublished': p['preprintDate'], 'description': p['summary']['en'],
            'sameAs': p['paper'], 'identifier': 'arXiv:' + p['arxiv'],
            'image': urljoin(BASE, p['figure']), 'inLanguage': 'en',
            'encoding': {'@type': 'MediaObject', 'encodingFormat': 'application/pdf',
                         'contentUrl': 'https://arxiv.org/pdf/' + p['arxiv']}}


def metadata(p=None):
    if p:
        address = urljoin(BASE, p['project'])
        title = f"{p['short']} | {p['venue']} {p['year']}" + (' Oral' if p['oral'] else '')
        description = p['summary']['en']
        alt = f"{p['short']} video quality and inference efficiency comparison"
        graph = [article(p)]
    else:
        address, title, description = BASE, 'Yifan Cui | Personal Homepage', DESCRIPTION
        alt = 'Yifan Cui · Efficient inference, model compression and low-bit quantization'
        profile = {'@type': 'Person', '@id': BASE + '#person', 'name': NAME, 'alternateName': '崔艺凡',
                   'url': BASE, 'affiliation': {'@type': 'CollegeOrUniversity',
                   'name': DATA['education'][0]['school']['en'], 'url': 'https://www.ustb.edu.cn/'},
                   'alumniOf': [{'@type': 'CollegeOrUniversity', 'name': e['school']['en']}
                                for e in DATA['education'][1:]],
                   'knowsAbout': ['Efficient model inference', 'Model compression', 'Model quantization'],
                   'sameAs': ['https://github.com/Efan-Cui']}
        graph = [{'@type': 'ProfilePage', 'url': BASE, 'name': title, 'mainEntity': profile,
                  'hasPart': [{'@id': article(pub)['@id']} for pub in PAPERS]}]
        graph += [article(pub) for pub in PAPERS]
    def asset(name):
        return name if p else f'{name}?v={version(HOME / name)}'
    image = address + asset('share.png')
    lines = [f'<title>{esc(title)}</title>', f'<link rel="canonical" href="{esc(address)}">',
             f'<link rel="icon" href="{asset("favicon.png")}" type="image/png" sizes="64x64">',
             f'<link rel="icon" href="{asset("favicon.svg")}" type="image/svg+xml" sizes="any">',
             f'<link rel="apple-touch-icon" href="{asset("apple-touch-icon.png")}">']
    tags = [('description', description), ('robots','index,follow,max-image-preview:large'),
            ('og:type','article' if p else 'profile'), ('og:title', title), ('og:url', address),
            ('og:description', description), ('og:image', image), ('og:image:alt', alt),
            ('og:image:width','1200'), ('og:image:height','630'), ('og:image:type','image/png'),
            ('twitter:card','summary_large_image'), ('twitter:title', title),
            ('twitter:description',description), ('twitter:image',image), ('twitter:image:alt',alt)]
    if p:
        tags.append(('citation_title',p['title']))
        tags.extend(('citation_author', author) for author in p['authors'])
        tags += [('citation_publication_date',str(p['year'])),
                 ('citation_online_date',p['preprintDate'].replace('-','/')),
                 ('citation_conference_title',p['booktitle']),
                 ('citation_arxiv_id',p['arxiv'])]
    for key, value in tags:
        attr = 'property' if key.startswith('og:') else 'name'
        lines.append(f'<meta {attr}="{key}" content="{esc(value)}">')
    schema = json.dumps({'@context':'https://schema.org', '@graph':graph}, ensure_ascii=False, indent=2)
    lines.append('<script type="application/ld+json">\n' + schema.replace('<', r'\u003c') + '\n</script>')
    return '\n'.join(lines)


def translated(tag, pair, cls=''):
    attr = f' class="{cls}"' if cls else ''
    return f'<{tag}{attr} data-zh="{esc(pair["zh"])}">{esc(pair["en"])}</{tag}>'


def education(e):
    return f"""        <article class="education-item">
          {translated('div', e['period'], 'education-period')}
          <div class="education-school">
            <img class="education-emblem" src="{url(e['emblem'])}" width="56" height="56" loading="lazy" decoding="async" alt="">
            <div class="education-detail">
              {translated('strong', e['school'])}
              {translated('p', e['degree'])}
              {translated('p', e['location'])}
            </div>
          </div>
        </article>"""


def publication(p):
    key, name = p['id'], esc(p['short'])
    authors = ', '.join(f'<strong>{NAME}</strong>' if a == NAME else esc(a)
                        for a in map(display_name, p['authors']))
    links = []
    for kind, (en, zh) in LABELS.items():
        label = translated('span', {'en': en, 'zh': zh})
        icon = f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[kind]}</svg>'
        if kind == 'bibtex':
            links.append(f'<button type="button" class="bib-toggle" aria-controls="bib-{key}" aria-expanded="false" hidden>{icon}{label}</button>')
        elif p.get(kind):
            links.append(f'<a href="{url(p[kind])}">{icon}{label}</a>')
    oral = ' <strong class="publication-oral">Oral</strong>' if p['oral'] else ''
    actions = '\n            '.join(links)
    return f"""      <article class="publication-item" id="{key}">
        <a class="publication-preview" href="{url(p['figure'])}" target="_blank" rel="noopener"
           data-zh-label="在新标签页中查看 {name} 方法原图" aria-label="Open the full-resolution {name} method overview in a new tab">
          <img class="publication-image" src="{url(p['preview'])}?v={version(HOME/p['preview'])}" width="{p['width']}" height="{p['height']}"
               loading="lazy" decoding="async" data-zh-alt="{name} 方法概览" alt="{name} method overview">
        </a>
        <div class="publication-content">
          <h3><a href="{url(p['project'])}">{esc(p['title'])}</a></h3>
          <p>{authors}</p>
          <p><em>{esc(p['venue'])} {p['year']}</em>{oral}</p>
          <p><strong data-zh="总结">Summary</strong> · {translated('span',p['summary'])}</p>
          <div class="publication-links">
            {actions}
          </div>
          <noscript><a href="citations/{key}.bib">BibTeX</a></noscript>
        </div>
        <div class="bib-panel" id="bib-{key}" hidden>
          <div class="bib-tools">
            <a href="citations/{key}.bib" download data-zh="下载 .bib">Download .bib</a>
            <button class="bib-copy" type="button" data-zh="复制 BibTeX">Copy BibTeX</button>
            <span role="status"></span>
          </div>
          <pre tabindex="0"><code>{esc(bibtex(p))}</code></pre>
        </div>
      </article>"""


def region(html, name, body):
    start, end = f'<!-- begin {name} -->', f'<!-- end {name} -->'
    if html.count(start) != 1 or html.count(end) != 1:
        raise ValueError(f'Missing or duplicate marker: {name}')
    left, right = html.split(start)
    indent = left.split('\n')[-1]
    return left + start + '\n' + body + '\n' + indent + end + right.split(end)[1]


def project_html(html, p):
    html = region(html, 'metadata', textwrap.indent(metadata(p), '  '))
    html = region(html, 'citation', '        <pre tabindex="0"><code id="bibtex">' +
                  esc(bibtex(p)) + '</code></pre>')
    def pill(match):
        kind, content = match.groups()
        attrs = f'class="pill" data-resource="{kind}"'
        if not p.get(kind):
            return f'<span {attrs} role="link" aria-disabled="true">{content}</span>'
        return f'<a {attrs} href="{url(p[kind])}">{content}</a>'
    return re.sub(r'<(?:a|span) class="pill" data-resource="(\w+)"[^>]*>(.*?)</(?:a|span)>',
                  pill, html, flags=re.S)


def build():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, help='TangentQuant gh-pages worktree')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    updates = {}
    if len({p['id'] for p in PAPERS}) != len(PAPERS):
        raise ValueError('Duplicate publication id')
    for p in PAPERS:
        if not re.fullmatch('[a-z0-9-]+', p['id']):
            raise ValueError('Invalid publication id')
        p['paper'] = 'https://arxiv.org/abs/' + p['arxiv']
        updates[HOME/'citations'/f"{p['id']}.bib"] = bibtex(p) + '\n'
    page = HOME/'index.html'
    html = page.read_text(encoding='utf8')
    html = region(html,'metadata',textwrap.indent(metadata(),'  '))
    html = region(html,'papers','\n'.join(map(publication, PAPERS)))
    html = region(html,'education','\n'.join(map(education, DATA['education'])))
    for file in ['stylesheet.css', 'profile-data.js', 'profile.js']:
        html = re.sub(r'"' + re.escape(file) + r'(?:\?v=[\w-]+)?"',
                      f'"{file}?v={version(HOME/file)}"', html)
    # Preserve the date on a no-op rebuild, even if the checking machine's clock differs.
    digest = sha256(region(html, 'updated', '').encode()).hexdigest()[:16]
    if f'data-revision="{digest}"' not in html:
        d = datetime.now(timezone(timedelta(hours=8)))
        stamp = (f'          <span class="mountain-updated" data-revision="{digest}" '
                 f'data-zh="最后更新于 {d.year} 年 {d.month} 月 {d.day} 日">'
                 f'Updated {d:%B} {d.day}, {d.year}</span>')
        html = region(html,'updated',stamp)
    updates[page] = html
    urls = [BASE] + [urljoin(BASE,p['project']) for p in PAPERS if p['project'].startswith('/')]
    updates[HOME/'sitemap.xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'  <url><loc>{esc(u)}</loc></url>\n' for u in dict.fromkeys(urls)) + '</urlset>\n')
    if args.project:
        t = next(p for p in PAPERS if p['id']=='tangentquant')
        target = args.project/'index.html'
        updates[target] = project_html(target.read_text(encoding='utf8'),t)
        updates[args.project/'tangentquant.bib'] = bibtex(t) + '\n'
    dirty = []
    for path, output in updates.items():
        if path.exists() and path.read_text(encoding='utf8') == output:
            continue
        dirty.append(str(path))
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(output, encoding='utf8')
    if args.check and dirty:
        raise SystemExit('Regenerate before publishing: ' + ', '.join(dirty))
    print('Updated: ' + ', '.join(dirty) if dirty else 'Static output is current.')


if __name__ == '__main__':
    build()
