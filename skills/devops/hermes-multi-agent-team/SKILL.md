---
name: hermes-multi-agent-team
description: Hermes 四人团队的 Profile 配置、SOUL.md、交接合同和协作规则
---

# Hermes 多智能体团队配置

## 成员

- **Hermes（协调员，即 default）** — 计划、拆解、路由、综合、批准
- **Alan（研究员）** — `hermes -p alan`，来源优先，保持怀疑
- **Mira（叙事架构师）** — `hermes -p mira`，清晰、结构、受众意识
- **Turing（工程师）** — `hermes -p turing`，实现、测试、可复现

## 配置位置

```
~/.hermes/profiles/
├── alan/
│   ├── SOUL.md         # 研究员身份定义
│   ├── config.yaml     # 策略门禁（只读 research/）
│   └── .env
├── mira/
│   ├── SOUL.md         # 写作者身份定义
│   ├── config.yaml
│   └── .env
├── turing/
│   ├── SOUL.md         # 工程师身份定义
│   ├── config.yaml     # 策略门禁（功能分支+沙箱测试）
│   └── .env
└── default/            # = Hermes（协调员）
    └── home/team/
        ├── team-agents.md
        └── handoffs/
            ├── alan-to-mira.md
            ├── mira-to-hermes.md
            ├── turing-to-hermes.md
            └── hermes-to-any.md
```

## 使用场景

| 场景 | 操作 |
|------|------|
| 查资料/验证 | `hermes -p alan` |
| 写文章/作业 | `hermes -p mira` |
| 写代码/修 bug | `hermes -p turing` |
| 启动新任务 | 我在 default 拆解后分派 |
| 多角色协作 | 我拆解 → delegate_task 给对应角色 → 我综合 |

## SOUL.md 维护规则

- 每个 SOUL.md 不超过 400 字
- 每周对比第一天版本，新增责任必须有记录
- 项目上下文放 AGENTS.md，身份放 SOUL.md，不混用

## 交接规则

- Alan → Mira：带来源的声明列表，不传原始堆砌
- Mira → Hermes：草稿 + 变更日志
- Turing → Hermes：分支 + 测试 + diff
- Hermes → 任意：限定范围 + 验收标准 + 失败处理

## 角色 vs 工作区：-p 和 -w 是正交的

容易混淆的两个概念：

| 维度 | `-p`（profile，角色） | `-w`（worktree，工作区） |
|---|---|---|
| 管什么 | **谁来做** — 身份、权限、门禁策略 | **在哪做** — git 工作副本隔离 |
| 典型值 | `alan`、`mira`、`turing` | `hermes-<8位随机ID>` |
| 互斥？ | 否，可以组合 | 否，可以组合 |
| 生命周期 | 永久（profile 存硬盘） | 临时（退出后若无 unpushed commit 自动清理） |

**组合用法**：让 Turing 工程师在两个隔离工作区并行干活：

```bash
hermes -p turing -w -q "写数据库迁移脚本"
hermes -p turing -w -q "重构 user API"
```

- Turing 带上了工程师身份（SOUL.md、仅限功能分支、强制测试）
- `-w` 确保两个任务在独立的 `.worktrees/hermes-xxxx/` 分支里操作，互不冲突

## 课程工作区模式（Student Workspace Setup）

对于按课程组织作业的场景，推荐的工作区模式：

### 结构

```
~/projects/
├── trust-lease/          # 信托与租赁
│   ├── AGENTS.md         # 课程上下文（身份、风格约定、工作流）
│   ├── .gitignore        # 含 .worktrees/
│   └── .git/
├── security-investment/  # 证券投资学
├── corporate-finance/    # 公司金融
├── study/                # 考公备考
└── writing/              # 作业写作
```

### AGENTS.md 模板

每个工作区的 AGENTS.md 应当包含：
1. **项目背景** — 学校、课程、学生身份
2. **使用方式** — `hermes -w` 进入隔离模式
3. **常见任务** — 该课程的典型作业类型
4. **输出规约** — 风格要求（平实客观、不夸张、公司名用泛称等）
5. **工作流** — 从用户投放文件夹到交付的具体步骤

### 初始化步骤

```bash
mkdir -p ~/projects/<course-name>
cd ~/projects/<course-name>
git init
echo ".worktrees/" >> .gitignore
# 编写 AGENTS.md
git add -A && git commit -m "初始化工作区" --allow-empty
```

### 使用方式

```bash
cd ~/projects/trust-lease
hermes -w                    # 交互式
hermes chat -q "做作业" -w   # 一次性
```

Hermes 自动读取 AGENTS.md 做上下文，同时在 `.worktrees/hermes-xxxx/` 创建隔离分支。退出时自动清理（空跑）或保留（有 unpushed commit）。

## 外部工具集成（Hermes + Obsidian + Claude Code）

### 整体架构

```
你 → Hermes（协调员）
  ├── 需要长期记忆？→ Obsidian vault（纯 .md，直接读写）
  ├── 需要写代码？→ Turing（工程师）或 Claude Code
  ├── 需要研究？→ Alan（研究员），结果存 Obsidian
  ├── 需要写作？→ Mira（写作者），输出存 Obsidian
  └── 需要多工具协同？→ Hermes 拆解分发，最后综合
```

### Obsidian 集成

- Vault 路径：`C:\Users\郑\Documents\Obsidian Vault\`
- Hermes 通过 `read_file/write_file/search_files` 直接读写
- 适合：长期知识库、对话记录存档、错题收集、学习日志
- 详见 skill: `hermes-obsidian-bridge`

### Claude Code 集成

- Claude Code 适合纯代码场景（调试、重构、快速原型）
- Turing 适合需要完整项目上下文 + 多文件协作的场景
- 选择规则：单文件代码 → Claude Code；多文件项目 → Turing
- Claude Code 的输出结果通过 Obsidian 笔记回传给团队
