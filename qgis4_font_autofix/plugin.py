# -*- coding: utf-8 -*-
"""
Projekt betöltésekor automatikusan kijavítja a QGIS 3-ból örökölt
betűvastagság-hibákat (félkövér/dőlt feliratok), és szól, mit javított.
A felület szövegei a QGIS nyelvét követik (magyar / angol), lásd i18n.py.

Működés:
  1. Egy QgsCustomProjectOpenHandler még a betöltés ELŐTT megnézi a fájlt
     (Projekt > Megnyitás, Legutóbbi projektek, drag & drop, parancssor).
  2. Ha van javítanivaló, a projekt mappájába ír egy ideiglenes, javított
     másolatot, azt tölti be (így a relatív útvonalak jók maradnak), törli,
     majd a projekt fájlnevét visszaállítja az eredetire.
  3. Az eredeti fájl a lemezen érintetlen marad; a projekt "módosított"
     állapotú lesz, mentéskor kerül a javítás a fájlba.
  Tartalék: ha a projekt más úton töltődött be (pl. egy másik plugin
  QgsProject.read()-del), a readProject jelzés után újratölti javítva.
"""

import os
import shutil

from qgis.core import Qgis, QgsMessageLog, QgsProject, QgsSettings
from qgis.gui import QgsCustomProjectOpenHandler
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtGui import QAction
from qgis.PyQt.QtWidgets import QMessageBox, QPushButton

from . import fontfix_core as core
from .i18n import tr

SETTING_AUTO = 'qgis4_font_autofix/auto'


def log(msg, level=Qgis.MessageLevel.Info):
    QgsMessageLog.logMessage(msg, tr('tag'), level)


class _OpenHandler(QgsCustomProjectOpenHandler):
    def __init__(self, plugin):
        super().__init__()
        self.plugin = plugin

    def filters(self):
        return []  # nem adunk új fájltípust a Megnyitás ablakhoz

    def handleProjectOpen(self, path):
        try:
            return self.plugin.open_with_fix(path, from_handler=True)
        except Exception as e:  # soha ne akadályozzuk meg a normál megnyitást
            log(tr('log_error_normal') % e, Qgis.MessageLevel.Critical)
            self.plugin._busy = False
            return False


