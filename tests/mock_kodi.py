# -*- coding: utf-8 -*-
"""Lightweight mock Kodi modules (xbmc, xbmcaddon, xbmcgui, xbmcplugin, xbmcvfs) for unit tests."""

import os
import shutil
import sys
import types


def install_mock_kodi():
    """Register stub Kodi modules into sys.modules."""
    xbmc = types.ModuleType("xbmc")
    xbmc.PLAYLIST_VIDEO = 1
    xbmc.LOGINFO = 1
    xbmc.executeJSONRPC = lambda payload: "{}"
    xbmc.getInfoLabel = lambda label: "21.1 (21.1.0)" if "BuildVersion" in label else ""
    xbmc.getCondVisibility = lambda cond: False
    xbmc.executebuiltin = lambda cmd: None
    xbmc.translatePath = lambda p: p

    class _Player:
        def __init__(self, *args, **kwargs):
            pass

        def play(self, *args, **kwargs):
            pass

        def isPlayingVideo(self):
            return False

        def pause(self):
            pass

        def seekTime(self, t):
            pass

        def getTime(self):
            return 0.0

        def getTotalTime(self):
            return 0.0

    class _Monitor:
        def abortRequested(self):
            return True

        def waitForAbort(self, timeout=0):
            return True

    class _PlayList:
        def __init__(self, kind=1):
            self.items = []

        def clear(self):
            self.items.clear()

        def add(self, url, listitem=None):
            self.items.append((url, listitem))

        def size(self):
            return len(self.items)

    xbmc.Player = _Player
    xbmc.Monitor = _Monitor
    xbmc.PlayList = _PlayList

    xbmcaddon = types.ModuleType("xbmcaddon")

    class _Addon:
        def __init__(self, *args, **kwargs):
            self._settings = {}

        def getSetting(self, key):
            return self._settings.get(key, "")

        def setSetting(self, key, val):
            self._settings[key] = str(val)

        def openSettings(self):
            pass

        def getAddonInfo(self, key):
            return ""

    xbmcaddon.Addon = _Addon

    xbmcgui = types.ModuleType("xbmcgui")
    xbmcgui.NOTIFICATION_INFO = "info"

    class _Dialog:
        def ok(self, *args, **kwargs):
            return True

        def yesno(self, *args, **kwargs):
            return False

        def yesnocustom(self, *args, **kwargs):
            return 0

        def select(self, *args, **kwargs):
            return -1

        def input(self, *args, **kwargs):
            return ""

        def notification(self, *args, **kwargs):
            pass

        def textviewer(self, *args, **kwargs):
            pass

        def browse(self, *args, **kwargs):
            return ""

        def multiselect(self, *args, **kwargs):
            return []

    class _DialogProgress:
        def create(self, *args, **kwargs):
            pass

        def update(self, *args, **kwargs):
            pass

        def iscanceled(self):
            return False

        def close(self):
            pass

    class _InfoTagVideo:
        def setTitle(self, v):
            pass

        def setPlot(self, v):
            pass

        def setDuration(self, v):
            pass

        def setYear(self, v):
            pass

        def setMediaType(self, v):
            pass

    class _ListItem:
        def __init__(self, label="", label2="", offscreen=False):
            self.label = label
            self.label2 = label2
            self.props = {}
            self.art = {}

        def setProperty(self, k, v):
            self.props[k] = v

        def setArt(self, d):
            self.art.update(d)

        def getVideoInfoTag(self):
            return _InfoTagVideo()

        def setInfo(self, kind, info):
            pass

        def addContextMenuItems(self, items):
            pass

        def setPath(self, p):
            self.path = p

    class _WindowXMLDialog:
        def __init__(self, *args, **kwargs):
            pass

        def doModal(self):
            self.onInit()

        def onInit(self):
            pass

        def close(self):
            pass

        def getControl(self, cid):
            return types.SimpleNamespace(setLabel=lambda *a: None, setText=lambda *a: None, setImage=lambda *a: None)

    xbmcgui.Dialog = _Dialog
    xbmcgui.DialogProgress = _DialogProgress
    xbmcgui.ListItem = _ListItem
    xbmcgui.WindowXMLDialog = _WindowXMLDialog

    xbmcplugin = types.ModuleType("xbmcplugin")
    xbmcplugin.addDirectoryItem = lambda *args, **kwargs: True
    xbmcplugin.endOfDirectory = lambda *args, **kwargs: None
    xbmcplugin.setContent = lambda *args, **kwargs: None
    xbmcplugin.setResolvedUrl = lambda *args, **kwargs: None

    xbmcvfs = types.ModuleType("xbmcvfs")
    xbmcvfs.translatePath = lambda p: p
    xbmcvfs.mkdirs = lambda p: os.makedirs(p, exist_ok=True) or True

    def _copy(src, dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        return True

    def _listdir(p):
        if not os.path.isdir(p):
            return [], []
        dirs, files = [], []
        for entry in os.listdir(p):
            if os.path.isdir(os.path.join(p, entry)):
                dirs.append(entry)
            else:
                files.append(entry)
        return dirs, files

    def _delete(p):
        if os.path.isfile(p):
            os.remove(p)
            return True
        return False

    class _VfsFile:
        def __init__(self, path, mode="r"):
            self._f = open(path, "rb" if "r" in mode else "wb")

        def readBytes(self, n):
            return self._f.read(n)

        def read(self, n=-1):
            return self._f.read(n)

        def close(self):
            self._f.close()

    xbmcvfs.copy = _copy
    xbmcvfs.listdir = _listdir
    xbmcvfs.delete = _delete
    xbmcvfs.exists = os.path.exists
    xbmcvfs.File = _VfsFile

    sys.modules["xbmc"] = xbmc
    sys.modules["xbmcaddon"] = xbmcaddon
    sys.modules["xbmcgui"] = xbmcgui
    sys.modules["xbmcplugin"] = xbmcplugin
    sys.modules["xbmcvfs"] = xbmcvfs
