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

By default, installation does three things together:
- lays down the memory files and directory structure
- installs `AGENTS.md` / `TOOLS.md` as the behavior-layer protocol files
- installs and enables the minimal WAL plugin in OpenClaw

默认安装会同时完成三件事：
- 落下记忆文件和目录结构
- 安装 `AGENTS.md` / `TOOLS.md` 这层行为协议文件
- 安装并启用 OpenClaw 的最小 WAL 插件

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
- an `AGENTS.md` startup protocol and a `TOOLS.md` local-notes file  
  一个 `AGENTS.md` 启动协议文件和一个 `TOOLS.md` 本地备注文件
- installer behavior that enables the WAL plugin in OpenClaw config by default  
  会默认在 OpenClaw config 中启用 WAL 插件的 installer 行为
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
SESSION-STATE.md      # active working summary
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

### What each layer means | 每一层分别代表什么

- **`.session_states/`** — raw per-session continuity logs  
  **`.session_states/`** —— 原始的逐 session 连续性日志
- **`SESSION-STATE.md`** — current working summary for active tasks and context  
  **`SESSION-STATE.md`** —— 当前任务和关键上下文的工作摘要
- **`memory/information/`** — archived raw history after compaction  
  **`memory/information/`** —— compaction 后的原始归档层
- **`memory/knowledge/`** — distilled reusable notes, patterns, and decisions  
  **`memory/knowledge/`** —— 提炼后的可复用知识、模式、决策
- **`memory/wisdom/`** — durable principles and lessons that change rarely  
  **`memory/wisdom/`** —— 长期稳定、变化很少的原则和教训
- **`MEMORY.md`** — curated long-term memory that stays human-readable  
  **`MEMORY.md`** —— 面向长期使用的人类可读记忆总表

---

## How memory writes actually happen | 记忆写入是如何真正发生的

In the current 1.0 implementation, automatic writes happen in the WAL layer first.

在当前 1.0 实现里，自动写入首先发生在 WAL 层。

### 1) User message arrives
### 1）用户消息到达

The OpenClaw WAL extension runs on `before_prompt_build`.
It extracts the current `sessionKey`, reads the current user message, loads recent WAL for continuity, and appends the new user input into:

OpenClaw WAL extension 挂在 `before_prompt_build` 上。
它会提取当前 `sessionKey`，读取本轮用户消息，加载最近 WAL 用于连续性，然后把新的用户输入追加到：

```text
.session_states/<session-key>.md
```

### 2) Assistant response is produced
### 2）助手回复产生

The extension also runs on `agent_end`.
When the assistant finishes, the response is appended to the same per-session WAL file.

这个 extension 也会挂在 `agent_end` 上。
当助手回复完成后，回复会被追加到同一个逐 session WAL 文件里。

### 3) Continuity is read back
### 3）连续性被读回上下文

Before prompting the model, the extension also reads the recent tail of that session WAL and injects it back into prompt assembly.
If a pending task recovery file exists, it gets injected too.

在模型推理之前，这个 extension 还会读取该 session 最近一段 WAL，并回注进 prompt 上下文。
如果存在 pending task recovery 文件，也会一起注入。

### What this means in practice
### 这在工程上意味着什么

In 1.0, the automatic continuity loop is mainly:

在 1.0 里，自动连续性闭环主要是：

```text
user/assistant turn
→ append to .session_states/<session>.md
→ read recent WAL back on next turn
```

This is the operational core of the 1.0 memory write path.

这就是 1.0 记忆写路径的核心闭环。

---

## `.session_states/` vs `SESSION-STATE.md` | `.session_states/` 和 `SESSION-STATE.md` 的关系

These two things are related, but they are **not the same layer**.

这两者有关联，但**不是同一层**。

### `.session_states/`
- raw per-session WAL
- append-heavy
- chronological
- designed for continuity and recovery

### `SESSION-STATE.md`
- active working summary
- concise and curated
- designed for current task state, key constraints, and recovery notes

### Important truth in 1.0
### 1.0 里一个很重要的事实

In this repository's current 1.0 implementation, `SESSION-STATE.md` is **not automatically merged from all WAL files**.
It is a working-memory summary file, not a hidden database output.

在这个仓库当前的 1.0 实现里，`SESSION-STATE.md` **不是自动从所有 WAL 文件合并生成的**。
它是一个工作记忆摘要文件，不是某种隐藏数据库自动吐出来的结果。

That means:

这意味着：

- `.session_states/` is the automatic raw continuity layer  
  `.session_states/` 是自动维护的原始连续性层
- `SESSION-STATE.md` is the explicit active summary layer  
  `SESSION-STATE.md` 是显式维护的当前摘要层
- they complement each other, but they are not auto-synced by a complex merge engine in 1.0  
  它们互补，但在 1.0 里并没有复杂的自动合并引擎去同步它们

---

## How conflicts are avoided | 如何避免冲突

