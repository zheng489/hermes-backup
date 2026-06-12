# 搬迁 Obsidian Vault（Windows）

## 前置条件
- 完全退出 Obsidian（任务管理器确认 Obsidian.exe 没有在跑）
- 目标盘剩余空间充足

## 搬迁之原因不能直接拖拽

常见卡住原因：
1. **Obsidian 没关** → `.obsidian/workspace.json` 被锁，Windows 不让动
2. **OneDrive 冲突** → 如果 Documents 被 OneDrive 接管，同步锁会阻止移动
3. **中文路径问题** → 如 `C:\Users\郑\Documents\Obsidian Vault\`，git-bash 的 MSYS shell 处理中文路径时常出语法错误
4. **Explorer 没显示"移动"选项** → Obsidian 本身没有"移动 Vault"按钮，是用文件管理器搬文件夹再重新打开

## 正确步骤

### 方法一：Python shutil.move（推荐，处理中文路径最好）

适用于 git-bash/Chinese 路径场景：

```python
import os, shutil

src = r"C:\Users\郑\Documents\Obsidian Vault"
dst = r"E:\Obsidian\Obsidian Vault"

# 创建目标父目录
os.makedirs(os.path.dirname(dst), exist_ok=True)

# 移动
shutil.move(src, dst)

# 验证
assert not os.path.isdir(src), "源文件夹应已不存在"
assert os.path.isdir(dst), "目标文件夹应已存在"
print(f"搬迁完成：{src} → {dst}")
```

> 注意：`shutil.move()` 在同一盘符下是重命名（瞬移），跨盘符是 copy+delete，速度取决于文件量。

### 方法二：文件资源管理器（适合纯英文路径）

1. 关掉 Obsidian
2. 文件资源管理器：剪切源文件夹 → 粘贴到目标位置
3. 打开 Obsidian → "打开其他 Vault" → "打开本地文件夹" → 选新位置

### 方法三：robocopy（适合大 vault，带进度）

```cmd
robocopy "C:\Users\郑\Documents\Obsidian Vault" "E:\Obsidian\Obsidian Vault" /E /MOVE
```

## 搬迁后

1. **更新 Hermes 存储路径**（已完成）：调用 `memory` tool 将 vault 路径从旧位置更新到新位置
2. **重新打开 Obsidian Vault**：
   - Obsidian → 左下角设置 → 关于 → 切换 Vault
   - 或 Obsidian 启动时 → "打开本地文件夹"
3. **验证**：检查 `.obsidian/workspace.json` 和所有笔记文件夹与新位置对应

## 路径兼容性

| 环境 | 写法 |
|------|------|
| Python | `r"E:\Obsidian\Obsidian Vault"` |
| git-bash (MSYS) | `/e/Obsidian/Obsidian Vault` |
| CMD | `E:\Obsidian\Obsidian Vault` |
| Obsidian 设置 | `E:\Obsidian\Obsidian Vault` |
