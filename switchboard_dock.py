# -*- coding: utf-8 -*-
import os
import traceback
from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtWidgets import (QWidget, QDockWidget, QVBoxLayout, QHBoxLayout,
                                 QLineEdit, QLabel, QListWidget, QListWidgetItem,
                                 QPushButton, QMessageBox)
from qgis.PyQt.QtGui import QFont
from qgis.core import QgsSettings
import qgis.utils as qgutils
from qgis.gui import QgsDockWidget

def _read_metadata_field(plugin_key, field):
    # Try to read metadata.txt from known plugin paths
    for base in getattr(qgutils, "plugin_paths", []):
        path = os.path.join(base, plugin_key, "metadata.txt")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith("#") or "=" not in line:
                            continue
                        k, v = line.split("=", 1)
                        if k.strip().lower() == field.lower():
                            return v.strip()
            except Exception:
                pass
    return ""

class PluginSwitchboardDock(QgsDockWidget):
    def __init__(self, iface, plugin_id="PluginSwitchboard", parent=None):
        super().__init__("Plugin Switchboard", parent or iface.mainWindow())
        self.setObjectName("PluginSwitchboardDock")
        self.iface = iface
        self.plugin_id = plugin_id  # used to avoid letting the user unload this plugin
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)

        cw = QWidget(self)
        self.setWidget(cw)
        v = QVBoxLayout(cw)
        v.setContentsMargins(8,8,8,8)
        v.setSpacing(6)

        # Filter row
        fr = QHBoxLayout()
        fr.addWidget(QLabel("Filter:"))
        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("type to filter by name or key…")
        self.filter_edit.textChanged.connect(self.applyFilter)
        fr.addWidget(self.filter_edit)

        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.refreshPlugins)
        fr.addWidget(self.refresh_btn)

        v.addLayout(fr)

        # List
        self.listw = QListWidget()
        self.listw.setSelectionMode(QListWidget.NoSelection)
        self.listw.itemChanged.connect(self._onItemChanged)
        v.addWidget(self.listw, 1)

        # Footer
        foot = QHBoxLayout()
        self.count_lbl = QLabel()
        foot.addWidget(self.count_lbl)
        foot.addStretch()
        self.check_all_btn = QPushButton("Check all")
        self.check_all_btn.clicked.connect(lambda: self._massToggle(True))
        self.uncheck_all_btn = QPushButton("Uncheck all")
        self.uncheck_all_btn.clicked.connect(lambda: self._massToggle(False))
        foot.addWidget(self.check_all_btn)
        foot.addWidget(self.uncheck_all_btn)
        v.addLayout(foot)

        self.refreshPlugins()

    def refreshPlugins(self):
        self.listw.blockSignals(True)
        self.listw.clear()
        try:
            available = set()
            try:
                available = set(qgutils.available_plugins)
            except Exception:
                # available_plugins may be a function in some versions
                try:
                    available = set(qgutils.availablePlugins())
                except Exception:
                    available = set()

            loaded = set(qgutils.plugins.keys())

            # # Build sorted list of (display_name, key)
            # rows = []
            # for key in sorted(available):
            #     disp = _read_metadata_field(key, "name") or key
            #     ver = _read_metadata_field(key, "version")
            #     if ver:
            #         disp = f"{disp}  (v{ver})"
            #     rows.append((disp, key))

            # Build list of (display, key, sort_name) and sort by name (case-insensitive)
            rows = []
            for key in available:
                name = _read_metadata_field(key, "name") or key
                ver = _read_metadata_field(key, "version")
                disp = f"{name}  (v{ver})" if ver else name
                rows.append((disp, key, name))

            rows.sort(key=lambda r: r[2].casefold())  # sort by name

            # for disp, key in rows:
            for disp, key, _ in rows:
                item = QListWidgetItem(disp)
                item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
                item.setData(Qt.UserRole, key)
                if key == self.plugin_id:
                    # Don't let the user unload this plugin
                    item.setFlags(Qt.ItemIsEnabled)  # not checkable
                    item.setToolTip("This plugin provides the switchboard itself and cannot be unloaded from here.")
                    item.setForeground(Qt.gray)
                else:
                    item.setCheckState(Qt.Checked if key in loaded else Qt.Unchecked)
                    item.setToolTip(f"Key: {key}\nLoaded: {'yes' if key in loaded else 'no'}")
                self.listw.addItem(item)

            self._updateCountLabel()
            self.applyFilter(self.filter_edit.text())
        finally:
            self.listw.blockSignals(False)

    def applyFilter(self, text):
        text = (text or "").lower().strip()
        for i in range(self.listw.count()):
            it = self.listw.item(i)
            key = (it.data(Qt.UserRole) or "").lower()
            name = (it.text() or "").lower()
            hidden = bool(text) and (text not in key and text not in name)
            self.listw.setRowHidden(i, hidden)

    def _updateCountLabel(self):
        total = self.listw.count()
        loaded = 0
        for i in range(total):
            it = self.listw.item(i)
            if it.flags() & Qt.ItemIsUserCheckable and it.checkState() == Qt.Checked:
                loaded += 1
        self.count_lbl.setText(f"Loaded {loaded} of {total} plugins")

    def _massToggle(self, state):
        # Toggle all visible items to state
        self.listw.blockSignals(True)
        try:
            for i in range(self.listw.count()):
                if self.listw.isRowHidden(i):
                    continue
                it = self.listw.item(i)
                if not (it.flags() & Qt.ItemIsUserCheckable):
                    continue
                it.setCheckState(Qt.Checked if state else Qt.Unchecked)
                self._applyItemChange(it, apply_persist=True)
        finally:
            self.listw.blockSignals(False)
            self._updateCountLabel()

    def _onItemChanged(self, item):
        if not (item.flags() & Qt.ItemIsUserCheckable):
            return
        self._applyItemChange(item, apply_persist=True)
        self._updateCountLabel()

    def _applyItemChange(self, item, apply_persist=True):
        key = item.data(Qt.UserRole)
        want_loaded = (item.checkState() == Qt.Checked)

        if key == self.plugin_id:
            QMessageBox.information(self, "Not allowed",
                                    "You can't unload the Plugin Switchboard from itself.")
            # revert
            item.setCheckState(Qt.Checked)
            return

        settings = QgsSettings()
        # Persist setting for next startup
        try:
            settings.setValue(f"PythonPlugins/{key}", True if want_loaded else False)
        except Exception:
            pass

        # Apply immediately
        ok = True
        err = None
        try:
            if want_loaded:
                if key not in qgutils.plugins:
                    # Some versions require loadPlugin + startPlugin
                    if hasattr(qgutils, "loadPlugin"):
                        qgutils.loadPlugin(key)
                    if hasattr(qgutils, "startPlugin"):
                        qgutils.startPlugin(key)
            else:
                if key in qgutils.plugins and hasattr(qgutils, "unloadPlugin"):
                    qgutils.unloadPlugin(key)
        except Exception as e:
            ok = False
            err = str(e) or e.__class__.__name__

        if not ok:
            QMessageBox.warning(self, "Toggle failed",
                                f"Could not {'load' if want_loaded else 'unload'} plugin '{key}'.\n\n{err}")
            # revert visual state to actual loaded state
            item.setCheckState(Qt.Checked if key in qgutils.plugins else Qt.Unchecked)
        else:
            # Update tooltip
            item.setToolTip(f"Key: {key}\nLoaded: {'yes' if key in qgutils.plugins else 'no'}")
