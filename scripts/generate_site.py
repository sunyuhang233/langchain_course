#!/usr/bin/env python3
"""
将根目录下的 lesson01~27.py 拆分为独立可运行的 demos/lessonXX/*.py，
并生成对应的 VitePress 学习文档（docs/lessons/lessonXX.md 及侧边栏配置）。

用法:
    python3 scripts/generate_site.py
"""

from __future__ import annotations

import ast
import html
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from lesson_guides import LESSON_GUIDES

ROOT = Path(__file__).resolve().parent.parent
DEMOS_DIR = ROOT / "demos"
DOCS_DIR = ROOT / "docs"
LESSONS_DOCS_DIR = DOCS_DIR / "lessons"

# 8 个学习阶段定义（与 README.md 保持一致）
STAGES = [
    {
        "id": "stage-1",
        "title": "第一阶段：基础入门",
        "range": "Lesson 01-04",
        "lessons": [1, 2, 3, 4],
    },
    {
        "id": "stage-2",
        "title": "第二阶段：LangChain 核心应用",
        "range": "Lesson 05-08",
        "lessons": [5, 6, 7, 8],
    },
    {
        "id": "stage-3",
        "title": "第三阶段：记忆系统",
        "range": "Lesson 09-10",
        "lessons": [9, 10],
    },
    {
        "id": "stage-4",
        "title": "第四阶段：LangGraph 深度掌握",
        "range": "Lesson 11-14",
        "lessons": [11, 12, 13, 14],
    },
    {
        "id": "stage-5",
        "title": "第五阶段：多代理系统",
        "range": "Lesson 15-19",
        "lessons": [15, 16, 17, 18, 19],
    },
    {
        "id": "stage-6",
        "title": "第六阶段：Deep Agents 框架",
        "range": "Lesson 20-25",
        "lessons": [20, 21, 22, 23, 24, 25],
    },
    {
        "id": "stage-7",
        "title": "第七阶段：可观测性与测试",
        "range": "Lesson 26",
        "lessons": [26],
    },
    {
        "id": "stage-8",
        "title": "第八阶段：部署与 UI",
        "range": "Lesson 27",
        "lessons": [27],
    },
]

# 课程短标题映射（用于侧边栏和导航更整洁）
LESSON_SHORT_TITLES: dict[int, str] = {
    1: "环境搭建与快速入门",
    2: "模型与消息",
    3: "工具高级用法",
    4: "提示词与中间件",
    5: "Agent 基础",
    6: "RAG 系统构建",
    7: "SQL Agent",
    8: "上下文工程",
    9: "短期记忆",
    10: "长期记忆",
    11: "LangGraph 基础",
    12: "LangGraph 高级用法",
    13: "持久化与流式输出",
    14: "LangGraph 实战",
    15: "多代理基础",
    16: "代理交接 (Handoffs)",
    17: "路由器 (Router)",
    18: "多代理工具系统",
    19: "自定义工作流",
    20: "Deep Agents 概述",
    21: "Backend 存储后端",
    22: "子代理系统",
    23: "技能系统 (Skills)",
    24: "记忆与权限控制",
    25: "ACP 与 MCP 协议",
    26: "Langfuse 可观测性与测试",
    27: "Agent Chat UI 与部署",
}

# 根目录下的本地 Python 模块名（如果 demo 导入了它们，自动补 sys.path）
LOCAL_MODULES = {
    "lesson21_OpenSandboxBackend",
    "acp_server",
    "cal",
    "mcp_server_http",
    "mcp_server_stdio",
}


@dataclass
class DemoInfo:
    func_name: str
    index: int
    title: str
    goal: str
    points: list[str]
    extra_notes: list[str]
    rel_demo_path: str
    line_count: int


@dataclass
class LessonInfo:
    number: int
    slug: str
    source_file: str
    short_title: str
    full_title: str
    stage_title: str
    module_code: str
    goal: str
    points: list[str]
    demos: list[DemoInfo] = field(default_factory=list)


