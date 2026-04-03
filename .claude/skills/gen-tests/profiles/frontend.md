# Frontend Profile — Gen Tests

供 gen-tests Skill 在 target=frontend 时加载。
定义 TypeScript/React 前端三层测试生成所需的 Auto-Discovery、文件结构、惯用模式、命令和 stub 模板。

---

## Auto-Discovery

在生成测试代码前，扫描项目已有的测试风格：

1. **测试框架** — 扫描 `package.json` 确认测试工具链
   ```
   Grep(pattern="vitest|jest|@testing-library", path="package.json")
   ```
2. **命名规范** — 扫描已有的测试文件
   ```
   Glob(glob_pattern="src/**/*.{test,spec}.{ts,tsx}")
   ```
   读取 1-2 个已有测试文件，提取命名模式（`describe/it` vs `test`、文件命名规范等）
3. **目录规范** — 测试文件与源码同目录还是独立 `__tests__/` 目录
4. **配置文件** — 检查 `vitest.config.ts` 或 `jest.config.ts` 中的特殊配置（路径别名、setup 文件等）
5. **MSW 版本** — 检查是否已安装 msw，确认版本（v1 用 `rest`，v2 用 `http`/`ws`）
   ```
   Grep(pattern="\"msw\"", path="package.json")
   ```

---

## 依赖检测与安装

Auto-Discovery 完成后，**在生成任何测试之前**，逐项检测以下依赖。缺失项自动安装，无需询问用户。

### 1. 测试框架依赖

检测 `package.json` 的 `devDependencies`，缺失则安装：

| 依赖 | 用途 | 版本策略 |
|------|------|---------|
| `vitest` | 测试运行器 | 最新稳定版 |
| `@testing-library/react` | 组件渲染与查询 | React 17 → `@12.x`；React 18+ → `@16.x` |
| `@testing-library/user-event` | 用户交互模拟 | React 17 → `@13.x`；React 18+ → `@14.x` |
| `@testing-library/jest-dom` | DOM 断言扩展 | 最新稳定版 |
| `msw` | 网络层 mock（集成测试） | `@2.x`（`http`/`ws` API） |
| `jsdom` | Vitest 浏览器环境模拟 | 最新稳定版 |

**React 版本检测：**

```
Grep(pattern="\"react\":", path="package.json")
# ^17 → @testing-library/react@12, user-event@13
# ^18 → @testing-library/react@16, user-event@14
```

### 2. Vitest 配置文件

检查是否存在 `vitest.config.ts`，缺失则生成。`resolve.alias` 必须与项目 `tsconfig.json` 或 Taro 配置对齐：

```
Grep(pattern="\"@/\":|\"@\":", path="tsconfig.json")
Grep(pattern="alias", path="config/index.ts")
```

### 3. 测试 setup 文件

检查 `src/__tests__/setup.ts` 是否存在，缺失则生成，包含：

- `@testing-library/jest-dom` 导入
- Taro API mock（`@tarojs/taro`：navigateTo、getSystemInfoSync 等）
- i18n mock（`@umu/ukit-lang`：`lang` 直接返回原文）
- `window.matchMedia` mock（PC/M 分流 Hook 依赖）

### 4. package.json scripts

缺失则添加：

```json
{
    "test": "vitest run",
    "test:watch": "vitest",
    "test:unit": "vitest run src/**/*.test.{ts,tsx}",
    "test:integration": "vitest run src/**/*.integration.test.{ts,tsx}"
}
```

### 5. Playwright MCP（E2E 执行依赖）

检查 `~/.claude.json` 中是否存在 `playwright` MCP server：

```
Grep(pattern="playwright", path="~/.claude.json")
```

缺失则添加到 `mcpServers`：

```json
{
    "playwright": {
        "command": "npx",
        "args": ["-y", "@playwright/mcp@latest"]
    }
}
```

添加后提示用户：**"已添加 Playwright MCP 配置，需重启 Claude Code 会话后生效。"**

### 检测流程

```
Auto-Discovery 完成
  → 检测 devDependencies → 缺失则 npm install -D
  → 检测 vitest.config.ts → 缺失则生成
  → 检测 setup.ts → 缺失则生成
  → 检测 package.json scripts → 缺失则添加
  → 检测 Playwright MCP → 缺失则添加配置
  → 开始生成测试
```

