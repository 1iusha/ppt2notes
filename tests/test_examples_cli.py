from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lxml import html


class Examples(unittest.TestCase):
    def test_all_course_links(self):
        script = Path(__file__).resolve().parents[1] / 'scripts/build_examples.py'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            cmd = [sys.executable, script, '--out', root]
            subprocess.run(cmd, check=True)
            subprocess.run(cmd + ['--check'], check=True)
            pages = set(root.rglob('index.html'))
            self.assertEqual(len(pages), 4)
            for page in pages:
                doc = html.fromstring(page.read_text(encoding='utf-8'))
                self.assertNotIn('1iusha.github.io', page.read_text(encoding='utf8'))
                if page.parent.name == 'computer-systems':
                    bank = html.fromstring((page.parent/'bank/index.html').read_text(encoding='utf8'))
                    refs = doc.xpath('//a[starts-with(@href,"./bank/index.html#")]/@href')
                    self.assertEqual(len(refs), 34)
                    for href in refs:
                        self.assertIn(href.split('#')[1], bank.xpath('//@id'))
                links = doc.xpath('//*[@id="courses"]//a/@href')
                related = [link for link in links if not link.startswith('#')]
                self.assertTrue(related)
                for href in related:
                    self.assertIn((page.parent / href / 'index.html').resolve(), pages)
            self.assertFalse(list(root.rglob('*.pdf')))
