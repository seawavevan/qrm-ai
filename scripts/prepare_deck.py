"""Prepare an explicitly approved student deck from the supplied Chapter 5 v5.
Never commit the instructor original. Fail if the expected answer block changes.
Usage: python scripts/prepare_deck.py /path/to/original.html
"""
from pathlib import Path
from html.parser import HTMLParser
import re, sys, json, html

ROOT = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1]).read_text()

class Ranges(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text; self.offsets = [0]; self.stack=[]; self.nodes=[]
        for match in re.finditer('\n',text): self.offsets.append(match.end())
    def absolute_offset(self):
        row,col=self.getpos(); return self.offsets[row-1]+col
    def handle_starttag(self,tag,attrs):
        if tag in ('div','aside'):
            self.stack.append((tag,dict(attrs),self.absolute_offset()))
    def handle_endtag(self,tag):
        if tag in ('div','aside') and self.stack:
            node=self.stack.pop()
            assert node[0]==tag
            self.nodes.append((*node,self.absolute_offset()+len('</'+tag+'>')))

parser=Ranges(source); parser.feed(source)
remove=[]; notes=0; answers=0
replacement='<div class="card tight"><h3>独立作答</h3><p>先写下自己的解释，再参与课堂讨论。参考答案由教师另行发布。</p></div>'
for tag,a,start,end in parser.nodes:
    classes=a.get('class','').split()
    if 'slide-notes' in classes:
        remove.append((start,end,'')); notes+=1
    elif a.get('id') in ('hud','help','notes'):
        remove.append((start,end,''))
    elif 'card' in classes and '参考答案（课后发）' in source[start:end]:
        remove.append((start,end,replacement)); answers+=1
assert notes>50 and answers==1, 'Unexpected instructor content structure; review before publishing.'
result=source
for start,end,value in sorted(remove,reverse=True): result=result[:start]+value+result[end:]
scripts=list(re.finditer(r'<script\b[^>]*>.*?</script>',result,re.S))
assert 'window.deck' in scripts[-1].group()
result=result[:scripts[-1].start()]+'<script src="../assets/deck.js"></script>'+result[scripts[-1].end():]
hud='''<nav id="hud" aria-label="课件控制"><button id="deck-prev" type="button" aria-label="上一页">←</button><span id="hud-pos" aria-live="polite"></span><button id="deck-next" type="button" aria-label="下一页">→</button><button id="deck-overview" type="button" aria-pressed="false">概览</button><button id="deck-fullscreen" type="button">全屏</button></nav>'''
result=result.replace('<script src="../assets/deck.js"></script>',hud+'\n<script src="../assets/deck.js"></script>')
style='''<style>body.embedded #hud{display:none}#hud{opacity:1;font-size:12px;gap:8px;background:#102638e8;color:#fff;padding:5px 10px}#hud button{border:1px solid #657c8d;border-radius:3px;color:white;background:transparent;padding:3px 9px;font:inherit;cursor:pointer}#hud button:disabled{opacity:.4}#hud button:focus-visible{outline:2px solid #e5ac74}body.overview #stage{grid-template-columns:repeat(auto-fit,288px)}@media(prefers-reduced-motion:reduce){.frag{transition:none}}</style>'''
result=result.replace('</head>',style+'\n</head>')
result=result.replace('含完整演讲者备注','学生在线阅读版')
result=re.sub(r'<meta name="description"[^>]*>','<meta name="description" content="第5章：问题、理论与反事实设计。学生在线课件。">',result)
assert '参考答案（课后发）' not in result and '讲师台_v4.html' not in result
(ROOT/'slides/chapter05.html').write_text(result)
slides=[{'id':id,'title':html.unescape(re.sub('<[^>]+>','',title))} for id,title in re.findall(r'<section[^>]*data-id="([^"]+)"[^>]*>.*?<h[12][^>]*>(.*?)</h[12]>',result,re.S)]
(ROOT/'content/chapter05-slides.json').write_text(json.dumps(slides,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'slides':len(slides),'speaker_notes_removed':notes,'deferred_answer_blocks_removed':answers,'student_bytes':len(result.encode())}))
