import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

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


def validate(files):
    assert set(files) == {path + 'index.html' for path in paths} | {'style.css'}
    pages = {path: Page(files[path + 'index.html']) for path in paths}
    graph = {}
    titles = set()
    for path, page in pages.items():
        source = files[path + 'index.html']
        title = source.split('<title>')[1].split('</title>')[0]
        assert title and title not in titles
        titles.add(title)
        tags = [tag for tag, _ in page.tags]
        assert tags.count('h1') == 1 and 'details' in tags and 'summary' in tags
        assert any(d.get('name') == 'viewport' and 'width=device-width' in d['content'] for _, d in page.tags)
        assert [d['href'] for _, d in page.tags if 'aria-current' in d] == [urlsplit(base).path + path] * 2
        assert {link[1:] for link in page.links if link.startswith('#')} == page.ids
        assert 'button' not in tags and 'style.css' in source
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
        for bad in ('/help/', '/prose-voice/prose-voice/', 'absent/', '#missing', 'help/#missing', 'https://dixson3.github.io/wrong/'):
            with self.subTest(link=bad), self.assertRaises(AssertionError):
                validate(files | {'index.html': files['index.html'] + f'<a href="{bad}">bad</a>'})
        with self.assertRaises(AssertionError):
            validate(files | {'essay.md': 'private'})
        with self.assertRaises(AssertionError):
            validate(files | {'index.html': files['index.html'] + '<div id="tasks"></div>'})


if __name__ == '__main__':
    unittest.main()
