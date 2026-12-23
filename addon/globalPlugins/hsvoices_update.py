# HS Voices for NVDA — update check (daily + manual) and user dictionary.
# Copyright (C) 2026 Jardel, Pablo Henrique Silva and Ana.
# GPL-3.0-or-later, same as the rest of this add-on.
import json
import os
import tempfile
import threading
import time
import urllib.request
import webbrowser

import addonHandler
import config
import globalPluginHandler
import globalVars
import gui
import wx
from logHandler import log

addonHandler.initTranslation()

REPO = "stefanmaster304-max/hs-voices-nvda"
CHECK_INTERVAL = 24 * 60 * 60  # once a day


def _current_version():
    for addon in addonHandler.getRunningAddons():
        if addon.name == "hsvoices":
            return addon.version
    return "0"


def _version_tuple(v):
    parts = []
    for piece in str(v).lstrip("v").split("."):
        digits = "".join(ch for ch in piece if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


# --- User dictionary -------------------------------------------------------
# Same rule as the Android app: no shipped default dictionary; the
# dictionary is the user's. It lives in the NVDA user config folder,
# outside the add-on, so installing/updating the add-on never touches it.

def _dictionary_path():
    return os.path.join(
        globalVars.appArgs.configPath, "hsvoices", "meu-dicionario.hs")


def _load_entries(path=None):
    entries = {}
    try:
        with open(path or _dictionary_path(), encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith(";") or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                word, pron = line.split("=", 1)
                if word.strip() and pron.strip():
                    entries[word.strip()] = pron.strip()
    except FileNotFoundError:
        pass
    except Exception:
        log.warning("HS Voices: could not read dictionary", exc_info=True)
    return entries


def _save_entries(entries):
    path = _dictionary_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for word in sorted(entries, key=str.lower):
            f.write("%s=%s\n" % (word, entries[word]))


class _EntryDialog(wx.Dialog):
    """Add/edit one entry: word and how it should be read."""

    def __init__(self, parent, word="", pron=""):
        title = "Editar entrada" if word else "Adicionar entrada"
        super().__init__(parent, title=title)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(wx.StaticText(self, label="&Palavra ou símbolo:"),
                  flag=wx.ALL, border=8)
        self.wordCtrl = wx.TextCtrl(self, value=word)
        sizer.Add(self.wordCtrl, flag=wx.EXPAND | wx.LEFT | wx.RIGHT, border=8)
        sizer.Add(wx.StaticText(self, label="&Como deve ser lido:"),
                  flag=wx.ALL, border=8)
        self.pronCtrl = wx.TextCtrl(self, value=pron)
        sizer.Add(self.pronCtrl, flag=wx.EXPAND | wx.LEFT | wx.RIGHT, border=8)
        buttons = self.CreateButtonSizer(wx.OK | wx.CANCEL)
        sizer.Add(buttons, flag=wx.ALL | wx.ALIGN_RIGHT, border=8)
        self.SetSizerAndFit(sizer)
        self.wordCtrl.SetFocus()

    def values(self):
        return self.wordCtrl.GetValue().strip(), self.pronCtrl.GetValue().strip()


class _DictionaryDialog(wx.Dialog):
    """Meu dicionário: add, edit, remove, import and export .hs entries."""

    def __init__(self, parent):
        super().__init__(parent, title="HS Voices — Meu dicionário")
        self.entries = _load_entries()
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(wx.StaticText(
            self,
            label="Entradas do seu dicionário (palavra = como é lida):"),
            flag=wx.ALL, border=8)
        self.listBox = wx.ListBox(self, size=(420, 240))
        sizer.Add(self.listBox, flag=wx.EXPAND | wx.LEFT | wx.RIGHT, border=8)
        row = wx.BoxSizer(wx.HORIZONTAL)
        for label, handler in (
                ("&Adicionar", self._on_add),
                ("&Editar", self._on_edit),
                ("&Remover", self._on_remove),
                ("&Importar", self._on_import),
                ("E&xportar", self._on_export)):
            button = wx.Button(self, label=label)
            button.Bind(wx.EVT_BUTTON, handler)
            row.Add(button, flag=wx.ALL, border=4)
        sizer.Add(row, flag=wx.ALIGN_CENTER)
        close = wx.Button(self, wx.ID_CLOSE, "&Fechar")
        close.Bind(wx.EVT_BUTTON, lambda evt: self.EndModal(wx.ID_CLOSE))
        sizer.Add(close, flag=wx.ALL | wx.ALIGN_RIGHT, border=8)
        self.SetSizerAndFit(sizer)
        self._refresh()
        self.listBox.SetFocus()

    def _refresh(self, select_word=None):
        self.words = sorted(self.entries, key=str.lower)
        self.listBox.Set(
            ["%s = %s" % (w, self.entries[w]) for w in self.words])
        if self.words:
            index = 0
            if select_word in self.words:
                index = self.words.index(select_word)
            self.listBox.SetSelection(index)

    def _selected_word(self):
        index = self.listBox.GetSelection()
        if index == wx.NOT_FOUND or index >= len(self.words):
            return None
        return self.words[index]

    def _on_add(self, evt):
        with _EntryDialog(self) as dialog:
            if dialog.ShowModal() != wx.ID_OK:
                return
            word, pron = dialog.values()
        if not word or not pron:
            gui.messageBox("Preencha a palavra e como ela deve ser lida.",
                           "HS Voices", wx.OK | wx.ICON_WARNING)
            return
        self.entries[word] = pron
        _save_entries(self.entries)
        self._refresh(word)

    def _on_edit(self, evt):
        word = self._selected_word()
        if word is None:
            return
        with _EntryDialog(self, word, self.entries[word]) as dialog:
            if dialog.ShowModal() != wx.ID_OK:
                return
            new_word, pron = dialog.values()
        if not new_word or not pron:
            gui.messageBox("Preencha a palavra e como ela deve ser lida.",
                           "HS Voices", wx.OK | wx.ICON_WARNING)
            return
        del self.entries[word]
        self.entries[new_word] = pron
        _save_entries(self.entries)
        self._refresh(new_word)

    def _on_remove(self, evt):
        word = self._selected_word()
        if word is None:
            return
        if gui.messageBox(
                "Remover a entrada \"%s\" do seu dicionário?" % word,
                "HS Voices", wx.YES | wx.NO | wx.ICON_QUESTION) != wx.YES:
            return
        del self.entries[word]
        _save_entries(self.entries)
        self._refresh()

    def _on_import(self, evt):
        with wx.FileDialog(
                self, "Importar dicionário HS",
                wildcard="Dicionário HS (*.hs)|*.hs|Todos os arquivos (*.*)|*.*",
                style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as dialog:
            if dialog.ShowModal() != wx.ID_OK:
                return
            imported = _load_entries(dialog.GetPath())
        # Merge preserving the user's own entries: existing words win.
        added = 0
        for word, pron in imported.items():
            if word not in self.entries:
                self.entries[word] = pron
                added += 1
        _save_entries(self.entries)
        self._refresh()
        gui.messageBox(
            "Importação concluída: %d entradas novas adicionadas. "
            "As suas entradas existentes foram mantidas." % added,
            "HS Voices", wx.OK | wx.ICON_INFORMATION)

    def _on_export(self, evt):
        with wx.FileDialog(
                self, "Exportar dicionário HS",
                defaultFile="meu-dicionario.hs",
                wildcard="Dicionário HS (*.hs)|*.hs",
                style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT) as dialog:
            if dialog.ShowModal() != wx.ID_OK:
                return
            path = dialog.GetPath()
        with open(path, "w", encoding="utf-8") as f:
            for word in sorted(self.entries, key=str.lower):
                f.write("%s=%s\n" % (word, self.entries[word]))
        gui.messageBox("Dicionário exportado para %s." % path,
                       "HS Voices", wx.OK | wx.ICON_INFORMATION)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self):
        super().__init__()
        config.conf.spec["hsvoices"] = {"lastUpdateCheck": "integer(default=0)"}
        self._timer = wx.CallLater(15000, self._maybe_check)
        self._menu = None
        self._menuItem = None
        try:
            tools_menu = gui.mainFrame.sysTrayIcon.toolsMenu
            self._menu = wx.Menu()
            dict_item = self._menu.Append(
                wx.ID_ANY, "Meu &dicionário...",
                "Adicionar, editar, remover, importar e exportar entradas")
            update_item = self._menu.Append(
                wx.ID_ANY, "&Verificar atualizações",
                "Procurar uma nova versão do HS Voices agora")
            gui.mainFrame.sysTrayIcon.Bind(
                wx.EVT_MENU, self._on_dictionary, dict_item)
            gui.mainFrame.sysTrayIcon.Bind(
                wx.EVT_MENU, self._on_check_now, update_item)
            self._menuItem = tools_menu.AppendSubMenu(self._menu, "HS Voices")
        except Exception:
            log.warning("HS Voices: could not create menu", exc_info=True)

    def terminate(self):
        if self._timer:
            self._timer.Stop()
        try:
            if self._menuItem is not None:
                gui.mainFrame.sysTrayIcon.toolsMenu.Remove(self._menuItem)
        except Exception:
            pass
        super().terminate()

    def _on_dictionary(self, evt):
        gui.mainFrame.prePopup()
        try:
            with _DictionaryDialog(gui.mainFrame) as dialog:
                dialog.ShowModal()
        finally:
            gui.mainFrame.postPopup()

    def _on_check_now(self, evt):
        threading.Thread(
            target=self._check, kwargs={"manual": True}, daemon=True).start()

    def _maybe_check(self):
        try:
            last = config.conf.get("hsvoices", {}).get("lastUpdateCheck", 0)
        except Exception:
            last = 0
        if time.time() - last < CHECK_INTERVAL:
            return
        threading.Thread(target=self._check, daemon=True).start()

    def _check(self, manual=False):
        try:
            try:
                config.conf["hsvoices"]["lastUpdateCheck"] = int(time.time())
            except Exception:
                pass
            req = urllib.request.Request(
                "https://api.github.com/repos/%s/releases/latest" % REPO,
                headers={"Accept": "application/vnd.github+json",
                         "User-Agent": "HSVoices-NVDA"},
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                release = json.loads(resp.read().decode("utf-8"))
            latest = release.get("tag_name", "")
            if _version_tuple(latest) <= _version_tuple(_current_version()):
                if manual:
                    wx.CallAfter(
                        gui.messageBox,
                        "Você já está na versão mais recente do HS Voices (%s)."
                        % _current_version(),
                        "HS Voices", wx.OK | wx.ICON_INFORMATION)
                return
            asset = None
            for a in release.get("assets", []):
                if a.get("name", "").endswith(".nvda-addon"):
                    asset = a
                    break
            if not asset:
                if manual:
                    wx.CallAfter(
                        gui.messageBox,
                        "Há uma nova versão (%s), mas o arquivo ainda não "
                        "está disponível para baixar." % latest,
                        "HS Voices", wx.OK | wx.ICON_INFORMATION)
                return
            wx.CallAfter(self._offer, latest, asset["browser_download_url"])
        except Exception:
            log.debugWarning("HS Voices: update check failed", exc_info=True)
            if manual:
                wx.CallAfter(
                    gui.messageBox,
                    "Não foi possível verificar atualizações. "
                    "Confira a sua conexão com a internet.",
                    "HS Voices", wx.OK | wx.ICON_ERROR)

    def _offer(self, version, url):
        msg = (
            "Uma nova versão do HS Voices está disponível: %s.\n"
            "Quer baixar e instalar agora?" % version
        )
        if gui.messageBox(msg, "HS Voices", wx.YES | wx.NO | wx.ICON_INFORMATION) != wx.YES:
            return
        threading.Thread(target=self._download, args=(url,), daemon=True).start()

    def _download(self, url):
        try:
            path = os.path.join(tempfile.gettempdir(), os.path.basename(url))
            req = urllib.request.Request(url, headers={"User-Agent": "HSVoices-NVDA"})
            with urllib.request.urlopen(req, timeout=120) as resp, open(path, "wb") as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
            # Opening a .nvda-addon file starts NVDA's own install prompt.
            os.startfile(path)
        except Exception:
            log.error("HS Voices: update download failed", exc_info=True)
            wx.CallAfter(
                gui.messageBox,
                "Não foi possível baixar a atualização. Abrindo a página de downloads.",
                "HS Voices", wx.OK | wx.ICON_ERROR)
            webbrowser.open("https://github.com/%s/releases/latest" % REPO)
