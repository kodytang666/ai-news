# Figma 转代码示例

## 示例 1：用户卡片组件

### Figma 设计信息

```
节点类型: Frame
尺寸: 320px × 180px
背景: #FFFFFF
圆角: 12px
阴影: 0 4px 6px rgba(0, 0, 0, 0.1)
内边距: 20px

子节点:
- 头像 (Frame): 48px × 48px, 圆形
- 用户名 (Text): 16px, 600, #111827
- 描述 (Text): 14px, 400, #6B7280
- 按钮 (Frame): 100% × 40px, #3B82F6, 圆角 8px
```

### React + Tailwind 输出

```tsx
interface UserCardProps {
  avatar: string;
  name: string;
  desc: string;
  onFollow: () => void;
}

const UserCard: React.FC<UserCardProps> = ({ avatar, name, desc, onFollow }) => {
  return (
    <div className="w-80 p-5 bg-white rounded-xl shadow-md">
      <div className="flex items-center gap-3 mb-4">
        <img
          src={avatar}
          alt={name}
          className="w-12 h-12 rounded-full object-cover"
        />
        <div className="flex flex-col">
          <span className="text-base font-semibold text-gray-900">{name}</span>
          <span className="text-sm text-gray-500">{desc}</span>
        </div>
      </div>
      <button
        onClick={onFollow}
        className="w-full h-10 bg-blue-500 hover:bg-blue-600 text-white text-sm font-medium rounded-lg transition-colors"
      >
        关注
      </button>
    </div>
  );
};
```

### Vue + UnoCSS 输出

```vue
<template>
  <div class="w-80 p-5 bg-white rounded-xl shadow-md">
    <div class="flex items-center gap-3 mb-4">
      <img
        :src="avatar"
        :alt="name"
        class="w-12 h-12 rounded-full object-cover"
      />
      <div class="flex flex-col">
        <span class="text-base font-semibold text-gray-900">{{ name }}</span>
        <span class="text-sm text-gray-500">{{ desc }}</span>
      </div>
    </div>
    <button
      @click="$emit('follow')"
      class="w-full h-10 bg-blue-500 hover:bg-blue-600 text-white text-sm font-medium rounded-lg transition-colors"
    >
      关注
    </button>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  avatar: string;
  name: string;
  desc: string;
}>();

defineEmits<{
  follow: [];
}>();
</script>
```

### Vue + SCSS 输出

```vue
<template>
  <div class="user-card">
    <div class="user-card__header">
      <img :src="avatar" :alt="name" class="user-card__avatar" />
      <div class="user-card__info">
        <span class="user-card__name">{{ name }}</span>
        <span class="user-card__desc">{{ desc }}</span>
      </div>
    </div>
    <button class="user-card__btn" @click="$emit('follow')">关注</button>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  avatar: string;
  name: string;
  desc: string;
}>();

defineEmits<{
  follow: [];
}>();
</script>

<style lang="scss" scoped>
.user-card {
  width: 20rem;
  padding: 1.25rem;
  background: #ffffff;
  border-radius: 0.75rem;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);

  &__header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 1rem;
  }

  &__avatar {
    width: 3rem;
    height: 3rem;
    border-radius: 50%;
    object-fit: cover;
  }

  &__info {
    display: flex;
    flex-direction: column;
  }

  &__name {
    font-size: 1rem;
    font-weight: 600;
    color: #111827;
  }

  &__desc {
    font-size: 0.875rem;
    color: #6b7280;
  }

  &__btn {
    width: 100%;
    height: 2.5rem;
    background: #3b82f6;
    color: #ffffff;
    font-size: 0.875rem;
    font-weight: 500;
    border: none;
    border-radius: 0.5rem;
    cursor: pointer;
    transition: background-color 0.2s;

    &:hover {
      background: #2563eb;
    }
  }
}
</style>
```

---

## 示例 2：导航栏

### Figma 设计信息

```
节点类型: Frame
尺寸: 100% × 64px
背景: #FFFFFF
边框底部: 1px solid #E5E7EB
内边距: 0 24px

子节点:
- Logo (Frame): 120px × 32px
- 导航链接 (Frame): 自动宽度, gap 32px
  - 首页 (Text): 14px, 500, #111827
  - 产品 (Text): 14px, 500, #6B7280
  - 关于 (Text): 14px, 500, #6B7280
- 按钮组 (Frame): gap 12px
  - 登录按钮: 透明背景, #3B82F6 文字
  - 注册按钮: #3B82F6 背景, 白色文字
```

### React + Tailwind 输出

```tsx
interface NavItem {
  label: string;
  href: string;
  active?: boolean;
}

interface NavbarProps {
  logo: React.ReactNode;
  items: NavItem[];
  onLogin: () => void;
  onSignup: () => void;
}

const Navbar: React.FC<NavbarProps> = ({ logo, items, onLogin, onSignup }) => {
  return (
    <nav className="w-full h-16 px-6 bg-white border-b border-gray-200">
      <div className="h-full flex items-center justify-between">
        {/* Logo */}
        <div className="w-30 h-8">{logo}</div>

        {/* 导航链接 */}
        <div className="flex items-center gap-8">
          {items.map((item) => (
            <a
              key={item.href}
              href={item.href}
              className={`text-sm font-medium transition-colors ${
                item.active
                  ? 'text-gray-900'
                  : 'text-gray-500 hover:text-gray-900'
              }`}
            >
              {item.label}
            </a>
          ))}
        </div>

        {/* 按钮组 */}
        <div className="flex items-center gap-3">
          <button
            onClick={onLogin}
            className="px-4 py-2 text-sm font-medium text-blue-500 hover:text-blue-600 transition-colors"
          >
            登录
          </button>
          <button
            onClick={onSignup}
            className="px-4 py-2 text-sm font-medium text-white bg-blue-500 hover:bg-blue-600 rounded-lg transition-colors"
          >
            注册
          </button>
        </div>
      </div>
    </nav>
  );
};
```

