# qfluentwidgets Migration Debugging Transcript

From the session where 7 PySide6 panels were rewritten to qfluentwidgets Fluent Design, hitting 3 distinct runtime errors.

## Error 1: `ValueError: The object name of 'interface' can't be empty string.`

```
File "ui\main_window.py", line 62, in __init__
  File "qfluentwidgets\window\fluent_window.py", line 303, in addSubInterface
    raise ValueError("The object name of `interface` can't be empty string.")
ValueError: The object name of `interface` can't be empty string.
```

**Root cause:** `FluentWindow.addSubInterface()` requires each interface to have a non-empty `objectName`. Panels were created without calling `setObjectName()`.

**Fix:** Add `self.page.setObjectName("someName")` before calling `addSubInterface()`.

**Detection:** This crashes immediately on startup — no way to miss it. But subagents generating the panels in parallel won't know about this requirement. **Always add `setObjectName()` calls in `main_window.py` around each `addSubInterface()` call.**

## Error 2: `ImportError: cannot import name 'TreeWidgetItem' from 'qfluentwidgets'`

```
File "ui\panel_knowledge.py", line 8, in <module>
    from qfluentwidgets import (
ImportError: cannot import name 'TreeWidgetItem' from 'qfluentwidgets'
```

**Root cause:** The subagent assumed `TreeWidgetItem` is exported by qfluentwidgets because `TreeWidget` is. It is NOT — only `TreeWidget` exists in the exports. `TreeWidgetItem` must be imported from PySide6 directly.

**Fix:**
```python
# WRONG — crashes
from qfluentwidgets import TreeWidget, TreeWidgetItem

# CORRECT
from qfluentwidgets import TreeWidget
from PySide6.QtWidgets import QTreeWidgetItem
```

**Common pattern:** Many qfluentwidgets widgets are styled wrappers around PySide6 classes. The widget class itself is in qfluentwidgets, but its item/data helper classes (TreeWidgetItem, TableWidgetItem, ListWidgetItem) are still in PySide6. **When in doubt, try importing the item class from PySide6.**

## Error 3: `AttributeError: 'QHeaderView' object has no attribute 'Stretch'`

```
File "ui\panel_papers.py", line 204, in load_data
    self.table.horizontalHeader().setSectionResizeMode(1, self.table.horizontalHeader().Stretch)
AttributeError: 'PySide6.QtWidgets.QHeaderView' object has no attribute 'Stretch'
```

**Root cause:** `self.table.horizontalHeader().Stretch` tries to access `Stretch` as an instance attribute — which works in PyQt5 (due to C++ enum forwarding) but NOT in PySide6. PySide6 requires accessing enum values from the class itself.

**Fix:**
```python
# WRONG — works in PyQt5, crashes in PySide6
self.table.horizontalHeader().setSectionResizeMode(1, self.table.horizontalHeader().Stretch)

# CORRECT
from PySide6.QtWidgets import QHeaderView
self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
```

**Rule of thumb for PySide6 enums:** Always import the enum class and reference values as `ClassName.VALUE`. Never chain through an instance to reach an enum value.

## Error 4: `AttributeError: 'ComboBox' object has no attribute 'setEditable'`

```
File "ui\panel_input.py", line 132, in setup_ui
AttributeError: 'ComboBox' object has no attribute 'setEditable'
```

**Root cause:** qfluentwidgets `ComboBox` doesn't support `setEditable()`. The editable variant is a separate class: `EditableComboBox`.

**Fix:**
```python
# WRONG — crashes
self.cmb = ComboBox()
self.cmb.setEditable(True)

# CORRECT
from qfluentwidgets import EditableComboBox
self.cmb = EditableComboBox()  # already editable by default
```

## Error 5: `DatePicker.setSpecialValueText` doesn't exist

```
AttributeError: 'DatePicker' object has no attribute 'setSpecialValueText'
```

