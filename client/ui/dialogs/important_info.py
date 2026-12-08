"""Help > Important information: the risk note, what to do if something fails
and where the news are, read inside WinZapp (no internet needed).

The text is the same as the one on the WinZapp page of the Blind Center site;
it lives in the catalogs as one string (``important_info_body``) so it reads
line by line in a read-only text field, with the headings as their own lines.

Plain wx controls only (imported when the window opens, so the pure helper
below is testable without wx); the text field takes the focus, Esc and Close close.
"""

# Address of the WinZapp page that carries this same text (published on the
# Blind Center site). While it is empty the first-run notice only points to
# Help > Important information (see terms_notice_extra).
INFO_PAGE_URL = "https://blind-center.com.br/projects/winzapp"


def terms_notice_extra(i18n, url=None):
    """The sentence appended to the first-run notice: it points to the page when
    its address is known, and always to the in-program section."""
    url = INFO_PAGE_URL if url is None else url
    parts = [i18n.t("terms_more_info_menu")]
    if url:
        parts.append(i18n.t("terms_more_info_link").format(url=url))
    return "\n\n".join(parts)


def show(parent, i18n):
    """Open the read-only information window."""
    import wx

    dialog = wx.Dialog(
        parent,
        title=i18n.t("important_info_title"),
        size=(640, 520),
        style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
    )
    panel = wx.Panel(dialog)
    sizer = wx.BoxSizer(wx.VERTICAL)
    text = wx.TextCtrl(
        panel,
        value=i18n.t("important_info_body"),
        style=wx.TE_MULTILINE | wx.TE_READONLY,
    )
    sizer.Add(text, 1, wx.EXPAND | wx.ALL, 10)
    close = wx.Button(panel, id=wx.ID_CANCEL, label=i18n.t("close"))
    sizer.Add(close, 0, wx.ALIGN_RIGHT | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
    panel.SetSizer(sizer)
    dialog.SetEscapeId(wx.ID_CANCEL)
    text.SetFocus()
    dialog.ShowModal()
    dialog.Destroy()
