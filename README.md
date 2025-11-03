# Plugin Switchboard

A tiny QGIS plugin that adds a dockable panel listing all installed **Python** plugins with checkboxes to enable/disable them.

- **Immediate effect**: loads/unloads plugins as you toggle.
- **Persists**: saves your choice to QGIS settings so it sticks after restart.
- **Filter**: type to filter by name or key.
- **Safety**: you can't unload this plugin from itself.

> Tested against QGIS 3.34+ and written to be compatible with QGIS 4 (PyQt via `qgis.PyQt` and `qgis.utils` helpers).

## Install (manual)

1. Unzip `PluginSwitchboard.zip`.
2. Copy the `PluginSwitchboard/` folder to your QGIS profile's Python plugins directory:
   - **Linux:** `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/`
   - **Windows:** `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\`
   - **macOS:** `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/`
3. Start QGIS (or restart), then enable **Plugin Switchboard** in *Plugins ▶ Manage and Install Plugins...*.
4. Open it from *Plugins ▶ Plugin Switchboard* or the toolbar button.

## Notes

- Only Python plugins are listed (core C++ plugins aren't managed here).
- Unloading some core Python plugins (e.g., Processing) may affect other tools—toggle with care.
- The plugin list and versions are read from each plugin's `metadata.txt` in your plugin paths.
