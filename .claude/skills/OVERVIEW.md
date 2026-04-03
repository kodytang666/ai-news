# Skills 总览

本文档汇总了所有可用的技能（Skills），帮助快速了解每个技能的用途和触发条件。

---

## 技能列表

| 技能名称 | 作用 | 触发条件 |
|---------|------|---------|
| **brainstorming** | 通过协作对话将想法转化为完整的设计和规范 | 在任何创意工作之前**必须**使用 - 创建功能、构建组件、添加功能或修改行为 |
| **dispatching-parallel-agents** | 当有多个无关的失败或任务时，分派独立的代理并行调查解决 | 面对 2+ 个独立任务，可以在没有共享状态或顺序依赖的情况下工作 |
| **executing-plans** | 加载计划，批量执行任务，在批次之间进行检查点审查 | 有书面实施计划需要在单独的会话中执行并带有审查检查点 |
| **figma-to-code** | 从 Figma 设计稿生成像素级还原的高质量前端代码 | 用户使用 Figma MCP 读取设计稿、要求还原设计稿、生成 UI 代码、切图转代码 |
| **finishing-a-development-branch** | 通过提供合并、PR或清理等结构化选项来指导完成开发工作 | 实现完成、所有测试通过，需要决定如何集成工作 |
| **receiving-code-review** | 技术性评估代码审查反馈，要求技术严谨性和验证，而非盲目同意 | 接收代码审查反馈时，在实施建议之前，特别是反馈不清楚或技术上有问题时 |
| **requesting-code-review** | 分派代码审查子代理，在问题级联之前捕获问题 | 完成任务、实现主要功能或合并前验证工作是否符合要求 |
| **subagent-driven-development** | 通过为每个任务分派新的子代理来执行计划，每个任务后进行两阶段审查（规格合规 + 代码质量） | 在当前会话中执行具有独立任务的实施计划 |
| **systematic-debugging** | 系统化调试方法论：先找根因再修复，避免随机修复 | 遇到任何 bug、测试失败或意外行为时，在提出修复**之前** |
| **test-driven-development** | 测试驱动开发：先写测试，看着它失败，然后写最少代码使其通过 | 实现任何功能或修复 bug 时，在编写实现代码**之前** |
| **using-git-worktrees** | 创建隔离的 Git 工作树，智能选择目录并进行安全验证 | 开始需要与当前工作区隔离的功能工作，或在执行实施计划之前 |
| **using-superpowers** | 建立如何查找和使用技能的规则，要求在任何响应前先调用技能 | 开始**任何**对话时 - 即使只有 1% 的可能性适用也必须调用 |
| **verification-before-completion** | 在声称工作完成之前运行验证命令并确认输出，证据先于断言 | 即将声称工作已完成、修复或通过时，在提交或创建 PR **之前** |
| **writing-plans** | 编写全面的实施计划，假设工程师对代码库没有任何上下文 | 有规格或需求用于多步骤任务时，在接触代码**之前** |
| **writing-skills** | 创建、编辑和测试技能文档，本质上是将 TDD 应用于流程文档 | 创建新技能、编辑现有技能或在部署前验证技能是否有效 |

---

## 技能分类

### 🔄 流程/工作流技能

完整的开发工作流程：

```
brainstorming → writing-plans → using-git-worktrees → subagent-driven-development/executing-plans → finishing-a-development-branch
```

| 技能 | 阶段 | 说明 |
|-----|------|------|
| `brainstorming` | 构思 | 将模糊的想法转化为清晰的设计规范 |
| `writing-plans` | 规划 | 将设计规范转化为可执行的实施计划 |
| `using-git-worktrees` | 准备 | 创建隔离的工作环境 |
| `subagent-driven-development` | 执行（同会话） | 在当前会话中执行计划，每任务一个子代理 |
| `executing-plans` | 执行（跨会话） | 在单独会话中批量执行计划 |
| `finishing-a-development-branch` | 收尾 | 合并、PR 或清理工作分支 |

### ✅ 质量保证技能

确保代码质量的技能：

| 技能 | 用途 |
|-----|------|
| `test-driven-development` | 先写测试再写代码，确保代码可测试 |
| `systematic-debugging` | 系统化定位问题根因，避免盲目修复 |
| `verification-before-completion` | 完成前必须运行验证，证据先于断言 |
| `requesting-code-review` | 主动请求代码审查 |
| `receiving-code-review` | 正确处理审查反馈 |

### 🎨 专业领域技能

特定领域的专业技能：

| 技能 | 领域 |
|-----|------|
| `figma-to-code` | 前端开发 - 设计稿转代码 |

### ⚙️ 元技能

关于如何使用和创建技能的技能：

| 技能 | 用途 |
|-----|------|
| `using-superpowers` | 技能使用指南 - 如何发现和调用技能 |
| `writing-skills` | 技能编写指南 - 如何创建新技能 |
| `dispatching-parallel-agents` | 并行代理调度 - 多任务并行处理 |
