from scripts.pipeline.extract_pdc_rules import extract_rules


def test_technical_decisions_are_retained_outside_business_rule_view() -> None:
    payload = {
        "edges": [{
            "from": "PAGE-NEXT",
            "to": "RETURN-MAIN",
            "type": "JUMP",
            "condition": "PDRGCODA-RETURN = '1' AND WCTRIG NOT GREATER 1",
            "evidence": "GO TO RETURN-MAIN.",
        }]
    }
    result = extract_rules(payload, "PDB305")
    assert result["rules"] == []
    assert len(result["decisions"]) == 1
    assert result["decisions"][0]["kind"] == "technical"
    assert result["decisions"][0]["condition"].startswith("PDRGCODA-RETURN")

