"""The sender prefix of a message row, and the setting that drops it for the
user's own messages (Settings > User Interface,
``user_interface.hide_own_sender_in_message_list``, off by default).

Only the lead of the row changes. The self-reference word of "How should I be
referred to?" is still used by reactions, mentions, quoted replies and group
notices, so hiding it here is a separate switch rather than an empty custom
word.
"""
from core.call_log import is_call_log


def hide_own_sender_enabled(settings) -> bool:
    """True only when the setting is explicitly on; a missing or malformed
    settings dict counts as off, like the shipped default."""
    ui = settings.get("user_interface") if isinstance(settings, dict) else None
    if not isinstance(ui, dict):
        return False
    return ui.get("hide_own_sender_in_message_list", False) is True


def should_hide_sender(msg, settings) -> bool:
    """Whether this row leaves out its sender: the setting is on and the message
    is the user's own. A call record keeps its sender, because its sentence
    does not say who called."""
    if not isinstance(msg, dict) or not hide_own_sender_enabled(settings):
        return False
    return bool((msg.get("key") or {}).get("fromMe")) and not is_call_log(msg)


def read_message_first_in_list(settings) -> bool:
    """Settings > Accessibility > Spoken content: in the message list, a row
    reads its message before the contact's name. Off unless explicitly on.
    Only the list rows follow it: spoken announcements and toasts do not."""
    sc = settings.get("speech_content") if isinstance(settings, dict) else None
    return isinstance(sc, dict) and sc.get("read_message_first") is True


def row_lead(sender: str, replying_to: str, body: str, hide_sender: bool = False,
             message_first: bool = False) -> str:
    """Sender, optional "replying to X" clause and body, as a row starts:
    ``Sender, replying to X: body``. Without its sender the row starts with the
    clause, or with the body itself when it is not a reply.

    *message_first* turns it into ``body, Sender, replying to X``: the header
    stays together and moves after the body. A row without a sender is the same
    either way."""
    if hide_sender:
        if message_first:
            # The reply reference follows the body here too: the user chose to
            # read the message first, and an own row has no name to keep apart.
            if not body:
                return replying_to
            return f"{body}, {replying_to}" if replying_to else body
        return f"{replying_to}: {body}" if replying_to else body
    header = f"{sender}, {replying_to}" if replying_to else sender
    if message_first:
        if not body:
            return header
        if not header:
            return body
        return f"{body}, {header}"
    return f"{header}: {body}"
