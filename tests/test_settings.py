from vidsaver.config.settings import AppSettings, SettingsRepository


def test_defaults(tmp_path):
    settings = SettingsRepository(tmp_path / "settings.json").load()
    assert settings.theme_mode in ("system", "light", "dark")
    assert isinstance(settings.auto_paste, bool)
    assert settings.auto_paste is True


def test_save_and_reload_roundtrip(tmp_path):
    path = tmp_path / "nested" / "settings.json"
    repo = SettingsRepository(path)
    settings = repo.load()
    settings.theme_mode = "dark"
    settings.auto_paste = False
    repo.save(settings)

    reloaded = SettingsRepository(path).load()
    assert reloaded.theme_mode == "dark"
    assert reloaded.auto_paste is False


def test_unknown_setting_values_fall_back(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"theme_mode": "neon"}', encoding="utf-8")
    assert SettingsRepository(path).load().theme_mode == "system"


def test_corrupt_settings_file_falls_back_to_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{broken", encoding="utf-8")
    settings = SettingsRepository(path).load()
    assert settings.theme_mode == "system" and settings.auto_paste is True


def test_app_settings_roundtrip_equality():
    s1 = AppSettings()
    s2 = AppSettings(s1.theme_mode, s1.auto_paste)
    assert s1.to_dict() == s2.to_dict()
