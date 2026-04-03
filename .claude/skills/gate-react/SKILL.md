---
name: gate-react
description: Use when designing React components, reviewing React design proposals, or code-reviewing React implementations. Triggers on component architecture decisions, props API design, state management patterns, and React-specific performance concerns.
---

# Gate React

React 组件质量门禁——在设计、设计 Review、Code Review 三个阶段系统化检查组件质量。

**核心原则：** 优秀的 React 组件 = 单一职责 + 最小 Props API + 可组合 + 可测试。每次违反都必须有明确理由。

## When to Use

- 设计 React 组件结构和 Props API 时
- Review 他人的 React 组件设计方案时
- Code Review React 实现代码时
- 重构 React 组件前评估现状时

## 质量检查清单

按以下 7 个维度逐一检查，**不可跳过任何维度**。每个维度标注 P0（必须修复）/ P1（强烈建议）/ P2（建议优化）。

### 1. 单一职责（SRP）

| 检查项 | 严重度 |
|--------|--------|
| 组件是否同时处理 UI 渲染和数据获取？ | P0 |
| 组件是否管理了超过 3 个不相关的 state？ | P0 |
| useEffect 中是否混合了多个不相关副作用？ | P1 |
| 组件代码是否超过 150 行（不含类型定义）？ | P1 |

**修复模式：** 数据逻辑 → 自定义 Hook；UI 子区域 → 子组件；副作用 → 独立 useEffect。

### 2. Props 设计

| 检查项 | 严重度 |
|--------|--------|
| 是否存在 `any` 类型的 prop？ | P0 |
| 布尔 prop 是否过多（>3 个布尔控制渲染分支）？ | P1 |
| 是否使用字符串字面量而非枚举/联合类型？ | P1 |
| 回调 prop 命名是否以 `on` 开头？ | P2 |
| 可选 prop 是否有合理默认值？ | P2 |

**设计原则：**
- Props 是组件的 API——最小化、类型严格、语义清晰
- 优先用 `children` 和 render props 代替大量配置 prop
- 区分受控/非受控模式，不要混用

### 3. 类型安全

| 检查项 | 严重度 |
|--------|--------|
| 是否使用 `as` 断言代替区分联合类型（discriminated union）？ | P0 |
| 事件处理是否有正确的事件类型？ | P1 |
| 泛型组件是否正确传递类型参数？ | P1 |

**正确做法——区分联合类型：**

```tsx
// ❌ BAD: 用 as 断言，运行时不安全
const content = payload as ITextPayload;

// ✅ GOOD: 区分联合类型，编译器自动收窄
type IMessage =
    | { type: 'text'; payload: { text: string } }
    | { type: 'image'; payload: { url: string; width: number; height: number } };

function renderContent(msg: IMessage) {
    switch (msg.type) {
        case 'text': return <span>{msg.payload.text}</span>; // 自动收窄
        case 'image': return <img src={msg.payload.url} />;  // 自动收窄
    }
}
```

### 4. 性能

| 检查项 | 严重度 |
|--------|--------|
| 列表渲染是否使用 `index` 作为 key？ | P0 |
| 长列表（>50 项）是否考虑虚拟化？ | P1 |
| 频繁渲染的子组件是否使用 `React.memo`？ | P1 |
| 回调是否在渲染中创建新引用（内联匿名函数传给 memo 子组件）？ | P1 |
| 昂贵计算是否使用 `useMemo`？ | P2 |

**关键判断：** 不要盲目 memo 一切。只在以下条件同时满足时使用 memo：
1. 父组件频繁重渲染
2. 子组件渲染开销大或接收引用类型 prop

### 5. 可组合性

| 检查项 | 严重度 |
|--------|--------|
| 组件是否"写死"了只能在一个场景使用？ | P1 |
| 是否可以通过 children/slot 模式扩展？ | P1 |
| 共享 UI（如 Menu、Modal）是否内联在业务组件中？ | P1 |

**模式：** 共享 UI 提取为独立组件，通过 Portal 或 Context 挂载到合适位置，而非内联在每个使用者中。

### 6. 状态管理

| 检查项 | 严重度 |
|--------|--------|
| 同一数据是否同时存在于本地 state 和全局 store？ | P0 |
| 是否用 `useState` 同步 props（`useEffect(() => setState(prop), [prop])`）？ | P0 |
| 派生数据是否存入 state 而非直接计算？ | P1 |
| 状态是否可以提升或下沉到更合适的层级？ | P2 |

**原则：** 单一数据源。要么全局 store，要么本地 state，不要双写。Props 同步到 state 几乎总是错误的——直接用 props 或用 `key` 重置组件。

### 7. 副作用与可测试性

| 检查项 | 严重度 |
|--------|--------|
| useEffect 依赖数组是否完整且正确？ | P0 |
| 副作用是否有清理函数（定时器、订阅、事件监听）？ | P0 |
| 副作用逻辑是否可以提取到自定义 Hook 中独立测试？ | P1 |
| 组件是否可以通过 props 注入依赖（而非内部硬编码）？ | P2 |

## Review 输出格式

Review 结果必须按以下结构输出：

```
## React 质量门禁 Review

### P0 问题（必须修复）
- [维度] 具体问题描述 → 修复建议

### P1 问题（强烈建议）
- [维度] 具体问题描述 → 修复建议

### P2 问题（建议优化）
- [维度] 具体问题描述 → 修复建议

### 亮点
- 做得好的地方（正面反馈同样重要）
```

## 设计阶段检查流程

设计组件时，按以下顺序思考：

1. **定义职责边界** → 这个组件只做什么？不做什么？
2. **设计数据模型** → 用区分联合类型，而非 `as` 断言
3. **设计 Props API** → 最小化、类型严格、语义清晰
4. **决定状态归属** → 本地 state vs 全局 store vs 派生计算
5. **规划组合结构** → 哪些部分应该是独立子组件或 Hook？
6. **评估性能需求** → 列表大小、渲染频率、是否需要 memo/虚拟化

## 常见反模式速查

| 反模式 | 问题 | 正确做法 |
|--------|------|----------|
| God Component | 一个组件 500+ 行，什么都做 | 拆分为容器组件 + 展示组件 + Hook |
| Props 同步 State | `useEffect(() => setX(prop), [prop])` | 直接用 prop，或用 `key` 重置 |
| 双重数据源 | 本地 state + Redux 存同一份数据 | 选择一个，保持单一数据源 |
| 类型断言滥用 | 到处 `as SomeType` | 使用区分联合类型让编译器自动收窄 |
| 内联共享 UI | Menu/Modal 写在每个使用者内部 | 提取为独立组件 + Portal |
| 盲目 memo | 给每个组件都加 React.memo | 只在父组件频繁重渲染 + 子组件开销大时使用 |
| index 作 key | `list.map((item, i) => <X key={i} />)` | 使用稳定唯一标识（如 id） |
| useEffect 混搭 | 一个 effect 里 fetch + subscribe + track | 每个副作用独立一个 useEffect |

## Red Flags — 立即停下检查

遇到以下情况，**立即暂停**，对照清单重新检查：

- 组件超过 200 行且没有拆分子组件或 Hook
- 超过 8 个 `useState` 在同一个组件中
- Props 中出现 `any` 类型
- `useEffect` 依赖数组为空但内部引用了外部变量
- 同一份数据同时存在于 `useState` 和 Redux store
- `as` 类型断言出现在 switch/if 分支中（应该用区分联合类型）
