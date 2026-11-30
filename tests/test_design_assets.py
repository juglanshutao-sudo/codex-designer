"""Retained HTML/SVG regression cases through the native entry point."""
import pathlib
import sys
import tempfile
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import codex_designer as cd

class ValidationTests(unittest.TestCase):
    def test_validate_html_accepts_complete_and_rejects_bad_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            good = root / "good.html"
            good.write_text(
                "<!doctype html><html><head><title>Test</title></head><body><h1>Real Copy</h1></body></html>",
                encoding="utf-8",
            )
            self.assertEqual(cd.main(["validate", "html", str(good)]), 0)

            lorem = root / "lorem.html"
            lorem.write_text(
                "<!doctype html><html><head></head><body>Lorem ipsum dolor sit amet</body></html>",
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "html", str(lorem)])

            fenced = root / "fenced.html"
            fenced.write_text(
                "<!doctype html><html><head></head><body><pre>```</pre></body></html>",
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "html", str(fenced)])

            file_url = root / "fileurl.html"
            file_url.write_text(
                "<!doctype html><html><head></head><body><img src='file:///c:/a.png'></body></html>",
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "html", str(file_url)])

    def test_validate_svg_and_fix_amp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg = pathlib.Path(tmp) / "mark.svg"
            svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 40"><text>A & B</text></svg>',
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "svg", str(svg)])

            rc = cd.main(["validate", "svg", str(svg), "--fix-amp"])
            self.assertEqual(rc, 0)
            self.assertIn("A &amp; B", svg.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
