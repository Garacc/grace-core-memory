# Grace Core Memory 1.0

> **Persistent memory for long-running agents.**  
> **面向长期运行 Agent 的持久记忆基础设施。**

Grace Core Memory 1.0 is a practical memory foundation for agents that need to survive restarts, long sessions, and context resets without losing continuity.

Grace Core Memory 1.0 是一个面向真实运行场景的记忆基础层，目标是在重启、长会话和 context reset 之后，依然尽可能保住 Agent 的连续性。

It currently ships as an **OpenClaw skill**.

当前它以 **OpenClaw skill** 的形式交付。

---

## Why this exists | 为什么做这个项目

Most agents are good at generating responses, but bad at staying consistent over time.
Once a session grows too long or the runtime gets interrupted, what disappears is not just chat history — it is task state, user preferences, recent decisions, and working context.

很多 Agent 都擅长生成回复，但不擅长在长时间运行中保持一致。
一旦会话过长、运行中断，丢掉的不只是聊天记录，更是任务状态、用户偏好、最近决策和工作上下文。

Grace Core Memory 1.0 starts with that baseline problem.
It does not try to solve every retrieval problem at once.
It focuses on something more fundamental first:

Grace Core Memory 1.0 就是从这个基础问题出发的。
它不试图一步解决所有高级检索问题，而是先把更根本的事做好：

**make memory durable, inspectable, recoverable, and operationally reliable.**

**让记忆系统具备持久性、可检查性、可恢复性和工程可靠性。**

---

## Highlights | 核心能力

- **Per-session WAL** — each active session writes to its own log  
  **按 session 隔离的 WAL** —— 每个活跃会话单独写日志，避免状态混写

- **Layered markdown memory** — active state, archive, knowledge, and wisdom stay separated  
  **分层 Markdown 记忆** —— 活跃状态、归档、知识、智慧分层管理

- **Compaction** — move older session state into long-term layers without turning memory into a dump  
  **Compaction** —— 把旧会话状态安全迁移到长期层，而不是让记忆无限堆积

- **Backup and recovery** — failures are designed to be recoverable  
  **备份与恢复** —— 不是假设永不出错，而是确保出错后仍可恢复

- **Continuity helpers** — pending task recovery and recent WAL reinjection  
  **连续性辅助机制** —— 中断任务恢复 + 最近 WAL 回注入上下文

- **Installer-grade delivery** — ships with installer, validator, backup, and QA flows  
  **安装级交付** —— 自带 installer、validator、backup、QA 流程

---

## Who this is for | 适合谁

Grace Core Memory 1.0 is a good fit if you are building:

如果你正在构建下面这些东西，它就很适合：

- long-running personal agents  
  长时间运行的个人 Agent
- assistants that need memory across sessions  
  需要跨 session 持续记忆的助手
- OpenClaw-based systems that need a reliable 1.0 memory foundation  
  需要稳定 1.0 记忆底座的 OpenClaw 系统
- workflows where human-readable memory is a feature, not a compromise  
  把“人类可读记忆”当作能力而不是妥协的工作流

If what you want is a memory foundation that is simple enough to inspect and solid enough to trust, this is the point of entry.

如果你想要的是一个既足够简单、能看懂，又足够可靠、能信任的记忆基础层，这就是合适的起点。

---

## Quick start | 快速开始

### 1) Install it into a workspace
### 1）把它安装到某个 workspace

```bash
python3 skills/grace-core-memory-1-0/scripts/install_grace_core_memory_1_0.py \
  --target /path/to/workspace
```

### 2) Validate the install
### 2）校验安装结果

```bash
python3 skills/grace-core-memory-1-0/scripts/validate_grace_core_memory_1_0.py \
  --target /path/to/workspace
```

At this point, for most users, you are done.

到这里为止，对大多数使用者来说就已经够了。

---

## What ships in this repository | 这个仓库里有什么

This repository contains:

这个仓库包含：

- `skills/grace-core-memory-1-0/` — the actual skill  
  `skills/grace-core-memory-1-0/` —— skill 本体
- installer / validator / backup / QA scripts  
  installer / validator / backup / QA 脚本
- workspace templates for memory files and folders  
  一套 memory 文件与目录模板
- a minimal OpenClaw WAL extension template  
  一个最小可用的 OpenClaw WAL extension 模板
- optional QA entrypoint for verification  
  用于额外验证的可选 QA 入口
- maintainer-facing build script for release packaging  
  面向维护者的发布构建脚本

---

## Memory model | 记忆模型

At a high level, Grace Core Memory 1.0 is built around this layout:

