"""從 Markdown 同步各單元講義／課本。依賴：pip install markdown-it-py。"""
import re
from pathlib import Path
from markdown_it import MarkdownIt

ROOT=Path(__file__).resolve().parents[1]
renderer=MarkdownIt('commonmark',{'html':False}).enable('table')
def chapters(pattern):
    text=next((ROOT/'assets/resources').glob(pattern)).read_text(encoding='utf-8')
    parts=re.split(r'^# (?:單元 \d+|第[一二三四五六七八九十]+章)[^\n]*\n',text,flags=re.M)[1:]
    assert len(parts)==10, len(parts)
    return [re.split(r'^##? 結語',part,flags=re.M)[0].strip().rstrip('-').strip() for part in parts]
def main():
    lectures=chapters('01_*.md'); books=chapters('02_*.md')
    for i,(lecture,book) in enumerate(zip(lectures,books),1):
        file=ROOT/f'unit-{i:02}.html';text=file.read_text(encoding='utf-8')
        for name,following,content in [('lecture','textbook',lecture),('textbook','slide',book)]:
            pattern=rf'(<div id="tab-content-{name}"[^>]*>).*?(?=<div id="tab-content-{following}")'
            text,n=re.subn(pattern,lambda m:m[1]+'\n'+renderer.render(content)+'    </div>\n\n    ',text,count=1,flags=re.S)
            assert n==1,(file,name)
        text=text.replace('unit-firebase.js?v=20260518','unit-firebase.js?v=20261218')
        if i==3:
            text=text.replace('✅ 簡報已由 NotebookLM 產製完成 — 可在下方直接翻頁播放','✅ 保安林制度法規校訂版（2026-12-18）— 11頁，可翻頁播放')
        file.write_text(text,encoding='utf-8')
    # Keep the shared version notice and media scope in sync after content rendering.
    import runpy
    runpy.run_path(str(ROOT/'scripts/sync-update-notices.py'),run_name='__main__')
if __name__=='__main__':main()