def get_node_source_lines(lines: list[str], node: ast.AST) -> list[str]:
    """提取 AST 节点对应的源码行（包含装饰器）。"""
    start = node.lineno
    if hasattr(node, "decorator_list") and node.decorator_list:
        start = min(d.lineno for d in node.decorator_list)
    end = node.end_lineno or start
    return lines[start - 1 : end]


def collect_referenced_names(node: ast.AST) -> set[str]:
    """收集一个 AST 子树中引用的所有标识符名称。"""
    names: set[str] = set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name):
            names.add(sub.id)
        elif isinstance(sub, ast.Attribute):
            names.add(sub.attr)
    return names


def parse_docstring_meta(doc: str | None, fallback_title: str) -> tuple[str, str, list[str], list[str]]:
    """从函数或模块 docstring 中提取标题、目标、知识点和其他说明。"""
    if not doc:
        return fallback_title, "", [], []

    raw_lines = [line.strip() for line in doc.strip().splitlines()]
    title = ""
    goal = ""
    points: list[str] = []
    extra_notes: list[str] = []

    in_points = False
    for line in raw_lines:
        if not line or set(line) <= {"=", "-", "━", "═"}:
            if in_points and not line:
                in_points = False
            continue
        if not title:
            title = line
            continue
        if line.startswith(("模块：", "模块:")):
            continue
        if line.startswith(("目标：", "目标:")):
            goal = line.split("：", 1)[-1].split(":", 1)[-1].strip()
            in_points = False
            continue
        if line.startswith(("知识点：", "知识点:", "核心知识点：", "核心知识点:")):
            in_points = True
            rest = re.split(r"[：:]", line, maxsplit=1)[-1].strip()
            if rest:
                points.append(rest)
            continue
        if in_points and re.match(r"^[-•*·\d]+[\.\) 、]?\s*", line):
            cleaned = re.sub(r"^[-•*·]\s*", "", line).strip()
            if cleaned:
                points.append(cleaned)
            continue
        if line.startswith(("- ", "• ", "* ")):
            points.append(line[2:].strip())
        else:
            extra_notes.append(line)

    return title or fallback_title, goal, points, extra_notes


def find_preceding_comment_title(lines: list[str], lineno: int) -> str:
    """如果函数没有 docstring，尝试从函数定义前的注释行提取标题。"""
    for idx in range(max(0, lineno - 6), lineno - 1):
        line = lines[idx].strip()
        if line.startswith("#") and ("示例" in line or "Example" in line or "Demo" in line):
            cleaned = line.lstrip("#").strip(" ━═=-")
            if cleaned:
                return cleaned
    return ""


def get_stage_for_lesson(num: int) -> str:
    for stage in STAGES:
        if num in stage["lessons"]:
            return stage["title"]
    return "课程内容"


def extract_module_code(doc: str | None) -> str:
    if not doc:
        return ""
    m = re.search(r"模块[：:]\s*([^\n]+)", doc)
    return m.group(1).strip() if m else ""