Grace Core Memory 1.0 avoids many merge problems by design instead of solving them with a heavy reconciliation system.

Grace Core Memory 1.0 主要是通过设计来避免冲突，而不是靠一个很重的冲突协调系统去解决。

### Main strategy
### 主要策略

Each session writes to its own WAL file.
That means Telegram, web chat, cron jobs, and subagents do not all compete for the same live log file.

每个 session 写自己的 WAL 文件。
也就是说 Telegram、web chat、cron、subagent 不会去竞争同一个实时日志文件。

### What 1.0 does not try to do
### 1.0 不试图做什么

It does not ship a sophisticated cross-session merge engine for `SESSION-STATE.md`.
If you want a merged active summary, that summary should be curated explicitly rather than inferred opaquely.

它不内置一个复杂的跨 session `SESSION-STATE.md` 自动合并器。
如果你想要一个合并后的活跃摘要，它应该被显式整理，而不是黑箱推导。

---

## How compaction works | Compaction 是怎么工作的

The current starter compactor is intentionally simple and conservative.

当前自带的 starter compactor 是刻意保持简单且保守的。

### Default rule
### 默认规则

A session WAL file is compacted when its file modification time is older than the threshold (default: 24 hours).

一个 session WAL 文件如果修改时间早于阈值（默认 24 小时），就会进入 compaction。

### What the compactor does
### compactor 做什么

1. create a backup in `.session-state-bak/`
2. append the whole old WAL content into `memory/information/YYYY-MM-DD.md`
3. reset the original WAL file back to a minimal header

1. 先在 `.session-state-bak/` 创建备份
2. 把整个旧 WAL 追加到 `memory/information/YYYY-MM-DD.md`
3. 再把原始 WAL 文件重置为最小 header

### What the starter compactor does **not** do
### starter compactor **不会**做什么

- it does not auto-distill knowledge
- it does not auto-update wisdom
- it does not auto-merge `SESSION-STATE.md`
- it does not run a complex conflict-resolution pipeline

- 不会自动提炼 knowledge
- 不会自动更新 wisdom
- 不会自动合并 `SESSION-STATE.md`
- 不会运行复杂冲突解决流水线

This is deliberate: 1.0 prefers a simple, inspectable archive path over an opaque automation stack.

这是刻意设计：1.0 优先选择简单、可检查的归档路径，而不是黑箱自动化栈。

---

## How `information`, `knowledge`, and `wisdom` differ | `information`、`knowledge`、`wisdom` 的区分标准

### `memory/information/`
Raw archived material.
If you want source history, this is the layer.

原始归档素材层。
如果你要追溯源历史，这一层就是入口。

### `memory/knowledge/`
Distilled, reusable output.
Patterns, implementation notes, decisions, and reusable operational context belong here.

提炼后的可复用产物层。
模式、实现笔记、决策、可复用运行上下文，适合放这里。

### `memory/wisdom/`
Stable principles and lessons.
This layer should be sparse, high-signal, and slow-changing.

稳定原则与长期教训层。
这一层应该稀疏、高信号、低频变化。

### Rule of thumb
### 一个简单判断法

- raw record → information  
- distilled reusable note → knowledge  
- durable principle or lesson → wisdom

- 原始记录 → information  
- 提炼后的可复用笔记 → knowledge  
- 长期稳定原则/教训 → wisdom

---

## What happens when memory is lost or damaged | 当记忆丢失或损坏时怎么办

Grace Core Memory 1.0 recovery works from the most local and explicit source outward.

Grace Core Memory 1.0 的恢复逻辑，是从最近、最显式的来源一路向外找。

### Recovery sources
### 恢复来源顺序

1. `.session_states/<session>.md`  
   first place to recover immediate continuity
2. `.session-state-bak/`  
   backup copies created before destructive compaction
3. `memory/information/YYYY-MM-DD.md`  
   archived raw history after compaction
4. `.pending-task-recovery.json` or `.pending-from-cron.json`  
   in-flight task recovery hints
5. `SESSION-STATE.md` / `MEMORY.md`  
   curated state and long-term memory

1. `.session_states/<session>.md`  
   第一恢复点：最近连续性
2. `.session-state-bak/`  
   compaction 前生成的备份
3. `memory/information/YYYY-MM-DD.md`  
   compaction 后的原始归档层
4. `.pending-task-recovery.json` 或 `.pending-from-cron.json`  
   中断任务恢复线索
5. `SESSION-STATE.md` / `MEMORY.md`  
   当前摘要和长期记忆

### Practical recovery story
### 实际恢复路径

If a live WAL file is damaged, restore from backup.
If the live WAL was already compacted, recover from `memory/information/`.
If the agent lost track of current work, restore pending task context and the latest curated summary.

如果实时 WAL 损坏，先从备份恢复。
如果实时 WAL 已经被 compact，就去 `memory/information/` 里找。
如果 Agent 丢了当前任务，就先恢复 pending task，再结合最近的摘要状态继续。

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
