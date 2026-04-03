---
name: gen-tests
description: >
  从设计文档生成三层测试（单元/集成/E2E）。当 task-breakdown 完成后、
  implement 之前使用。覆盖场景：测试生成、TDD Red、测试先行、
  从规格推导测试、编写失败测试。即使用户只说"写测试"或"开始 TDD"，
  也应触发此 Skill。
args:
  --target:
    type: enum
    values: [frontend, backend, fullstack]
    required: false
    description: >
      指定本次测试生成的技术栈方向。未指定时从设计文档和任务上下文自动检测。
tags:
  - coding
  - testing
  - tdd
user_invocable: true
---

# Gen Tests — 三层测试生成

从 PRD、设计文档、Figma 上下文和现有代码推导出三层测试：
- **单元测试** — 独立验证函数/Hook/组件
- **集成测试** — 验证组件 + 网络 + 状态管理协作
- **E2E 测试用例** — 详细的可执行步骤文档（供 Playwright 或 AI Agent 执行）

**铁律：没有亲眼看到测试失败，就不知道它是否在测正确的东西。**

具体技术栈的测试模式、代码示例、命令和 log 格式见 `profiles/{target}.md`。

---

## Phase 0: 收集上下文

### 0.1 必读文档

| 输入源 | 提取内容 | 缺失处理 |
|--------|---------|---------|
| **PRD** (`docs/{feature}/prd-*.md`) | 功能需求、验收标准 | 停止，提示补全 |
| **设计文档** (`docs/{feature}/design-*.md`) | 接口设计、数据结构、测试用例表 | 停止，提示补全 |
| **Figma 设计稿**（通过 MCP 或 UI 文档） | 组件视觉结构、交互细节 | 可选，E2E 细节会减少 |
| **现有代码**（老项目迭代） | 已有组件/Hook/类型定义 | 扫描被测文件目录 |

### 0.2 确定 target & 加载 profile

如果用户传入了 `--target`，直接使用。否则自动检测：

| 信号 | 判定 |
|------|------|
| 文件路径含 `.tsx`、`src/components/`、`src/pages/` | frontend |
| 文件路径含 `.go`、`internal/`、`cmd/`、`pkg/` | backend |
| 两侧都涉及 | fullstack（同时加载两份 profile） |

读取 `profiles/{target}.md`，按其中的 Auto-Discovery、惯用模式、命令执行后续步骤。

### 0.3 询问用户：mock 策略

**必须在生成集成测试前向用户确认：**

> 集成测试的网络请求使用什么策略？
> 1. **Mock**（推荐）— 网络层拦截，不侵入业务代码
> 2. **真实后端** — 连接测试环境 API
> 3. **混合** — HTTP mock，WebSocket 真实（或反过来）

### 0.4 Auto-Discovery

按 **profile 中的 Auto-Discovery 步骤** 扫描项目测试惯例。生成的测试必须与已有风格一致。

---

## Phase 1: 单元测试

### 1.1 从设计文档推导（CheckList 三分类法）

| 类型 | 缩写 | 规则 |
|------|------|------|
| **Minimum Functionality Test** | MFT | 每个用例必生成，按"输入→期望行为"转换 |
| **Invariance Test** | INV | 接口对大小写不敏感、做 trim/normalize、多种等价格式时生成 |
| **Directional Expectation Test** | DIR | 有数值阈值、排序/优先级语义时生成 |

### 1.2 可追溯性

> **每个测试断言都必须追溯到设计文档中的具体条款。**

无法追溯的测试 → 不写。不凭"感觉应该测"添加。

### 1.3 Anti-Pattern 防护

| Anti-Pattern | 修正 |
|-------------|------|
| Tautological Assert — expected 调用被测函数 | 改硬编码常量 |
| Weak Assert — 只检查非空/无错 | 补具体值断言 |
| Mock-Testing-Mock — 断言 mock 调用而非输出 | 断言实际输出值 |
| Flaky Source — 非确定性数据 | 注入固定值 |
| God Test — 一个测试超 3 个断言 | 拆分 |
| No Source Tracing — 无来源标注 | 补充或删除 |

