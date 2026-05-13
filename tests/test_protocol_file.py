import json
from pathlib import Path


def test_protocol_file_exists():
    protocol_path = Path("data/protocols.json")

    assert protocol_path.exists()


def test_protocol_file_contains_protocols():
    protocol_path = Path("data/protocols.json")

    with open(protocol_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert "protocols" in data
    assert len(data["protocols"]) > 0


def test_dna_extraction_protocol_exists():
    protocol_path = Path("data/protocols.json")

    with open(protocol_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    protocol_ids = [protocol["id"] for protocol in data["protocols"]]

    assert "dna_extraction" in protocol_ids


def test_each_protocol_has_required_fields():
    protocol_path = Path("data/protocols.json")

    with open(protocol_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    for protocol in data["protocols"]:
        assert "id" in protocol
        assert "name" in protocol
        assert "description" in protocol
        assert "steps" in protocol
        assert len(protocol["steps"]) > 0

        for step in protocol["steps"]:
            assert "step_number" in step
            assert "name" in step
            assert "action" in step
            assert "duration_seconds" in step