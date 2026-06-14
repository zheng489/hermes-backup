---
name: hermes-obsidian-bridge
description: Hermes 与 Obsidian 知识库的连接桥 — 读写 .md 笔记、搜索、组织知识
---

# Hermes ↔ Obsidian 连接桥

## Vault 位置
```
E:\Obsidian\Obsidian Vault\
```

## Hermes 用什么工具操作

| 操作 | 方法 |
|------|------|
| 读笔记 | `read_file("vault/路径/笔记.md")` |
| 写笔记 | `write_file("vault/路径/笔记.md", 内容)` |
| 搜索笔记 | `search_files(pattern, path="vault/")` |
| 列出笔记 | `search_files(pattern="*.md", target="files", path="vault/")` |
| 批量整理 | `delegate_task` 给 Mira 整合，结果写回 vault |

## 使用示例

用户说 "帮我查一下关于公务员考试的资料" →
```python
search_files(pattern="公务员|行测|申论", path="vault/")
```

用户说 "把我刚才的对话总结记到 Obsidian" →
```python
write_file("vault/对话记录/2025-06-09-总结.md", content)
```

用户说 "帮我整理一下 vault 里的笔记" →
```python
# 读所有笔记 → 给 Mira 整理分类 → 写回组织好的结构
```

## 推荐插件的安装目录
插件手动安装路径：
```
E:\Obsidian\Obsidian Vault\.obsidian\plugins\<插件名>\
```

## 团队协同

- **Hermes（我）**：读写 Obsidian，协调团队
- **Alan**：研究结果存到 `知识库/` 
- **Mira**：写作用 Obsidian 笔记作为素材，输出存 `考公笔记/` 或 `对话记录/`
- **Turing / Claude Code**：代码文档存到 `项目/`
- **每日总结**：Hermes 综合后存到 `日记/YYYY-MM-DD.md`

## 注意事项
- Obsidian 实时监控文件变化，write_file 后自动刷新
- 中文文件名在 git-bash 下注意转义
- 用 `session_search` 查过去的对话，用 `search_files` 查 Obsidian 笔记，两者分工不同

## 参考文件

- `references/book-to-notes.md` — 从书籍 → Obsidian 知识笔记的完整工作流
- `references/move-vault.md` — Windows 下搬迁 Obsidian Vault 的完整步骤（含 Python/robocopy 方法、中文路径兼容性）
- `references/capture-ideas.md` — 「稀奇古怪想法」自动捕获工作流：当用户提出新想法时，自动归档到 Obsidian 的待评估/已评估目录，同步更新 INDEX

## 文件夹组织规范（重要）

Obsidian 的层级关系靠文件夹结构体现，而不是靠文件名前缀。错误的做法是把所有文件平铺：

```
❌ 错误（平铺文件名）：
行测/判断推理.md
行测/判断推理-分析推理.md       ← 和父级同级，不是子级
行测/判断推理-论证推理.md
```

正确的做法是用子文件夹：

```
✅ 正确（文件夹结构体现层级）：
行测/判断推理.md                  ← 父级概览笔记
行测/判断推理/分析推理.md         ← 子文件夹内的子笔记
行测/判断推理/论证推理.md
行测/判断推理/形式逻辑.md
```

### 规则
1. 父级笔记叫 `主题.md`，子笔记放进 `主题/` 子文件夹
2. 子笔记文件名去掉父级前缀（例如 `判断推理-分析推理.md` → `分析推理.md`）
3. 父级笔记中的 wiki 链接使用完整路径：`[[行测/判断推理/分析推理]]`
4. 子笔记底部的"返回上级"链接也用完整路径：`[[行测/判断推理]] ← 返回上级`
5. 这个模式适用于所有知识分类（判断推理、言语理解、资料分析等）
