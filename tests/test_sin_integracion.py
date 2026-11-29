"""Convención de AppImageKit: no preguntar si integrar cuando el sistema lo ha desactivado."""
from __future__ import annotations

from tuxenc import integration


def _isolate(monkeypatch, tmp_path):
    monkeypatch.setattr(integration, "DATA_HOME", tmp_path / "share")
    monkeypatch.setattr(integration, "NO_INTEGRATION_FILES", (tmp_path / "etc" / "no_desktopintegration",))
    monkeypatch.delenv("DESKTOPINTEGRATION", raising=False)


def test_por_defecto_se_pregunta(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    assert not integration.desktop_integration_disabled()


def test_archivo_del_usuario(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    f = tmp_path / "share" / "appimagekit" / "no_desktopintegration"
    f.parent.mkdir(parents=True)
    f.touch()
    assert integration.desktop_integration_disabled()


def test_archivo_del_sistema(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    f = tmp_path / "etc" / "no_desktopintegration"
    f.parent.mkdir(parents=True)
    f.touch()
    assert integration.desktop_integration_disabled()


def test_variable_de_entorno(monkeypatch, tmp_path):
    _isolate(monkeypatch, tmp_path)
    for value, expected in (("no", True), ("0", True), ("False", True), ("yes", False), ("", False)):
        monkeypatch.setenv("DESKTOPINTEGRATION", value)
        assert integration.desktop_integration_disabled() is expected
