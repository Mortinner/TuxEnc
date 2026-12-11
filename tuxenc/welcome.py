"""Bienvenida del primer arranque: el idioma elegido fija los valores iniciales.

Con el idioma de la bienvenida se deciden, solo esta vez:

* el idioma de la interfaz;
* los idiomas preferidos de audio y subtítulos (primero el elegido; después el inglés, o el
  español si el elegido es el inglés);
* el idioma de los títulos al renombrar (si Retitler no lo tiene, inglés).

Después, cambiar el idioma de la interfaz solo cambia la interfaz: los otros dos se ajustan a
mano en Preferencias. Quien ya usaba TuxEnc antes de la bienvenida no la ve
(``Config.load`` marca ``welcome_done``) y no se le toca nada.
"""

from __future__ import annotations

from pathlib import Path

from retitler.config import LANGUAGES as TITLE_LANGUAGES
from retitler.config import Settings

from .config import Config

# Idiomas de la interfaz que ofrece la bienvenida, en este orden (el inglés es el principal).
UI_LANGUAGES = (("en", "English"), ("es", "Español"))

# Código de la interfaz → código ISO 639-2 de las pistas (el que usan FFmpeg y Matroska).
_TRACK_CODE = {"en": "eng", "es": "spa"}


def media_langs(ui: str) -> list[str]:
    """Idiomas preferidos de audio y subtítulos para quien elige ``ui`` en la bienvenida."""
    first = _TRACK_CODE.get(ui, "eng")
    second = "spa" if first == "eng" else "eng"
    return [first, second]


def title_lang(ui: str) -> str:
    """Idioma de los títulos al renombrar: el elegido si Retitler lo tiene; si no, inglés."""
    return ui if ui in TITLE_LANGUAGES else "en"


def apply(cfg: Config, ui: str, settings_path: str | Path | None = None) -> None:
    """Guarda lo elegido en la bienvenida. No toca nada más de la configuración."""
    cfg.ui_lang = ui
    cfg.default_langs = media_langs(ui)
    cfg.welcome_done = True
    cfg.integration_prompted = True       # la bienvenida ya ofreció integrar (o no tocaba)
    path = Path(settings_path or Settings.default_path())
    first_run = not path.exists()
    settings = Settings.load(path)
    if first_run:                         # mismas plantillas que pone Library en su primer arranque
        from .library import LIB_MOVIE, LIB_SERIES
        settings.series_template, settings.movie_template = LIB_SERIES, LIB_MOVIE
    settings.language = title_lang(ui)
    try:
        settings.save(path)
    except OSError:
        pass
    cfg.save()