---

## 示例 3：商品卡片列表

### Figma 设计信息

```
容器:
- 布局: Grid, 3列
- gap: 24px

商品卡片:
- 尺寸: 自适应 × auto
- 背景: #FFFFFF
- 圆角: 8px
- 阴影: 0 1px 3px rgba(0, 0, 0, 0.1)

子节点:
- 图片: 100% × 200px, 圆角顶部 8px
- 内容区: padding 16px
  - 标题: 16px, 600, #111827, 单行省略
  - 价格: 20px, 700, #EF4444
  - 原价: 14px, 400, #9CA3AF, 删除线
```

### React + CSS-in-JS 输出

```tsx
import styled from 'styled-components';

const ProductGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.5rem;

  @media (max-width: 1024px) {
    grid-template-columns: repeat(2, 1fr);
  }

  @media (max-width: 640px) {
    grid-template-columns: 1fr;
  }
`;

const ProductCard = styled.div`
  background: #ffffff;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  transition: box-shadow 0.2s;

  &:hover {
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  }
`;

const ProductImage = styled.img`
  width: 100%;
  height: 12.5rem;
  object-fit: cover;
`;

const ProductContent = styled.div`
  padding: 1rem;
`;

const ProductTitle = styled.h3`
  font-size: 1rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 0.5rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
`;

const PriceWrapper = styled.div`
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
`;

const CurrentPrice = styled.span`
  font-size: 1.25rem;
  font-weight: 700;
  color: #ef4444;
`;

const OriginalPrice = styled.span`
  font-size: 0.875rem;
  color: #9ca3af;
  text-decoration: line-through;
`;

interface Product {
  id: string;
  image: string;
  title: string;
  price: number;
  originalPrice?: number;
}

interface ProductListProps {
  products: Product[];
}

const ProductList: React.FC<ProductListProps> = ({ products }) => {
  return (
    <ProductGrid>
      {products.map((product) => (
        <ProductCard key={product.id}>
          <ProductImage src={product.image} alt={product.title} />
          <ProductContent>
            <ProductTitle>{product.title}</ProductTitle>
            <PriceWrapper>
              <CurrentPrice>¥{product.price}</CurrentPrice>
              {product.originalPrice && (
                <OriginalPrice>¥{product.originalPrice}</OriginalPrice>
              )}
            </PriceWrapper>
          </ProductContent>
        </ProductCard>
      ))}
    </ProductGrid>
  );
};
```

---

## 示例 4：表单输入框

### Figma 设计信息

```
输入框容器:
- 布局: 垂直, gap 6px

Label:
- 字体: 14px, 500, #374151

Input:
- 尺寸: 100% × 44px
- 背景: #FFFFFF
- 边框: 1px solid #D1D5DB
- 圆角: 8px
- padding: 0 12px
- 字体: 16px, 400, #111827
- placeholder: #9CA3AF

Focus 状态:
- 边框: 2px solid #3B82F6
- 阴影: 0 0 0 3px rgba(59, 130, 246, 0.1)

Error 状态:
- 边框: 1px solid #EF4444
- 错误提示: 12px, 400, #EF4444
```

### Vue + SCSS 输出

```vue
<template>
  <div class="form-field">
    <label v-if="label" class="form-field__label" :for="id">
      {{ label }}
      <span v-if="required" class="form-field__required">*</span>
    </label>
    <input
      :id="id"
      v-model="modelValue"
      :type="type"
      :placeholder="placeholder"
      :class="['form-field__input', { 'form-field__input--error': error }]"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />
    <span v-if="error" class="form-field__error">{{ error }}</span>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  id: string;
  label?: string;
  type?: string;
  placeholder?: string;
  modelValue: string;
  required?: boolean;
  error?: string;
}>();

defineEmits<{
  'update:modelValue': [value: string];
}>();
</script>

<style lang="scss" scoped>
.form-field {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;

  &__label {
    font-size: 0.875rem;
    font-weight: 500;
    color: #374151;
  }

  &__required {
    color: #ef4444;
    margin-left: 0.125rem;
  }

  &__input {
    width: 100%;
    height: 2.75rem;
    padding: 0 0.75rem;
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 0.5rem;
    font-size: 1rem;
    color: #111827;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;

    &::placeholder {
      color: #9ca3af;
    }

    &:focus {
      border-color: #3b82f6;
      border-width: 2px;
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }

    &--error {
      border-color: #ef4444;

      &:focus {
        border-color: #ef4444;
        box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
      }
    }
  }

  &__error {
    font-size: 0.75rem;
    color: #ef4444;
  }
}
</style>
```

---

## 常见 Figma 节点到 CSS 映射

| Figma 属性 | CSS 属性 |
|------------|----------|
| Fill (Solid) | background-color |
| Fill (Gradient) | background: linear-gradient() |
| Fill (Image) | background-image |
| Stroke | border |
| Corner Radius | border-radius |
| Drop Shadow | box-shadow |
| Inner Shadow | box-shadow: inset |
| Blur | filter: blur() |
| Opacity | opacity |
| Auto Layout | display: flex |
| Gap (Auto Layout) | gap |
| Padding (Auto Layout) | padding |
| Text / Font Family | font-family |
| Text / Font Size | font-size |
| Text / Font Weight | font-weight |
| Text / Line Height | line-height |
| Text / Letter Spacing | letter-spacing |
| Text / Text Align | text-align |
| Text / Decoration | text-decoration |
| Constraints (Center) | margin: auto / justify-content: center |
| Constraints (Scale) | width: 100% |
