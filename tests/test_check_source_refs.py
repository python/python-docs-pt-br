import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "check_source_refs.py"

PO = '''msgid ""
msgstr "Content-Type: text/plain; charset=UTF-8\\n"

#: library/asyncio-task.rst:10
msgid "**Source code:** :source:`Lib/asyncio/coroutines.py`"
msgstr "**Código-fonte:** :source:`Lib/asyncio/{target}`"

msgid "Untranslated :source:`Lib/os.py`"
msgstr ""
'''


class CheckSourceRefsTest(unittest.TestCase):
    def run_check(self, target):
        with tempfile.TemporaryDirectory() as tmp:
            po = Path(tmp) / "asyncio-task.po"
            po.write_text(PO.format(target=target), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), tmp],
                capture_output=True, text=True,
            )

    def test_kept_reference_passes(self):
        result = self.run_check("coroutines.py")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_translated_reference_fails(self):
        result = self.run_check("corrotina.py")
        self.assertEqual(result.returncode, 1)
        self.assertIn("coroutines.py", result.stdout)


if __name__ == "__main__":
    unittest.main()
