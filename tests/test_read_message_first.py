"""Settings > Accessibility > Spoken content: in the message list, a row reads
its message before the contact's name. Announcements and toasts stay as they were."""
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "client"))

from ui.conversation_panel.own_sender import (  # noqa: E402
    read_message_first_in_list, row_lead,
)

ON = {"speech_content": {"read_message_first": True}}


def test_setting_is_off_unless_explicitly_on():
    assert read_message_first_in_list({}) is False
    assert read_message_first_in_list(None) is False
    assert read_message_first_in_list({"speech_content": {}}) is False
    assert read_message_first_in_list({"speech_content": {"read_message_first": "yes"}}) is False
    assert read_message_first_in_list(ON) is True


def test_off_row_is_unchanged():
    assert row_lead("Ana", "", "hola") == "Ana: hola"
    assert row_lead("Ana", "Luis", "hola") == "Ana, Luis: hola"
    assert row_lead("Ana", "", "hola", False, False) == "Ana: hola"


def test_message_first_row():
    assert row_lead("Ana", "", "hola", False, True) == "hola, Ana"


def test_message_first_keeps_the_reply_header_together():
    assert row_lead("Ana", "respondiendo a Luis", "hola", False, True) == (
        "hola, Ana, respondiendo a Luis")


def test_message_first_hidden_sender_and_empty_parts():
    assert row_lead("Ana", "", "hola", True, True) == "hola"
    assert row_lead("Ana", "r Luis", "hola", True, True) == "hola, r Luis"
    assert row_lead("Ana", "r Luis", "", True, True) == "r Luis"
    assert row_lead("Ana", "r Luis", "hola", True, False) == "r Luis: hola"
    assert row_lead("", "", "hola", False, True) == "hola"
    assert row_lead("Ana", "", "", False, True) == "Ana"


def test_row_suffix_keeps_time_and_position():
    lead = row_lead("Milo", "", "texto", False, True)
    assert f"{lead} , 12:11 , 15 de 15".replace(" ,", ",") == "texto, Milo, 12:11, 15 de 15"


def test_announcements_stay_original_even_with_the_option_on(monkeypatch):
    import core.notification_manager as nm
    assert not hasattr(nm, "spoken_incoming_message")
    assert not hasattr(nm, "read_message_first")
    monkeypatch.setattr(nm, "format_foreground_sender", lambda *a: "Ana")
    win = types.SimpleNamespace(settings=ON)
    assert nm.format_foreground_message({}, win, None, "hola") == "Ana: hola"
    spoken = []
    win2 = types.SimpleNamespace(settings={"speech_content": {
        "read_message_first": True, "speak_other_conv_messages": True}},
        output=lambda t: spoken.append(t))
    i18n = types.SimpleNamespace(t=lambda k: "Nuevo mensaje de {name}")
    monkeypatch.setattr(nm.wx, "CallAfter", lambda f, *a: f(*a), raising=False)
    nm.announce_background_message(win2, i18n, "Ana", "hola")
    assert spoken == ["Nuevo mensaje de Ana: hola"]


def test_default_keys_present():
    d = json.loads((ROOT / "client/data/settings_default.json").read_text(encoding="utf-8"))
    assert d["speech_content"]["read_message_first"] is False
