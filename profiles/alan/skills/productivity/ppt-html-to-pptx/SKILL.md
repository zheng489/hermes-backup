---
name: ppt-html-to-pptx
description: 两步式 PPT 制作工作流：先用 guizang-ppt-skill 生成瑞士风 HTML 网页幻灯片做视觉预览，再用 python-pptx 导出为标准可编辑 PPTX 文件。
---

# PPT 两步工作流：HTML 预览 → PPTX 导出

## 何时使用

任何需要制作"好看"的 PPT 时使用此工作流。适合：学术汇报、产品发布、技术分享、行业观察等。

## 可用 PPT 工具速查

详情见 `references/installation-status.md`。

| 工具名称 | 来源 | ⭐ | 状态 | 说明 |
|---------|------|:--:|:----:|------|
| **guizang-ppt-skill** ✅ 已装 | `op7418/guizang-ppt-skill` ⭐15K | Swiss Style / 电子杂志风，HTML 横向翻页 |
| **Frontend Slides** ✅ 已装 | `zarazhangrui/frontend-slides` ⭐20K | 最流行的 HTML 幻灯片生成器，零依赖 |
| **PPT Master** ✅ 已装 | `Categorytyy/ppt-master` (基于 hugohe3) | AI 驱动的原生 PPTX 生成 skill，22个模板+52个SVG图表 |
| **frontend-transfer-pptx** ✅ 已装 | `DoTheWorkNow/frontend-transfer-pptx` | 把 frontend-slides HTML 转成可编辑 PPTX/Keynote |
| **Magazine Web PPT** | = guizang-ppt 风格 A | guizang-ppt 的"电子杂志 × 电子墨水"风格 |

## 工作流

### Step 1：用 guizang-ppt-skill 生成 HTML 网页版

1. 加载 skill：`skill_view(name='guizang-ppt')`
2. 确定内容大纲
3. 选择风格（学术/技术类默认 **风格 B · 瑞士国际主义 · 克莱因蓝 IKB**）
4. 按照 layouts-swiss.md 选版式，生成 `index.html`
5. 所有图片放在 `images/` 下
6. 浏览器打开 HTML 预览视觉效果

### Step 2：用 python-pptx 导出 PPTX

1. 参考 `templates/build_pptx.py` 模板，从 HTML 内容提取每页的文字+图片
2. 用 python-pptx 创建 16:9 (13.333" × 7.5") 的空白演示文稿
3. 每页按以下保留瑞士风格：
   - 无衬线字体（Microsoft YaHei 中 / Consolas 英文）
   - IKB 蓝（RGB 0,47,167）做 accent 色
   - 直角纯色块，无渐变无阴影
   - 大片留白
4. 图片直接用 `shapes.add_picture()` 插入
5. 保存到桌面

### 瑞士风格配色（IKB 默认）

| 用途 | RGB 值 |
|------|--------|
| 背景/paper | 250, 250, 248 |
| 文字/ink | 10, 10, 10 |
| Accent/IKB | 0, 47, 167 |
| 浅灰 | 240, 240, 238 |
| 中灰 | 212, 212, 210 |
| 暗灰 | 115, 115, 115 |
| 白色 | 255, 255, 255 |

### 工作目录结构

```
桌面/<项目名>-ppt/
├── index.html          ← guizang-ppt 生成的网页版
├── images/             ← 图片素材
├── assets/
│   └── motion.min.js
├── build_pptx.py       ← python-pptx 导出脚本
└── <项目名>-瑞士风.pptx  ← 最终交付件
```

## 质量检查清单（来自实战经验）

HTML 生成后**不要直接交付**，用户一定会发现问题。先逐页检查以下常见问题：

### 布局问题

| 问题 | 表现 | 修复方法 |
|------|------|---------|
| **内容挤在上方** | Split 布局右半的三项都堆在顶部 | 容器改为 `display:flex;flex-direction:column;justify-content:space-evenly` |
| **图片太小** | S19 Four Cards 图片只有 `10vh` | 图片容器至少 `16vh`，用 `max-width:100%;max-height:100%;object-fit:contain` |
| **图文比例失调** | P23 Reverse 图片太大/太小 | 调整 `grid-template-columns` 比例（如 `5.5fr 6.5fr`）；图片改用 `r-4x3` 而非 `r-16x10` |
| **文字拥挤/下沉** | P23 左侧文字被推到页面下半 | 缩小 `gap`（`4vh`→`2vh`），用 `justify-content:flex-start` 替代 `align-image-bottom` |

### 内容问题

| 问题 | 表现 | 修复方法 |
|------|------|---------|
| **描述太浅** | 卡片/列表只有一句话 | 每项扩至 3-4 句：机理 + 举例 + 对比，融入具体数字和类比 |
| **S19 图片区域不够** | 图片被裁切或留白过多 | 容器 `height:16vh` + `display:flex;align-items:center;justify-content:center` |

### 渲染问题

| 问题 | 表现 | 修复方法 |
|------|------|---------|
| **P22 Image Hero 背景异常** | 全幅图片+半透明白块方案渲染不稳定 | 放弃 P22，改成 P23 Swiss Image Split 两栏布局（左文右图） |
| **WebGL/canvas 模式冲突** | canvas-mode 下某些 slide 布局偏移 | 确认 canvas-card 子元素不用额外 padding（水平方向用 5vw 统一） |

### 交付前自检步骤

1. 浏览器逐页翻看一遍（← → 键翻页）
2. 检查每页底部内容是否碰到 nav 分页圆点（nav 在 ~97vh）
3. 检查图片是否完整显示、不被裁剪
4. 检查文字是否溢出或被截断
5. 检查多卡并列时样式是否统一
6. 先给用户 HTML 预览，收反馈 → 修复 → 再导出 PPTX

## 注意事项

- Style A（电子杂志风）和 Style B（瑞士风）不能混用，根据内容选一套
- 网页版 HTML 直接浏览器打开即可，不需要服务器
- PPTX 是独立的可编辑文件，不依赖 HTML
- 每次交付两个文件一起给用户：HTML（预览）+ PPTX（编辑）
- 对于图片为主的幻灯片（光催化、抗菌等应用页），P22 全幅图方案不稳定，优先用 P23 两栏布局
- 学术/技术类内容默认用瑞士风（风格 B）+ IKB 克莱因蓝
