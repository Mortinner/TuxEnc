"""Bienvenida del primer arranque: el idioma elegido fija los valores iniciales."""
from __future__ import annotations

import json

from retitler.config import Settings
from tuxenc import config as config_mod
from tuxenc import welcome
from tuxenc.config import Config
from tuxenc.library import LIB_MOVIE, LIB_SERIES
from tuxenc.presets import builtin_presets


def _isolate(monkeypatch, tmp_path):
    monkeypatch.setattr(config_mod, "CONFIG_DIR", tmp_path / "c")
    monkeypatch.setattr(config_mod, "CONFIG_FILE", tmp_path / "c" / "config.json")
    return tmp_path / "rt" / "config.json"


def test_idiomas_de_pistas_y_de_titulos():
    assert welcome.media_langs("en") == ["eng", "spa"]
    assert welcome.media_langs("es") == ["spa", "eng"]
    assert welcome.media_langs("pl") == ["eng", "spa"]   # sin código propio todavía: inglés
    assert welcome.title_lang("es") == "es"
    assert welcome.title_lang("en") == "en"
    assert welcome.title_lang("pl") == "en"               # Retitler no lo tiene: inglés


def test_aplicar_en_ingles_en_un_primer_arranque(monkeypatch, tmp_path):
    rt = _isolate(monkeypatch, tmp_path)
    cfg = Config.load()
    assert not cfg.welcome_done                          # sin config: toca bienvenida
    welcome.apply(cfg, "en", settings_path=rt)
    again = Config.load()
    assert again.welcome_done and again.integration_prompted
    assert again.ui_lang == "en" and again.default_langs == ["eng", "spa"]
    st = again.encode_settings()
    assert st.audio_langs == ["eng", "spa"] and st.sub_langs == ["eng", "spa"]
    s = Settings.load(rt)
    assert s.language == "en"
    assert (s.series_template, s.movie_template) == (LIB_SERIES, LIB_MOVIE)


def test_aplicar_respeta_las_plantillas_que_ya_hubiera(monkeypatch, tmp_path):
    rt = _isolate(monkeypatch, tmp_path)
    rt.parent.mkdir(parents=True)
    Settings(language="es", movie_template="{title} ({year})").save(rt)
    welcome.apply(Config(), "en", settings_path=rt)
    s = Settings.load(rt)
    assert s.language == "en" and s.movie_template == "{title} ({year})"


def test_quien_ya_usaba_tuxenc_no_ve_la_bienvenida(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    f = tmp_path / "c" / "config.json"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"ui_lang": "es", "settings": {"audio_langs": ["spa"]}}))
    cfg = Config.load()
    assert cfg.welcome_done and cfg.default_langs == []
    assert cfg.encode_settings().audio_langs == ["spa"]   # lo suyo, intacto
    f.write_text(json.dumps({"welcome_done": False}))     # config nueva a medias: sí la ve
    assert not Config.load().welcome_done


def test_presets_integrados_con_los_idiomas_de_la_bienvenida():
    plain = builtin_presets("en", None)
    assert all(p.settings.audio_langs == ["spa", "eng"] for p in plain)   # como siempre
    cfg = Config(default_langs=["eng", "spa"])
    for p in builtin_presets("en", None, cfg.lang_defaults()):
        assert p.settings.audio_langs == ["eng", "spa"]
        assert p.settings.sub_langs == ["eng", "spa"]
    keep = {p.key: p.settings for p in plain}
    for p in builtin_presets("en", None, cfg.lang_defaults()):           # lo demás, igual
        assert p.settings.video_encoder == keep[p.key].video_encoder
        assert p.settings.audio_mode == keep[p.key].audio_mode
