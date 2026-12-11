"""Ventana de bienvenida: idioma preseleccionado, textos al momento y casillas de integrar."""
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
T = Path(tempfile.mkdtemp(prefix="tx-bienvenida-"))
os.environ.update(XDG_CONFIG_HOME=str(T / "c"), XDG_CACHE_HOME=str(T / "k"), XDG_STATE_HOME=str(T / "s"),
                  XDG_DATA_HOME=str(T / "d"), QT_QPA_PLATFORM=os.environ.get("QT_QPA_PLATFORM", "offscreen"),
                  PYTHON_KEYRING_BACKEND="keyring.backends.null.Keyring")
os.environ.pop("APPIMAGE", None)

from tuxenc import i18n  # noqa: E402
i18n.set_language("es")
from tuxenc.app import _make_app  # noqa: E402
app = _make_app()
from tuxenc.ui.dialogs import WelcomeDialog  # noqa: E402

# Sin integrar (paquete, código fuente): solo el idioma
d = WelcomeDialog("es", offer_integration=False)
d.show()
app.processEvents()
assert d.chosen() == "es"
assert d.windowTitle() == "Bienvenido a TuxEnc" and d.ok.text() == "Empezar"
assert not d.integrate.isVisible() and not d.wants_integration()
assert [d.lang.itemData(i) for i in range(d.lang.count())] == ["en", "es"]   # inglés primero
d.lang.setCurrentIndex(d.lang.findData("en"))
app.processEvents()
assert d.windowTitle() == "Welcome to TuxEnc" and d.ok.text() == "Start"
assert d.chosen() == "en"
d.close()

# AppImage descargado: idioma + integrar (marcado) + acceso directo
d = WelcomeDialog("en", offer_integration=True)
d.show()
app.processEvents()
assert d.chosen() == "en" and d.ok.text() == "Start"
assert d.integrate.isVisible() and d.integrate.isChecked() and d.wants_integration()
d.integrate.setChecked(False)
assert not d.shortcut.isEnabled() and not d.wants_integration()
d.integrate.setChecked(True)
assert d.shortcut.isEnabled()
d.close()

# Idioma del sistema que no existe en la lista: se queda el primero (inglés)
d = WelcomeDialog("pl", offer_integration=False)
assert d.chosen() == "en"

# ---- Arranque: _welcome_flow con el sistema en español y el usuario eligiendo inglés
from retitler.config import Settings  # noqa: E402
from tuxenc import app as appmod, integration  # noqa: E402
from tuxenc.config import Config  # noqa: E402
from tuxenc.ui import dialogs  # noqa: E402

os.environ["LANG"] = "es_ES.UTF-8"
seen = {}


def fake_exec(self):
    seen["preselect"] = self.chosen()
    seen["offer"] = self.integrate.isVisibleTo(self)
    self.lang.setCurrentIndex(self.lang.findData("en"))
    return 1


dialogs.WelcomeDialog.exec = fake_exec
cfg = Config.load()
assert not cfg.welcome_done
assert appmod._welcome_flow(cfg, []) is False            # sin integrar: sigue al programa
assert seen == {"preselect": "es", "offer": False}        # preselecciona el idioma del sistema
saved = Config.load()
assert saved.welcome_done and saved.ui_lang == "en" and saved.default_langs == ["eng", "spa"]
assert Settings.load().language == "en"
assert i18n.current() == "en"

# ---- Con no_desktopintegration (appimaged, prueba de AppImageHub): sin ventana, idioma del sistema
(T / "c" / "tuxenc" / "config.json").unlink()
flag = T / "d" / "appimagekit" / "no_desktopintegration"
flag.parent.mkdir(parents=True, exist_ok=True)
flag.touch()
assert integration.desktop_integration_disabled()
seen.clear()
cfg = Config.load()
assert appmod._welcome_flow(cfg, []) is False
assert seen == {}                                         # no se mostró
saved = Config.load()
assert saved.welcome_done and saved.ui_lang == "es" and saved.default_langs == ["spa", "eng"]
print("OK bienvenida")
