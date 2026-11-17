"""Prepare the supplied Chapter 3 v1 for the public course site; keep original untouched."""
from pathlib import Path
import re,json,html,sys
root=Path(__file__).resolve().parents[1]
s=Path(sys.argv[1]).read_text()
assert len(re.findall(r'<section class="slide',s))==59
assert not re.search(r'class="[^"]*(?:slide-notes|speaker-notes)',s)
assert not re.search(r'sk-[a-zA-Z0-9]{16,}',s)
s=s.replace('    markThumb();\n  }','''    markThumb();
    document.dispatchEvent(new CustomEvent('deckchange', {detail:{index:cur,total:slides.length,id:slides[cur].dataset.id,previousDisabled:cur===0,nextDisabled:cur===slides.length-1}}));
  }''',1)
s=s.replace('  show(start);\n  fit();', '''  window.deck = {
    next: function(){ setOverview(false); show(cur+1); },
    prev: function(){ setOverview(false); show(cur-1); },
    count: function(){ return slides.length; },
    index: function(){ return cur; },
    ids: function(){ return slides.map(function(s){return s.dataset.id;}); },
    go: function(id){ var i=typeof id==='number'?id-1:indexOfId(id); if(i>=0){setOverview(false);show(i);} }
  };
  if(window.parent!==window) document.body.classList.add('embedded');
  show(start);
  fit();''')
s=s.replace('if (overview || shot) return;\n    var now', 'if (overview || shot || window.parent!==window) return;\n    var now')
s=s.replace('</head>','<style>#stage{flex-shrink:0}body.embedded #hud{display:none}</style>\n</head>')
assert not re.search(r'class="[^"]*(?:slide-notes|speaker-notes)',s)
assert '参考答案' not in s and '讲师台' not in s
# Keep original SVG content, fonts, images and presentation driver intact.
s=s.replace('<span><kbd>←</kbd><kbd>→</kbd> 翻页</span>', '<button type="button" onclick="window.deck.prev()">← 上一页</button><button type="button" onclick="window.deck.next()">下一页 →</button>')
s=s.replace('<span><kbd>O</kbd> 概览</span>', '<button type="button" onclick="document.dispatchEvent(new KeyboardEvent(\'keydown\',{key:\'o\'}))">概览</button>')
s=s.replace('<span><kbd>F</kbd> 全屏</span>', '<button type="button" onclick="document.dispatchEvent(new KeyboardEvent(\'keydown\',{key:\'f\'}))">全屏</button>')
s=s.replace('</head>', '''<style>
#hud button{font:inherit;cursor:pointer;padding:3px 8px}
#hud{opacity:1;max-width:calc(100vw - 16px);flex-wrap:wrap;gap:8px}
body.overview{overflow:auto}
@media(max-width:600px){#hud{right:8px;bottom:8px;font-size:11px}body.overview #stage{grid-template-columns:repeat(2,1fr);padding:0 12px;gap:12px}#help .sheet{max-height:100vh;overflow:auto;padding:20px}#help table{font-size:12px}#help td:first-child{white-space:normal;padding-right:12px}}
</style></head>''')
s=s.replace('（页 id 见 order.txt）', '（使用页面标识，如 P15、A3）')
items=[]
for id,body in re.findall(r'<section[^>]*data-id="([^"]+)"[^>]*>(.*?)</section>',s,re.S):
 texts=re.findall(r'<text\b([^>]*)>(.*?)</text>',body,re.S)
 title=''.join(html.unescape(re.sub('<[^>]*>','',t)) for attrs,t in texts if float(re.search(r'font-size="([\d.]+)',attrs)[1])>=24)
 assert title, 'Missing SVG slide title'
 items.append({'id':id,'title':title})
(root/'content/chapter03-slides.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n')

# Lossless markup compression: share repeated SVG presentation attributes.
# Coordinates, textLength, lengthAdjust, fonts and JPEG bytes stay unchanged.
styles={}
def compact_text(match):
 tag=match.group(0)
 declarations=[]
 for attr in ('font-size','fill','stroke','stroke-width'):
  found=re.search(r' '+attr+r'="([^"]+)"',tag)
  if found:
   value=found[1]+('px' if attr in ('font-size','stroke-width') else '')
   declarations.append(f'{attr}:{value}')
   tag=tag.replace(found[0],'',1)
 key=';'.join(declarations)
 name=styles.setdefault(key,f't{len(styles)}')
 tag=re.sub(r'class="([^"]+)"',lambda m:f'class="{m[1]} {name}"',tag, count=1)
 # Keep xml:space on each text node: Chromium trims some spaces if inherited.
 return tag
s=re.sub(r'<text\b[^>]*>',compact_text,s)
css=''.join(f'.{name}{{{declarations}}}' for declarations,name in styles.items())
s=s.replace('</head>',f'<style>{css}</style></head>')
(root/'slides/chapter03.html').write_text(s)
print(f'Prepared 59 slides; original layout retained; {len(s.encode()):,} bytes (lossless markup compression).')
