import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent / 'build/prose-voice'
base = 'https://dixson3.github.io/prose-voice/'
paths = {'', 'review/', 'prompts/', 'guidance/', 'decisions/', 'help/'}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = set()
        self.links = []
        self.tags = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        self.tags.append((tag, data))
        if 'id' in data:
            assert data['id'] not in self.ids, data
            self.ids.add(data['id'])
        for attr in ('href', 'src'):
            if attr in data:
                self.links.append(data[attr])


sample = """# Before the shift ends

I leave a note when a job is unfinished. Yesterday I wrote “waiting on parts” and went home.

The next lead needed to know who would call the supplier. I now write the next action and the name of the person responsible."""


def check_home(main):
    assert main.find('h1').text is None and main.find('h1/span').tail == 'prosevoice'
    subtitle = main.findtext('p[@class="subtitle"]', '')
    for term in ('agent skill', 'drafting', 'reviewing', 'persuasive', 'explanatory', 'Markdown essays'):
        assert term in subtitle
    assert '-g' in ''.join(main.itertext()) and 'across projects' in ''.join(main.itertext())
    terminal = main.find('div[@class="terminal"]')
    assert terminal is not None
    bar = terminal.find('div[@aria-hidden="true"]')
    assert bar is not None and len(bar.findall('i')) == 3 and ''.join(bar.itertext()) == 'bash'
    assert terminal.findtext('pre/span[@aria-hidden="true"]') == '$'
    command = 'npx skills@latest add dixson3/prose-voice --skill prosevoice -g -y'
    assert terminal.findtext('pre/code') == command
    assert ''.join(terminal.find('pre').itertext()) == '$' + command
    assert [a.get('href') for a in main.findall('div[@class="actions"]/a')] == ['review/', '#tasks']
    assert main.findtext('h2[@id="tasks"]') == 'Choose a task'
    cards = main.findall('div[@class="cards"]/a[@class="card"]')
    assert len(cards) == 4 and {a.get('href') for a in cards} == paths - {'', 'review/'}
    for card in cards:
        assert card.findtext('h3') and card.findtext('p')
        assert card.findtext('h3/span[@aria-hidden="true"]') == '→'


def check_setup(main):
    blocks = [node.text for node in main.findall('pre/code')]
    for command in ('pv rule', 'pv rule --apply'):
        assert [block for block in blocks if command in block.splitlines()] == [command]
    children = list(main)
    preview = children.index(main.find("pre[code='pv rule']"))
    apply = children.index(main.find("pre[code='pv rule --apply']"))
    warning = ' '.join(''.join(node.itertext()) for node in children[preview+1:apply])
    for phrase in ('Inspect every', 'confirm', 'pv init --scope project', 'user-wide', '~/.pi/agent/AGENTS.md'):
        assert phrase in warning
    content = ''.join(main.itertext())
    for phrase in ('-g', 'across projects', 'project installation', 'pv init --scope user', 'ready: true',
                   'required tools and guides', 'rules', 'actions', 'missing or stale', 'explicit review can proceed'):
        assert phrase in content, phrase


