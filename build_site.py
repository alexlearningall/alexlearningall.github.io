"""Render the public HTML files from the approved anonymous board data."""
import json, pathlib, subprocess, tempfile, sys, shutil
ROOT=pathlib.Path(__file__).resolve().parent
d={key:json.loads((ROOT/(key+'.json')).read_text(encoding='utf-8')) for key in ('jobs','translations','rotation')}
dist=ROOT/'dist'
if dist.exists(): shutil.rmtree(dist)
with tempfile.TemporaryDirectory() as tmp:
    src=pathlib.Path(tmp)/'board.json'
    src.write_text(json.dumps(d,ensure_ascii=False),encoding='utf-8')
    subprocess.run([sys.executable,str(ROOT/'render_site.py'),str(src),str(dist)],check=True)
assert sorted(p.name for p in dist.iterdir())==['index.html','zh.html']
