# CSS 编写规范

## 1. 布局优先级

### 移动端（需要兼容低版本浏览器）

```
Flexbox > 正常流 > 绝对定位
```

**移动端禁止使用 Grid**，因为部分低版本 WebView 和浏览器兼容性差。

### PC 端（现代浏览器）

```
Flexbox > Grid > 正常流 > 绝对定位
```

### 1.1 Flexbox 使用场景（推荐，兼容性好）

- 一维布局（水平或垂直方向）
- 元素对齐
- 等分空间
- 自适应宽度
- **多列网格布局**（移动端替代 Grid）

```css
/* 水平居中 */
display: flex;
justify-content: center;
align-items: center;

/* 子元素等分 */
display: flex;
& > * {
  flex: 1;
}

/* 固定 + 自适应 */
display: flex;
.fixed { width: 200px; }
.flexible { flex: 1; }

/* 多列网格（移动端友好，替代 Grid） */
display: flex;
flex-wrap: wrap;
.item {
  width: 50%;      /* 两列 */
  /* width: 33.33%; 三列 */
}
```

### 1.2 Grid 使用场景（仅限 PC 端）

> ⚠️ **警告**：Grid 布局在移动端兼容性差，请勿在移动端项目中使用！
> - iOS Safari < 10.3 不支持
> - Android WebView < 57 不支持
> - 部分国产浏览器/App 内置 WebView 支持不完整

**仅在以下条件下使用 Grid**：
- 明确是 PC 端项目
- 目标用户使用现代浏览器
- 项目有 polyfill 或降级方案

```css
/* 等分三列（仅 PC 端） */
display: grid;
grid-template-columns: repeat(3, 1fr);
gap: 1rem;

/* 自适应列数（仅 PC 端） */
display: grid;
grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
gap: 1rem;
```

### 1.3 移动端多列布局替代方案

使用 Flexbox 实现多列网格，兼容性更好：

```css
/* 两列布局 */
.grid {
  display: flex;
  flex-wrap: wrap;
  margin: -0.5rem; /* 抵消子元素 padding */
}

.grid-item {
  width: 50%;
  padding: 0.5rem;
  box-sizing: border-box;
}

/* 三列布局 */
.grid-item {
  width: 33.33%;
}

/* 带间距的两列 */
.grid {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem; /* gap 在 Flexbox 中兼容性好于 Grid */
}

.grid-item {
  width: calc(50% - 0.5rem);
}
```

### 1.4 绝对定位使用场景

- 叠加效果（徽章、蒙层）
- 固定位置元素
- 装饰性元素

```css
/* 右上角徽章 */
position: relative;
.badge {
  position: absolute;
  top: -0.5rem;
  right: -0.5rem;
}
```

---

## 2. 尺寸单位规范

### 2.1 使用 rem 的场景

| 属性 | 说明 |
|------|------|
| font-size | 字体大小 |
| padding | 内边距 |
| margin | 外边距 |
| gap | 间距 |
| width/height | 容器尺寸 |
| border-radius | 圆角（大于 4px 时） |

### 2.2 使用 px 的场景

| 属性 | 说明 |
|------|------|
| border-width | 边框宽度（通常 1px） |
| box-shadow | 阴影参数 |
| outline | 轮廓 |
| 小于 4px 的值 | 避免 rem 计算误差 |

### 2.3 使用百分比的场景

| 属性 | 说明 |
|------|------|
| width: 100% | 撑满父容器 |
| max-width | 限制最大宽度 |
| flex-basis | flex 布局基准 |

### 2.4 rem 转换表（1rem = 16px）

```
4px   → 0.25rem
8px   → 0.5rem
12px  → 0.75rem
14px  → 0.875rem
16px  → 1rem
18px  → 1.125rem
20px  → 1.25rem
24px  → 1.5rem
32px  → 2rem
40px  → 2.5rem
48px  → 3rem
64px  → 4rem
```

---

## 3. 颜色规范

### 3.1 格式选择

```css
/* 纯色使用 hex */
color: #333333;
background: #ffffff;

/* 需要透明度使用 rgba */
background: rgba(0, 0, 0, 0.5);
box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);

/* 渐变 */
background: linear-gradient(180deg, #FF6B6B 0%, #FF8E53 100%);
```

