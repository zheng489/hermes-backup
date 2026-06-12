# Worktree 隔离机制参考

## 查找 git root

`_git_repo_root()` 通过 `git rev-parse --show-toplevel` 定位仓库根目录。
Windows 下经过 `_normalize_git_bash_path()` 处理，将 `/c/Users/...` 转为
`C:\Users\...` 格式供 Python pathlib/subprocess 使用。

## 工作区创建流程

`_setup_worktree()` 执行：

1. 检查 CWD 是否在 git 仓库内（否则报错退出）
2. 生成 8 位随机 hex ID
3. 在 `.worktrees/hermes-<ID>/` 创建 worktree
4. 创建分支 `hermes/hermes-<ID>`，基于 HEAD
5. 确保 `.worktrees/` 在 `.gitignore` 中
6. 读取 `.worktreeinclude`（如有），将 gitignore 文件/目录复制或 symlink 进 worktree
   - 目录在 Linux/macOS 做 symlink，Windows 上 symlink 失败时降级为 copytree

## 退出清理

`_cleanup_worktree()` 执行：

1. 检查 worktree 是否存在
2. 用 `git log HEAD --not --remotes` 判断有无 unpushed commit
3. 有 unpushed -> **保留 worktree 不删**（防止误销毁实际工作）
4. 无 unpushed -> 自动删除 worktree 和分支

## Windows 注意

- symlink 依赖 Developer Mode 或管理员权限，失败时自动降级为 copytree
- git-bash 路径（`/c/Users/...`）需要 normalize 后 Windows Python 才认

## 源码位置

`cli.py` lines 975-1240+:
- `_active_worktree` — 全局跟踪器
- `_normalize_git_bash_path()` — Windows 路径转换
- `_git_repo_root()` — 仓库根目录探测
- `_path_is_within_root()` — 路径逃逸检查（安全）
- `_setup_worktree()` — 创建隔离 worktree
- `_worktree_has_unpushed_commits()` — 判断是否保留
- `_cleanup_worktree()` — 清理退出
