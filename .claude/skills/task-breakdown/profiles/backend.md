# Backend Profile

供 task-breakdown Skill 在 target=backend 时加载。
定义后端任务拆解所需的实现维度、分层模型和验证命令。

---

## 实现维度表

从设计文档中，按以下维度逐一列出需要实现的单元：

| 维度 | 示例 |
|------|------|
| 接口/类型定义 | `Provider` interface, `Config` struct |
| 核心实现 | `OpenAIProvider.Chat()` method |
| 注册/集成 | 在 registry 中注册新 provider |
| 配置支持 | 配置解析、默认值、验证 |
| 测试 | 对应的 `_test.go` 文件 |

---

## Foundation-First 分层模型

```
Layer 1: 类型/接口定义（被其他所有层依赖）
Layer 2: 底层实现（repository / provider / adapter）
Layer 3: 业务逻辑（service / manager / orchestrator）
Layer 4: 对外接口（API handler / CLI command / gateway）
Layer 5: 集成注册（wire / registry / config binding）
```

---

## 跨层违规示例

以下模式视为 Architecture Compliance 不通过：

- API handler 直接调用 repository（跳过 service 层）
- CLI command 直接操作数据库（跳过业务逻辑层）
- 注册层包含业务逻辑（应只做 wire/binding）

---

## 示例：LLM Provider 模块拆解

```markdown
### T1: 定义 Provider 接口和公共类型

**目标**
定义 LLM Provider 的统一接口（ChatProvider / CompleteProvider）和
公共数据类型（Message, ChatRequest, ChatResponse 等），
为后续各 provider 实现提供编程合约。

**涉及文件**
- `internal/llm/provider.go` — 新增（接口 + 公共类型定义）

**依赖**
- 无

**并行组**: 1

**验收标准**
- [ ] 接口包含 Chat() 和 Complete() 方法签名
- [ ] Message 类型支持 system/user/assistant 三种 role
- [ ] `/verify` 通过

**验证方法**: command

**复杂度**: Low

**关联设计**
- 设计文档 §1.2: 接口设计

**关联测试用例**
- 无（纯定义，测试在 T2 中覆盖）


### T2: 实现 OpenAI-compatible Provider

**目标**
实现基于 OpenAI Chat Completions API 的 Provider，
支持流式和非流式两种调用模式，覆盖 OpenAI/Groq/xAI 等兼容服务。

**涉及文件**
- `internal/llm/openai.go` — 新增（OpenAIProvider 实现）
- `internal/llm/openai_test.go` — 新增（单元测试）

**依赖**
- T1: 定义 Provider 接口和公共类型 — 需要 ChatProvider 接口和 Message 类型

**并行组**: 2

**验收标准**
- [ ] 非流式调用返回完整 ChatResponse
- [ ] 流式调用通过 channel 逐 token 返回
- [ ] HTTP 错误（401/429/500）有明确的错误处理
- [ ] `/verify` 通过

**验证方法**: test

**复杂度**: Medium

**关联设计**
- 设计文档 §1.4: 核心逻辑 — OpenAI 调用流程

**关联测试用例**
- T1: 正常非流式调用
- T2: 正常流式调用
- T3: API Key 无效（401）
- T4: 速率限制（429）重试

**DRY 提示**
> ⚠️ `internal/gateway/http_client.go` 中已有 HTTP 重试逻辑。
> 建议：复用已有的 RetryableClient，避免重复实现退避策略。

**实现提示**
- 使用 `net/http` 标准库，不引入第三方 HTTP client
- Mock HTTP server 用 `net/http/httptest` 实现
```
