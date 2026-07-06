from app.core.config import Settings


def test_settings_load_from_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "openai-key")
    monkeypatch.setenv("META_ACCESS_TOKEN", "meta-token")
    monkeypatch.setenv("META_VERIFY_TOKEN", "verify-token")
    monkeypatch.setenv("META_PHONE_NUMBER_ID", "123456")
    monkeypatch.setenv("META_APP_SECRET", "app-secret")
    monkeypatch.setenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    settings = Settings()

    assert settings.openai_api_key == "openai-key"
    assert settings.meta_app_secret == "app-secret"
    assert settings.chroma_persist_directory == "./data/chroma"
    assert settings.log_level == "DEBUG"
