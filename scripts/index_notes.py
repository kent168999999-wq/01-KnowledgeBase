#!/usr/bin/env python3
"""为知识库中的 Markdown 文件生成索引。"""

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIRS = ("notes", "projects", "sources")
INDEX_PATH = ROOT / "INDEX.md"


def first_heading(path: Path) -> str:
    """返回 Markdown 文件的第一个一级标题。"""
    with path.open(encoding="utf-8") as file:
        for line in file:
            if line.startswith("# "):
                title = line[2:].strip()
                if title:
                    return title
    return "（无一级标题）"


def main() -> None:
    entries: list[tuple[str, str]] = []

    for directory_name in CONTENT_DIRS:
        directory = ROOT / directory_name
        for path in sorted(directory.rglob("*.md")):
            relative_path = path.relative_to(ROOT).as_posix()
            entries.append((relative_path, first_heading(path)))

    lines = ["# 知识库索引", ""]
    if entries:
        lines.extend(
            f"- [`{relative_path}`]({relative_path}): {title}"
            for relative_path, title in entries
        )
    else:
        lines.append("暂无 Markdown 文件。")

    INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已生成 {INDEX_PATH.name}，共收录 {len(entries)} 个文件。")


if __name__ == "__main__":
    main()
