"""Convert the reviewed ch06 v3 or ch07 v2 original. Keep originals outside Git."""
from pathlib import Path
import base64, os, hashlib, html, json, re, sys

ROOT = Path(__file__).resolve().parents[1]
versions = {
    '84108aa4bb7f400b5fa3e4a372d47b980e696e572ce5f713df6fb1d6dbb7afc9': 6,
    'cad1609914c390f74c249186d7786399f66aa27d7325b0b0424a0edd0edf0562': 7,
}
raw = Path(sys.argv[1]).read_bytes()
n = versions.get(hashlib.sha256(raw).hexdigest())
if not n:
    sys.exit('Unreviewed template. Check notes, answer policy and driver before conversion.')
source = raw.decode()
count = 43 if n == 6 else 54
source, removed = re.subn(r'<div class="slide-notes">.*?</div>\s*(?=</section>)', '', source, flags=re.S)
assert removed == count
tags = re.findall(r'<section [^>]*data-id="[^"]+"[^>]*>', source)
ids = [re.search('data-id="([^"]+)"', tag)[1] for tag in tags]
assert len(ids) == len(set(ids)) == count
page, js = source.rsplit('<script>', 1)

# Drop the teacher UI and its keyboard shortcuts. Retain each original's
# interactive exercises, search, route switches and local math runtime.
def cut(s, start, end):
    i = s.index(start)
    return s[:i] + s[s.index(end, i):]

page = cut(page, '/* ---------- 备注源', '/* ---------- 页脚')
page = cut(page, '/* ---------- 备注抽屉', '/* ---------- 概览')
page = page.replace('讲师台 / 黑屏','黑屏').replace('.slide-notes{display:none!important}', '')
if n == 6:
    titles = [html.unescape(re.search('data-title="([^"]+)"', tag)[1]) for tag in tags]
    page = cut(page, '<aside id="notes">', '<nav id="hud">')
    page = cut(page, 'P　打开独立讲师台', 'B　黑屏')
    page = page.replace('　·　教师版参考答案见逐页教案 V-08', '')
    js = cut(js, ' $("notes-id")', ' try{history')
    js = cut(js, ' if(win&&', ' window.dispatchEvent')
    js = cut(js, 'function presenter()', 'function black()')
    js = cut(js, ',notes:()=>', ',black};')
    js = cut(js, ' if(k==="escape")', ' if(k==="enter"')
    js = cut(js, '$("closeNotes").onclick', 'window.addEventListener')
    js = js.replace('+s.querySelector(".slide-notes").textContent', '')
    js = js.replace('core=true,back=null,win=null', 'core=false,back=null')
    js = js.replace('n:actions.notes,','').replace('p:presenter,','').replace('prev,presenter,','prev,index:()=>pos,')
    js = js.replace('window.dispatchEvent', 'document.dispatchEvent').replace(
        'page:pos+1,id,', 'previousDisabled:pos===0&&!step,nextDisabled:pos===total()-1&&step===steps(pos),id,')
else:
    mapping, _ = json.JSONDecoder().raw_decode(js.split('titles=',1)[1])
    titles = [mapping[key] for key in ids]
    page = cut(page, '<button data-k="n">', '<button data-k="f">')
    page = page.replace('含演讲者备注','学生展示版').replace('N 看本页备注，P 打开讲者窗口，','')
    js = cut(js, "if(shown==='n')", "hide();\n present()")
    js = cut(js, "else if(type==='n')", "else{t='第 7 章")
    js = cut(js, '<p><b>讲者', '<p><b>实验')
    js = cut(js, 'function present(){', 'if(window.renderMathInElement)')
    js = cut(js, "window.addEventListener('pagehide'", 'sync();')
    js = js.replace('present()', 'notifySite()').replace("||k==='n'",'').replace(" if(k==='p')openPresenter();",'')
    js = js.replace('o t n h ? m c r b f p','o t h ? m c r b f').replace('win=null,','').replace(',basetime=Date.now()','')
    js = js.replace("notes:()=>panel('n'),",'').replace('presenter:openPresenter,','').replace('get index(){return cur}', 'index:()=>cur')
    js = js.replace('function filterRows', """function notifySite(){
 if(cur<0)return;
 safeFit(all[cur]);
 document.dispatchEvent(new CustomEvent('deckchange',{detail:{
   index:cur,id:ids[cur],previousDisabled:target(-1)===cur,nextDisabled:target(1)===cur
 }}));
}
function filterRows""")
assert not re.search(r'讲师台|演讲者备注|openPresenter|slide-notes|讲授要点|课堂调度', js)
result = page + '<script>' + js
# Include the missing size fonts for standalone and embedded rendering.
fonts = Path(os.environ['KATEX_FONTS'])
for size in range(1, 5):
    name = f'KaTeX_Size{size}-Regular'
    font = (fonts / (name + '.woff2')).read_bytes()
    assert font.startswith(b'wOF2')
    urls = ','.join(f'url(fonts/{name}.{ext}) format("{fmt}")' for ext, fmt in
                    [('woff2','woff2'), ('woff','woff'), ('ttf','truetype')])
    assert urls in result
    result = result.replace(urls, 'url(data:font/woff2;base64,' + base64.b64encode(font).decode() + ') format("woff2")')
index = [dict(id=i,title=t) for i,t in zip(ids,titles)]
(ROOT/f'slides/chapter{n:02}.html').write_text(result, encoding='utf8')
(ROOT/f'content/chapter{n:02}-slides.json').write_text(json.dumps(index, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
print(n, count, 'slides, notes removed:', removed)
