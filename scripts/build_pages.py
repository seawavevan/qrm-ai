"""Rebuild the small static course site. Python standard library only."""
from pathlib import Path
from html import escape
import json
from panel_lessons import chapters
panel_rows = ''.join(f'<a class="chapter-row" href="lessons/chapter{n}.html"><span class="chapter-number">{n}</span><div><h3>{c["title"]} <span class="tag">已发布</span></h3><p>{c["intro"]}</p></div><span class="arrow" aria-hidden="true">↗</span></a>' for n,c in chapters.items())
ROOT=Path(__file__).resolve().parents[1]
resources=json.loads((ROOT/'content/resources.json').read_text())
slides=json.loads((ROOT/'content/chapter05-slides.json').read_text())

def shell(title,body,active='home',prefix=''):
    def current(name): return ' aria-current="page"' if active==name else ''
    links = ''.join(
        f'<a href="{prefix}lessons/chapter{n}.html"{current("chapter"+n)}><small>CHAPTER {n}</small>{c["title"]}</a>'
        for n,c in chapters.items()
    )
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="定量研究方法 AI 增强版（QRM-AI）：课程课件、阅读材料与研究方法资源。"><title>{escape(title)} · QRM-AI</title><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/site.css"><script defer src="{prefix}assets/site.js"></script></head>
<body><a class="skip" href="#main">跳到正文</a><header class="topbar"><a class="brand" href="{prefix}index.html"><span class="brand-mark" aria-hidden="true">Q</span>QRM–AI</a><span class="term">2026 秋季 · 课程网站</span></header>
<div class="layout"><aside class="sidebar"><p class="nav-label">COURSE / 课程</p><nav aria-label="主导航"><a href="{prefix}index.html"{current('home')}>课程首页</a><a href="{prefix}index.html#lectures">课程课件</a><a href="{prefix}resources.html"{current('resources')}>参考资料</a></nav><div class="chapter-nav"><p class="nav-label">LECTURES / 已发布</p><nav aria-label="章节导航"><a href="{prefix}lessons/chapter03.html"{current('chapter03')}><small>CHAPTER 03</small>现代 AI 概念与<br>研究任务组织</a><a href="{prefix}lessons/chapter04.html"{current('chapter04')}><small>CHAPTER 04</small>AI 辅助编程与<br>可复现环境</a><a href="{prefix}lessons/chapter05.html"{current('chapter05')}><small>CHAPTER 05</small>问题、理论与<br>反事实设计</a>{links}</nav></div><div class="side-foot"><b>范世炜</b>定量研究方法<br>AI 增强版</div></aside>
<main id="main">{body}<footer class="course-footer"><span>QRM-AI · 定量研究方法 AI 增强版</span><span>课程材料仅供学习，转载请联系授课教师。</span></footer></main></div></body></html>'''

home='''<section class="hero"><p class="eyebrow">QUANTITATIVE RESEARCH METHODS + AI</p><h1>定量研究方法<br><span class="edition">AI 增强版</span></h1><p class="english">From research questions to credible evidence.</p><p class="intro">围绕公共管理与社会科学研究，从问题、理论和反事实出发，理解研究设计，掌握定量分析，并在 AI 辅助下完成可解释、可核查、可复现的研究实践。</p><div class="meta"><span>授课教师：范世炜</span><span>博士生课程</span><span>HTML 在线课件</span></div></section>
<section class="section" id="lectures"><div class="section-head"><h2>课程课件</h2><small>随课程进度更新</small></div><a class="chapter-row" href="lessons/chapter03.html"><span class="chapter-number">03</span><div><h3>现代 AI 概念与研究任务组织 <span class="tag">已发布</span></h3><p>大语言模型 · Agent 与工作流 · 研究任务说明 · 证据核验与人工决策</p></div><span class="arrow" aria-hidden="true">↗</span></a><a class="chapter-row" href="lessons/chapter04.html"><span class="chapter-number">04</span><div><h3>AI 辅助编程与可复现环境 <span class="tag">已发布</span></h3><p>R 与 RStudio · AI 辅助编程 · 空气质量信息公开案例 · 保存与重跑</p></div><span class="arrow" aria-hidden="true">↗</span></a><a class="chapter-row" href="lessons/chapter05.html"><span class="chapter-number">05</span><div><h3>问题、理论与反事实设计 <span class="tag">已发布</span></h3><p>潜在结果与因果图 · 识别与设计工具箱 · 从 DID 手算到 AI 辅助研究实践</p></div><span class="arrow" aria-hidden="true">↗</span></a>'''+panel_rows+'''<p class="text-note" style="margin:4px 0 0">点击章节进入阅读材料与在线课件。其余章节将陆续加入。</p></section>
<section class="section"><h2>贯穿课程的三个问题</h2><div class="concepts"><div><h3>研究什么？</h3><p>把现实观察转化为清晰的研究问题，说明理论机制与目标参数。</p></div><div><h3>凭什么比较？</h3><p>明确反事实的来源、识别假设与可能威胁，让方法服务于设计。</p></div><div><h3>如何形成证据？</h3><p>核对数据、代码与解释，记录 AI 协作过程，保留可复现的研究轨迹。</p></div></div></section>
<section class="section"><div class="section-head"><h2>阅读与方法资源</h2><a href="resources.html" style="font-size:13px">查看全部资源 →</a></div><p class="intro" style="margin-bottom:14px">两本主教材贯穿研究设计与因果推断的学习。每讲页面会列出对应阅读范围。</p><div class="segments"><a class="button" href="https://theeffectbook.net/" target="_blank" rel="noopener noreferrer">The Effect ↗</a><a class="button" href="https://mixtape.scunning.com/" target="_blank" rel="noopener noreferrer">Causal Inference: The Remix ↗</a></div></section>'''
(ROOT/'index.html').write_text(shell('课程首页',home))

def viewer(number, title, version, slides):
    options=''.join(f'<option value="{escape(s["id"])}">{escape(s["id"])} · {escape(s["title"])}</option>' for s in slides)
    return f'''<section class="lesson-section" id="lecture"><div class="section-head"><h2>在线课件</h2><small>{len(slides)} 页 · {version} 学生展示版</small></div><div class="viewer" id="viewer"><div class="screen"><iframe id="slides" src="../slides/chapter{number}.html" title="第{int(number)}章：{title}课件" allow="fullscreen" allowfullscreen tabindex="0"></iframe></div><div class="viewer-controls"><button id="previous" type="button" disabled>← 上一步</button><span class="position" id="slide-position" aria-live="polite">载入中</span><button id="next" type="button" disabled>下一步 →</button><button class="expand" id="expand" type="button">全屏查看</button></div></div><p id="viewer-status" role="status" class="text-note" style="margin:8px 0">正在加载课件…</p><noscript><p>启用 JavaScript 后即可翻阅课件。</p></noscript><div class="viewer-bottom"><p>点击课件后，用 ← → 翻页；同一页可能有逐步展开的内容。</p><a id="separate" href="../slides/chapter{number}.html" target="_blank" rel="noopener">单独打开课件 ↗</a></div><div class="select-row"><label for="slide-select">跳转到</label><select id="slide-select" disabled>{options}</select></div><div class="segments" aria-label="课件分节定位">'''

lesson=f'''<div class="crumb"><a href="../index.html">课程首页</a><span>/</span><span>第 5 章</span></div><p class="eyebrow">CHAPTER 05 · RESEARCH DESIGN</p><h1 class="lesson-title">问题、理论与反事实设计</h1><p class="lesson-summary">从“要回答什么问题”走向“一个数在什么条件下允许被解释”。用潜在结果与因果图梳理识别逻辑，再通过两组两期的 DID 练习连接数据、代码与证据。</p><nav class="jump-nav" aria-label="本页目录"><a href="#lecture">在线课件</a><a href="#readings">课前阅读</a><a href="#practice">学习任务</a></nav>
{viewer('05', '问题、理论与反事实设计', 'v5', slides)}<button type="button" data-slide="S1" disabled>Ⅰ 因果问题</button><button type="button" data-slide="S2" disabled>Ⅱ 因果图与识别</button><button type="button" data-slide="S3" disabled>Ⅲ 设计工具箱</button><button type="button" data-slide="S4" disabled>Ⅳ 从数据到证据</button><button type="button" data-slide="S5" disabled>附录与来源</button></div></section>
<section class="lesson-section" id="readings"><h2>课前阅读</h2><p class="text-note">阅读范围依据本讲课件 F2 页。请以课程采用的教材版本为准。</p><ul class="reading-list"><li><a href="https://theeffectbook.net/" target="_blank" rel="noopener noreferrer">The Effect <span class="out">原站阅读 ↗</span></a><p>Nick Huntington-Klein</p><p class="reading-sections">共同阅读：§1.2—1.3、§5.1—5.3、§8.3—8.5。</p><p>重点关注因果路径的开闭、对撞点与后门准则；将阅读中的定义对应到课件的图和例子。</p></li><li><a href="https://mixtape.scunning.com/" target="_blank" rel="noopener noreferrer">Causal Inference: The Remix <span class="out">原站阅读 ↗</span></a><p>Scott Cunningham</p><p class="reading-sections">共同阅读：§4.2—4.5；拓展阅读：§5.1—5.3。</p><p>关注潜在结果、分配机制与 SUTVA，以及观察性研究如何获得可比的对照。</p></li></ul><a href="../resources.html" style="font-size:14px">查看课程参考资料 →</a></section>
<section class="lesson-section" id="practice"><h2>学习任务</h2><ol class="learning-list"><li>写出一句清晰的因果问题，并说明目标参数。</li><li>画出因果图，指出需要处理的后门路径与关键假设。</li><li>完成四均值表、反事实图和一段 120 字的条件性解释。</li><li>填写研究设计卡；保留一次 AI 问答记录，说明采纳或拒绝的理由。</li></ol><div class="notice"><p><strong>配套练习包</strong><br>本讲提及的 Chapter5_Practice 尚未在本站发布。数据、代码与复现包将在教师确认后单独提供。</p></div></section>'''
(ROOT/'lessons/chapter05.html').write_text(shell('第5章 · 问题、理论与反事实设计',lesson,'chapter05','../'))

items=[]
for r in resources:
    links=[]
    if r.get('onlineView'):
        links.append(f'<a href="{escape(r["url"])}" target="_blank" rel="noopener noreferrer">{escape(r["title"])} <span class="out">访问原站 ↗</span></a>')
    else:
        links.append(f'<strong>{escape(r["title"])}</strong>')
    if r.get('allowDownload') and r.get('downloadUrl'):
        links.append(f'<a class="button" href="{escape(r["downloadUrl"])}" download>下载</a>')
    items.append(f'<li><div class="resource-type">{escape(r["type"])}</div>{" ".join(links)}<p>{escape(r["author"])}</p><p>{escape(r["description"])}</p></li>')
resource_body='''<p class="eyebrow">READINGS & RESOURCES</p><h1>参考资料</h1><p class="intro">从主教材到方法专题，按研究问题查找所需资料。各讲的具体阅读范围请查看对应章节页面。</p><section class="section" style="padding-top:10px"><ul class="reading-list">'''+''.join(items)+'''</ul></section><div class="notice"><p>以上链接前往作者或课程原站，资料的使用方式以原站说明为准。本站的代码、数据与复现包由授课教师逐项决定是否发布及提供下载。</p></div>'''
(ROOT/'resources.html').write_text(shell('参考资料',resource_body,'resources'))
print('Built index.html, lessons/chapter05.html, resources.html')

from chapter04 import render
render(shell)

from chapter03 import render as render_chapter03
render_chapter03(shell)

for number, chapter in chapters.items():
    key = 'chapter' + number
    label = f'第 {int(number)} 章'
    title = chapter['title']
    slides = json.loads((ROOT/f'content/{key}-slides.json').read_text())
    jumps = ''.join(f'<button type="button" data-slide="{i}" disabled>{t}</button>' for i,t in chapter['sections'])
    tasks = ''.join(f'<li>{t}</li>' for t in chapter['tasks'])
    reading = chapter['reading']
    body = f'''<div class="crumb"><a href="../index.html">课程首页</a><span>/</span><span>{label}</span></div>
<p class="eyebrow">CHAPTER {number} · {chapter['topic']}</p><h1 class="lesson-title">{title}</h1>
<p class="lesson-summary">{chapter['summary']}</p>
<nav class="jump-nav" aria-label="本页目录"><a href="#lecture">在线课件</a><a href="#readings">相关阅读</a><a href="#practice">学习任务</a></nav>
{viewer(number, title, chapter['version'], slides)}{jumps}</div></section>
<section class="lesson-section" id="readings"><h2>相关阅读</h2><ul class="reading-list"><li>
<a href="https://credible-answers.github.io/did_book/chapters/ch{reading}.html" target="_blank" rel="noopener noreferrer">Causal Inference with Differences-in-Differences · 第 {int(reading)} 章 <span class="out">原站阅读 ↗</span></a>
<p>{chapter['focus']}</p></li></ul><a href="../resources.html">查看课程参考资料 →</a></section>
<section class="lesson-section" id="practice"><h2>学习任务</h2><ol class="learning-list">{tasks}</ol>
<div class="notice"><p>本站暂未发布本章配套练习包。</p></div></section>'''
    (ROOT/f'lessons/{key}.html').write_text(shell(label+' · '+title,body,key,'../'))
