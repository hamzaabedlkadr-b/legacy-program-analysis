from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "pipeline" / "extract_dataflow.py"
SPEC = importlib.util.spec_from_file_location("extract_dataflow_cics", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CicsAccessRoleTest(unittest.TestCase):
    def test_formattime_input_and_output_roles(self) -> None:
        writes, reads, read_writes, _ = MODULE.detect_statement_accesses(
            "EXEC CICS FORMATTIME ABSTIME(WW-DATE) DDMMYY(M1DATAO) END-EXEC"
        )
        self.assertIn("M1DATAO", writes)
        self.assertNotIn("M1DATAO", reads)
        self.assertIn("WW-DATE", reads)
        self.assertEqual(read_writes, set())

    def test_asktime_abstime_is_an_output(self) -> None:
        writes, reads, _, _ = MODULE.detect_statement_accesses(
            "EXEC CICS ASKTIME ABSTIME(WW-DATE) END-EXEC"
        )
        self.assertIn("WW-DATE", writes)
        self.assertNotIn("WW-DATE", reads)

    def test_link_commarea_is_read_write(self) -> None:
        writes, reads, read_writes, _ = MODULE.detect_statement_accesses(
            "EXEC CICS LINK PROGRAM('PD1VOCI') COMMAREA(WPD1VOCI) LENGTH(WLEN) END-EXEC"
        )
        self.assertEqual(writes, set())
        self.assertIn("WPD1VOCI", read_writes)
        self.assertIn("WLEN", reads)
        self.assertNotIn("WPD1VOCI", reads)


if __name__ == "__main__":
    unittest.main()
