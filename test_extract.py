import json
import tempfile
import unittest
from pathlib import Path

from extract import TYPES, extract, geometry, read


class ReportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.pages = self.root / "pages.json"
        self.pages.write_text('{"pageOrder":["p"]}')
        folder = self.root / "p"
        visual = folder / "visuals" / "a"
        visual.mkdir(parents=True)
        self.page = dict(width=1280,height=848,displayName="confidential")
        self.item = dict(position=dict(x=16,y=92,width=238,height=110,z=1),
                         visual=dict(visualType="card",query="confidential",title="confidential"))
        (folder / "page.json").write_text(json.dumps(self.page))
        self.visual = visual / "visual.json"
        self.visual.write_text(json.dumps(self.item))

    def test_drop_metadata(self):
        self.assertEqual(extract(self.root),[dict(width=1280,height=848,boxes=[["KPI card",16,92,238,110]])])

    def test_invalid_metadata(self):
        for ids in ([],["p","p"],["../p"]):
            self.pages.write_text(json.dumps(dict(pageOrder=ids)))
            with self.assertRaises(ValueError):
                extract(self.root)
        for bad in (None, True, -1, float("inf")):
            with self.assertRaises(ValueError):
                geometry(dict(self.page,width=bad),[self.item])
        for bad in (-1, True, float("nan"), 1266):
            with self.assertRaises(ValueError):
                geometry(self.page,[dict(self.item,position=dict(self.item["position"],x=bad))])
        with self.assertRaises(ValueError):
            geometry(self.page,[])
        with self.assertRaises(ValueError):
            geometry(self.page,[dict(self.item,visual=dict(visualType="unknown"))])

    def test_symlinks(self):
        file = self.root / "link"
        file.symlink_to(self.visual)
        with self.assertRaises(ValueError):
            read(file)
        extra = self.root / "p/visuals/link"
        extra.symlink_to(self.visual.parent)
        with self.assertRaises(ValueError):
            extract(self.root)
        self.pages.write_text('{"pageOrder":["alias"]}')
        (self.root/"alias").symlink_to(self.root/"p")
        with self.assertRaises(ValueError):
            extract(self.root)

    def test_public_report(self):
        pages = json.loads(Path("docs/layout.json").read_text())
        self.assertEqual([len(p["boxes"]) for p in pages], [12,10,15,11,8])
        for page in pages:
            self.assertEqual(set(page), {"width","height","boxes"})
            self.assertEqual((page["width"],page["height"]),(1280,848))
            for kind,x,y,w,h in page["boxes"]:
                self.assertIn(kind,TYPES.values())
                self.assertTrue(all(type(v) in (int,float) for v in (x,y,w,h)))
                self.assertTrue(0<=x<x+w<=page["width"] and 0<=y<y+h<=page["height"])
