#!/usr/bin/env python3
"""交互式创建知识库条目，并刷新知识库索引。"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
INDEX_SCRIPT = ROOT / "scripts" / "index_notes.py"
TYPE_DIRECTORIES = {
    "note": "notes",
    "project": "projects",
    "source": "sources",
}


def create_entry(
    title: str,
    entry_type: str,
    content: str,
    *,
    root: Path | None = None,
    created_at: datetime | None = None,
) -> Path:
    """创建条目并返回其路径，不覆盖任何已有文件。"""
    title = title.strip()
    if not title:
        raise ValueError("标题不能为空")
    if entry_type not in TYPE_DIRECTORIES:
        raise ValueError(f"不支持的类型：{entry_type}")

    root = root or ROOT
    created_at = created_at or datetime.now().astimezone()
    directory = root / TYPE_DIRECTORIES[entry_type]
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = created_at.strftime("%Y%m%d_%H%M%S_%f")
    path = directory / f"{timestamp}.md"
    sequence = 1
    while path.exists():
        path = directory / f"{timestamp}_{sequence}.md"
        sequence += 1

    created_text = created_at.isoformat(timespec="seconds")
    body = content.strip()
    text = f"# {title}\n\n创建时间：{created_text}\n"
    if body:
        text += f"\n{body}\n"
    path.write_text(text, encoding="utf-8")
    return path


def update_index() -> None:
    """调用项目已有脚本更新 INDEX.md。"""
    subprocess.run(
        [sys.executable, str(INDEX_SCRIPT)],
        cwd=ROOT,
        check=True,
    )


def main() -> None:
    title = input("标题：")
    entry_type = input("类型（note / project / source）：").strip().lower()
    content = input("内容：")

    try:
        path = create_entry(title, entry_type, content)
    except ValueError as error:
        print(f"创建失败：{error}", file=sys.stderr)
        raise SystemExit(2) from error

    print(f"已创建：{path.relative_to(ROOT)}")
    update_index()


if __name__ == "__main__":
    main()
