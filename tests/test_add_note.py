from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import add_note


class CreateEntryTests(TestCase):
    def test_creates_note_with_heading_time_and_content(self) -> None:
        created_at = datetime(2026, 7, 15, 14, 30, 5, 123456, tzinfo=timezone.utc)
        with TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            path = add_note.create_entry(
                "测试标题", "note", "测试内容", root=root, created_at=created_at
            )

            self.assertEqual(path.parent, root / "notes")
            self.assertEqual(path.name, "20260715_143005_123456.md")
            self.assertEqual(
                path.read_text(encoding="utf-8"),
                "# 测试标题\n\n创建时间：2026-07-15T14:30:05+00:00\n\n测试内容\n",
            )

    def test_routes_each_type_to_its_directory(self) -> None:
        expected = {"note": "notes", "project": "projects", "source": "sources"}
        with TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            for entry_type, directory in expected.items():
                with self.subTest(entry_type=entry_type):
                    path = add_note.create_entry("标题", entry_type, "", root=root)
                    self.assertEqual(path.parent.name, directory)

    def test_does_not_overwrite_file_with_same_timestamp(self) -> None:
        created_at = datetime(2026, 7, 15, tzinfo=timezone.utc)
        with TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            first = add_note.create_entry("一", "note", "", root=root, created_at=created_at)
            second = add_note.create_entry("二", "note", "", root=root, created_at=created_at)

            self.assertNotEqual(first, second)
            self.assertEqual(first.read_text(encoding="utf-8").splitlines()[0], "# 一")
            self.assertEqual(second.read_text(encoding="utf-8").splitlines()[0], "# 二")


class MainTests(TestCase):
    @patch("scripts.add_note.update_index")
    @patch("builtins.input", side_effect=["新条目", "project", "正文"])
    def test_main_creates_entry_then_updates_index(self, _input, update_index) -> None:
        with TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            with patch.object(add_note, "ROOT", root):
                add_note.main()

            files = list((root / "projects").glob("*.md"))
            self.assertEqual(len(files), 1)
            update_index.assert_called_once_with()
