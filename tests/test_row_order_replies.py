"""A reply row keeps its "replying to" clause where the user's reading order puts
it, for the user's own messages (with or without the hidden own name) and for
messages that arrive quoting one of ours.

The row is exercised against a stub that binds the real _render_message_line(),
as tests/test_hide_own_sender.py does, because ConversationsPanel is a wx.Panel.
"""
import pytest

from ui.conversation_panel.message_rendering import MessageRenderingMixin
from ui.conversation_panel import row_order as ro


class _I18n:
    def t(self, key):
        return {"replying_to": "replying to {name}"}.get(key, f"[{key}]")


class _Stub:
    _render_message_line = MessageRenderingMixin._render_message_line
    _is_message_forwarded = MessageRenderingMixin._is_message_forwarded
    _is_system_event = staticmethod(MessageRenderingMixin._is_system_event)
    _get_context_info = MessageRenderingMixin._get_context_info

    def __init__(self, order=None, hide_own=False, read_first=None):
        speech = {}
        if order is not None:
            speech["message_row_order"] = list(order)
        if read_first is not None:
            speech["read_message_first"] = read_first
        self.main_window = type("MW", (), {
            "settings": {"speech_content": speech,
                         "user_interface": {"hide_own_sender_in_message_list": hide_own}},
            "i18n": _I18n(),
        })()
        self._message_list_mode = "classic"
        self._media_upload_progress = {}
        self._upload_stages_seen = {}
        self.selected_messages = set()

    def _is_separator(self, msg):
        return False

    def _extract_timestamp(self, msg):
        return 0

    def _format_date(self, ts):
        return ""

    def _get_message_content(self, msg):
        return "oi"

    def _sender_label(self, msg):
        return "Eu" if msg["key"]["fromMe"] else "Ana"

    def _map_status(self, msg):
        return ""

    def _get_quoted_sender(self, ctx, msg):
        return "Luis"

    def _get_quoted_preview(self, quoted):
        return ""

    def _reaction_counts(self, msg_id):
        return {}


def _reply(from_me):
    """A reply the way the client stores it: contextInfo under the content field."""
    return {"key": {"id": "M1", "fromMe": from_me}, "messageType": "extendedTextMessage",
            "message": {"extendedTextMessage": {
                "text": "oi",
                "contextInfo": {"stanzaId": "Q1", "participant": "", "quotedMessage": {}}}}}


@pytest.mark.parametrize("from_me", [True, False])
def test_message_first_standard_order_keeps_the_reference_after_the_message(from_me):
    stub = _Stub(order=ro.MESSAGE_FIRST)
    name = "Eu" if from_me else "Ana"
    assert stub._render_message_line(_reply(from_me)) == f"oi, {name}, replying to Luis"


def test_own_row_with_the_name_hidden_and_message_first_reads_the_message_first():
    stub = _Stub(order=ro.MESSAGE_FIRST, hide_own=True)
    assert stub._render_message_line(_reply(True)) == "oi, replying to Luis"
    # someone else's row keeps its name
    assert stub._render_message_line(_reply(False)) == "oi, Ana, replying to Luis"


def test_own_row_with_the_name_hidden_follows_the_old_checkbox_too():
    stub = _Stub(order=None, hide_own=True, read_first=True)
    assert stub._render_message_line(_reply(True)) == "oi, replying to Luis"


def test_name_first_order_with_the_name_hidden_is_unchanged():
    stub = _Stub(order=ro.NAME_FIRST, hide_own=True)
    assert stub._render_message_line(_reply(True)) == "replying to Luis: oi"


@pytest.mark.parametrize("order", [
    (ro.MESSAGE, ro.TIME, ro.STATUS, ro.SENDER, ro.REPLY),
    (ro.TIME, ro.REPLY, ro.MESSAGE, ro.SENDER, ro.STATUS),
    (ro.REPLY, ro.SENDER, ro.MESSAGE, ro.TIME, ro.STATUS),
])
@pytest.mark.parametrize("from_me", [True, False])
def test_a_custom_order_always_carries_the_reference(order, from_me):
    stub = _Stub(order=order)
    row = stub._render_message_line(_reply(from_me))
    assert "replying to Luis" in row
    assert row.index("replying to Luis") > row.index("oi") or order.index(ro.REPLY) < order.index(ro.MESSAGE)


def test_a_custom_order_puts_the_reference_after_the_message_when_asked():
    order = (ro.MESSAGE, ro.REPLY, ro.SENDER, ro.TIME, ro.STATUS)
    for from_me, name in ((True, "Eu"), (False, "Ana")):
        stub = _Stub(order=order)
        assert stub._render_message_line(_reply(from_me)) == f"oi, replying to Luis, {name}"
