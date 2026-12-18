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

## HTML 课件接入

原始 HTML → 本章转换脚本 → `build_pages.py` → `validate_deck.py` → 浏览器测试 → GitHub 提交与部署。

### 第一阶段：本地转换与验证

在仓库根目录使用 Python 3 标准库。先确认教师授权，将原件只读保存在仓库外。记录 `git status --short` 和 `git rev-parse HEAD`，使用干净工作区。只检查现有页面时直接运行以下命令，跳过转换和构建。

```sh
python3 scripts/validate_deck.py --chapter 03
python3 scripts/validate_deck.py --all
```

更新课件时按模板选择一个转换脚本。以下示例把教师原件放在仓库外的个人目录，按实际情况替换路径和章号。**转换和构建会覆盖生成文件**，构建还会重写首页、各章节页和资料页。

```sh
chapter=05
original="$HOME/course-originals/chapter$chapter.html"
case "$chapter" in
  03) converter=scripts/prepare_chapter03.py ;;
  04) converter=scripts/prepare_chapter04.py ;;
  05) converter=scripts/prepare_deck.py ;;
  06|07) converter=scripts/prepare_panel.py ;;
  *) converter="scripts/prepare_chapter$chapter.py" ;;
esac
python3 "$converter" "$original" &&
python3 scripts/build_pages.py &&
python3 scripts/validate_deck.py --chapter "$chapter" &&
python3 scripts/validate_deck.py --all &&
python3 -m http.server 8000 --bind 127.0.0.1
```

新增章节时，先核对原件的页面标记、标题来源、备注和放映逻辑。编写相应转换脚本，输出 `slides/chapterNN.html` 和有序的 `content/chapterNN-slides.json`（每项包含 `id`、`title`）。更新构建脚本的章节页、首页和导航，沿用 `.slide[data-id]`、`window.deck` 与 `deckchange` 接口。第 3 章从 SVG 提取标题，第 4、5 章使用 HTML 标题。第 3、4 章内联控制，第 5 章加载 `assets/deck.js`。新模板需核对验证规则，可在 `EXPECTED` 登记独立核实的页数。

- `--all` 在已登记章节之外也扫描课件、章节页和索引目录。单章可用 `--chapter 5` 或 `--chapter 05`。
- `PASS` 表示静态必检项通过。`WARN` 单列需复核的风险，只有警告时退出码为 0。例如第 5 章 CSS 引用未随仓库提供的 KaTeX Size1–4 字体，需检查公式渲染和网络请求。
- `FAIL` 返回非零退出码。任何自动检查失败都必须停止部署。保留原件和其他工作，仅恢复本次生成的文件，修复脚本后重新验证。

**静态检查不能替代浏览器功能测试或人工内容审核。** 在 [本地首页](http://127.0.0.1:8000/) 进入章节页，检查嵌入、前后翻页、逐步展开、页码同步、分节和逐页跳转、单独打开与 URL 锚点、全屏及移动端。对照原件抽查图形、字体和公式，检查控制台与网络请求。确认教师备注、讲师台入口、暂缓发布的答案和敏感信息均未泄露。测试后用 Ctrl+C 停止服务。

### 第二阶段：提交与部署

全部检查通过并复核警告后，逐项核准提交范围。以下为已接入章节的更新示例，沿用上面的章号。新增章节还须逐项暂存对应转换脚本、构建源和导航变更。只维护文档或工具时仅暂存相应文件。

```sh
git status --short
git diff --stat
git add -- "slides/chapter$chapter.html" "content/chapter$chapter-slides.json" "lessons/chapter$chapter.html"
git diff --cached --stat
```

确认暂存清单和当前发布分支后执行：

```sh
git commit -m "Update chapter $chapter student deck" &&
git push origin HEAD:main
```

在 GitHub Actions 核对 Pages 的提交和发布状态，再从[线上首页](https://seawavevan.github.io/qrm-ai/) 复测。部署失败先查日志和相对路径。若错误版本已上线，用 `git revert` 撤销对应发布提交，验证恢复后再推送，避免强推。修复后重新走第一阶段。

`prepare_deck.py` 针对已提供的第 5 章 v5 结构。换用不同模板时必须先检查结构，不能假设教师备注或答案已经移除。它会移除 `.slide-notes`、讲师台入口和标注“参考答案（课后发）”的答案区块，换用学生放映控制。保留全部 83 页、图形、公式和教学内容（上述暂缓发布答案除外）。教师原件不进入公开仓库。

## 资料与访问边界

本仓库公开，GitHub Pages 公开；浏览器可以保存 HTML，仓库里的文件可被读取和下载。隐藏下载入口不等于权限控制。不得放入密钥、学生名单、教师备注、未发布答案或不允许公开的数据。

代码、数据、复现包均须逐项取得教师发布指示后再加入。当前未发布 Chapter5_Practice，页面明确说明其状态。外部教材只提供原站链接，不镜像整本参考书。

此仓库未授予课程材料开放再许可。第三方组件保留各自的许可；KaTeX 见 `THIRD_PARTY_NOTICES.md`。

## 第 4 章

- `lessons/chapter04.html`：章节页面。
- `slides/chapter04.html`：37 页 v1 课件，保留原版排版及放映逻辑，增加父页面控制接口。
- 更新时按上述两阶段流程使用章号 `04`。
- `scripts/chapter04.py` 管理本章阅读和学习任务。配套教学包尚未发布。

## 第 3 章

- `lessons/chapter03.html`：章节页面，沿用统一导航与课件控制。
- `slides/chapter03.html`：59 页 v1，保留原始 SVG、内嵌字体和图像。
- 对重复的 SVG 文字样式做无损合并；不重编码图片和字体。课件约 7.15 MB，可独立离线打开，并兼容章节页嵌入控制。
- `content/chapter03-slides.json`：从原始 SVG 标题提取的逐页索引。
- 更新时按上述两阶段流程使用章号 `03`。

## 第 6、7 章

- 第 6 章《识别、回归与推断》v3 共 43 页，默认使用全部路线。第 7 章《从政策事实到分析面板》v2 共 54 页，保留交互实验。两章均可按 O 查看目录，按 M 切换主讲路线。
- 重建时先设置环境变量 `export KATEX_FONTS=/path/to/katex/fonts`，指向含 KaTeX_Size1 至 Size4 的 Regular WOFF2 字体目录（本次取自 R 文档所附 KaTeX 0.15.3，许可见 THIRD_PARTY_NOTICES.md）。转换器将字体嵌入 HTML。
- `scripts/prepare_panel.py` 按已审核原件的 SHA-256 区分模板。新版本须重新核对备注、暂缓发布的答案和放映接口。`scripts/panel_lessons.py` 管理分节、阅读和学习任务。
