from __future__ import annotations

import importlib.util
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "artifacts/final/final_scripts/architecture.cics_operations"
    / "build_architecture_cics_operations.py"
)
SPEC = importlib.util.spec_from_file_location("cics_operation_builder", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def test_structured_options_publish_map_mapset_and_queue_resources() -> None:
    options, resources = MODULE.structured_options(
        "EXEC CICS SEND MAP('PDCBVC1') MAPSET('PDCBVCM') END-EXEC"
    )
    assert {item["name"] for item in options} == {"MAP", "MAPSET"}
    assert resources == [
        {"resource_type": "MAP", "resource": "PDCBVC1"},
        {"resource_type": "MAPSET", "resource": "PDCBVCM"},
    ]

    _, queue_resources = MODULE.structured_options(
        "EXEC CICS WRITEQ TS QUEUE(TWCOB-TS-CODA) FROM(TWCOB-INIZIO) END-EXEC"
    )
    assert queue_resources == [
        {"resource_type": "QUEUE", "resource": "TWCOB-TS-CODA"}
    ]

