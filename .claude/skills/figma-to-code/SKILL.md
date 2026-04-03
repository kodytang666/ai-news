---
name: figma-to-code
description: |
  从 Figma 设计稿生成前端代码。
  当用户使用 Figma MCP 读取设计稿、要求还原设计稿、生成 UI 代码、切图转代码时使用。
  支持 Tailwind、UnoCSS、SCSS、CSS-in-JS。
user-invocable: false
---

# Figma 设计稿转代码

将 Figma 设计稿像素级还原为高质量前端代码。

---

## 第一步：配置确认

在生成代码前，**必须**向用户确认以下配置：

### 1.1 rem/px 比例

```
请确认 rem 和 px 的换算比例：
- 默认：1rem = 16px
- 常用：1rem = 100px（方便计算）
- 其他：请指定具体比例
```

### 1.2 目标平台

```
请确认目标平台：
- 移动端（H5/App WebView）：禁止使用 Grid，优先 Flexbox
- PC 端（现代浏览器）：需要兼容 ie11 及以上版本
- 跨平台/响应式：禁止使用 Grid，需要断点适配
```

### 1.3 技术栈确认（如用户未指定）

- **CSS 方案**：Tailwind CSS / SCSS / CSS Modules

---

## 第二步：设计稿分析

### 2.1 结构分析

1. 识别页面整体布局结构（Header、Content、Footer）
2. 识别组件层级关系
3. 识别可复用的组件模式
4. 识别设计稿中的设计系统（颜色、字体、间距规律）

### 2.2 元素提取

从 Figma 节点中提取：

| 属性 | 说明 |
|------|------|
| 尺寸 | width、height（转换为 rem 或保持 px） |
| 位置 | 相对位置关系，用于确定布局方式 |
| 颜色 | 背景色、文字色、边框色（使用 rgba 或 hex） |
| 字体 | font-family、font-size、font-weight、line-height |
| 间距 | padding、margin、gap |
| 圆角 | border-radius |
| 阴影 | box-shadow |
| 边框 | border |

---

## 第三步：代码生成规则

### 3.1 布局规则

**优先使用 Flexbox**（兼容性好）：
```css
/* 水平排列 */
display: flex;
flex-direction: row;
align-items: center;
gap: 0.5rem;

/* 垂直排列 */
display: flex;
flex-direction: column;
gap: 1rem;

/* 两端对齐 */
display: flex;
justify-content: space-between;

/* 多列网格（移动端友好） */
display: flex;
flex-wrap: wrap;
.item { width: 50%; }  /* 两列 */
```

**Grid 布局**（⚠️ 仅限 PC 端）：

> **警告**：移动端禁止使用 Grid！部分低版本 WebView 兼容性差。

```css
/* 仅 PC 端使用 */
display: grid;
grid-template-columns: repeat(3, 1fr);
gap: 1rem;
```

**禁止使用**：
- Grid 布局（移动端项目）
- 绝对定位模拟布局（除非设计稿明确需要叠加效果）
- float 布局
- 负 margin hack

### 3.2 尺寸转换

```javascript
// rem 转换公式
rem = px / baseSize

// 示例（1rem = 16px）
// 设计稿 24px → 1.5rem
// 设计稿 12px → 0.75rem
```

**保持 px 的情况**：
- border-width（1px 边框）
- box-shadow 的 blur/spread
- 非常小的尺寸（< 4px）

### 3.3 颜色规范

```css
/* 使用 rgba 保留透明度信息 */
background: rgba(255, 255, 255, 0.8);

/* 纯色使用 hex */
color: #333333;

/* 渐变 */
background: linear-gradient(180deg, #FF6B6B 0%, #FF8E53 100%);
```

### 3.4 字体规范
不使用 figma 中的 font-family，全局已定义了 font-family。
```css
font-size: 0.16rem;
font-weight: 500;
line-height: 1.5;
letter-spacing: 0.02em;
```

