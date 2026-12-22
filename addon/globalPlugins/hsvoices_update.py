# HS Voices for NVDA — automatic update check via GitHub releases.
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


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self):
        super().__init__()
        config.conf.spec["hsvoices"] = {"lastUpdateCheck": "integer(default=0)"}
        self._timer = wx.CallLater(15000, self._maybe_check)

    def terminate(self):
        if self._timer:
            self._timer.Stop()
        super().terminate()

    def _maybe_check(self):
        try:
            last = config.conf.get("hsvoices", {}).get("lastUpdateCheck", 0)
        except Exception:
            last = 0
        if time.time() - last < CHECK_INTERVAL:
            return
        threading.Thread(target=self._check, daemon=True).start()

    def _check(self):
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
                return
            asset = None
            for a in release.get("assets", []):
                if a.get("name", "").endswith(".nvda-addon"):
                    asset = a
                    break
            if not asset:
                return
            wx.CallAfter(self._offer, latest, asset["browser_download_url"])
        except Exception:
            log.debugWarning("HS Voices: update check failed", exc_info=True)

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
