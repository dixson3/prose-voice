import json
import re
import unittest
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent / 'build/prose-voice'
base = 'https://dixson3.github.io/prose-voice/'

legacy = {
    '': 'tasks', 'review/': 'sample install setup', 'prompts/': 'draft review challenge export',
    'guidance/': 'reader voice figures config', 'decisions/': 'scope edits sources ready',
    'help/': 'commands reports lint blocked',
}
paths = set(legacy) | {'activity/', 'implementation/'}
paths.update('guidance/' + name + '/' for name in ('audience', 'voice', 'figures', 'config'))
paths.update('implementation/' + name + '/' for name in ('setup', 'rule', 'language', 'reports', 'migration'))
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


def validate(files):
    pages = {path: Page(files[path]) for path in paths}
    titles = set()
    for path, page in pages.items():
        source = files[path]
        assert source.count('<title>') == source.count('<h1>') == 1
        titles.add(source.split('<title>')[1].split('</title>')[0])
        assert 'width=device-width' in source
        assert set(legacy.get(path, '').split()) <= page.ids
        for nav in re.findall(r'<nav .*?</nav>', source, re.S):
            links = [attrs for tag, attrs in Page(nav).tags if tag == 'a']
            assert sorted(a['href'] for a in links) == sorted('/prose-voice/' + p for p in paths)
            assert [a['href'] for a in links if a.get('aria-current') == 'page'] == ['/prose-voice/' + path]
        assert source.count('<nav ') == 2
        if path:
            aside = source.split('<aside>')[1].split('</aside>')[0]
            assert page.ids and set(Page(aside).links) == {'#' + name for name in page.ids}
        else:
            assert '<aside>' not in source and 'terminal' not in source
        for ref in page.links:
            link = urlsplit(urljoin(base + path, ref))
            if link.hostname != urlsplit(base).hostname:
                assert link.scheme == 'https' and link.hostname == 'github.com'
                continue
            assert link.path.startswith('/prose-voice/')
            target = unquote(link.path[len('/prose-voice/'):])
            assert target in files, ref
            if link.fragment:
                assert unquote(link.fragment) in pages[target].ids
        if not path.startswith('implementation/'):
            assert not re.search(r'\bpv (?:[a-z]+|\()|prosevoice\.py', source)
    assert len(titles) == len(paths)
    assert '<pre tabindex="0"><code>Use prosevoice' in files['']
    home = files[''].split('<main')[1].split('</main>')[0]
    assert 'review/#install' in home and 'Leave my file unchanged' in home
    assert 'Example agent reply' in home and '/prosevoice</code>' in home
    for slug in ('audience', 'voice', 'figures', 'config'):
        assert f'href="/prose-voice/guidance/{slug}/"' in home
    assert '<pre class="sample"><code>' + sample + '</code>' in files['review/']
    assert 'npx skills@latest add dixson3/prose-voice --skill prosevoice -g -y' in files['review/']
    assert 'who would call the supplier' in files['review/']
    for slug, heading in [('audience', 'De-jargon table'), ('voice', 'Register / mechanics'), ('figures', 'Style block')]:
        body = files['guidance/' + slug + '/']
        assert '## ' + heading in body and 'handoff.md' in body and 'pv-template: unfilled' in body
    config = files['guidance/config/'].split('<pre class="sample"><code>')[2].split('</code>')[0]
    data = json.loads(unescape(config))
    assert type(data['schema_version']) is int and data == {
        'schema_version': 1, 'artifacts': {'location': 'adjacent'},
        'guidance': {'AUDIENCE.md': ['notes/reader.md', 'team/lead.md'], 'VOICE.md': ['.prosevoice/VOICE.md']}}
    commands = set()
    for path in paths:
        if path.startswith('implementation/'):
            commands.update(re.findall(r'<code>pv ([a-z]+)\b', files[path]))
    assert commands == {"version","config","resolve","check","init","rule","artifacts","policy","lint","extract","premise","ready","migrate"}
    rule = files['implementation/rule/']
    assert rule.index('<code>pv rule</code>') < rule.index('Inspect every target') < rule.index('<code>pv rule --apply</code>')
    assert rule.index('<code>pv rule --remove</code>') < rule.index('<code>pv rule --remove --apply</code>')
    activity = files['activity/']
    assert 'href="../activity.svg"' in activity and 'src="/prose-voice/activity.svg"' in activity
    assert 'alt="Writer and agent' in activity and 'Defer and stop' in activity and 'Recheck after corrections' in activity
    assert '<!' not in files['activity.svg']
    svg = ET.fromstring(files['activity.svg'])  # noqa: S314 - local allowlisted asset
    assert svg.get('aria-labelledby') == 'activity-title activity-desc'
    _, _, width, height = map(float, svg.attrib['viewBox'].split())
    assert 0 < width < height and '<img class="diagram"' in activity
    assert 'Scrollable activity diagram' not in activity
    background = svg.find('{*}rect')
    assert background is not None and background.get('width') == background.get('height') == '100%'
    for name in ('title', 'desc'):
        element = svg.find('{*}' + name)
        assert element is not None and element.text and element.get('id') == 'activity-' + name
    panels = svg.findall('{*}g')
    expected = {
        'setup': {'01', 'Ready?', '[DEFER]', '[RETRY]'},
        'writing': {'02', '[DRAFT]', '[REVIEW]', 'Edit agreed?', 'Apply agreed edits'},
        'delivery': {'03', 'Blocked?', 'Settled?', '[RETRY]', 'or verify export'},
    }
    assert [panel.get('id') for panel in panels] == list(expected)
    for panel in panels:
        labels = {item.text for item in panel.iterfind('.//{*}text')}
        assert expected[panel.attrib['id']] <= labels
        assert panel.findall('{*}polygon')
        circles = panel.findall('{*}circle')
        centers = [(c.get('cx'), c.get('cy')) for c in circles]
        assert len(set(centers)) < len(centers)  # Concentric circles mark an activity final.
        edges = panel.findall('{*}path[@class="edge"]')
        assert 0 < len(edges) <= 12 and all(e.get('marker-end') == 'url(#arrow)' for e in edges)
    assert svg.find('.//{*}marker[@id="arrow"]') is not None
    for item in svg.iter():
        assert not item.tag.endswith(('script', 'image', 'foreignObject'))
        for name, value in item.attrib.items():
            if name.endswith('href'):
                assert value.startswith('#') and svg.find(f'.//*[@id="{value[1:]}"]') is not None


