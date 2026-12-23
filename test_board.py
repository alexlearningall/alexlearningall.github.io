import unittest, tempfile, json
from datetime import date
from pathlib import Path
from board import validate, active, render, manage, refresh, load, ROOT
D=date(2026,12,23)
class BoardTests(unittest.TestCase):
    def setUp(self): self.jobs=load(ROOT/"test_fixture.json")
    def title(self,id): return next(j["title"] for j in self.jobs if j["id"]==id)
    def test_visibility(self):
        ids={j["id"] for j in active(self.jobs,D)}
        self.assertEqual(len(ids),8)
        self.assertTrue(all(f"AI-{i:03}" not in ids for i in range(909,914)))
        md,_=render(self.jobs,{},D)
        self.assertNotIn(self.title("AI-912"),md);self.assertNotIn(self.title("AI-909"),md)
        self.assertNotRegex(md,r"AI-[0-9]{3}")
        self.assertIn(self.title("AI-901"),md)
    def test_rotation_deterministic_and_fair(self):
        _,s=render(self.jobs,{},D);_,repeat=render(self.jobs,s,D)
        self.assertEqual(s,repeat);self.assertEqual(s["featured"][0],"AI-901")
        _,next_s=render(self.jobs,s,date(2026,12,24))
        self.assertEqual(next_s["featured"][0],"AI-901")
        self.assertEqual(len(set(s["featured"]) & set(next_s["featured"])),1)
        self.assertEqual(len(set(next_s["featured"])),4)
    def test_pause_and_resume(self):
        _,s=render(self.jobs,{},D)
        updated=manage(self.jobs,"pause","AI-901",day=D)
        md,s2=render(updated,s,D)
        self.assertNotIn(self.title("AI-901"),md);self.assertNotIn("AI-901",s2["featured"])
        resumed=manage(updated,"resume","AI-901",day=D)
        self.assertEqual(next(j for j in resumed if j["id"]=="AI-901")["published"],"2026-12-22")
    def test_publish(self):
        edited=manage(self.jobs,"publish","AI-909",day=D)
        self.assertIn(self.title("AI-909"),render(edited,{},D)[0])
        closed=manage(edited,"close","AI-909",day=D)
        self.assertNotIn(self.title("AI-909"),render(closed,{},D)[0])
    def test_publish_new(self):
        draft=dict(title="模拟岗位",category="LLM",base="上海",focus="模型评测",priority=2,pinned=False,expires="2027-03-31")
        rows=manage(self.jobs,"publish_new","AI-914",draft,D)
        self.assertIn(draft["title"],render(rows,{},D)[0])
        with self.assertRaises(ValueError): manage(rows,"publish_new","AI-914",draft,D)
    def test_invalids(self):
        with self.assertRaises(ValueError): validate(self.jobs+[self.jobs[0]])
        with self.assertRaises(ValueError): manage(self.jobs,"resume","AI-912",day=D)
        with self.assertRaises(ValueError): render(self.jobs,{"day":"2026-12-24"},D)
    def test_files(self):
        with tempfile.TemporaryDirectory() as name:
            p=Path(name); (p/"jobs.json").write_text(json.dumps(self.jobs))
            one=refresh(p,D); md=(p/"README.md").read_text()
            two=refresh(p,D); self.assertEqual(one,two);self.assertEqual(md,(p/"README.md").read_text())
    def test_bilingual_rotation_and_visibility(self):
        sample=self.jobs[0]
        translations={sample["title"]:{"en":"Example LLM Lead","zh":"示例大模型负责人"},
                      sample["base"]:{"en":"Beijing","zh":"北京"},
                      sample["focus"]:{"en":"Training","zh":"训练"}}
        en,s1=render(self.jobs,{},D,"en",translations)
        zh,s2=render(self.jobs,{},D,"zh",translations)
        self.assertEqual(s1,s2)
        self.assertIn("Example LLM Lead",en); self.assertIn("示例大模型负责人",zh)
        self.assertIn('href="README.zh-CN.md"',en); self.assertIn('href="README.md"',zh)
        for md in (en,zh):
            self.assertNotIn(self.title("AI-909"),md)
            self.assertNotRegex(md,r"AI-[0-9]{3}")
        with tempfile.TemporaryDirectory() as name:
            p=Path(name); (p/"jobs.json").write_text(json.dumps(self.jobs))
            (p/"translations.json").write_text(json.dumps(translations))
            refresh(p,D)
            self.assertIn("示例大模型负责人",(p/"README.zh-CN.md").read_text())
            paused=manage(self.jobs,"pause","AI-901",day=D)
            (p/"jobs.json").write_text(json.dumps(paused))
            refresh(p,D)
            self.assertNotIn("示例大模型负责人",(p/"README.zh-CN.md").read_text())
            self.assertNotIn("Example LLM Lead",(p/"README.md").read_text())
if __name__=="__main__": unittest.main()
