# -*- coding: utf-8 -*-
from .plugin_switchboard import PluginSwitchboard

def classFactory(iface):
    return PluginSwitchboard(iface)