### 1.4 Verify RED

1. 在目标生产文件创建最小 stub（格式见 profile）
2. 运行测试（命令见 profile）
3. 确认全部**失败**，原因是 stub 未实现，不是编译/导入错误
4. 如有测试立刻通过 → 审查是否在测已有行为，是则删除

---

## Phase 2: 集成测试

验证**多模块协作**：组件 + 网络 + 状态管理。

具体的 mock 工具、handler 模板、文件结构和命名规范见 profile。

**层级隔离原则：**
- 集成测试**禁止** mock 子组件（那是单元测试的事）
- 单元测试**禁止** mock 网络请求（那是集成测试的事）

---

## Phase 3: E2E 测试用例

生成**结构化可执行步骤文档**，不生成自动化代码。

**每个用例必须包含：**
- 前置条件（环境、窗口尺寸、登录状态、测试数据）
- 操作步骤 + 每步 UI/交互预期表格
- checkbox 格式的成功标准
- 明确的失败标准

**覆盖要求：** 每个页面级组件至少一个 E2E 用例；每个可交互组件必须有 UI 预期和交互预期。

**禁止模糊标准：** "页面正常"、"UI 正确"不是标准。每个标准可被第三方独立判定。

具体格式模板见 profile。

---

## Phase 4: 质量门禁 & 输出

### 4.1 前置门禁：Verify RED

- 单元测试：全部失败，原因是 stub 未实现
- 集成测试：全部失败，原因是 stub 未实现
- E2E 用例：格式完整，每个用例有成功/失败标准

### 4.2 Test Quality Score

| # | 维度 |
|---|------|
| 1 | **Coverage** — 设计文档每个条目都有对应测试 |
| 2 | **Traceability** — 每个测试标注设计文档来源 |
| 3 | **Assertion Strength** — 无 tautological/weak assert |
| 4 | **Determinism** — 无非确定性数据源 |
| 5 | **Style Consistency** — 与项目已有风格一致 |
| 6 | **Three-Layer Separation** — 单元/集成/E2E 边界清晰 |

**6/6**：通过。**4-5/6**：修正后继续。**<4/6**：重新生成。

### 4.3 输出到 log 文件

结果**必须**写入与设计文档同目录的 log 文件。具体格式见 profile。

```
docs/{feature}/
├── prd-{name}.md
├── design-{name}.md
├── unit-testing.log
├── integration-testing.log
└── e2e-testing.log
```

### 4.4 输出报告

```
## Gen-Tests 完成报告

- 设计文档：{path}
- 单元测试：{N} 个（MFT: {x}, INV: {y}, DIR: {z}）→ unit-testing.log
- 集成测试：{N} 个 → integration-testing.log
- E2E 用例：{N} 个 → e2e-testing.log
- Test Quality Score：{X}/6
- Verify RED：单元 {N}/{N} 失败 ✅ | 集成 {N}/{N} 失败 ✅
```

---

## 异常处理

| 场景 | 处理 |
|------|------|
| 设计文档缺少测试用例表 | 停止，提示补全 |
| 项目无测试基础设施 | 提示安装依赖，给出配置模板 |
| 用户只需要某一层 | 允许 `--layer unit/integration/e2e` |
| 某些测试立刻通过 | 审查是否在测已有行为，是则删除 |
| E2E 缺 Figma 上下文 | UI 预期仅含功能性断言，标注"视觉细节待补充" |

---

## 禁止行为

| 禁止 | 理由 |
|------|------|
| 跳过 Verify RED | 不看测试失败就不知道在测什么 |
| 写实现代码（除 stub） | Red 阶段，实现属于 Green |
| 单元测试 mock 网络 | 层级隔离，那是集成测试的事 |
| 集成测试 mock 子组件 | 层级隔离，那是单元测试的事 |
| E2E 用模糊标准 | "页面正常"不是标准 |
| 不输出 log 文件 | 测试记录必须持久化 |
| 不问用户 mock 策略 | 用户有权选择 |
| 添加无设计文档依据的测试 | 测试必须可追溯 |
