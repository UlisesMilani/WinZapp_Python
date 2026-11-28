"""Settings > Accessibility > Spoken content: read the message before the name."""
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "client"))

from core.notification_manager import (  # noqa: E402
    read_message_first, spoken_incoming_message,
)


def test_default_is_name_first():
    assert read_message_first({}) is False
    assert read_message_first(None) is False
    assert spoken_incoming_message("Ana", "hola", {}) == "Ana: hola"


def test_message_first_when_enabled():
    s = {"speech_content": {"read_message_first": True}}
    assert read_message_first(s) is True
    assert spoken_incoming_message("Ana", "hola", s) == "hola, Ana"


def test_empty_parts():
    s = {"speech_content": {"read_message_first": True}}
    assert spoken_incoming_message("Ana", "", s) == "Ana"
    assert spoken_incoming_message("", "hola", s) == "hola"


def test_foreground_message_order(monkeypatch):
    import core.notification_manager as nm
    monkeypatch.setattr(nm, "format_foreground_sender", lambda *a: "Ana")
    win = types.SimpleNamespace(settings={"speech_content": {"read_message_first": True}})
    assert nm.format_foreground_message({}, win, None, "hola") == "hola, Ana"
    win.settings = {}
    assert nm.format_foreground_message({}, win, None, "hola") == "Ana: hola"


def test_default_keys_present():
    import json
    d = json.loads((Path(__file__).resolve().parents[1] / "client/data/settings_default.json").read_text(encoding="utf-8"))
    assert d["speech_content"]["read_message_first"] is False