**Root cause:** qfluentwidgets `DatePicker` is a composite widget backed by `QPushButton`, not `QDateEdit`. Methods from `QDateEdit` like `setSpecialValueText()` are not available.

**Fix:** Remove the call. If a placeholder/empty-state label is needed, add a separate `CaptionLabel` that shows/hides based on the selected date.

## Error 6: `ComboBox.addItem` positional arg trap — icon vs userData

No visible crash — but `currentData()` always returns `None`, so filtering/lookup silently fails.

```
# User says: "在错题导入那一块，选择不了卷子"
# Root cause: self.cmb_paper.addItem(f"{p['name']}", p['id'])
#           → p['id'] is assigned to `icon` parameter, not `userData`
```

**Root cause:** qfluentwidgets `ComboBoxBase.addItem(self, text, icon=None, userData=None)`. Passing a second positional argument maps to `icon`, NOT `userData`. `currentData()` then returns `None` because no userData was ever set.

**Fix:** Use keyword argument `userData=` explicitly:
```python
# WRONG
self.cmb_paper.addItem(f"{p['name']}", p['id'])

# CORRECT
self.cmb_paper.addItem(f"{p['name']}", userData=p['id'])
```

**Affected files in session:** `panel_input.py`, `panel_browser.py`, `panel_export.py` — every file that used `ComboBox.addItem(text, data)` pattern.

**Scan command:** `grep -Pn '\.addItem\([^,]+,\s+(?!userData)' ui/panel_*.py`

## Error 7: `TableWidget.Item` does not exist

```
File "ui\panel_papers.py", line 333, in load_data
    self.table.setItem(i, 0, TableWidget.Item(p['name']))
AttributeError: type object 'TableWidget' has no attribute 'Item'
```

**Root cause:** qfluentwidgets `TableWidget` does NOT expose an `.Item` class. Only the widget itself is exported — items are standard `QTableWidgetItem` from PySide6. Same pattern as Error 2 (TreeWidgetItem).

**Fix:**
```python
# WRONG
self.table.setItem(i, 0, TableWidget.Item(p['name']))

# CORRECT
from PySide6.QtWidgets import QTableWidgetItem
self.table.setItem(i, 0, QTableWidgetItem(p['name']))
```

**Scan command:** `grep -rn 'TableWidget\.Item\b' ui/panel_*.py`

## Batch Fixing Pattern

After a parallel subagent rewrite of 7 panels, the following systematic fixes were needed:

```bash
# 1. Fix InfoBar positional args (most common bug)
grep -n 'InfoBar\.\(success\|warning\|error\)(' ui/panel_*.py | grep -v 'title='
# Expected output: nothing. Every hit is a bug.

# 2. Fix ComboBox.setEditable
grep -rn 'setEditable' ui/panel_*.py
# Expected output: nothing. Every hit is a bug.

# 3. Fix QHeaderView instance access
grep -rn '\.horizontalHeader()\.' ui/panel_*.py
# Check each hit — if any uses `.Stretch` on the instance, fix to `QHeaderView.Stretch`

# 4. Fix ComboBox.addItem positional arg (icon vs userData)
grep -Pn '\.addItem\([^,]+,\s+(?!userData)' ui/panel_*.py
# Expected output: nothing. Every hit assigns to `icon` instead of `userData`.

# 5. Fix TableWidget.Item
grep -rn 'TableWidget\.Item\b' ui/panel_*.py
# Expected output: nothing.

# 6. Run cross-import check
python -c "
from database.db_operations import get_setting, set_setting, get_db_path, get_all_papers
print('db_operations OK')
"
python -c "
from ui.panel_papers import PapersPanel
from ui.panel_input import InputPanel
from ui.panel_browser import BrowserPanel
from ui.panel_stats import StatsPanel
from ui.panel_export import ExportPanel
from ui.panel_knowledge import KnowledgePanel
from ui.panel_settings import SettingsPanel
print('All panels import OK')
"
```
