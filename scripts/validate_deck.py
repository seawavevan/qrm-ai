"""Read-only checks for the course's static HTML decks. Never print input text."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {3: 59, 4: 37, 5: 83, 6: 43, 7: 54}
CONTROLS = "slides viewer slide-select viewer-status slide-position previous next expand separate"
PRIVATE = {"slide-notes", "speaker-notes", "presenter-notes", "instructor-notes"}
SECRET = re.compile(r"sk-[a-zA-Z0-9_-]{16,}|gh[pousr]_[a-zA-Z0-9]{30,}|-----BEGIN (?:RSA )?PRIVATE KEY-----")
CSS_URL = re.compile(r"""url\(\s*['"]?([^'")]+)""", re.I)


class Page(HTMLParser):
    def __init__(self, path, errors, warnings):
        super().__init__()
        self.path = path
        self.errors = errors
        self.warnings = warnings
        self.ids = []
        self.elements = {}
        self.targets = []
        self.options = []
        self.in_small = False
        self.select = self.option = self.script = self.style = False
        self.code = []
        self.scripts = set()
        self.text = []
        self.page_counts = []
        source = path.read_text(encoding="utf-8")
        if re.search(r"讲师台[^\s<>]*\.html|presenter(?:[-_]window)?\.html", source, re.I):
            errors.add("含讲师窗口链接")
        if SECRET.search(source):
            errors.add("疑似密钥")
        self.feed(source)
        self.close()
        visible = "".join(self.text)
        if re.search(r"参考答案\s*[（(]\s*课后发(?:布)?\s*[）)]|讲师台|演讲者备注", visible):
            errors.add("含暂缓发布答案或讲师内容")
        elif "参考答案" in visible.replace("参考答案由教师另行发布", ""):
            warnings.add("请人工确认参考答案发布范围")

    def resource(self, value, link=False, base=None, font=False):
        value = value.strip()
        if value.startswith("#") or value.lower().startswith("data:"):
            return None
        url = urlsplit(value)
        name = unquote(url.path)
        if re.search(r"讲师台|presenter|speaker[-_]?notes", name, re.I):
            self.errors.add("含讲师窗口链接")
        if url.scheme in ("http", "https") or (not url.scheme and url.netloc):
            if not link:
                self.warnings.add("外部资源需检查可用性")
        elif url.scheme == "file" or re.match(r"^[a-zA-Z]:", value) or name.startswith(("/", "\\")) or "\\" in name:
            self.errors.add("资源路径非相对路径")
        elif url.scheme:
            if url.scheme not in ("mailto", "tel"):
                self.warnings.add("非常规链接需复核")
        else:
            base = base or self.path
            target = (base.parent / name).resolve()
            if font and ROOT in target.parents and not target.is_file():
                self.warnings.add("@font-face 本地字体缺失，需检查实际渲染")
                return None
            if ROOT not in target.parents or not target.is_file():
                self.errors.add(f"{self.path.parent.name} 第 {self.getpos()[0]} 行本地资源缺失或越界")
            else:
                return target
        return None

    def css(self, data, base=None):
        # Font faces load on demand. Other missing CSS resources block release.
        data = re.sub(r"/\*.*?\*/", "", data, flags=re.S)
        for rule in data.split("}"):
            font = bool(re.search(r"@font-face\s*\{", rule, re.I))
            for match in CSS_URL.finditer(rule):
                self.resource(match[1], base=base, font=font)

    def handle_starttag(self, tag, attrs):
        a = {key: value or "" for key, value in attrs}
        ident = a.get("id", "")
        classes = set(a.get("class", "").split())
        if ident:
            self.elements[ident] = tag
        if "slide" in classes:
            self.ids.append(a.get("data-id", ""))
        if PRIVATE.intersection(classes | {ident}) or ident in ("notes", "presenter"):
            self.errors.add("含教师备注或讲师窗口元素")
        if "data-slide" in a:
            self.targets.append(a["data-slide"])
        if tag == "select":
            self.select = ident == "slide-select"
        if tag == "option" and self.select:
            self.option = True
            self.options.append([a.get("value", ""), ""])
        self.css(a.get("style", ""))
        for key in ("src", "href", "xlink:href", "poster"):
            if key not in a:
                continue
            target = self.resource(a[key], tag == "a")
            if ident in ("slides", "separate"):
                self.elements[ident] = (tag, key, target)
            if target and tag == "script" and key == "src":
                self.scripts.add(target)
            if target and tag == "link" and "stylesheet" in a.get("rel", "").split():
                self.css(target.read_text(encoding="utf-8"), target)
        self.script = tag == "script"
        self.style = tag == "style"
        self.in_small = tag == "small"

    def handle_endtag(self, tag):
        if tag == "small":
            self.in_small = False
        if tag == "select":
            self.select = False
        if tag in ("option", "select"):
            self.option = False
        if tag == "script":
            self.script = False
        if tag == "style":
            self.style = False

    def handle_data(self, data):
        if self.script:
            self.code.append(data)
        elif self.style:
            self.css(data)
        else:
            self.text.append(data)
            if self.in_small:
                self.page_counts.extend(re.findall(r"^\s*([0-9]+)\s*页", data))
            if self.option:
                self.options[-1][1] += data


def check_driver(deck, errors):
    driver = ROOT / "assets/deck.js"
    if driver in deck.scripts:
        deck.code.append(driver.read_text(encoding="utf-8"))
        for control in "stage progress hud-pos deck-prev deck-next deck-overview deck-fullscreen".split():
            if control not in deck.elements:
                errors.add("缺少放映控件 " + control)
    code = "\n".join(deck.code)
    # Both inline function properties and the shared driver's shorthand are valid.
    api = re.search(r"window\s*\.\s*deck\s*=\s*\{(.*?)\}\s*;", code, re.S)
    if not api:
        errors.add("缺少 window.deck")
    else:
        for method in ("next", "prev", "go", "count", "index", "ids"):
            if not re.search(rf"(?:^|,)\s*{method}\s*(?=:|,|\(|$)", api[1]):
                errors.add("缺少 deck." + method)
    event = re.search(r"""dispatchEvent\s*\(\s*new\s+CustomEvent\s*\(\s*['"]deckchange['"].*?detail\s*:\s*\{([^}]*)""", code, re.S)
    if not event or any(not re.search(rf"\b{k}\b", event[1])
                        for k in ("index", "id", "previousDisabled", "nextDisabled")):
        errors.add("缺少 deckchange 事件或状态字段")


def validate(number):
    stem = f"chapter{number:02d}"
    paths = [ROOT / f"slides/{stem}.html", ROOT / f"lessons/{stem}.html",
             ROOT / f"content/{stem}-slides.json"]
    errors = {f"缺少 {p.relative_to(ROOT)}" for p in paths if not p.is_file()}
    warnings = set()
    count = 0
    if not errors:
        try:
            deck, lesson = (Page(p, errors, warnings) for p in paths[:2])
            ids = deck.ids
            count = len(ids)
            if not count or count != EXPECTED.get(number, count):
                errors.add("课件页数异常")
            if lesson.page_counts != [str(count)]:
                errors.add("章节页标注页数不一致")
            if any(not i or i.strip() != i for i in ids) or len(set(i.lower() for i in ids)) != count:
                errors.add("页面 ID 为空、含首尾空格或重复")
            index = json.loads(paths[2].read_text(encoding="utf-8"))
            if not isinstance(index, list) or not all(
                isinstance(row, dict) and isinstance(row.get("title"), str)
                and row["title"].strip() and isinstance(row.get("id"), str) for row in index
            ):
                errors.add("索引格式或标题无效")
            else:
                if [row["id"] for row in index] != ids:
                    errors.add("索引页数、ID 或顺序不一致")
                options = [[row["id"], row["id"] + " · " + row["title"]] for row in index]
                if lesson.options != options:
                    errors.add("跳页列表与索引不一致")
            if not lesson.targets or not set(lesson.targets).issubset(ids):
                errors.add("缺少分节跳转或目标无效")
            for control in CONTROLS.split():
                if control not in lesson.elements:
                    errors.add("章节页缺少 " + control)
            for key, tag, attr in (("slides", "iframe", "src"), ("separate", "a", "href")):
                if lesson.elements.get(key) != (tag, attr, paths[0]):
                    errors.add("章节页课件路径错误 " + key)
            site = ROOT / "assets/site.js"
            if site not in lesson.scripts:
                errors.add("缺少 site.js")
            else:
                code = site.read_text(encoding="utf-8")
                if "contentWindow.deck" not in code or "deckchange" not in code:
                    errors.add("site.js 缺少课件连接或同步事件")
            check_driver(deck, errors)
        except (OSError, ValueError, RuntimeError, AssertionError) as exc:
            errors.add(f"读取或解析失败 ({type(exc).__name__})")
    for label, issues in (("WARN", warnings), ("FAIL", errors)):
        if issues:
            print(label, stem, "；".join(sorted(issues)[:6]))
    if not errors:
        print("PASS", stem, count, "页")
    return bool(errors)


def chapters():
    numbers = set(EXPECTED)
    for folder in ("slides", "lessons", "content"):
        for path in (ROOT / folder).glob("chapter*"):
            match = re.fullmatch(r"chapter([0-9]{2,})(?:\.html|-slides\.json)", path.name)
            if match:
                numbers.add(int(match[1]))
    return sorted(numbers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="检查已知和自动发现的所有章节")
    group.add_argument("--chapter", type=int, help="章节号，例如 3 或 03")
    args = parser.parse_args()
    if args.chapter is not None and args.chapter < 1:
        parser.error("章节号必须为正整数")
    numbers = chapters() if args.all else [args.chapter]
    failures = sum(validate(number) for number in numbers)
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
