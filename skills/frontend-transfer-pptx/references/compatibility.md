# Compatibility 参考

跨平台 / 跨软件兼容性的注意事项。

## 平台差异速查

| 能力 | macOS | Windows | Linux |
|---|:---:|:---:|:---:|
| 生成 PPTX (python-pptx) | ✅ | ✅ | ✅ |
| 渲染 SVG (Chrome headless) | ✅ | ✅ | ✅ |
| PPTX → Keynote (.key) | ✅ AppleScript | ❌ | ❌ |
| 在 Keynote 里打开生成的 PPTX | ✅ | ❌ | ❌ |
| 在 PowerPoint 里打开生成的 PPTX | ✅ | ✅ | ❌（无 PowerPoint） |
| 在 LibreOffice Impress 里打开 | ✅ | ✅ | ✅（兼容性 ~80%） |

## 字体回退表

`builder_template.py` 顶部已经做了平台自动检测：

```python
if _OS == 'Darwin':       FONT_SERIF = 'Songti SC',  FONT_SANS = 'PingFang SC'
elif _OS == 'Windows':    FONT_SERIF = 'SimSun',     FONT_SANS = 'Microsoft YaHei'
else:                     FONT_SERIF = 'Noto Serif CJK SC', FONT_SANS = 'Noto Sans CJK SC'
```

但这只是**生成端**的偏好。实际**打开 PPTX 的人**才决定看到什么字体：

| 生成机 / 打开机 | 字体行为 |
|---|---|
| Mac → Mac | 完美：Songti / PingFang |
| Mac → Windows | Windows 找不到 Songti SC，自动回退到 SimSun（仍是宋体类，看起来差不多）。PingFang SC 回退到 Microsoft YaHei |
| Windows → Mac | 类似互换 |
| Mac/Win → Linux/LibreOffice | 中文宋体可能回退到 DejaVu Serif（不带 CJK），中文显示可能变成□。建议在 Linux 机上同时安装 Noto CJK |

**建议**：如果生成的 PPTX 要发给客户/同事，先问对方在哪个 OS 用什么软件打开，然后在你的生成机上**用同名字体**生成 —— 比如要发给 Windows 客户，把 builder_template 顶部改成 `'SimSun'` / `'Microsoft YaHei'`，这样字体名和客户机上的真实字体名一致，PowerPoint 会直接用本地字体渲染。

## PowerPoint vs Keynote 渲染差异

同一份 PPTX，在两个软件里渲染会有些细微差异：

| 元素 | PowerPoint 表现 | Keynote 表现 |
|---|---|---|
| 圆角矩形 | adjustment 0.06 → 较小圆角 | adjustment 0.06 → **看起来圆角更大** |
| 文本框边距 | 严格按 `Inches(0.04)` | 略微更大 |
| 阴影 | shadow.inherit = False 关掉所有阴影 | 同样关掉，但 Keynote 默认的"光照效果"可能仍有微弱投影 |
| 表格表头底色 | 完美 | 完美 |
| 表格交替行底色 | 完美 | 完美 |
| 中文字体 | 严格用指定的字体 | **如果中文字体不存在，会回退到 PingFang SC（macOS）** |

如果客户两个软件都要用，做 PPTX 时按 PowerPoint 标准（更严格），Keynote 那边会自动适配。

## .pptx 在 Keynote 中的注意事项

打开 .pptx 时 Keynote 会做以下隐式转换：

1. **PPT 圆角矩形** → Keynote 自己的圆角形状（视觉相同，但点选编辑时变成了 Keynote 的内部 shape）
2. **PPT Table** → Keynote 的原生表格（每个单元格仍然可编辑）
3. **嵌入图片** → 保持原图（不会被压缩或重编码）
4. **文本框字体** → 如果系统有同名字体则保留；如果没有则回退到 PingFang SC

如果客户想要 .key 而不是 .pptx：调用 `pptx_to_keynote.sh` 让 Keynote 在 macOS 上自动 save 一份 .key（本质就是 Keynote 自己重新打开 + 另存）。这一步必须在 Mac 上运行。

## Windows 用户的 Keynote 替代方案

如果客户是 Windows 用户但坚持要 Keynote 文件：

1. 把 .pptx 发给一个 Mac 同事
2. Mac 同事在 Keynote 里打开 .pptx
3. Keynote → 文件 → 导出为 → Keynote
4. 把 .key 文件传给客户

或者更简单：跟客户解释 .pptx 在 Keynote 里完全可以打开和编辑，没必要专门要 .key 格式。

## 常见 Bug

### 1. PowerPoint 报错"无法打开文件，因为内容有问题"

通常是 builder 脚本在某个 cell 里写了非法字符（比如未转义的 XML 控制字符）。检查所有 `cell.text = ...` 和 `run.text = ...` 的赋值，确保不是 `None`、不含 `\x00`-`\x1f` 控制字符。

### 2. 中文字体在 Keynote 里变成方框

生成 PPTX 时用的字体名（比如 `Source Han Serif SC`）在客户机器上不存在。改成更通用的名字（`Songti SC` 或 `STSong`）。

### 3. 圆角矩形在不同 PowerPoint 版本里圆角程度不一致

`MSO_SHAPE.ROUNDED_RECTANGLE` 的 `adjustments[0]` 值在 PPT 2016/2019/365 之间略有差异。0.06 是经验值，能保证主流版本看起来都是"小圆角"。如果你需要更圆，调到 0.10-0.15；更方，调到 0.02-0.04。

### 4. 表格列宽设置后没生效

`table.columns[i].width = Inches(...)` 必须在添加 cell 内容**之前**调用。如果你先填表格再改列宽，PowerPoint 不会重新布局。
