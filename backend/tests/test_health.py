def test_placeholder():
    """Placeholder test — replace with real tests in Sprint 1."""
    assert True


def test_app_version():
    from app.core.config import get_settings
    settings = get_settings()
    assert settings.APP_VERSION == "0.1.0"
