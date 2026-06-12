# UI Theming Tips for PySide6 Apps

## Navigation Sidebar Patterns

Two competing patterns — choose based on the user's taste:

### Pattern A: Light sidebar (default, simpler)
- White/gray background with blue accent for selected item
- Works well for professional/corporate tools
- Default palette: background `#ffffff`, selected `#1976D2` (blue)

### Pattern B: Dark sidebar (monochrome/black-white scheme)
- Dark `#1a1a1a` background with subtle borders
- Selected item has left-indicator bar + brighter text
- Unselected items are muted gray (`#b0b0b0`)
- Works well for modern/minimalist tools
- This is the palette the user chose after seeing the blue version

## Monochrome Palette Reference

```css
/* Application root */
QMainWindow { background-color: #f8f9fa; }

/* Navigation */
QWidget#navWidget { background-color: #1a1a1a; }
QLabel#navTitle { color: #ffffff; font-size: 15px; font-weight: 600; }

/* Buttons */
QPushButton { background-color: #333333; color: #ffffff; border-radius: 4px; padding: 8px 24px; }
QPushButton:hover { background-color: #555555; }
QPushButton#btnDanger { background-color: #c0392b; }
QPushButton#btnSuccess { background-color: #27ae60; }
QPushButton#btnSecondary { background-color: #7f8c8d; }

/* Inputs */
QLineEdit, QTextEdit { border: 1px solid #dcdcdc; border-radius: 4px; padding: 8px 10px; background: #ffffff; }
QLineEdit:focus, QTextEdit:focus { border-color: #888888; }

/* Tables */
QTableWidget { border: 1px solid #e8e8e8; alternate-background-color: #fafafa; }
QHeaderView::section { background: #f8f9fa; border-bottom: 2px solid #e0e0e0; font-weight: 600; color: #555555; }

/* Groups */
QGroupBox { border: 1px solid #e8e8e8; border-radius: 6px; margin-top: 16px; padding: 16px; padding-top: 24px; background: #ffffff; }

/* Scrollbars (thin modern look) */
QScrollBar:vertical { background: #f5f5f5; width: 8px; border-radius: 4px; }
QScrollBar::handle:vertical { background: #cccccc; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #aaaaaa; }

/* Checkboxes */
QCheckBox::indicator { width: 18px; height: 18px; border: 2px solid #cccccc; border-radius: 3px; }
QCheckBox::indicator:checked { background-color: #333333; border-color: #333333; }
```

## Moving Inline Styles to QSS

**Detecting leftover inline styles:** After building the QSS file, search the Python code for `setStyleSheet(` calls. Each one is a potential inconsistency.

**Transition checklist:**
1. Add `setObjectName("uniqueName")` to each widget that needs custom styling
2. Move the style rules to `style.qss` using `QPushButton#uniqueName { ... }` syntax
3. Remove the `setStyleSheet("""...""")` call from the Python code
4. Verify by running the app

## Dark Sidebar Spacing

When using a dark sidebar, the navigation items need consistent spacing:
- navTitle: 20px top padding, 16px horizontal, 12px bottom
- Each navButton: 44px height, 20px left padding for text alignment
- Version label at bottom: 12px padding, border-top separator from nav content
- Total nav width: 200px (wider than 180px on light themes to accommodate the indicator bar + padding)
