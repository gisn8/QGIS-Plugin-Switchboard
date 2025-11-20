# -*- coding: utf-8 -*-
from qgis.PyQt.QtCore import Qt, QSize, QTimer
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

        from qgis.PyQt.QtCore import QTimer  # at top of file too

        # Inner definiton intentional
        def _refresh_later():
            # Kick one refresh at end of event loop, then another a moment later
            QTimer.singleShot(0, self.dock.refreshPlugins)
            QTimer.singleShot(600, self.dock.refreshPlugins)

        # Try multiple lifecycle hooks; each may or may not exist depending on version
        try:
            self.iface.initializationCompleted.connect(_refresh_later)
        except Exception:
            pass
        try:
            self.iface.projectRead.connect(lambda _p=None: _refresh_later())
        except Exception:
            pass
        try:
            self.iface.newProjectCreated.connect(lambda _p=None: _refresh_later())
        except Exception:
            pass

        # Also do a delayed pass at first open (covers no-project scenarios)
        QTimer.singleShot(600, self.dock.refreshPlugins)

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
