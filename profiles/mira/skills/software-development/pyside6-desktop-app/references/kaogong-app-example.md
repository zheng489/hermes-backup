# 考公错题管理桌面应用 — 完整实现参考

这是一个使用 PySide6 + qfluentwidgets + SQLite 构建的 Windows 桌面应用参考案例。

## 技术栈
- 语言：Python 3.11
- GUI：PySide6 + PySide6-Fluent-Widgets (qfluentwidgets)
- 数据库：SQLite（本地）
- PDF 处理：PyMuPDF (fitz) 文本提取
- AI 集成：DeepSeek API（结构化 JSON 输出）
- PDF 导出：reportlab
- 打包：PyInstaller

## 项目结构

```
D:\考公错题管理\
├── main.py                    # 入口
├── database/
│   ├── __init__.py            # DB 初始化 + 路径管理
│   └── db_operations.py       # CRUD 操作
├── modules/
│   ├── __init__.py
│   ├── pdf_importer.py        # PDF 文字抽取 + 题号切分
│   ├── ai_handler.py          # DeepSeek API 调用 + JSON 解析
│   ├── export_pdf.py          # reportlab PDF 导出
│   ├── knowledge_manager.py   # 知识点文本解析
│   └── stats.py               # 统计查询
├── ui/
│   ├── main_window.py         # FluentWindow + NavigationInterface
│   ├── panel_papers.py        # 卷子管理
│   ├── panel_input.py         # 错题录入（核心）
│   ├── panel_browser.py       # 错题库浏览
│   ├── panel_stats.py         # 统计分析
│   ├── panel_export.py        # PDF 导出
│   ├── panel_knowledge.py     # 知识点管理
│   └── panel_settings.py      # 设置
├── resources/styles/style.qss
├── requirements.txt
└── dist/
    └── 考公错题管理/
        └── 考公错题管理.exe    # 打包输出
```

## 主窗口模式

使用 `qfluentwidgets.FluentWindow` 作为基类，提供：
- Mica 云母材质半透明背景
- 自定义标题栏（不可拖动区域已处理）
- 左侧 NavigationView 导航（220px 宽）
- 内置亮/暗主题切换

## 页面列表（与导航对应）

| 导航项 | 页面文件 | 功能 |
|--------|---------|------|
| 卷子管理 | panel_papers.py | 导入 PDF → 自动切分题号 → 保存卷子记录 |
| 错题录入 | panel_input.py | 选卷子 → 输错题号 → AI处理 → 校对 → 保存 |
| 错题库 | panel_browser.py | 按科目/卷子筛选 → 查看/编辑/删除 |
| 统计 | panel_stats.py | 科目分布/知识点排行/每日趋势 |
| 导出PDF | panel_export.py | 按条件筛选导出，支持自测版 |
| 知识点管理 | panel_knowledge.py | 导入知识点清单 → 树形展示 → 增删 |
| 设置 | panel_settings.py | API Key / 备份 / 导出知识点 |

## 打包命令

```bash
cd D:\考公错题管理
pyinstaller --noconfirm --windowed --name '考公错题管理' \
  --collect-all qfluentwidgets --collect-all PySide6 \
  --hidden-import database --hidden-import database.db_operations \
  --hidden-import modules.pdf_importer --hidden-import modules.ai_handler \
  --hidden-import modules.export_pdf --hidden-import modules.knowledge_manager \
  --hidden-import modules.stats \
  --hidden-import ui.main_window \
  --hidden-import ui.panel_papers --hidden-import ui.panel_input \
  --hidden-import ui.panel_browser --hidden-import ui.panel_stats \
  --hidden-import ui.panel_export --hidden-import ui.panel_knowledge \
  --hidden-import ui.panel_settings \
  main.py
```

## Win11 Fluent Design 规格

参见 `references/qfluentwidgets-design-spec.md` 获取完整的配色、字体、间距规格。
