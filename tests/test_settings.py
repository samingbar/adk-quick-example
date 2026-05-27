from adk_temporal_agent.settings import TemporalSettings


def test_temporal_settings_uses_local_defaults(monkeypatch) -> None:
    for name in (
        "TEMPORAL_ADDRESS",
        "TEMPORAL_NAMESPACE",
        "TEMPORAL_TASK_QUEUE",
        "TEMPORAL_API_KEY",
        "TEMPORAL_TLS",
    ):
        monkeypatch.delenv(name, raising=False)

    settings = TemporalSettings.from_env()

    assert settings.address == "localhost:7233"
    assert settings.namespace == "default"
    assert settings.task_queue == "adk-temporal-agent-task-queue"
    assert settings.api_key is None
    assert settings.tls is None


def test_temporal_settings_reads_cloud_values(monkeypatch) -> None:
    monkeypatch.setenv("TEMPORAL_ADDRESS", "example.tmprl.cloud:7233")
    monkeypatch.setenv("TEMPORAL_NAMESPACE", "example")
    monkeypatch.setenv("TEMPORAL_TASK_QUEUE", "queue")
    monkeypatch.setenv("TEMPORAL_API_KEY", "secret")
    monkeypatch.setenv("TEMPORAL_TLS", "true")

    settings = TemporalSettings.from_env()

    assert settings.address == "example.tmprl.cloud:7233"
    assert settings.namespace == "example"
    assert settings.task_queue == "queue"
    assert settings.api_key == "secret"
    assert settings.tls is True