---

## 第一层：单元测试（Vitest + React Testing Library）

### 测试范围优先级

| 目标 | 优先级 | 测试方式 |
|------|--------|---------|
| 自定义 Hook | P0 | `renderHook` 独立测试 |
| Redux reducer / action | P0 | 纯函数直接调用 |
| 工具函数 | P0 | 纯函数直接调用 |
| 展示组件（props → UI） | P1 | `render` + query DOM |
| 容器组件 | P2 | mock 子组件，测分流逻辑 |

### 测试文件结构

```typescript
// xxx.test.ts（纯逻辑测试）或 xxx.test.tsx（组件测试）
import { describe, it, expect, vi, beforeEach } from 'vitest';

// ============================================================
// MFT: Minimum Functionality Tests（基本功能验证）
// ============================================================

describe('模块/组件名', () => {
    // 来源：设计文档 §X.X + 测试用例 TN
    it('should 预期行为描述', () => {
        // Arrange
        // Act
        // Assert
    });
});

// ============================================================
// INV: Invariance Tests（等价输入验证）
// ============================================================

describe('模块/组件名 - invariance', () => {
    // ...
});

// ============================================================
// DIR: Directional Expectation Tests（方向性验证）
// ============================================================

describe('模块/组件名 - directional', () => {
    // ...
});
```

**可追溯性注释格式**：

```typescript
// 来源：设计文档 §2.3 + 测试用例 T5
it('should return sessions sorted by updatedAt', () => {
    // ...
});
```

### 惯用模式

#### 纯函数/工具测试

```typescript
import { describe, it, expect } from 'vitest';
import { formatSessionDate } from '../utils/format';

describe('formatSessionDate', () => {
    // 来源：设计文档 §2.1 + T1
    it('should format ISO date to readable string', () => {
        expect(formatSessionDate('2025-03-16T10:30:00Z')).toBe('2025-03-16 10:30');
    });

    // 来源：设计文档 §2.1 + T2
    it('should return fallback for invalid date', () => {
        expect(formatSessionDate('invalid')).toBe('--');
    });
});
```

#### Hook 测试（renderHook）

```typescript
import { describe, it, expect, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { useSessionList } from '../hooks/use-session-list';
import * as api from '../api/session';

describe('useSessionList', () => {
    // 来源：设计文档 §2.3 + T5
    it('should fetch and return sessions', async () => {
        const mockSessions = [{ id: '1', title: 'Test' }];
        vi.spyOn(api, 'fetchSessions').mockResolvedValue({ sessions: mockSessions });

        const { result } = renderHook(() => useSessionList());

        await waitFor(() => {
            expect(result.current.isLoading).toBe(false);
        });
        expect(result.current.sessions).toEqual(mockSessions);
    });
});
```

#### 组件测试（React Testing Library）

```typescript
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { SessionCard } from '../components/SessionCard';

describe('SessionCard', () => {
    const defaultProps = {
        session: { id: '1', title: 'Test Session', updatedAt: '2025-03-16T10:00:00Z', messageCount: 5 },
        onClick: vi.fn(),
    };

    // 来源：设计文档 §2.4 + T8
    it('should render session title and message count', () => {
        render(<SessionCard {...defaultProps} />);
        expect(screen.getByText('Test Session')).toBeInTheDocument();
        expect(screen.getByText('5')).toBeInTheDocument();
    });

    // 来源：设计文档 §2.4 + T9
    it('should call onClick when clicked', async () => {
        render(<SessionCard {...defaultProps} />);
        await userEvent.click(screen.getByRole('button'));
        expect(defaultProps.onClick).toHaveBeenCalledWith('1');
    });
});
```

### 单元测试禁止事项

- 禁止在单元测试中 mock 网络请求（HTTP/WebSocket）— 那是集成测试的事
- 禁止在单元测试中渲染完整页面 — 只测被测组件/Hook 本身

---

## 第二层：集成测试（Vitest + MSW + Testing Library）

### 测试范围