---

## 第四步：框架适配

### 4.1 React + Tailwind CSS

```tsx
const Card: React.FC<{ title: string; desc: string }> = ({ title, desc }) => {
  return (
    <div className="flex flex-col gap-4 p-6 bg-white rounded-xl shadow-md">
      <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
      <p className="text-sm text-gray-600 leading-relaxed">{desc}</p>
    </div>
  );
};
```

### 4.2 React + CSS-in-JS (styled-components)

```tsx
import styled from 'styled-components';

const Card = styled.div`
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1.5rem;
  background: #ffffff;
  border-radius: 0.75rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
`;

const Title = styled.h3`
  font-size: 1.125rem;
  font-weight: 600;
  color: #111827;
`;
```

### 4.3 Vue + UnoCSS

```vue
<template>
  <div class="flex flex-col gap-4 p-6 bg-white rounded-xl shadow-md">
    <h3 class="text-lg font-semibold text-gray-900">{{ title }}</h3>
    <p class="text-sm text-gray-600 leading-relaxed">{{ desc }}</p>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title: string;
  desc: string;
}>();
</script>
```

### 4.4 Vue + SCSS

```vue
<template>
  <div class="card">
    <h3 class="card__title">{{ title }}</h3>
    <p class="card__desc">{{ desc }}</p>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title: string;
  desc: string;
}>();
</script>

<style lang="scss" scoped>
.card {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1.5rem;
  background: #ffffff;
  border-radius: 0.75rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);

  &__title {
    font-size: 1.125rem;
    font-weight: 600;
    color: #111827;
  }

  &__desc {
    font-size: 0.875rem;
    color: #4b5563;
    line-height: 1.625;
  }
}
</style>
```

### 4.5 原生 HTML + CSS

```html
<div class="card">
  <h3 class="card-title">标题</h3>
  <p class="card-desc">描述文字</p>
</div>

<style>
.card {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1.5rem;
  background: #ffffff;
  border-radius: 0.75rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.card-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: #111827;
  margin: 0;
}

.card-desc {
  font-size: 0.875rem;
  color: #4b5563;
  line-height: 1.625;
  margin: 0;
}
</style>
```

---

## 第五步：质量检查

生成代码后，检查以下项目：

### 5.1 像素级还原检查

- [ ] 尺寸是否与设计稿一致
- [ ] 颜色是否准确（hex/rgba）
- [ ] 字体大小、粗细、行高是否正确
- [ ] 间距（padding/margin/gap）是否正确
- [ ] 圆角是否正确
- [ ] 阴影是否正确

### 5.2 代码质量检查

- [ ] 使用语义化 HTML 标签
- [ ] 类名命名清晰有意义
- [ ] 无冗余样式
- [ ] 布局使用 flex/grid，无 hack
- [ ] 响应式适配（如有要求）

### 5.3 可访问性检查

- [ ] 图片有 alt 属性
- [ ] 按钮/链接可聚焦
- [ ] 颜色对比度足够

---

## 能力边界

### 能做

- 从 Figma 节点生成结构化的 HTML/JSX/Vue 模板
- 精确还原设计稿的视觉样式
- 适配多种前端框架和 CSS 方案
- px 到 rem 的自动转换
- 生成语义化、可维护的代码

### 不能做

- 生成复杂的业务逻辑
- 实现动画效果（需要用户额外说明动画需求）
- 自动连接后端 API
- 生成完整的路由和状态管理

---

## 输出格式

```
## 配置信息

- rem/px 比例：1rem = [X]px
- 框架：[React/Vue/HTML]
- CSS 方案：[Tailwind/UnoCSS/SCSS/CSS-in-JS]
- 设计稿宽度：[X]px

## 生成的代码

[代码块]

## 样式说明

- 主色调：[颜色值]
- 字体大小：[列表]
- 间距系统：[列表]
```
