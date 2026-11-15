"""Prepare the supplied Chapter 4 v1 for the public course site; keep original untouched."""
from pathlib import Path
import re,json,html,sys
root=Path(__file__).resolve().parents[1]
s=Path(sys.argv[1]).read_text()
assert len(re.findall(r'<section class="slide',s))==37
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
(root/'slides/chapter04.html').write_text(s)
items=[]
for id,body in re.findall(r'<section[^>]*data-id="([^"]+)"[^>]*>(.*?)</section>',s,re.S):
 m=re.search(r'<h[12][^>]*>(.*?)</h[12]>',body,re.S)
 title=html.unescape(re.sub('<[^>]*>','',m.group(1))) if m else 'AI辅助编程与可复现环境'
 items.append({'id':id,'title':title})
(root/'content/chapter04-slides.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n')
print('Prepared 37 slides; original layout and navigation retained.')