集成测试验证**组件 + 网络 + 状态管理**的协作，不 mock 子组件。

| 场景 | 示例 |
|------|------|
| 页面加载 → API 请求 → 数据渲染 | 进入首页 → 获取场景列表 → 渲染卡片 |
| 用户交互 → 请求 → 状态更新 → UI 响应 | 点击发送 → WebSocket 编码 → 收到回复 → 消息列表更新 |
| 错误处理 | API 500 → 显示错误提示 |
| Loading 状态 | 请求中 → 显示骨架屏 → 数据返回 → 渲染内容 |

### MSW 配置模板（v2.x API）

```typescript
// src/__tests__/mocks/server.ts
import { setupServer } from 'msw/node';
import { handlers } from './handlers';

export const server = setupServer(...handlers);
```

```typescript
// src/__tests__/mocks/handlers.ts
import { http, HttpResponse } from 'msw'; // MSW 2.x — 不要用 v1 的 rest

export const handlers = [
    // 来源：design-home.md §2.1 — 获取场景列表
    http.get('/api/v1/scenes', () => {
        return HttpResponse.json({
            code: 0,
            data: { scenes: [/* 固定测试数据 */] },
        });
    }),
];
```

**WebSocket mock**（MSW 2.x）：

```typescript
import { ws } from 'msw';

const chatSocket = ws.link('wss://your-socket-url');
chatSocket.addEventListener('connection', ({ client }) => {
    client.send(mockProtobufMessage);
});
```

### 集成测试文件结构

```typescript
// xxx.integration.test.tsx
import { setupServer } from 'msw/node';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { handlers } from './__mocks__/handlers';

const server = setupServer(...handlers);

beforeAll(() => server.listen({ onUnhandledRequest: 'error' }));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

describe('Index 页面集成测试', () => {
    // 来源：prd AC-1 — 进入首页显示场景列表
    it('renders scene list after API response', async () => {
        render(<TestProvider><Index /></TestProvider>);
        await waitFor(() => {
            expect(screen.getByText('场景名称')).toBeInTheDocument();
        });
    });
});
```

### MSW Handler 工厂函数

对于复杂接口，提供工厂函数生成不同场景的 mock 数据：

```typescript
export function makeThemeSummaryResponse(overrides?: Partial<ThemeSummary>) {
    return {
        code: 0,
        data: {
            chatbot_type: 2,
            version: 1,
            summary: { scene_total: 10, scene_val: 3, ...overrides },
        },
    };
}
```

### 集成测试禁止事项

- 禁止 mock 子组件（`vi.mock('./ChildComponent')`）— 那是单元测试的事
- 禁止直接 mock `fetch`/`XMLHttpRequest` — 用 MSW 在网络层拦截
- `onUnhandledRequest: 'error'` 必须开启 — 防止意外请求真实后端

### Mock 策略确认

**在生成集成测试前，必须向用户确认 mock 策略：**

| 选项 | 适用场景 |
|------|---------|
| **MSW mock**（推荐） | 大部分场景，不侵入业务代码，可发现序列化问题 |
| **真实后端** | 需验证真实接口契约，需配置测试环境地址 |
| **混合** | HTTP 用 MSW，WebSocket 用真实连接（或反过来） |

将用户选择记录到 integration-testing.log 头部。

---

## 第三层：E2E 测试用例

E2E 用例**不生成可执行代码**，而是生成**结构化可执行步骤文档**，供 Playwright MCP 执行。

### E2E 用例格式

每个用例必须包含以下字段：

```markdown
### E{N}: {用例名称}

**设计文档来源**: §X.X / prd AC-N
**验证目标**: 一句话描述

**前置条件：**
- 环境：H5 / 小程序
- 浏览器宽度：{具体值}px
- 登录状态：{已登录/未登录}
- 测试数据：{具体 chatbot_type/version/测试账号}

**操作步骤与 UI 预期：**

| 步骤 | 操作 | UI 预期 | 交互预期 |
|------|------|---------|---------|
| 1 | 打开页面 `{URL}` | {具体组件}可见，{布局描述} | 无报错 |
| 2 | {操作描述} | {组件名}显示{具体内容} | {交互结果} |

**UI 还原度验证：**

| 组件 | Figma nodeId | 检查项 | 容差 |
|------|-------------|--------|------|
| {组件名} | {nodeId} | 布局、间距、圆角、字号、颜色 | 间距 ±2px，颜色 ±5% |

**成功标准：**
- [ ] {具体可验证的断言 1}
- [ ] {具体可验证的断言 2}

**失败标准：**
- [ ] {具体的失败条件 1}
- [ ] {具体的失败条件 2}
```

