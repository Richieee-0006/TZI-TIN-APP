from webapp import git_sync


def test_external_sync_only_writes_trigger(tmp_path, monkeypatch):
    trigger = tmp_path / "sync-request"
    monkeypatch.setenv("TZI_SYNC_TRIGGER", str(trigger))
    monkeypatch.delenv("UNI_MIGRATION_MODE", raising=False)

    def no_git(*args, **kwargs):
        raise AssertionError("git se nesmí spustit")

    monkeypatch.setattr(git_sync, "_git", no_git)
    assert "vyžádána" in git_sync.git_pull()
    assert trigger.read_text()
    git_sync.sync_worker()  # vrátí se hned, smyčku nespouští