class Qgis4FontAutofix:
    def __init__(self, iface):
        self.iface = iface
        self.handler = None
        self._busy = False
        self._checked = {}   # path -> mtime, amit már megvizsgáltunk és nem kellett javítani
        self._failed = set()
        self.actions = []

    # ---------------------------------------------------------------- GUI
    def initGui(self):
        self.handler = _OpenHandler(self)
        self.iface.registerCustomProjectOpenHandler(self.handler)
        QgsProject.instance().readProject.connect(self._on_read_project)

        a_auto = QAction(tr('act_auto'), self.iface.mainWindow())
        a_auto.setCheckable(True)
        a_auto.setChecked(self.auto_enabled())
        a_auto.toggled.connect(lambda on: QgsSettings().setValue(SETTING_AUTO, on))
        a_now = QAction(tr('act_now'), self.iface.mainWindow())
        a_now.triggered.connect(self.fix_current_project)
        for a in (a_auto, a_now):
            self.iface.addPluginToMenu(tr('menu'), a)
            self.actions.append(a)

    def unload(self):
        try:
            QgsProject.instance().readProject.disconnect(self._on_read_project)
        except Exception:
            pass
        if self.handler:
            self.iface.unregisterCustomProjectOpenHandler(self.handler)
            self.handler = None
        for a in self.actions:
            self.iface.removePluginMenu(tr('menu'), a)
        self.actions = []

    @staticmethod
    def auto_enabled():
        return QgsSettings().value(SETTING_AUTO, True, type=bool)

    # ---------------------------------------------------------------- core
    def open_with_fix(self, path, from_handler=False, manual=False):
        """True, ha a projektet (javítva) mi töltöttük be."""
        if self._busy or not path:
            return False
        if not manual and not self.auto_enabled():
            return False
        if not path.lower().endswith(('.qgs', '.qgz')) or not os.path.isfile(path):
            return False

        stats, data, version = core.fix_project_file(path)
        if not stats:
            self._checked[path] = self._mtime(path)
            if manual:
                self.iface.messageBar().pushMessage(
                    tr('tag'), tr('nothing'), Qgis.MessageLevel.Info, 5)
            return False

        folder, base = os.path.split(path)
        stem, ext = os.path.splitext(base)
        tmp = os.path.join(folder, '%s.fontfix_tmp_%d%s' % (stem, os.getpid(), ext))
        tmp_files = [tmp]
        try:
            with open(tmp, 'wb') as f:
                f.write(data)
        except OSError as e:
            log(tr('log_not_writable') % (folder, e), Qgis.MessageLevel.Warning)
            self._failed.add(path)
            self._notify_failed(e)
            return False
        try:
            # .qgs mellett a kiegészítő adatok (.qgd) és a projektbe csatolt
            # fájlok (_attachments.zip) külön fájlban vannak
            for suffix in ('.qgd', '_attachments.zip'):
                extra = os.path.join(folder, stem + suffix)
                if ext.lower() == '.qgs' and os.path.isfile(extra):
                    tmp_files.append(os.path.splitext(tmp)[0] + suffix)
                    shutil.copy2(extra, tmp_files[-1])

            self._busy = True
            prj = QgsProject.instance()
            ok = prj.read(tmp)
        finally:
            self._busy = False
            for p in tmp_files:
                if os.path.exists(p):
                    try:
                        os.remove(p)
                    except OSError:
                        QTimer.singleShot(3000, lambda p=p: os.path.exists(p) and os.remove(p))

        if not ok:
            log(tr('log_load_failed') % prj.error(), Qgis.MessageLevel.Critical)
            self._failed.add(path)
            return False

        prj.setFileName(path)
        prj.setDirty(True)
        summary, lines = core.describe(stats)
        log('%s (QGIS %s): %s\n  %s' % (path, version or '?', summary, '\n  '.join(lines)),
            Qgis.MessageLevel.Success)
        # a QGIS a megnyitás végén még frissít, ezért kicsit később szólunk
        QTimer.singleShot(0, lambda: self._notify_fixed(path, version, summary, lines))
        return True

    def _on_read_project(self, _doc):
        """Tartalék: más úton (nem a megnyitás-kezelőn át) betöltött projekt."""
        if self._busy or not self.auto_enabled():
            return
        path = QgsProject.instance().fileName()
        if not path or path in self._failed:
            return
        if self._checked.get(path) == self._mtime(path):
            return  # a kezelő már megnézte, nem volt javítanivaló
        QTimer.singleShot(0, lambda: self._deferred_fix(path))

    def _deferred_fix(self, path):
        if QgsProject.instance().fileName() != path or QgsProject.instance().isDirty():
            return
        try:
            self.open_with_fix(path)
        except Exception as e:
            self._busy = False
            self._failed.add(path)
            log(tr('log_error') % e, Qgis.MessageLevel.Critical)

    def fix_current_project(self):
        prj = QgsProject.instance()
        path = prj.fileName()
        if not path:
            self.iface.messageBar().pushMessage(tr('tag'), tr('no_project'),
                                                Qgis.MessageLevel.Warning, 5)
            return
        if prj.isDirty():
            r = QMessageBox.question(self.iface.mainWindow(), tr('tag'), tr('dirty_q'))
            if r != QMessageBox.StandardButton.Yes:
                return
        self._failed.discard(path)
        self.open_with_fix(path, manual=True)

    # ---------------------------------------------------------------- üzenetek
    def _notify_fixed(self, path, version, summary, lines):
        QgsProject.instance().setDirty(True)
        bar = self.iface.messageBar()
        w = bar.createMessage(tr('tag'), tr('fixed') % summary)
        btn = QPushButton(tr('details'))
        detail = tr('detail_body') % (path, version or '?', '\n'.join(lines))
        btn.clicked.connect(lambda: QMessageBox.information(self.iface.mainWindow(), tr('tag'), detail))
        w.layout().addWidget(btn)
        bar.pushWidget(w, Qgis.MessageLevel.Success, 0)

    def _notify_failed(self, err):
        self.iface.messageBar().pushMessage(
            tr('tag'), tr('not_writable') % err, Qgis.MessageLevel.Warning, 15)

    @staticmethod
    def _mtime(path):
        try:
            return os.path.getmtime(path)
        except OSError:
            return None
