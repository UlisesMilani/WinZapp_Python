"""Help > Important information and the pointer in the first-run notice.

Nothing here opens a window: the notice sentence is pure, the catalogs are
read as data, and the wiring is checked in the source of the menu.
"""

import pathlib

from tests.locales import load_strings, registered_locale_codes
from ui.dialogs import important_info

_CLIENT = pathlib.Path(__file__).resolve().parents[1] / "client"
_KEYS = ("menu_important_info", "important_info_title", "important_info_body",
         "terms_more_info_menu", "terms_more_info_link")


class _I18n:
    def __init__(self, strings):
        self.strings = strings

    def t(self, key):
        return self.strings[key]


def test_every_locale_carries_the_five_strings():
    for code in registered_locale_codes():
        strings = load_strings(code)
        for key in _KEYS:
            assert strings.get(key, "").strip(), (code, key)
        assert "{url}" in strings["terms_more_info_link"], code
        assert strings["important_info_body"].count("\n") >= 15, code


def test_notice_points_to_the_menu_and_only_adds_the_page_when_it_is_known():
    i18n = _I18n(load_strings("en-US"))
    without = important_info.terms_notice_extra(i18n, url="")
    assert without == i18n.t("terms_more_info_menu")
    with_page = important_info.terms_notice_extra(i18n, url="https://example.test/p")
    assert with_page.startswith(without)
    assert with_page.endswith("https://example.test/p")


def test_the_page_address_is_the_published_winzapp_page():
    assert important_info.INFO_PAGE_URL == "https://blind-center.com.br/projects/winzapp"


def test_help_menu_wires_the_section():
    source = (_CLIENT / "main_window" / "window_chrome.py").read_text(encoding="utf-8")
    assert "self._ID_IMPORTANT_INFO, self.i18n.t(\"menu_important_info\")" in source
    assert "id=self._ID_IMPORTANT_INFO" in source
    assert "FindItemById(self._ID_IMPORTANT_INFO)" in source
