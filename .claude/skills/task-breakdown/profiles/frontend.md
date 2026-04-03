# Frontend Profile

供 task-breakdown Skill 在 target=frontend 时加载。
定义前端任务拆解所需的实现维度、分层模型和验证命令。

---

## 实现维度表

从设计文档中，按以下维度逐一列出需要实现的单元：

| 维度 | 示例 |
|------|------|
| 类型/接口定义 | props type, API response type, state shape |
| API 对接层 | API client function, custom hook (`useXxx`) |
| 状态管理 | store / context / reducer |
| UI 组件 | 基础组件、业务组件、页面组件 |
| 路由/入口 | route 定义、页面注册、lazy loading |
| 测试 | 对应的 `.test.tsx` / `.spec.ts` 文件 |

---

## Foundation-First 分层模型

```
Layer 1: 类型/接口定义（共享类型、API 契约类型）
Layer 2: API 对接层（API client、data fetching hook）
Layer 3: 状态管理（store / context / reducer）
Layer 4: UI 组件（基础组件 → 业务组件）
Layer 5: 页面/路由（页面组装、route 注册、lazy loading）
```

---

## 跨层违规示例

以下模式视为 Architecture Compliance 不通过：

- 页面组件直接调用 fetch/axios（跳过 API 对接层）
- UI 组件直接操作全局 store（应通过 props 或 hook 注入）
- 路由文件包含业务逻辑（应只做页面组装和 lazy loading）

---

## 示例：会话列表页拆解

```markdown
### T1: 定义会话相关类型和 API 契约

**目标**
定义会话列表所需的 TypeScript 类型（Session, SessionListResponse）
和 API client 函数签名，为后续 UI 组件和状态管理提供类型合约。

**涉及文件**
- `src/types/session.ts` — 新增（Session 类型 + API 响应类型）
- `src/api/session.ts` — 新增（fetchSessions API client 函数）

**依赖**
- 无

**并行组**: 1

**验收标准**
- [ ] Session 类型包含 id, title, updatedAt, messageCount 字段
- [ ] fetchSessions 返回 Promise<SessionListResponse>
- [ ] `/verify` 通过

**验证方法**: command

**复杂度**: Low

**关联设计**
- 设计文档 §2.1: 数据模型

**关联测试用例**
- 无（纯类型定义，测试在 T2 中覆盖）


### T2: 实现会话列表 store 和 data hook

**目标**
实现会话列表的状态管理（zustand store）和数据获取 hook（useSessionList），
支持加载状态、错误处理和刷新。

**涉及文件**
- `src/stores/session-store.ts` — 新增（zustand store）
- `src/hooks/use-session-list.ts` — 新增（data fetching hook）
- `src/hooks/use-session-list.test.ts` — 新增（hook 单元测试）

**依赖**
- T1: 定义会话相关类型和 API 契约 — 需要 Session 类型和 fetchSessions 函数

**并行组**: 2

**验收标准**
- [ ] hook 返回 { sessions, isLoading, error, refresh }
- [ ] 加载中状态和错误状态均有测试覆盖
- [ ] `/verify` 通过

**验证方法**: test

**复杂度**: Medium

**关联设计**
- 设计文档 §2.3: 状态管理

**关联测试用例**
- T5: 正常加载会话列表
- T6: 加载失败展示错误状态
- T7: 手动刷新

**DRY 提示**
> ⚠️ `src/hooks/use-fetch.ts` 中已有通用 data fetching hook。
> 建议：评估是否可以基于 useFetch 封装，避免重复实现 loading/error 状态逻辑。
```
