---
name: task-breakdown
description: >
  将已确认的设计文档拆解为可执行的原子任务列表。当设计方案通过人工确认后、
  进入编码阶段前使用。覆盖场景：任务拆解、子任务规划、实现计划制定、
  工作量分解、依赖分析、并行任务编排。
args:
  --target:
    type: enum
    values: [frontend, backend, fullstack]
    required: false
    description: >
      指定本次拆解的技术栈方向。未指定时从设计文档自动检测。
tags:
  - planning
  - workflow
user_invocable: true
---

# Task Breakdown

将设计文档拆解为结构化的原子任务列表，确保每个任务独立可验证、上下文自包含、
依赖关系清晰，并支持并行调度。

本 Skill 基于三个经过验证的行业模式：
- **Foundation-First 排序** — 地基层（数据/接口定义）先行，上层（业务逻辑/API）后建
- **Readiness Gating** — 拆解结果必须通过质量门禁才能进入编码
- **Bounded Decomposition** — 控制拆解宽度和深度，避免过度分解带来的协调开销

---

## Phase 1: 加载上下文 & 确定 Target

1. **确定 target** — 如果用户传入了 `--target`，直接使用。否则从设计文档自动检测：

   | 信号 | 判定 |
   |------|------|
   | 文件路径含 `.go`、`internal/`、`cmd/`、`pkg/` | backend |
   | 文件路径含 `.tsx`、`.vue`、`src/components/`、`src/pages/` | frontend |
   | 两侧都涉及 | fullstack |

   将 target 写入输出头部。

2. **加载 profile** — 读取 `profiles/{target}.md`。fullstack 同时加载 backend + frontend 两份 profile。
   后续所有 Phase 中“见 profile”的地方，均引用此处加载的内容。

3. **读取设计文档** — 找到并读取本次任务的设计文档。设计文档通常位于 `docs/` 目录
   或由统一版 `write-design` Skill 生成。重点提取：
   - 接口设计（interface / API / component props）
   - 数据结构（struct / type / schema / state shape）
   - 核心逻辑（算法、流程、状态机、交互状态）
   - 测试用例表（场景、输入、期望行为）
   - 配置定义（配置项、默认值、环境变量）

4. **读取项目规范** — 阅读以下文件获取约束条件：
   - `CLAUDE.md` — 项目级强制规则（特别是文件变更限制等）
   - 当前任务文件（`docs/tasks/` 下对应的 `.md`）— 进度和上下文

5. **扫描代码库现状** — 快速了解已有实现：
   - 用 Glob 查看与本次任务相关的目录结构
   - 用 Grep 搜索关键接口名、类型名，判断哪些已经存在、哪些需要新建

---

## Phase 2: Goal Articulation Gate

在动手拆解之前，先回答：

> **这个任务的真正目标（交付物）是什么？**
> **我要改变什么？（What exactly changes?）**
> **我不会改变什么？（What explicitly stays the same?）**
> **成功是什么样子的？（可观测的验收状态）**
> **什么可能出错？（已知风险和边界条件）**

写下来，然后自查：后续的每一个子任务是否都直接服务于这个目标？
如果某个子任务与目标无关（比如"顺便重构一下"），立刻剔除。

这一步的目的是防止拆解过程中"跑偏"——做了一堆看起来合理但不服务于核心目标的事情。

---

## Phase 3: 提取实现单元 & 构建依赖 DAG

### 3.1 提取实现单元

从设计文档中，按 **profile 中的实现维度表** 逐一列出需要实现的单元。

fullstack 时同时使用两份 profile 的维度表；前后端交界处的 API 契约（请求/响应类型）单独作为一个实现单元，优先实现。

### 3.2 DRY Check（代码重复预防）

对每个实现单元，扫描 codebase 中是否已有相似功能：

```
Grep(pattern="关键类型名或函数名", path="opengiraffe/", output_mode="files_with_matches")
```

如果发现高度相似的已有代码，在对应任务的描述中标注：

> ⚠️ DRY 提示：`internal/xxx/yyy.go` 中已有类似实现，优先考虑复用或扩展。

### 3.3 Foundation-First 排序 & 依赖 DAG

按照 **地基优先** 原则，使用 **profile 中的分层模型** 排列实现单元。

fullstack 时先排 backend 分层，再排 frontend 分层；API 契约类型（Layer 1 共享）作为前后端的衔接点。

构建依赖关系时确保 **无前向依赖**——Task N 只能依赖 Task 1..N-1。
如果发现前向依赖，必须调整顺序或拆分任务来消除。

---

## Phase 4: 封装为原子任务

将排序后的实现单元封装为原子任务。每个任务必须满足以下条件：

### 4.1 原子性检验标准

| 维度 | 要求 | 不满足时的处理 |
|------|------|--------------|
| **独立可验证** | 有具体的功能性验收条件（验证命令由 `/verify` Skill 提供） | 补充验证方法 |
| **上下文自包含** | 执行所需信息不超出设计文档范围 | 在任务描述中补充必要上下文 |
| **单一职责** | 一个任务只做一件事 | 继续拆分 |
| **文件数 ≤ 3** | 单次变更涉及的文件数不超过 3 个 | 拆分为多个任务 |
| **依赖明确** | 清楚标注 `depends_on` | 补充依赖关系 |

### 4.2 任务结构

每个原子任务使用以下结构（读取 `references/task-template.md` 获取完整模板和示例）：