def inspect_tree(root=root):
    expected = {path + 'index.html' for path in paths} | {'style.css', 'activity.svg'}
    assert not root.is_symlink() and not root.parent.is_symlink()
    assert list(root.parent.iterdir()) == [root]
    entries = list(root.rglob('*'))
    assert not any(p.is_symlink() for p in entries)
    assert {p.relative_to(root).as_posix() for p in entries if p.is_dir()} == {p.rstrip('/') for p in paths if p}
    assert {p.relative_to(root).as_posix() for p in entries if p.is_file()} == expected
    return {p: (root / p / 'index.html').read_text() for p in paths} | {
        name: (root / name).read_text() for name in ('style.css', 'activity.svg')}


class Site(unittest.TestCase):
    def test_site(self):
        validate(inspect_tree())

    def test_unexpected_output(self):
        with TemporaryDirectory(dir=Path(__file__).parent) as scratch:
            site = Path(scratch) / 'prose-voice'
            for path in paths:
                directory = site / path
                directory.mkdir(parents=True, exist_ok=True)
                (directory / 'index.html').touch()
            for asset in ('style.css', 'activity.svg'):
                (site / asset).touch()
            inspect_tree(site)
            extra = site / 'unexpected'
            extra.touch()
            with self.assertRaises(AssertionError):
                inspect_tree(site)
            extra.unlink()
            extra.symlink_to('style.css')
            with self.assertRaises(AssertionError):
                inspect_tree(site)

    def test_damage(self):
        files = inspect_tree()
        for path, before, after in [
            ('', '/prose-voice/', '/'), ('', '/prose-voice/', '/prose-voice/prose-voice/'),
            ('', 'review/#install', 'review/#absent'), ('', 'id="tasks"', 'id="lost"'),
            ('', '<main', '<div id="tasks"></div><main'), ('review/', 'waiting on parts', 'lost'),
            ('guidance/config/', '&quot;schema_version&quot;: 1', '"schema_version": true'),
            ('guidance/config/', '&quot;location&quot;:', 'location:'), ('help/', '</main>', 'pv check</main>'),
            ('implementation/rule/', 'Inspect every target', 'Read'),
            ('implementation/rule/', 'pv rule</code>', 'pv rule\npv rule --apply</code>'),
            ('activity/', 'src="/prose-voice/activity.svg"', ''), ('activity.svg', '[RETRY]', ''),
            ('activity.svg', 'id="arrow"', 'id="lost"'),
        ]:
            with self.subTest(path=path, before=before):
                assert before in files[path]
                with self.assertRaises((AssertionError, ValueError, IndexError)):
                    validate(files | {path: files[path].replace(before, after, 1)})


if __name__ == '__main__':
    unittest.main()
