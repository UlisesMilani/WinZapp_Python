"""The order in which a message-list row reads its five parts: the message, the
sender's name, the reply reference, the time and the delivery status.

Settings > Accessibility > Spoken content > "Reading order...". Only the list
rows follow it; spoken announcements and toasts do not.

The setting is ``speech_content.message_row_order``, a list of the five field
names. When it is missing or malformed the older on/off setting
``speech_content.read_message_first`` decides, so nobody's row changes until
they open the dialog: off is name first (``Name, reply: message, time,
status``), on is message first (``message, Name, reply, time, status``).
"""

MESSAGE = "message"
SENDER = "sender"
REPLY = "reply"
TIME = "time"
STATUS = "status"

FIELDS = (MESSAGE, SENDER, REPLY, TIME, STATUS)
#: What a row reads today with the old option off / on.
NAME_FIRST = (SENDER, REPLY, MESSAGE, TIME, STATUS)
MESSAGE_FIRST = (MESSAGE, SENDER, REPLY, TIME, STATUS)


def valid_order(value) -> bool:
    return (isinstance(value, (list, tuple)) and len(value) == len(FIELDS)
            and all(isinstance(item, str) for item in value)
            and set(value) == set(FIELDS))


def row_order(settings) -> tuple:
    """The order the rows follow: the saved one, else the one the old option
    gives."""
    sc = settings.get("speech_content") if isinstance(settings, dict) else None
    if not isinstance(sc, dict):
        return NAME_FIRST
    saved = sc.get("message_row_order")
    if valid_order(saved):
        return tuple(saved)
    return MESSAGE_FIRST if sc.get("read_message_first") is True else NAME_FIRST


def is_standard(order) -> bool:
    """The two orders the row builder has always produced; they keep their
    exact text (including the space before the time)."""
    return tuple(order) in (NAME_FIRST, MESSAGE_FIRST)


def compose_row(order, message: str, sender: str, reply: str, time: str, status: str) -> str:
    """The row text for *order*. Empty parts are left out. A colon follows the
    name or reply reference only when the message comes right after it; every
    other join is a comma."""
    values = {MESSAGE: message, SENDER: sender, REPLY: reply, TIME: time, STATUS: status}
    text = ""
    previous = None
    for field in order:
        value = values.get(field) or ""
        if not value:
            continue
        if previous is not None:
            text += ": " if field == MESSAGE and previous in (SENDER, REPLY) else ", "
        text += value
        previous = field
    return text