```
### T{N}: {简明名称}

- **目标**: 一句话说明这个任务要达成什么
- **涉及文件**:
  - `path/to/file` (新增 | 修改)
  - `path/to/file_test` (新增 | 修改)
- **依赖**: T{X}, T{Y} | 无
- **并行组**: {Group Number}
- **验收标准**:
  - [ ] {功能性验收条件}（如：接口包含 X 方法、组件渲染 Y 状态）
  - [ ] `/verify` 通过
- **验证方法**: test | command | inspect
- **复杂度**: Low | Medium | High
- **关联设计**: 设计文档 §X.X
- **关联测试用例**: T1, T2（设计文档中的测试编号）
- **DRY 提示**: （如有）已有相似代码的位置和建议
```

### 4.3 并行组分配

按依赖关系分配并行组号，使无互相依赖的任务可以同时执行：

**算法：**
```
group = 1
FOR EACH task T IN ordered_plan:
  deps = T 依赖的所有任务
  IF any dep is in CURRENT group:
    group++
  T.parallel_group = group
```

**示例：**

| 任务 | 依赖 | 并行组 |
|------|------|--------|
| T1: 定义 interface | 无 | 1 |
| T2: 实现 ProviderA | T1 | 2 |
| T3: 实现 ProviderB | T1 | 2 ← 与 T2 可并行 |
| T4: 实现 Service | T2, T3 | 3 |
| T5: 注册到 Registry | T4 | 4 |

同一组内的任务没有互相依赖，可以并行执行（如果使用 subagent）。

---

## Phase 5: Readiness Score 质量门禁

拆解完成后，逐项检查以下 6 个维度。每项 PASS 计 1 分：

| # | 维度 | 检查方法 |
|---|------|---------|
| 1 | **Independence（独立性）** | 无前向依赖——Task N 只使用 Task 1..N-1 的产出 |
| 2 | **AC Clarity（验收清晰度）** | 每个任务至少有 1 个可执行的验证命令（`test` 或 `command`），不全是 `inspect` |
| 2 | **安全确认节点** | 如果任务涉及 DELETE/DROP/TRUNCATE/PURGE/不可逆写操作，必须在该任务前插入一个显式的"安全确认节点"（HITL），或在任务描述中标注 ⚠️ 不可逆操作。 |
| 3 | **Scope Isolation（范围隔离）** | 任务之间无文件重叠；每个任务涉及 ≤ 3 个文件 |
| 4 | **Architecture Compliance（架构合规）** | 遵循 Foundation-First 分层，无跨层违规（如 API 层直接操作 DB） |
| 5 | **Parallel Groups Valid（并行组有效）** | 同组任务无互相依赖；组号连续无间隔 |
| 6 | **Bounded Fan-out（受控展开）** | 总任务数在 2-8 个范围内；超过 8 个需要分批 |

**评分规则：**

| 分数 | 行动 |
|------|------|
| **5-6 / 6** | ✅ 通过，可以进入编码阶段 |
| **3-4 / 6** | ⚠️ 向用户展示警告项，修复后再继续 |
| **< 3 / 6** | ❌ 重新拆解，当前方案不可接受 |

---

## Phase 6: 输出任务列表

### 6.1 输出格式

按以下结构输出完整的任务列表：

```markdown
# [模块名] 任务拆解

> 目标：{Phase 2 中的一句话目标}
> 设计文档：{设计文档路径}
> 总任务数：{N} | 预估并行组：{M}
> Readiness Score：{X}/6

## 执行总览

| 任务 | 并行组 | 依赖 | 复杂度 | 涉及文件数 |
|------|--------|------|--------|-----------|
| T1: xxx | 1 | — | Low | 2 |
| T2: xxx | 2 | T1 | Medium | 3 |
| ... | | | | |

## 详细任务

### T1: {名称}
（完整的任务结构，见 Phase 4.2）

### T2: {名称}
...

## Replan 触发条件
- 任何子任务连续失败 3 次
- 发现设计文档未覆盖的边界情况
- 实际文件变更超出预期范围
```
每个子任务执行完成后，由 implement Skill 负责执行对齐检查（verify against design doc）。本 Skill 不负责执行阶段的监控。

### 6.2 呈现给用户

输出任务列表后，明确告知用户：

1. 任务总数和并行组数
2. Readiness Score 及不满足的项（如有）
3. 需要特别注意的风险点（DRY 提示、复杂度 High 的任务）
4. 建议的执行方式（串行逐个 or 按并行组并发）

等待用户确认后，才进入编码阶段。

---

## 异常处理

| 场景 | 处理方式 |
|------|---------|
| 设计文档不存在或不完整 | 停止拆解，提示用户先完成设计文档（建议使用统一版 `write-design` Skill，并明确 frontend / backend 目标） |
| 拆解后超过 8 个任务 | 考虑按功能模块分批，每批 ≤ 8 个。先完成第一批，再拆解后续批次 |
| 无法消除前向依赖 | 向用户说明冲突，讨论是否需要调整设计文档的接口边界 |
| DRY Check 发现大量重复 | 在任务列表前增加一个"评估复用"任务，先确定复用策略再实现 |
| 用户要求跳过某些步骤 | 允许跳过 DRY Check 和并行组分配，但 Readiness Score 门禁不可跳过 |

---

## 理论依据

本 Skill 的设计融合了以下经过验证的行业模式：
- **Upfront Decomposition** — 需求稳定（设计已确认）时前置拆解效率最高
- **Foundation-First** (ln-300-task-coordinator) — 地基优先排序消除前向依赖
- **Readiness Gating** (ln-300-task-coordinator) — 多维质量门禁防止低质量计划流入执行
- **DRY Check** (ln-301-task-creator) — 在编码前预防代码重复
- **ADaPT** (Prasad et al., NAACL 2024) — 失败时按需递归拆解的 replan 机制
- **[Time Horizon & Half-Life Model](https://metr.org/time-horizons/)** (METR 2025 + Toby Ord 2025) — AI agent 成功率随任务时长指数衰减（任务时长翻倍 → 成功率平方级下降），原子任务的自包含性是对抗这一衰减的核心手段
