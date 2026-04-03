# Backend Profile — Gen Tests

供 gen-tests Skill 在 target=backend 时加载。
定义 Go 后端测试生成所需的 Auto-Discovery、文件结构、惯用模式、命令和 stub 模板。

---

## Auto-Discovery

在生成测试代码前，扫描项目已有的测试风格：

1. **测试框架** — 扫描 `go.mod` 确认是否使用第三方断言库
   ```
   Grep(pattern="testify|gomega|gocheck", path="go.mod")
   ```
2. **命名规范** — 扫描已有的 `_test.go` 文件
   ```
   Glob(glob_pattern="opengiraffe/**/*_test.go")
   ```
   读取 1-2 个已有测试文件，提取命名模式（`TestXxx`、table-driven 风格等）
3. **目录规范** — 测试文件与源码同目录（Go 标准做法）

---

## 测试文件结构

```go
package xxx_test  // 使用外部测试包，强制通过公共 API 测试

import (
    "testing"
    // 项目已有的断言库（如 testify），或标准库
)

// ============================================================
// MFT: Minimum Functionality Tests（基本功能验证）
// ============================================================

// TestXxx_Scenario_ExpectedBehavior 验证 ...
// 来源：设计文档 §X.X + 测试用例 TN
func TestXxx_Scenario_ExpectedBehavior(t *testing.T) {
    // Arrange
    // Act
    // Assert
}

// ============================================================
// INV: Invariance Tests（等价输入验证）
// ============================================================

// ...

// ============================================================
// DIR: Directional Expectation Tests（方向性验证）
// ============================================================

// ...
```

**可追溯性注释格式**：

```go
// TestOpenAIProvider_Chat_Success 验证非流式调用返回完整响应
// 来源：设计文档 §1.4 + 测试用例 T1
func TestOpenAIProvider_Chat_Success(t *testing.T) {
    // ...
}
```

---

## 惯用模式

### Table-Driven Tests

当同一个函数有 3+ 个测试用例时使用：

```go
func TestProviderName_Validate(t *testing.T) {
    tests := []struct {
        name    string
        input   string
        wantErr bool
        source  string // 设计文档来源
    }{
        {
            name:    "valid openai provider",
            input:   "openai",
            wantErr: false,
            source:  "设计文档 §1.2 + T1",
        },
        {
            name:    "empty provider name rejected",
            input:   "",
            wantErr: true,
            source:  "设计文档 §1.2 + T2",
        },
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            err := Validate(tt.input)
            if (err != nil) != tt.wantErr {
                t.Errorf("Validate(%q) error = %v, wantErr %v", tt.input, err, tt.wantErr)
            }
        })
    }
}
```

### httptest 模拟 HTTP 服务

测试 HTTP 客户端（如 LLM Provider）时，用 `httptest.NewServer` 返回固定响应。

```go
func TestOpenAIProvider_Chat(t *testing.T) {
    server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        w.Header().Set("Content-Type", "application/json")
        w.WriteHeader(http.StatusOK)
        fmt.Fprint(w, `{"choices": [{"message": {"content": "Hello"}}]}`)
    }))
    defer server.Close()

    provider := NewOpenAIProvider(Config{BaseURL: server.URL, APIKey: "test-key"})
    resp, err := provider.Chat(ChatRequest{
        Messages: []Message{{Role: "user", Content: "Hi"}},
    })

    if err != nil {
        t.Fatalf("unexpected error: %v", err)
    }
    if resp.Content != "Hello" {
        t.Errorf("got content %q, want %q", resp.Content, "Hello")
    }
}
```

**何时用**：任何涉及 HTTP 调用的测试。`server.URL` 替代真实 endpoint，确保隔离和确定性。

### HTTP 错误场景（table-driven + httptest）

