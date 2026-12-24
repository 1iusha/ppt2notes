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
                                          ('离散数学', 'discrete-math', 41, 8),
                                          ('计算机系统基础', 'computer-systems-notes', 64, 32)]:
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

    def test_systems_lecture_links(self):
        import fitz
        src = ROOT / 'examples' / '计算机系统基础'
        pdf = src / '计算机系统基础-课件与题库精讲.pdf'
        folder = self.build(src / 'course.html', 'computer-systems-notes',
                            '--related', '配套题库', './bank/', '--pdf', pdf, '--page-links')
        page = html.fromstring((folder / 'index.html').read_text(encoding='utf-8'))
        self.assertIn('./bank/', page.xpath('//*[@id="courses"]//a/@href'))
        self.assertEqual(page.xpath('//div[@class="chapterline"]/a/@href'),
                         [f'notes.pdf#page={n}' for n in range(2, 36)])
        lessons = page.xpath('//section[@data-kind="lesson"]')
        self.assertEqual(len(lessons), 32)
        with fitz.open(pdf) as doc:
            self.assertEqual(len(doc), 35)
            titles = [(title, n) for level, title, n in doc.get_toc() if level == 2]
            self.assertEqual(titles, [(el.find('h1').text_content(), n)
                                      for n, el in enumerate(lessons, 3)])
            for n, el in enumerate(lessons, 3):
                self.assertEqual(el.get('id'), f'p{n}')
                self.assertEqual(len(el.find_class('qa')), 2)
                self.assertEqual(len(el.find_class('watch')), 1)
                links = {link.get('uri') for link in doc[n-1].get_links()}
                for url in el.xpath('.//a[starts-with(@href, "https://")]/@href'):
                    self.assertIn(url, links)

    def test_systems_question_links(self):
        import fitz
        import re
        src = ROOT / 'examples' / '计算机系统基础'
        pdf = src / '计算机系统基础-期末题库与课件大题详解.pdf'
        args = ['--related', '返回精讲', '../']
        folder = self.build(src / 'bank.html', 'computer-systems', *args)
        self.assertNotIn('notes.pdf', (folder / 'index.html').read_text(encoding='utf-8'))
        self.build(src / 'bank.html', 'computer-systems', *args, '--pdf', pdf, '--page-links')
        page = html.fromstring((folder / 'index.html').read_text(encoding='utf-8'))
        self.assertEqual(page.xpath('//*[@id="courses"]//a/@href'), ['#home', '../'])
        with fitz.open(pdf) as doc:
            self.assertEqual(len(doc), 442)
            for href in page.xpath('//a[starts-with(@href, "notes.pdf#page=")]/@href'):
                self.assertTrue(1 <= int(href.split('=')[-1]) <= len(doc))
            examples = [n for level, title, n in doc.get_toc() if level == 3 and title.startswith('例 ')]
            self.assertEqual([int(q.xpath('.//a/@href')[0].split('=')[-1]) for q in page.find_class('qa')], examples)
            keys = ''.join(re.findall(r'^[A-D]+$', doc[-1].get_text(), re.M))
            marked = page.xpath('//div[@class="item"]/p/b[starts-with(text(), "选 ")]/text()')
            self.assertEqual(len(marked), 189)
            self.assertEqual(''.join(k[-1] for k in marked), keys)
        for label, count in [('单选', 189), ('问', 100), ('应用', 99)]:
            self.assertEqual(len(page.xpath(f'//h3[starts-with(text(), "{label} ")]')), count)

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
