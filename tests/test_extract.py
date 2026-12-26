import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/extract.py'


class Extraction(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def extract(self, src):
        subprocess.run([sys.executable, SCRIPT, src, 'result.json'], cwd=self.folder, check=True)
        return json.loads((self.folder/'result.json').read_text(encoding='utf8'))['slides']

    def test_pptx(self):
        from pptx import Presentation
        from pptx.util import Inches
        doc = Presentation()
        slide = doc.slides.add_slide(doc.slide_layouts[1])
        slide.shapes.title.text = '关系的闭包'
        slide.placeholders[1].text = '传递闭包'
        slide.notes_slide.notes_text_frame.text = '保留原页码'
        table = slide.shapes.add_table(1,2,*[Inches(1)]*4).table
        table.cell(0,0).text = '甲'
        doc.save(self.folder/'课件.pptx')
        row, = self.extract('课件.pptx')
        self.assertEqual((row['title'],row['text'],row['notes']),('关系的闭包',['传递闭包'],'保留原页码'))
        self.assertEqual(row['tables'],[[['甲','']]])

    def test_pdf_without_text(self):
        import pymupdf
        with pymupdf.open() as doc:
            doc.new_page().insert_text((72,72),'lecture')
            doc.new_page()
            doc.save(self.folder/'slides.pdf')
        a,b = self.extract('slides.pdf')
        self.assertEqual(a['text'],['lecture'])
        self.assertFalse(a['needs_ocr'])
        self.assertTrue(b['needs_ocr'])
        self.assertEqual(b['no'],2)

    def test_reader_copy_matches(self):
        self.assertEqual(SCRIPT.read_bytes(),(ROOT/'ppt2web/scripts/extract.py').read_bytes())