```go
func TestOpenAIProvider_Chat_Errors(t *testing.T) {
    tests := []struct {
        name       string
        statusCode int
        body       string
        wantErrMsg string
        source     string
    }{
        {"401 unauthorized", http.StatusUnauthorized, `{"error":{"message":"Invalid API key"}}`, "unauthorized", "§1.4+T3"},
        {"429 rate limited", http.StatusTooManyRequests, `{"error":{"message":"Rate limit exceeded"}}`, "rate limit", "§1.4+T4"},
        {"500 server error", http.StatusInternalServerError, `{"error":{"message":"Internal error"}}`, "server error", "§1.4+T5"},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
                w.WriteHeader(tt.statusCode)
                fmt.Fprint(w, tt.body)
            }))
            defer server.Close()

            provider := NewOpenAIProvider(Config{BaseURL: server.URL, APIKey: "key"})
            _, err := provider.Chat(ChatRequest{})

            if err == nil {
                t.Fatal("expected error, got nil")
            }
            if !strings.Contains(err.Error(), tt.wantErrMsg) {
                t.Errorf("error %q should contain %q", err.Error(), tt.wantErrMsg)
            }
        })
    }
}
```

### Interface Compliance Test（编译时断言）

```go
var _ ChatProvider = (*OpenAIProvider)(nil)
```

放在测试文件顶部。实现缺少方法时编译即失败。

### Helper 函数

```go
func newTestProvider(t *testing.T, handler http.HandlerFunc) (*OpenAIProvider, *httptest.Server) {
    t.Helper()
    server := httptest.NewServer(handler)
    t.Cleanup(func() { server.Close() })
    return NewOpenAIProvider(Config{BaseURL: server.URL, APIKey: "test-key"}), server
}
```

`t.Helper()` 使错误信息指向调用方。`t.Cleanup()` 替代 `defer`，确保子测试也能正确清理。

### 错误类型断言

设计文档定义了特定错误类型时：

```go
func TestProvider_Chat_ReturnsDomainError(t *testing.T) {
    // ... setup ...
    _, err := provider.Chat(req)

    var apiErr *APIError
    if !errors.As(err, &apiErr) {
        t.Fatalf("expected *APIError, got %T: %v", err, err)
    }
    if apiErr.StatusCode != 429 {
        t.Errorf("status code = %d, want 429", apiErr.StatusCode)
    }
}
```

### Context 取消测试

设计文档要求支持 context 取消时：

```go
func TestProvider_Chat_RespectsContextCancel(t *testing.T) {
    server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        time.Sleep(5 * time.Second)
    }))
    defer server.Close()

    provider := NewOpenAIProvider(Config{BaseURL: server.URL})
    ctx, cancel := context.WithTimeout(context.Background(), 50*time.Millisecond)
    defer cancel()

    _, err := provider.ChatWithContext(ctx, ChatRequest{})
    if !errors.Is(err, context.DeadlineExceeded) {
        t.Errorf("expected context.DeadlineExceeded, got %v", err)
    }
}
```

---

## 编译/测试命令

| 用途 | 命令 |
|------|------|
| 编译检查（只编译不执行） | `go test -run=^$ ./path/to/pkg/...` |
| 执行测试 | `go test ./path/to/pkg/... -v -count=1` |

注意：不能用 `go build` 做编译检查——它不编译 `_test.go` 文件。

---

## Stub 模板

在**目标生产文件**中创建最小 stub（不要创建独立的 stub.go）：

```go
// chat.go — 被测函数的正式文件位置
package provider

func Chat(req ChatRequest) (ChatResponse, error) {
    panic("not implemented") // gen-tests stub: implement 阶段填充
}
```

**Stub 规则**：
- 类型定义完整（使测试中的类型引用能编译）
- 方法体只有 `panic("not implemented")` 或返回零值
- 不包含任何业务逻辑
- 用注释明确标记为 stub

---

## 确定性实现参考

| 做法 | Go 实现 |
|------|---------|
| 固定时间 | `time.Date(2025, 1, 1, 0, 0, 0, 0, time.UTC)` 或注入 clock interface |
| Mock HTTP | `httptest.NewServer` 返回固定 JSON |
| Map 遍历 | 用 `sort.Strings(keys)` 后再比较 |
| 固定随机 | `rand.New(rand.NewSource(42))` |

---

## 默认风格

如果项目无已有测试可参考：使用 Go 标准库 `testing` + table-driven 作为默认风格。