### UI 还原度验证（AI 视觉对比）

E2E 用例中的 **UI 还原度验证** 通过多模态 AI 对比 Figma 截图与浏览器截图来完成。

**为什么不用像素对比：** Figma 和浏览器渲染引擎不同，字体抗锯齿、subpixel 差异会导致大量误报。AI 能理解语义差异——字体渲染略不同但视觉效果一致会被正确判定为通过。

**执行步骤：**

1. **获取 Figma 基准图**
   ```
   Figma Desktop MCP → get_screenshot(nodeId="{组件对应的 Figma nodeId}")
   ```

2. **获取浏览器实测图**
   ```
   Playwright MCP → 导航到目标页面 → 截图指定组件区域
   ```

3. **AI 对比两张图**，逐项检查：

   | 检查维度 | 具体对比项 | 容差 |
   |---------|-----------|------|
   | 布局结构 | Flex/Grid 方向、排列顺序、嵌套层级 | 结构必须一致 |
   | 间距 | padding、margin、gap | ±1px |
   | 尺寸 | 组件宽高、最小/最大约束 | ±2px |
   | 颜色 | 背景色、文字色、边框色 | ±5%（HSL 各通道） |
   | 字体 | 字号、字重、行高 | 字号 ±1px，字重必须一致 |
   | 圆角/阴影 | border-radius、box-shadow | 圆角 ±1px |
   | 图标/图片 | 尺寸、位置、是否缺失 | 必须存在且位置正确 |

4. **输出还原度报告**（追加到 e2e-testing.log）：

   ```
   ## UI 还原度验证结果

   | 组件 | Figma nodeId | 结果 | 差异描述 |
   |------|-------------|------|---------|
   | PcStatsPanel | 21:217 | PASS ✅ | — |
   | PcLeaderboard | 21:340 | FAIL ❌ | Tab 下划线颜色偏深(#1890FF → #096DD9)，间距偏大 2px |
   ```

**在 E2E 用例中的位置：** 每个用例的操作步骤完成后、成功标准之前执行 UI 还原度验证。UI 还原度验证的结果也计入成功/失败标准。

**前置条件：**
- 必须有 Figma 设计稿且设计文档中标注了 nodeId
- 必须配置 Figma Desktop MCP 和 Playwright MCP
- 如果缺少 Figma 上下文，跳过 UI 还原度验证，在 log 中标注"视觉验证待 Figma 补充"

### E2E 覆盖要求

| 必须覆盖 | 说明 |
|---------|------|
| 页面首次加载的完整渲染 | 所有组件按设计稿渲染 |
| 核心用户交互路径 | 点击 → 弹窗 → 操作 → 关闭 |
| 条件分支渲染 | PC/M 分流、不同 chatbot_type |
| 响应式断点切换 | 跨越断点时布局变化 |

每个**可交互组件**必须列出：
- **UI 预期**：位置、尺寸范围、文案、层级关系
- **交互预期**：点击/hover/滚动后的行为、状态变化

### 成功/失败标准规则

| 要求 | 示例 |
|------|------|
| 成功标准用 checkbox | `- [ ] PcHomePage 可见且包含 PcStatsPanel` |
| 失败标准明确具体 | `- [ ] 页面显示 M 端组件而非 PcHomePage` |
| 禁止模糊标准 | 禁止"页面正常"、"UI 正确"、"功能正常" |
| 每个标准可被第三方独立判定 | 人或 AI 都能明确判断 pass/fail |

---

## 编译/测试命令

| 用途 | 命令 |
|------|------|
| 类型检查 | `npx tsc --noEmit` |
| 执行全部测试 | `npx vitest run --reporter=verbose` |
| 执行单元测试 | `npx vitest run src/**/*.test.{ts,tsx} --reporter=verbose` |
| 执行集成测试 | `npx vitest run src/**/*.integration.test.{ts,tsx} --reporter=verbose` |

