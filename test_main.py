import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import main


class UniquePathTests(unittest.TestCase):
    def test_returns_original_name_when_available(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            self.assertEqual(main.get_unique_path(target, "report.md"), target / "report.md")

    def test_increments_name_without_overwriting(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            (target / "report.md").touch()
            (target / "report_1.md").touch()
            self.assertEqual(main.get_unique_path(target, "report.md"), target / "report_2.md")


class ProcessDocumentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.input_dir = self.root / "input"
        self.output_dir = self.root / "output"
        self.history_dir = self.root / "history"
        for directory in (self.input_dir, self.output_dir, self.history_dir):
            directory.mkdir()
        self.source = self.input_dir / "report.csv"
        self.source.write_text("source", encoding="utf-8")
        self.patches = [
            patch.object(main, "OUTPUT_DIR", self.output_dir),
            patch.object(main, "HISTORY_DIR", self.history_dir),
        ]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.temp.cleanup()

    def test_success_writes_markdown_and_archives_original(self):
        converter = SimpleNamespace(convert=lambda _: SimpleNamespace(markdown="# Converted"))
        self.assertIsNone(main.process_document(self.source, converter))

        self.assertEqual((self.output_dir / "report.md").read_text(encoding="utf-8"), "# Converted")
        self.assertTrue((self.history_dir / "report.csv").exists())
        self.assertFalse(self.source.exists())

    def test_conversion_error_preserves_source_and_removes_temp_file(self):
        converter = SimpleNamespace(convert=lambda _: (_ for _ in ()).throw(RuntimeError("conversion failed")))
        self.assertIn("conversion failed", main.process_document(self.source, converter))

        self.assertTrue(self.source.exists())
        self.assertEqual(list(self.output_dir.iterdir()), [])

    def test_write_error_removes_partial_temporary_file(self):
        converter = SimpleNamespace(convert=lambda _: SimpleNamespace(markdown="converted"))
        with patch.object(Path, "write_text", side_effect=OSError("disk full")):
            self.assertIn("disk full", main.process_document(self.source, converter))

        self.assertTrue(self.source.exists())
        self.assertEqual(list(self.output_dir.iterdir()), [])

    def test_duplicate_output_and_history_are_preserved(self):
        (self.output_dir / "report.md").write_text("old", encoding="utf-8")
        (self.history_dir / "report.csv").write_text("older source", encoding="utf-8")
        converter = SimpleNamespace(convert=lambda _: SimpleNamespace(markdown="new"))
        self.assertIsNone(main.process_document(self.source, converter))

        self.assertEqual((self.output_dir / "report.md").read_text(encoding="utf-8"), "old")
        self.assertEqual((self.history_dir / "report_1.csv").read_text(encoding="utf-8"), "source")

    def test_archive_failure_keeps_output_and_source(self):
        converter = SimpleNamespace(convert=lambda _: SimpleNamespace(markdown="converted"))
        with patch.object(main.shutil, "move", side_effect=OSError("archive unavailable")):
            with self.assertLogs(main.LOGGER, level="ERROR") as logs:
                self.assertIn("archive failed", main.process_document(self.source, converter))

        self.assertTrue(self.source.exists())
        self.assertEqual((self.output_dir / "report.md").read_text(encoding="utf-8"), "converted")
        self.assertIn("could not archive the source", logs.output[0])


class MainTests(unittest.TestCase):
    def test_cleanup_cancel_preserves_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            generated = output_dir / "result.md"
            generated.write_text("keep", encoding="utf-8")
            with patch.object(main, "OUTPUT_DIR", output_dir), patch("builtins.input", return_value="n"), self.assertLogs(main.LOGGER, level="INFO"):
                self.assertEqual(main.clean_output(), 0)
            self.assertTrue(generated.exists())

    def test_cleanup_confirmation_removes_only_output_files(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            generated = output_dir / "result.md"
            generated.write_text("remove", encoding="utf-8")
            with patch.object(main, "OUTPUT_DIR", output_dir), self.assertLogs(main.LOGGER, level="INFO"):
                self.assertEqual(main.clean_output(confirm=True), 0)
            self.assertFalse(generated.exists())

    def test_empty_input_reports_empty(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(main, "INPUT_DIR", Path(directory)), self.assertLogs(main.LOGGER, level="INFO") as output:
                main.main()

        self.assertIn("Input folder is empty.", output.output[0])

    def test_skips_unsupported_and_processes_supported_files(self):
        with tempfile.TemporaryDirectory() as directory:
            input_dir = Path(directory)
            unsupported = input_dir / "notes.txt"
            supported = input_dir / "sheet.csv"
            unsupported.touch()
            supported.touch()
            converter = SimpleNamespace()
            with patch.object(main, "INPUT_DIR", input_dir), patch.object(main, "MarkItDown", return_value=converter), patch.object(main, "process_document") as process, self.assertLogs(main.LOGGER, level="WARNING"):
                main.main()

        process.assert_called_once_with(supported, converter)

    def test_summary_lists_failed_filename_and_reason(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "broken.csv"
            source.touch()
            converter = SimpleNamespace()
            with patch.object(main, "INPUT_DIR", Path(directory)), patch.object(main, "MarkItDown", return_value=converter), patch.object(main, "process_document", return_value="conversion failed: invalid file"), self.assertLogs(main.LOGGER, level="ERROR") as logs:
                status = main.main()

        self.assertEqual(status, 1)
        self.assertTrue(any("broken.csv" in line and "invalid file" in line for line in logs.output))

    def test_unsupported_only_input_is_skipped_without_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "notes.txt").touch()
            with patch.object(main, "INPUT_DIR", Path(directory)), patch.object(main, "MarkItDown") as converter, self.assertLogs(main.LOGGER, level="WARNING") as logs:
                status = main.main()

        self.assertEqual(status, 0)
        converter.assert_not_called()
        self.assertIn("Skipping unsupported file", logs.output[0])

    def test_oversized_file_is_skipped_and_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "large.csv"
            source.write_text("data", encoding="utf-8")
            with patch.object(main, "INPUT_DIR", root), patch.object(main, "MAX_FILE_SIZE_MB", 0), patch.object(main, "MarkItDown") as converter, self.assertLogs(main.LOGGER, level="WARNING") as logs:
                status = main.main()

        self.assertEqual(status, 1)
        converter.assert_not_called()
        self.assertTrue(source.exists() or "size limit" in " ".join(logs.output))
        self.assertTrue(any("large.csv" in line and "size limit" in line for line in logs.output))

    def test_lists_each_failed_file_and_returns_failure_status(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.csv").touch()
            (root / "b.pdf").touch()
            with patch.object(main, "INPUT_DIR", root), patch.object(main, "MarkItDown", return_value=SimpleNamespace()), patch.object(main, "process_document", side_effect=["conversion failed: invalid", "archive failed"]), self.assertLogs(main.LOGGER, level="ERROR") as logs:
                status = main.main()

        self.assertEqual(status, 1)
        self.assertTrue(any("a.csv" in line and "invalid" in line for line in logs.output))
        self.assertTrue(any("b.pdf" in line and "archive failed" in line for line in logs.output))


if __name__ == "__main__":
    unittest.main()
