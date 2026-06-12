# Win11 Fluent Design Spec Reference (qfluentwidgets)

From the session where the user provided a detailed Fluent Design implementation spec for the 考公错题管理 desktop app.

## Full Implementation Spec

### Color System (Light Theme)

| Purpose | Color | Notes |
|---------|-------|-------|
| Accent (选中态、主按钮) | `#0067C0` | Win11 standard blue |
| Accent hover | `#0078D4` | |
| Window background | `#F3F3F3` | Mica-translucent |
| Card background | `#FFFFFF` (90% opacity) | Slight acrylic |
| Primary text | `#1A1A1A` | Titles, stems |
| Secondary text | `#605E5C` | Descriptions, placeholders |
| Dividers/borders | `#E5E5E5` | |
| Success (connected) | `#107C10` | Green dot |
| Error | `#C42B1C` | Red dot, delete buttons |
| Card shadow | rgba(0,0,0,0.08), blur 16px, y-offset 2px | |

### Typography

| Level | Font | Size | Weight |
|-------|------|------|--------|
| Chinese UI | Microsoft YaHei UI | — | — |
| Latin/numbers | Segoe UI Variable | — | — |
| Page title H1 | | 24px | SemiBold |
| Card title H2 | | 18px | SemiBold |
| Body | | 14px | Regular |
| Stem text | | 15px | Regular, line-height 1.6 |
| Caption | | 12px | Regular |

### Layout Structure

```
[Custom Title Bar]  App Icon + "考公错题管理"    [DeepSeek Status] [Settings]   48px tall

  Left Nav (220px)            Right Content (padding 24px)
  ┌─────────────────┐        ┌──────────────────────────────────────┐
  │  📄 卷子管理     │        │  CardWidget (rounded 8px, shadow)     │
  │  ✏️ 错题录入     │        │  ┌────────────────────────────────┐  │
  │  📚 错题库       │        │  │  Page title H1 (24px)         │  │
  │  📊 统计         │        │  │                                │  │
  │  💾 导出PDF      │        │  │  Content area...               │  │
  │  🏷️ 知识点管理   │        │  └────────────────────────────────┘  │
  │                   │        │                                      │
  │  ⚙️ 设置(底部)   │        │                                      │
  └─────────────────┘        └──────────────────────────────────────┘
```

### Navigation Item Details

| Order | Name | FluentIcon | Route Key |
|-------|------|-----------|-----------|
| 1 | 卷子管理 | `DOCUMENT` | paperInterface |
| 2 | 错题录入 | `EDIT` | entryInterface |
| 3 | 错题库 | `LIBRARY` | libraryInterface |
| 4 | 统计 | `PIE_SINGLE` | statsInterface |
| 5 | 导出PDF | `SAVE_AS` | exportInterface |
| 6 | 知识点管理 | `TAG` | knowledgeInterface |
| Bottom | 设置 | `SETTING` | settingInterface |

- Default width: 220px, collapsible to 48px (icons only)
- Selected state: accent `#0067C0`, left pill indicator
- Hover: light gray background

### Card Spec

- `border-radius: 8px`
- `padding: 16px`
- Card spacing: `12px`
- Page padding: `24px`

### Status Indicator (Title Bar)

- Connected: green dot `#107C10` + text "DeepSeek 已连接"
- Disconnected: red dot `#C42B1C` + text "未连接"
- Checking: yellow dot + "检测中"

### Interaction Patterns

- All global notifications: `InfoBar` (success=green, error=red, info=blue), auto-dismiss
- Dangerous operations: `MessageBox` confirmation dialog
- Long operations: `IndeterminateProgressRing` + background thread (QTimer.singleShot)
- DeepSeek status: `TransparentToolButton` with `FluentIcon.SETTING` opens settings page

### Deep/Dark Theme

- Background: `#202020`
- Cards: `#2B2B2B`
- Primary text: `#FFFFFF`
- Accent: `#0067C0` (slightly brightened)

## Pages

See the `pyside6-desktop-app` skill's `references/kaogong-app-example.md` for the full 7-page layout description including:
- paperInterface: TableWidget with PrimaryPushButton "导入PDF" + SearchLineEdit
- entryInterface: Two-column (45%/55%) — left: read-only text, right: editable form fields + ComboBoxes
- libraryInterface: Filter row + card list + InfoBadge tags
- statsInterface: KPI cards + pyqtgraph/QtCharts (pie, bar, line)
- exportInterface: Filter + SwitchButton "隐藏答案" + export button
- knowledgeInterface: TreeWidget (left) + import text area (right)
- settingInterface: SettingCardGroup with PasswordLineEdit + test button + backup + theme switch