def validate(files):
    assert set(files) == {path + 'index.html' for path in paths} | {'style.css'}
    pages = {path: Page(files[path + 'index.html']) for path in paths}
    graph = {}
    titles = set()
    for path, page in pages.items():
        source = files[path + 'index.html']
        title = source.split('<title>')[1].split('</title>')[0]
        assert title and '<' not in title and title not in titles
        titles.add(title)
        tags = [tag for tag, _ in page.tags]
        assert tags.count('h1') == 1 and 'details' in tags and 'summary' in tags
        assert any(d.get('name') == 'viewport' and 'width=device-width' in d['content'] for _, d in page.tags)
        assert [d['href'] for _, d in page.tags if 'aria-current' in d] == [urlsplit(base).path + path] * 2
        assert {link[1:] for link in page.links if link.startswith('#')} == page.ids
        assert 'button' not in tags and 'style.css' in source
        main = ET.fromstring(source[source.index('<main'):source.index('</main>') + 7])  # noqa: S314 - locally generated static markup
        assert ('link', {'rel': 'stylesheet', 'href': '/prose-voice/style.css'}) in page.tags
        if path:
            assert tags.count('aside') == 1
            aside = Page(source.split('<aside>')[1].split('</aside>')[0])
            assert aside.links == ['#' + h.attrib['id'] for h in main.findall('h2')] != []
        else:
            assert 'aside' not in tags
            check_home(main)
        for block in main.iter('pre'):
            if block.get('class') != 'sample':
                assert block.get('tabindex') == '0'
        if path in ('review/', 'help/'):
            check_setup(main)
        if path == 'review/':
            assert main.findtext('pre[@class="sample"]/code') == sample
            assert 'pre.sample {white-space:pre-wrap;overflow-wrap:anywhere}' in files['style.css']
            assert 'pre {overflow:auto' in files['style.css']
        graph[path] = set()
        for link in page.links:
            target = urlsplit(urljoin(base + path, link))
            if target.netloc != urlsplit(base).netloc:
                assert target.netloc == 'github.com'
                continue
            assert target.path.startswith('/prose-voice/'), link
            key = unquote(target.path).removeprefix('/prose-voice/')
            if key == 'style.css':
                continue
            key = key.removesuffix('index.html')
            assert key in pages, link
            assert not target.fragment or unquote(target.fragment) in pages[key].ids, link
            graph[path].add(key)
    visited = set()
    todo = {''}
    while todo:
        key = todo.pop()
        visited.add(key)
        todo.update(graph[key] - visited)
    assert visited == paths
    for phrase in ('npx skills@latest add dixson3/prose-voice --skill prosevoice -g -y', 'pv()','pv init', 'pv-template: unfilled', 'pv rule --apply', 'pv check', 'review handoff.md', 'Mira will call'):
        assert phrase in files['review/index.html'], phrase


class Site(unittest.TestCase):
    def test_output(self):
        entries = list(root.rglob('*'))
        self.assertFalse(root.is_symlink() or any(item.is_symlink() for item in entries))
        self.assertEqual({item.name for item in entries if item.is_dir()}, {p.strip('/') for p in paths if p})
        files = {item.relative_to(root).as_posix(): item.read_text() for item in entries if item.is_file()}
        validate(files)
        for key in paths - {''}:
            name = key + 'index.html'
            with self.subTest(toc=name), self.assertRaises(AssertionError):
                validate(files | {name: files[name].split('<aside>')[0] + '</div></body></html>'})
        with self.assertRaises(AssertionError):
            validate(files | {'index.html': files['index.html'].replace('<code>npx', '<code>$ npx')})
        for path in ('review/index.html', 'help/index.html'):
            warning = next(line for line in files[path].split('<p') if line.startswith(' class="warning"')).split('</p>')[0]
            paragraph = '<p' + warning + '</p>'
            for broken in (files[path].replace('pv rule</code></pre>', 'pv rule\npv rule --apply</code></pre>'),
                           files[path].replace(paragraph, '') + paragraph):
                with self.subTest(path=path), self.assertRaises(AssertionError):
                    validate(files | {path: broken})
        with self.assertRaises(AssertionError):
            validate(files | {'review/index.html': files['review/index.html'].replace(sample, sample.replace('\n\n', ' '))})
        for bad in ('/help/', '/prose-voice/prose-voice/', 'absent/', '#missing', 'help/#missing', 'https://dixson3.github.io/wrong/'):
            with self.subTest(link=bad), self.assertRaises(AssertionError):
                validate(files | {'index.html': files['index.html'] + f'<a href="{bad}">bad</a>'})
        with self.assertRaises(AssertionError):
            validate(files | {'essay.md': 'private'})
        with self.assertRaises(AssertionError):
            validate(files | {'index.html': files['index.html'] + '<div id="tasks"></div>'})


if __name__ == '__main__':
    unittest.main()