注意：`tsc --noEmit` 同时检查生产代码和测试文件中的类型错误。

---

## Stub 模板

在**目标生产文件**中创建最小 stub（不要创建独立的 stub 文件）：

```typescript
// session.ts — 被测函数的正式文件位置
export interface Session {
    id: string;
    title: string;
    updatedAt: string;
    messageCount: number;
}

// gen-tests stub: implement 阶段填充
export async function fetchSessions(): Promise<{ sessions: Session[] }> {
    throw new Error('not implemented');
}
```

**Stub 规则**：
- 类型定义完整（使测试中的类型引用能通过类型检查）
- 函数体只有 `throw new Error('not implemented')` 或返回空值
- 不包含任何业务逻辑
- 用注释明确标记为 stub

---

## 确定性实现参考

| 做法 | TS/React 实现 |
|------|--------------|
| 固定时间 | `vi.useFakeTimers()` + `vi.setSystemTime(new Date('2025-01-01'))` |
| Mock HTTP | MSW 2.x (`msw/node`) — `http`/`HttpResponse` |
| Mock WebSocket | MSW 2.x (`msw`) — `ws.link()` |
| Mock 模块 | `vi.mock('../api/session')` 或 `vi.spyOn()` |
| 固定随机 | `vi.spyOn(Math, 'random').mockReturnValue(0.5)` |

---

## Log 输出格式

三层测试结果写入与设计文档同目录：

```
docs/{feature}/
├── prd-{name}.md
├── design-{name}.md
├── unit-testing.log        # 单元测试记录
├── integration-testing.log # 集成测试记录
└── e2e-testing.log         # E2E 测试用例记录
```

### unit-testing.log

```
# 单元测试记录
# 生成时间：{YYYY-MM-DD HH:mm}
# 设计文档：{path}
# 框架：Vitest + React Testing Library

## 测试文件清单
{path} — {N} 个测试

## 测试用例清单
| # | 测试函数 | 类型 | 设计文档来源 | 状态 |
|---|---------|------|------------|------|
| 1 | it('should ...') | MFT | §1.3 | RED ❌ |

## Anti-Pattern 检查
- [x] 无 tautological assert
- [x] 无 weak assert
- [x] 无 flaky source

## Verify RED 结果
执行命令：npx vitest run --reporter=verbose
失败数：{N}/{N}
全部失败原因：stub 未实现 ✅
```

### integration-testing.log

```
# 集成测试记录
# 生成时间：{YYYY-MM-DD HH:mm}
# 设计文档：{path}
# 框架：Vitest + MSW 2.x + React Testing Library
# Mock 策略：{用户选择}

## MSW Handlers
| 接口 | 方法 | Mock 数据来源 |
|------|------|-------------|
| /api/v1/scenes | GET | 固定测试数据 |

## 测试用例清单
| # | 测试函数 | 覆盖场景 | 设计文档来源 | 状态 |
|---|---------|---------|------------|------|
| 1 | it('renders ...') | 页面加载→数据渲染 | prd AC-1 | RED ❌ |

## Verify RED 结果
{同上}
```

### e2e-testing.log

```
# E2E 测试用例记录
# 生成时间：{YYYY-MM-DD HH:mm}
# 设计文档：{path}
# 执行方式：Playwright

## 用例清单
| # | 用例名称 | 前置条件 | 步骤数 | 成功标准数 | 状态 |
|---|---------|---------|--------|-----------|------|
| E1 | PC 布局分流 | 宽度>=1200px | 3 | 4 | PENDING ⏳ |

## 详细用例
{按 E2E 用例格式的完整用例}
```

---

## 默认风格

如果项目无已有测试可参考：

```
框架: Vitest + @testing-library/react
命名: 单元 {name}.test.ts(x)，集成 {name}.integration.test.ts(x)
目录: 就近放置（与源文件同目录）
断言: expect (vitest)
MSW: 2.x (http/HttpResponse/ws)
Taro mock: __mocks__/@tarojs/taro.ts
```
