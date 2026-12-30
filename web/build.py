import re
import shutil
from html import escape
from pathlib import Path

base = Path(__file__).resolve().parent
root = base / 'build'
if root.is_symlink():
    raise ValueError('Unsafe build directory')
if root.exists():
    shutil.rmtree(root)
out = root / 'prose-voice'
out.mkdir(parents=True)
repo = 'https://github.com/dixson3/prose-voice/blob/main/'
prefix = '/prose-voice/'
pages = {}
for section in re.split(r'\n@?(?=[a-z/]+[|])', (base / 'guide.txt').read_text().strip()):
    slug, group, title = section.strip().splitlines()[0].split('|')
    pages[slug] = (group, title, section.splitlines()[1:])


def url(slug):
    return prefix if slug == 'home' else prefix + slug + '/'


for slug, (_group, title, lines) in pages.items():
    nav = ''
    last = None
    for key, (category, label, _) in pages.items():
        if category != last:
            nav += f'<strong>{category}</strong>'
            last = category
        active = ' aria-current="page"' if key == slug else ''
        nav += f'<a href="{url(key)}"{active}>{label}</a>'
    article = toc = ''
    for line in lines:
        if line.startswith('#'):
            anchor, heading = line[1:].split('|')
            article += f'<h2 id="{anchor}">{heading}</h2>'
            toc += f'<a href="#{anchor}">{heading}</a>'
        elif line.startswith('+'):
            destination, name, description = line[1:].split('|')
            article += (f'<a class="card" href="{url(destination)}"><h3>{name}'
                        f'<span aria-hidden="true">→</span></h3><p>{description}</p></a>')
        elif line.startswith('!'):
            article += f'<p class="warning">{line[1:]}</p>'
        elif line.startswith('~'):
            sample = escape(line[1:].replace('§', '\n'))
            article += f'<pre class="sample"><code>{sample}</code></pre>'
        elif line == '%':
            article += f'''<div class="diagram" tabindex="0" role="region" aria-label="Scrollable activity diagram"><img src="{prefix}activity.svg" alt="Writer and agent activity from request through setup, alternative gates, corrections and delivery"></div>'''
        elif line.startswith('$'):
            shell = slug.startswith('implementation') or line.startswith('$npx ')
            if not shell:
                article += '<div class="speaker">You</div>'
            article += '<pre tabindex="0"><code>' + escape(line[1:].replace('§', '\n')) + '</code></pre>'
        elif line.startswith('>'):
            article += f'<div class="speaker reply">Example agent reply</div><blockquote>{line[1:]}</blockquote>'
        elif line.startswith(('<div', '</div>', '<p class=')):
            article += line
        elif line:
            article += '<p>' + line.replace('REPO/', repo) + '</p>'
    if slug == 'home':
        heading = '<span aria-hidden="true">¶</span>prosevoice'
        title = 'User guide'
        sidebar = ''
    else:
        heading = escape(title)
        sidebar = f'<aside><strong>On this page</strong>{toc}</aside>'
    target = out / url(slug).removeprefix(prefix)
    target.mkdir(parents=True, exist_ok=True)
    (target / 'index.html').write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · prosevoice</title><link rel="stylesheet" href="{prefix}style.css"></head>
<body><header><a href="{prefix}">¶ prosevoice</a><a href="https://github.com/dixson3/prose-voice">GitHub ↗</a></header>
<details><summary>Guide menu</summary><nav aria-label="Mobile guide">{nav}</nav></details>
<div class="layout"><nav aria-label="Guide">{nav}</nav><main class="{'hero' if slug == 'home' else 'detail'}"><h1>{heading}</h1>{article}</main>
{sidebar}</div></body></html>''')
(out / 'activity.svg').write_bytes((base / 'activity.svg').read_bytes())
(out / 'style.css').write_bytes((base / 'style.css').read_bytes())
