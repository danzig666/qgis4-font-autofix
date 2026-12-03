# -*- coding: utf-8 -*-
"""Kétnyelvű (angol / magyar) szövegek. A nyelvet a QGIS felület nyelve dönti el,
ugyanúgy, ahogy a QGIS bővítménykezelője is: magyar QGIS-en magyar, minden
más nyelven angol."""

STRINGS = {
    'tag': ('QGIS 3→4 font fix', 'QGIS4 betűjavítás'),
    'menu': ('&QGIS 3 → 4 Font Fix', '&QGIS 3 → 4 betűjavítás'),
    'act_auto': ('Fix fonts automatically when a project is opened',
                 'Automatikus javítás projekt betöltésekor'),
    'act_now': ('Check / fix current project now',
                'Aktuális projekt ellenőrzése / javítása most'),
    'nothing': ('Nothing to fix in this project.', 'Nincs javítanivaló ebben a projektben.'),
    'no_project': ('No saved project is open.', 'Nincs mentett projekt megnyitva.'),
    'dirty_q': ('The project has unsaved changes. The fix reloads the version on disk, '
                'so unsaved changes will be lost.\n\nContinue?',
                'A projektnek mentetlen módosításai vannak. A javítás a lemezen lévő '
                'változatot tölti újra, a mentetlen módosítások elvesznek.\n\nFolytatod?'),
    'fixed': ('Fixed: %s. Save the project to write the fix to the file.',
              'Javítva: %s. Mentsd a projektet, hogy a javítás a fájlba kerüljön.'),
    'details': ('Details', 'Részletek'),
    'detail_body': ('%s\nSaved with QGIS: %s\n\n%s\n\nThe original file on disk is unchanged; '
                    'the fix is written when you save the project.',
                    '%s\nA fájlt mentő QGIS: %s\n\n%s\n\nAz eredeti fájl a lemezen változatlan; '
                    'a javítás mentéskor kerül bele.'),
    'not_writable': ('Font problems could not be fixed automatically (folder is not writable): %s',
                     'A betűtípus-hibák nem javíthatók automatikusan (a mappa nem írható): %s'),
    'log_not_writable': ('Project folder is not writable (%s), fix skipped: %s',
                         'Nem írható a projekt mappája (%s), a javítás kimarad: %s'),
    'log_load_failed': ('Loading the fixed project failed: %s',
                        'A javított projekt betöltése nem sikerült: %s'),
    'log_error_normal': ('Error while fixing, opening normally: %s',
                         'Hiba a javítás közben, normál betöltés: %s'),
    'log_error': ('Error while fixing: %s', 'Hiba a javítás közben: %s'),
    # összefoglaló / részletek
    'sum_weights': ('%d font weight(s) (Qt5 → Qt6 scale)', '%d betűvastagság (Qt5 → Qt6 skála)'),
    'sum_styles': ('%d corrupted font style name(s)', '%d sérült betűstílus-név'),
    'pcs': ('%d ×', '%d db'),
}

WEIGHT_NAMES = {
    100: ('thin', 'vékony'), 200: ('extra light', 'extra vékony'), 300: ('light', 'könnyű'),
    400: ('normal', 'normál'), 500: ('medium', 'közepes'), 600: ('semi-bold', 'félkövér (semi)'),
    700: ('bold', 'félkövér'), 800: ('extra bold', 'extra félkövér'), 900: ('black', 'fekete'),
}

_lang = None


def current_lang():
    """'hu' vagy 'en' a QGIS felület nyelve szerint."""
    global _lang
    if _lang is None:
        try:
            from qgis.core import QgsSettings
            from qgis.PyQt.QtCore import QLocale
            s = QgsSettings()
            if s.value('locale/overrideFlag', False, type=bool):
                loc = s.value('locale/userLocale', '') or ''
            else:
                loc = QLocale.system().name()
        except Exception:
            loc = ''
        _lang = 'hu' if loc.lower().startswith('hu') else 'en'
    return _lang


def set_lang(lang):
    global _lang
    _lang = lang


def tr(key, lang=None):
    en, hu = STRINGS[key]
    return hu if (lang or current_lang()) == 'hu' else en


def weight_name(w, lang=None):
    en, hu = WEIGHT_NAMES.get(w, ('', ''))
    return hu if (lang or current_lang()) == 'hu' else en
