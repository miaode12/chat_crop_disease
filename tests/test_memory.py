from core.llm.memory_manager import MemoryManager
import os
import json

def test_memory_append_and_load(tmp_path):
    mgr = MemoryManager()
    # reset underlying memory dir to tmp_path for test isolation
    mgr._storage_dir = tmp_path
    session = "testsess"
    mgr.reset(session)

    mgr.append(session, "user", "hello")
    mgr.append(session, "assistant", "hi")
    mgr.save(session)

    # file should exist
    filepath = tmp_path / f"{session}.json"
    assert filepath.exists()
    data = json.loads(filepath.read_text(encoding="utf-8"))
    assert data == [{"role":"user","content":"hello"},{"role":"assistant","content":"hi"}]

    # new manager should load it
    mgr2 = MemoryManager()
    mgr2._storage_dir = tmp_path
    history = mgr2.load(session)
    assert history == data


def test_memory_reset(tmp_path):
    mgr = MemoryManager()
    mgr._storage_dir = tmp_path
    session = "resetme"
    mgr.append(session, "user", "foo")
    mgr.save(session)
    mgr.reset(session)
    assert mgr.get(session) == []
    assert not (tmp_path / f"{session}.json").exists()