从高层看，Grace Core Memory 1.0 围绕下面这套结构展开：

```text
.session_states/      # per-session WAL
SESSION-STATE.md      # active working state
memory/information/   # archived raw records
memory/knowledge/     # distilled reusable knowledge
memory/wisdom/        # durable principles and lessons
MEMORY.md             # curated long-term memory
```

The structure is intentionally simple.
The goal is not to be clever.
The goal is to be understandable, debuggable, and recoverable.

这套结构是刻意保持简单的。
目标不是“显得聪明”，而是“能理解、能调试、能恢复”。

---

## Design principles | 设计原则

### Markdown is the source of truth  
Memory should remain readable and editable without exotic infrastructure.  
**Markdown 是事实源**：记忆应该保持可读、可编辑，而不是依赖晦涩基础设施。

### Continuity should be explicit  
Recent turns, active tasks, and recovery state should not depend on luck.  
**连续性必须显式存在**：最近对话、当前任务、恢复状态，不应该靠“模型刚好记住了”。

### Compaction should be conservative  
Archive first, distill second, overwrite only with backups.  
**Compaction 必须保守**：先归档，再提炼，覆盖前先备份。

### Recovery is part of the product  
A memory system that cannot explain how it fails and recovers is not production-worthy.  
**恢复能力本身就是产品的一部分**：一个说不清怎么失败、怎么恢复的记忆系统，不算合格产品。

---

## Maintainers and release packaging | 维护与发布构建

Most users do **not** need to build a distributable `.skill` artifact themselves.
That is mainly a maintainer or release concern.

大多数使用者其实**不需要**自己构建可分发的 `.skill` 产物。
这主要是维护者或发布流程需要关心的事情。

If you are maintaining or publishing this project, you can build the artifact with:

如果你是这个项目的维护者或发布者，可以用下面的命令构建产物：

```bash
./scripts/build.sh
```

Build output:

```text
dist/grace-core-memory-1-0.skill
```

## Optional verification | 可选验证

Most users do not need to run QA in order to use Grace Core Memory 1.0.
QA is mainly useful when you want extra confidence, are debugging an install, or are maintaining the project.

大多数使用者其实不需要为了“使用” Grace Core Memory 1.0 而去跑 QA。
QA 更适合在你想额外确认、排查安装问题、或者正在维护这个项目时使用。

```bash
./scripts/qa.sh
```

The acceptance flow checks actual behavior, not just file presence.

这套验收验证的是实际行为，不只是文件是否存在。

It covers:

它覆盖：

- installer behavior / 安装器行为
- validator behavior / 校验器行为
- backup behavior / 备份行为
- WAL plugin smoke behavior / WAL 插件 smoke 行为
- pending task recovery injection / 中断任务恢复注入
- recent WAL reinjection / 最近 WAL 回注
- compaction smoke behavior / compaction smoke 行为
- final skill packaging / 最终 skill 打包

---

## Repository layout | 仓库结构

```text
grace-core-memory-skill/
├── README.md
├── LICENSE
├── scripts/
│   ├── qa.sh
│   └── build.sh
├── dist/
│   └── grace-core-memory-1-0.skill
└── skills/
    └── grace-core-memory-1-0/
        ├── SKILL.md
        ├── scripts/
        ├── references/
        └── assets/
```

---

## Requirements | 环境要求

Minimum practical requirements:

最低可用要求：

- Python 3
- Node.js
- OpenClaw `package_skill.py`

If `package_skill.py` is not in a default path, set:

如果 `package_skill.py` 不在默认路径，请设置：

```bash
export SKILL_CREATOR_PACKAGE_SCRIPT=/path/to/package_skill.py
```

---

## Scope of version 1.0 | 1.0 的边界

Grace Core Memory 1.0 is intentionally narrow.
That is part of the design.

Grace Core Memory 1.0 是刻意收边界的。
这本身就是设计的一部分。

This version is about:

这个版本只专注于：

- durable memory
- continuity
- compaction
- backup
- recovery

- 持久记忆
- 连续性
- 压缩归档
- 备份
- 恢复

The goal is not to do everything.
The goal is to be a foundation you can actually trust.

目标不是一口气把所有事都做完。
目标是先成为一个你真的能信任的基础层。

---

## Status | 当前状态

This project is active and focused on making Grace Core Memory 1.0 solid enough for public open-source use.

这个项目目前在持续完善中，目标是把 Grace Core Memory 1.0 打磨到足够稳定、适合公开开源使用的状态。

---

## License | 许可证

MIT License.

当前仓库使用 MIT 许可证。
