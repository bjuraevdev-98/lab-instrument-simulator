from storage.run_history_store import RunHistoryStore


def test_create_and_save_run_record(tmp_path):
    db_path = tmp_path / "test_instrument_runs.db"
    store = RunHistoryStore(db_path=str(db_path))

    record = store.create_run_record(
        protocol_id="dna_extraction",
        protocol_name="DNA Extraction",
        total_steps=8
    )

    store.save_run_record(record)

    recent_runs = store.get_recent_runs(limit=1)

    assert len(recent_runs) == 1
    assert recent_runs[0]["protocol_id"] == "dna_extraction"
    assert recent_runs[0]["protocol_name"] == "DNA Extraction"
    assert recent_runs[0]["status"] == "RUNNING"
    assert recent_runs[0]["total_steps"] == 8


def test_update_run_record_to_completed(tmp_path):
    db_path = tmp_path / "test_instrument_runs.db"
    store = RunHistoryStore(db_path=str(db_path))

    record = store.create_run_record(
        protocol_id="dna_extraction",
        protocol_name="DNA Extraction",
        total_steps=8
    )

    store.save_run_record(record)

    store.update_run_record(
        run_id=record["run_id"],
        status="COMPLETED",
        completed_steps=8,
        error_message=None
    )

    updated_record = store.get_run_by_id(record["run_id"])

    assert updated_record is not None
    assert updated_record["status"] == "COMPLETED"
    assert updated_record["completed_steps"] == 8
    assert updated_record["error_message"] is None


def test_update_run_record_to_error(tmp_path):
    db_path = tmp_path / "test_instrument_runs.db"
    store = RunHistoryStore(db_path=str(db_path))

    record = store.create_run_record(
        protocol_id="dna_extraction",
        protocol_name="DNA Extraction",
        total_steps=8
    )

    store.save_run_record(record)

    store.update_run_record(
        run_id=record["run_id"],
        status="ERROR",
        completed_steps=3,
        error_message="Simulated timeout"
    )

    updated_record = store.get_run_by_id(record["run_id"])

    assert updated_record["status"] == "ERROR"
    assert updated_record["completed_steps"] == 3
    assert updated_record["error_message"] == "Simulated timeout"