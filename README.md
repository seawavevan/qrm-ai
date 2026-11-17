# QRM-AI

定量研究方法 AI 增强版（Quantitative Research Methods + AI）课程网站。

网站：https://seawavevan.github.io/qrm-ai/

## 发布方式

GitHub Settings → Pages → Deploy from a branch → `main` → `/(root)`。
纯 HTML、CSS、JavaScript；`.nojekyll` 保留目录和文件原样发布。
不需要 Node、数据库、付费托管或框架构建。更新已发布文件后由 GitHub Pages 自动发布。

## 文件位置

- `index.html`：课程首页。
- `lessons/chapter05.html`：第 5 章页面，嵌入课件并列出阅读与学习任务。
- `slides/chapter05.html`：学生展示版课件，数学字体、KaTeX 和图形来自原始单文件课件。
- `resources.html`：参考资料。
- `content/resources.json`：逐项资料设置，`onlineView` 控制阅读链接，`allowDownload` 与 `downloadUrl` 控制下载入口。
- `assets/`：本地样式、放映和页面交互脚本。

## 维护

可以直接让 AI 修改静态文件。若修改参考资料配置，执行 `python scripts/build_pages.py` 重新生成页面。无需在 GitHub 上运行 Python，生成后的页面已经提交。

更新第 5 章时，在本地运行：

```sh
python scripts/prepare_deck.py /path/to/instructor-deck.html
python scripts/build_pages.py
```

`prepare_deck.py` 针对已提供的第 5 章 v5 结构。换用不同模板时必须先检查结构，不能假设教师备注或答案已经移除。它会移除 `.slide-notes`、讲师台入口和标注“参考答案（课后发）”的答案区块，换用学生放映控制。保留全部 83 页、图形、公式和教学内容（上述暂缓发布答案除外）。教师原件不进入公开仓库。

## 资料与访问边界

本仓库公开，GitHub Pages 公开；浏览器可以保存 HTML，仓库里的文件可被读取和下载。隐藏下载入口不等于权限控制。不得放入密钥、学生名单、教师备注、未发布答案或不允许公开的数据。

代码、数据、复现包均须逐项取得教师发布指示后再加入。当前未发布 Chapter5_Practice，页面明确说明其状态。外部教材只提供原站链接，不镜像整本参考书。

此仓库未授予课程材料开放再许可。第三方组件保留各自的许可；KaTeX 见 `THIRD_PARTY_NOTICES.md`。

## 第 4 章

- `lessons/chapter04.html`：章节页面。
- `slides/chapter04.html`：37 页 v1 课件，保留原版排版及放映逻辑，增加父页面控制接口。
- 更新时先运行 `python scripts/prepare_chapter04.py /path/to/original.html`，再运行 `python scripts/build_pages.py`。
- `scripts/chapter04.py` 管理本章阅读和学习任务。配套教学包尚未发布。

## 第 3 章

- `lessons/chapter03.html`：章节页面，沿用统一导航与课件控制。
- `slides/chapter03.html`：59 页 v1，保留原始 SVG、内嵌字体和图像。
- 对重复的 SVG 文字样式做无损合并；不重编码图片和字体。课件约 7.15 MB，可独立离线打开，并兼容章节页嵌入控制。
- `content/chapter03-slides.json`：从原始 SVG 标题提取的逐页索引。
- 更新：运行 `python3 scripts/prepare_chapter03.py /path/to/original.html`，再运行 `python3 scripts/build_pages.py`。教师原件保存在仓库之外。
