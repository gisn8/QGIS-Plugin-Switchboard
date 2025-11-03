# -*- coding: utf-8 -*-
from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtWidgets import QAction
from qgis.PyQt.QtGui import QIcon
from qgis.utils import iface
from .switchboard_dock import PluginSwitchboardDock

import os

class PluginSwitchboard:
    def __init__(self, iface_obj):
        self.iface = iface_obj
        self.action = None
        self.dock = None

    def initGui(self):
        icon = QIcon(os.path.join(os.path.dirname(__file__), "icon.png"))
        self.action = QAction(icon, "Plugin Switchboard", self.iface.mainWindow())
        self.action.setCheckable(True)
        self.action.toggled.connect(self.toggleDock)
        self.iface.addPluginToMenu("&Plugin Switchboard", self.action)
        self.iface.addToolBarIcon(self.action)

        # Create the dock (but don't show until toggled)
        self.dock = PluginSwitchboardDock(self.iface, plugin_id="PluginSwitchboard")
        self.dock.visibilityChanged.connect(self._dockVisibilityChanged)

    def toggleDock(self, checked):
        if not self.dock:
            return
        if checked:
            if self.dock.isHidden():
                self.iface.addDockWidget(Qt.LeftDockWidgetArea, self.dock)
            self.dock.show()
            self.dock.raise_()
        else:
            self.dock.hide()

    def _dockVisibilityChanged(self, visible):
        # Keep action state in sync if user closes the dock via [x]
        if self.action:
            self.action.blockSignals(True)
            self.action.setChecked(visible)
            self.action.blockSignals(False)

    def unload(self):
        try:
            if self.dock:
                self.iface.removeDockWidget(self.dock)
                self.dock.deleteLater()
                self.dock = None
        except Exception:
            pass
        if self.action:
            try:
                self.iface.removePluginMenu("&Plugin Switchboard", self.action)
            except Exception:
                pass
            try:
                self.iface.removeToolBarIcon(self.action)
            except Exception:
                pass
            self.action.deleteLater()
            self.action = None