def sanitize_md_table_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def process_lesson(lesson_path: Path) -> LessonInfo:
    source = lesson_path.read_text(encoding="utf-8")
    lines = source.splitlines()
    tree = ast.parse(source)

    m = re.match(r"lesson(\d+)_", lesson_path.name)
    assert m, f"Unexpected filename: {lesson_path.name}"
    lesson_num = int(m.group(1))
    lesson_slug = f"lesson{lesson_num:02d}"

    mod_doc = ast.get_docstring(tree)
    short_title = LESSON_SHORT_TITLES.get(lesson_num, lesson_path.stem)
    full_title, mod_goal, mod_points, _ = parse_docstring_meta(
        mod_doc, f"Lesson {lesson_num:02d}: {short_title}"
    )
    module_code = extract_module_code(mod_doc)
    stage_title = get_stage_for_lesson(lesson_num)

    # 分类顶层 AST 节点
    preamble_nodes: list[ast.AST] = []
    helper_nodes: dict[str, ast.AST] = {}
    example_nodes: list[ast.FunctionDef | ast.AsyncFunctionDef] = []

    first_example_seen = False
    for idx, node in enumerate(tree.body):
        # 跳过模块 docstring
        if idx == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("example"):
                first_example_seen = True
                example_nodes.append(node)
            elif node.name == "main":
                continue
            else:
                helper_nodes[node.name] = node
        elif isinstance(node, ast.ClassDef):
            helper_nodes[node.name] = node
        elif isinstance(node, ast.If):
            # 跳过 if __name__ == "__main__":
            test_src = "\n".join(get_node_source_lines(lines, node.test))
            if "__name__" in test_src and "__main__" in test_src:
                continue
            if not first_example_seen:
                preamble_nodes.append(node)
        else:
            # 模块级 import / 变量初始化（只保留第一个 example 之前的公共准备代码）
            if not first_example_seen:
                preamble_nodes.append(node)

    # 构建公共 preamble 代码块
    preamble_chunks: list[str] = []
    for node in preamble_nodes:
        preamble_chunks.append("\n".join(get_node_source_lines(lines, node)))
    preamble_code = "\n".join(preamble_chunks).strip()

    # 检测是否引用了根目录本地模块
    needs_sys_path = any(mod in source for mod in LOCAL_MODULES)

    lesson_demo_dir = DEMOS_DIR / lesson_slug
    lesson_demo_dir.mkdir(parents=True, exist_ok=True)

    demos: list[DemoInfo] = []
    for ex_idx, ex_node in enumerate(example_nodes, 1):
        ex_doc = ast.get_docstring(ex_node)
        fallback_title = find_preceding_comment_title(lines, ex_node.lineno) or f"示例 {ex_idx}"
        ex_title, ex_goal, ex_points, ex_extra = parse_docstring_meta(ex_doc, fallback_title)

        # 递归解析当前 example 依赖哪些顶层 helper 函数/类
        needed_helpers: list[str] = []
        queue = list(collect_referenced_names(ex_node))
        visited: set[str] = set()
        while queue:
            name = queue.pop(0)
            if name in visited:
                continue
            visited.add(name)
            if name in helper_nodes:
                needed_helpers.append(name)
                queue.extend(collect_referenced_names(helper_nodes[name]))

        # 按源码出现顺序排列 helpers
        needed_helpers.sort(key=lambda n: helper_nodes[n].lineno)

        # 拼装独立可运行的 demo 文件
        parts: list[str] = [
            f'"""',
            f"Lesson {lesson_num:02d} - {ex_title}",
            f"源文件: {lesson_path.name} ({ex_node.name})",
            f'"""',
            "",
        ]
        if needs_sys_path:
            parts.extend(
                [
                    "import sys",
                    "from pathlib import Path",
                    "",
                    "# 确保可以导入仓库根目录下的辅助模块",
                    "sys.path.insert(0, str(Path(__file__).resolve().parents[2]))",
                    "",
                ]
            )
        if preamble_code:
            parts.append(preamble_code)
            parts.append("")
        for h_name in needed_helpers:
            parts.append("\n".join(get_node_source_lines(lines, helper_nodes[h_name])))
            parts.append("")

        parts.append("\n".join(get_node_source_lines(lines, ex_node)))
        parts.append("")
        parts.append('if __name__ == "__main__":')
        parts.append(f"    {ex_node.name}()")
        parts.append("")

        demo_content = "\n".join(parts)
        demo_filename = f"{ex_node.name}.py"
        demo_path = lesson_demo_dir / demo_filename
        demo_path.write_text(demo_content, encoding="utf-8")

        rel_demo_path = f"demos/{lesson_slug}/{demo_filename}"
        demos.append(
            DemoInfo(
                func_name=ex_node.name,
                index=ex_idx,
                title=ex_title,
                goal=ex_goal,
                points=ex_points,
                extra_notes=ex_extra,
                rel_demo_path=rel_demo_path,
                line_count=len(demo_content.splitlines()),
            )
        )

    return LessonInfo(
        number=lesson_num,
        slug=lesson_slug,
        source_file=lesson_path.name,
        short_title=short_title,
        full_title=full_title,
        stage_title=stage_title,
        module_code=module_code,
        goal=mod_goal,
        points=mod_points,
        demos=demos,
    )


def vue_attr_str(val: str) -> str:
    return html.escape(val, quote=True)


