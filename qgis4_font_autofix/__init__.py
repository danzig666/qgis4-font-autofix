# -*- coding: utf-8 -*-


def classFactory(iface):
    from .plugin import Qgis4FontAutofix
    return Qgis4FontAutofix(iface)
