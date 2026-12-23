"""Rebuild real course sources and enforce the shared reader contract."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lxml import html

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'ppt2web'


class Reader(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def build(self, source, slug, *extra, success=True):
        result = subprocess.run([sys.executable, WEB / 'scripts/build_web.py', source, '--slug', slug,
                                 '--out', self.work / slug, *extra], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return self.work / slug

    def test_live_sources(self):
        for name, slug, count, videos in [('数字逻辑设计', 'logic-design', 32, 28),
                                          ('离散数学', 'discrete-math', 41, 8)]:
            with self.subTest(course=name):
                source = ROOT / 'examples' / name / 'course.html'
                folder = self.build(source, slug)
                self.build(source, slug, '--check')
                page = html.fromstring((folder / 'index.html').read_text(encoding='utf-8'))
                self.assertEqual(len(page.find_class('qa')), count)
                self.assertEqual(len(page.find_class('watch')), videos)
                self.assertFalse(page.xpath('//textarea|//*[@data-minutes or @data-kind="quiz" or @data-kind="answers"]'))
                self.assertNotIn('自测', page.text_content())
                for file in ['reader.js', 'style.css', 'mark.svg', 'surface.svg']:
                    self.assertEqual((folder / file).read_bytes(), (WEB / 'assets/reader' / file).read_bytes())

    def test_no_custom_theme_or_quiz(self):
        raw = (WEB / 'templates/course.html').read_text(encoding='utf-8')
        for text in ['<style>body{color:red}</style>', '<p style="color:red">x</p>',
                     '<section data-kind="quiz">限时自测</section>']:
            src = self.work / 'custom.html'
            src.write_text(raw.replace('</h2>', '</h2>' + text, 1), encoding='utf-8')
            self.build(src, 'custom', success=False)

    def test_detect_manual_edits(self):
        source = WEB / 'templates/course.html'
        folder = self.build(source, 'test')
        for file in ['index.html', 'style.css', 'reader.js']:
            path = folder / file
            original = path.read_bytes()
            path.write_bytes(original + b' ')
            self.build(source, 'test', '--check', success=False)
            self.assertEqual(path.read_bytes(), original + b' ')
            path.write_bytes(original)