def vue_attr_json(val: object) -> str:
    return html.escape(json.dumps(val, ensure_ascii=False), quote=True)


def render_lesson_markdown(lesson: LessonInfo) -> str:
    guide = LESSON_GUIDES.get(lesson.number, {})
    difficulty = guide.get("difficulty", "实战")
    duration = guide.get("duration", "约 30 分钟")
    prerequisite = guide.get("prerequisite", "")
    prerequisite_link = guide.get("prerequisite_link", "")
    apis = guide.get("apis", [])
    overview = guide.get("overview", "")
    flow = guide.get("flow", "")
    pitfalls = guide.get("pitfalls", [])
    checklist = guide.get("checklist", [])
    challenge = guide.get("challenge", "")

    header_props = [
        f'slug="{vue_attr_str(lesson.slug)}"',
        f'stage="{vue_attr_str(lesson.stage_title)}"',
        f'module-code="{vue_attr_str(lesson.module_code)}"',
        f'difficulty="{vue_attr_str(difficulty)}"',
        f'duration="{vue_attr_str(duration)}"',
        f':demo-count="{len(lesson.demos)}"',
        f'source-file="{vue_attr_str(lesson.source_file)}"',
    ]
    if prerequisite:
        header_props.append(f'prerequisite="{vue_attr_str(prerequisite)}"')
    if prerequisite_link:
        header_props.append(f'prerequisite-link="{vue_attr_str(prerequisite_link)}"')
    if apis:
        header_props.append(f':apis="{vue_attr_json(apis)}"')

    md: list[str] = [
        "---",
        f'title: "Lesson {lesson.number:02d}: {lesson.short_title}"',
        f'description: "{lesson.goal or lesson.short_title}"',
        "outline: [2, 3]",
        "---",
        "",
        f"# Lesson {lesson.number:02d}：{lesson.short_title}",
        "",
        f"<LessonHeader {' '.join(header_props)} />",
        "",
    ]

    # 核心概念导读 + 学习目标
    if overview or lesson.goal or lesson.points:
        md.append("## 核心概念导读")
        md.append("")
        if overview:
            md.append(overview)
            md.append("")
        if lesson.goal or lesson.points:
            md.append("::: tip 本课学习目标与知识点")
            if lesson.goal:
                md.append(f"**学习目标**：{lesson.goal}")
                md.append("")
            if lesson.points:
                md.append("**核心知识点**：")
                for pt in lesson.points:
                    md.append(f"- {pt}")
            md.append(":::")
            md.append("")

    # 架构与执行脉络
    if flow:
        md.append("## 架构与执行脉络")
        md.append("")
        md.append("```text")
        md.append(flow)
        md.append("```")
        md.append("")

    # Demo 速览导航表
    md.append("## 本课 Demo 列表")
    md.append("")
    md.append(
        f"> 原始完整文件 `{lesson.source_file}` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。"
    )
    md.append("")
    md.append("| 序号 | 示例主题 | 学习目标 | 单独运行命令 |")
    md.append("| :--- | :--- | :--- | :--- |")
    for d in lesson.demos:
        goal_cell = sanitize_md_table_cell(d.goal or "见下方代码与注释")
        title_cell = sanitize_md_table_cell(d.title)
        md.append(f"| {d.index} | **{title_cell}** | {goal_cell} | `python {d.rel_demo_path}` |")
    md.append("")

    # 每个 Demo 的详细区块
    for d in lesson.demos:
        md.append(f"## {d.title}")
        md.append("")
        if d.goal or d.points:
            md.append("::: info 示例说明")
            if d.goal:
                md.append(f"**目标**：{d.goal}")
                md.append("")
            if d.points:
                md.append("**要点**：")
                for pt in d.points:
                    md.append(f"- {pt}")
            md.append(":::")
            md.append("")

        md.append(f"**单独运行此示例**（共 {d.line_count} 行，已自动包含所需依赖和辅助函数）：")
        md.append("")
        md.append("```bash")
        md.append(f"python {d.rel_demo_path}")
        md.append("```")
        md.append("")
        md.append(f"<<< @/../{d.rel_demo_path}")
        md.append("")

    # 特殊附加：Lesson 21 展示 OpenSandboxBackend.py
    if lesson.number == 21 and (ROOT / "lesson21_OpenSandboxBackend.py").exists():
        md.append("## 附录：OpenSandboxBackend 自定义后端实现")
        md.append("")
        md.append("本课 `example_7` / `example_8` 使用了自定义沙箱后端模块 `lesson21_OpenSandboxBackend.py`，完整源码如下：")
        md.append("")
        md.append("<<< @/../lesson21_OpenSandboxBackend.py")
        md.append("")

    # 常见踩坑与排错指南
    if pitfalls:
        md.append("## 常见踩坑与排错指南")
        md.append("")
        md.append("::: warning 实战避坑提示")
        for pit in pitfalls:
            md.append(f"- {pit}")
        md.append(":::")
        md.append("")

    # 交互式课后自测与微实战挑战
    if checklist:
        checklist_props = [
            f'slug="{vue_attr_str(lesson.slug)}"',
            f':items="{vue_attr_json(checklist)}"',
        ]
        if challenge:
            checklist_props.append(f'challenge="{vue_attr_str(challenge)}"')
        md.append(f"<LessonChecklist {' '.join(checklist_props)} />")
        md.append("")

    return "\n".join(md)