### 3.2 颜色变量（推荐）

```css
:root {
  /* 主色 */
  --color-primary: #3B82F6;
  --color-primary-hover: #2563EB;

  /* 文字色 */
  --color-text-primary: #111827;
  --color-text-secondary: #6B7280;
  --color-text-muted: #9CA3AF;

  /* 背景色 */
  --color-bg-primary: #FFFFFF;
  --color-bg-secondary: #F9FAFB;

  /* 边框色 */
  --color-border: #E5E7EB;
}
```

---

## 4. 字体规范

### 4.1 字体族

```css
/* 系统字体栈 */
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto,
  'Helvetica Neue', Arial, 'Noto Sans', sans-serif;

/* 中文字体栈 */
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto,
  'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;

/* 等宽字体 */
font-family: 'SF Mono', SFMono-Regular, Consolas, 'Liberation Mono',
  Menlo, monospace;
```

### 4.2 字重映射

| Figma | CSS |
|-------|-----|
| Thin | 100 |
| Light | 300 |
| Regular | 400 |
| Medium | 500 |
| SemiBold | 600 |
| Bold | 700 |
| ExtraBold | 800 |
| Black | 900 |

### 4.3 行高规范

```css
/* 标题 */
line-height: 1.2;

/* 正文 */
line-height: 1.5;

/* 长文本 */
line-height: 1.75;
```

---

## 5. 间距系统

### 5.1 间距比例（基于 4px）

```
0.25rem  = 4px   (xs)
0.5rem   = 8px   (sm)
0.75rem  = 12px  (md)
1rem     = 16px  (base)
1.5rem   = 24px  (lg)
2rem     = 32px  (xl)
3rem     = 48px  (2xl)
4rem     = 64px  (3xl)
```

### 5.2 间距使用原则

```css
/* 组件内部间距：使用 gap 或 padding */
.card {
  padding: 1.5rem;
  gap: 1rem;
}

/* 组件之间间距：使用 gap 或 margin */
.card-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
```

---

## 6. 阴影规范

### 6.1 阴影层级

```css
/* 小阴影 - 按钮、输入框 */
box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);

/* 中阴影 - 卡片、下拉菜单 */
box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1),
            0 2px 4px -1px rgba(0, 0, 0, 0.06);

/* 大阴影 - 模态框、弹窗 */
box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1),
            0 4px 6px -2px rgba(0, 0, 0, 0.05);

/* 超大阴影 - 悬浮卡片 */
box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
```

---

## 7. 圆角规范

```css
/* 小圆角 - 按钮、输入框 */
border-radius: 0.25rem;  /* 4px */

/* 中圆角 - 卡片 */
border-radius: 0.5rem;   /* 8px */

/* 大圆角 - 模态框 */
border-radius: 0.75rem;  /* 12px */
border-radius: 1rem;     /* 16px */

/* 圆形 */
border-radius: 9999px;
border-radius: 50%;
```

---

## 8. 响应式断点

```css
/* 移动端优先 */
@media (min-width: 640px)  { /* sm */ }
@media (min-width: 768px)  { /* md */ }
@media (min-width: 1024px) { /* lg */ }
@media (min-width: 1280px) { /* xl */ }
@media (min-width: 1536px) { /* 2xl */ }
```

---

## 9. 禁止事项

### 9.1 禁止的布局方式

```css
/* 禁止 float 布局 */
float: left;  /* ✗ */

/* 禁止 table 布局（非表格数据） */
display: table;  /* ✗ */

/* 禁止滥用绝对定位 */
position: absolute;
top: 100px;
left: 200px;  /* ✗ 用于常规布局 */
```

### 9.2 禁止的 hack

```css
/* 禁止负 margin hack */
margin-top: -20px;  /* ✗ */

/* 禁止 calc 复杂计算 */
width: calc(100% - 20px - 1rem + 5px);  /* ✗ */

/* 禁止 !important（除非覆盖第三方样式） */
color: red !important;  /* ✗ */
```

### 9.3 禁止的冗余

```css
/* 禁止冗余的默认值 */
display: block;  /* div 默认就是 block ✗ */
position: static;  /* 默认值 ✗ */

/* 禁止重复声明 */
margin: 0;
margin-top: 0;  /* 已包含在 margin: 0 中 ✗ */
```