def main() -> None:
    DEMOS_DIR.mkdir(parents=True, exist_ok=True)
    LESSONS_DOCS_DIR.mkdir(parents=True, exist_ok=True)

    lesson_files = sorted(
        p for p in ROOT.glob("lesson*.py") if re.match(r"lesson\d+_[a-z]", p.name)
    )

    lessons_by_num: dict[int, LessonInfo] = {}
    total_demos = 0

    for lp in lesson_files:
        info = process_lesson(lp)
        lessons_by_num[info.number] = info
        total_demos += len(info.demos)

        md_content = render_lesson_markdown(info)
        (LESSONS_DOCS_DIR / f"{info.slug}.md").write_text(md_content, encoding="utf-8")

    # 生成 VitePress 侧边栏 JSON
    sidebar_groups = [
        {
            "text": "学习指南",
            "collapsed": False,
            "items": [
                {"text": "快速开始与环境配置", "link": "/guide/getting-started"},
                {"text": "完整课程大纲", "link": "/guide/curriculum"},
            ],
        },
        {
            "text": "Agent 学习（手写实战专栏）",
            "collapsed": False,
            "items": [
                {"text": "专栏导读", "link": "/agent/"},
                {"text": "00 什么是 MCP？", "link": "/agent/00-what-is-mcp"},
                {"text": "01 手写 Streamable HTTP", "link": "/agent/01-streamable-http"},
                {"text": "02 手写 Stdio 与双传输层架构", "link": "/agent/02-stdio"},
                {"text": "03 手写 JSON-RPC 2.0 与 MCP 协议栈", "link": "/agent/03-jsonrpc"},
            ],
        },
    ]

    for stage in STAGES:
        items = []
        for num in stage["lessons"]:
            if num in lessons_by_num:
                l = lessons_by_num[num]
                items.append(
                    {
                        "text": f"L{l.number:02d} {l.short_title}",
                        "link": f"/lessons/{l.slug}",
                    }
                )
        sidebar_groups.append(
            {
                "text": f"{stage['title']}（{stage['range']}）",
                "collapsed": stage["id"] not in ("stage-1", "stage-2"),
                "items": items,
            }
        )

    vitepress_dir = DOCS_DIR / ".vitepress"
    vitepress_dir.mkdir(parents=True, exist_ok=True)
    (vitepress_dir / "sidebar.json").write_text(
        json.dumps(sidebar_groups, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"✅ 处理完成：共 {len(lessons_by_num)} 节课，拆出 {total_demos} 个独立 Demo")
    print(f"   - 独立脚本目录: {DEMOS_DIR}")
    print(f"   - 文档页面目录: {LESSONS_DOCS_DIR}")
    print(f"   - 侧边栏配置:   {vitepress_dir / 'sidebar.json'}")


if __name__ == "__main__":
    main()
