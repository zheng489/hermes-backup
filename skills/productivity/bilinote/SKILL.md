---
name: bilinote
description: 使用 BiliNote 解析视频链接并生成 AI 笔记，支持 B站/YouTube/小红书/抖音等平台
category: productivity
tags: [bilibili, youtube, video-notes, ai-transcription, bilinote]
---

# BiliNote — AI 视频笔记生成工具

当用户发送视频链接时，用 BiliNote 解析视频内容，生成结构化的 Markdown 笔记。

## 触发条件

用户发送 Bilibili / YouTube / 小红书 / 抖音 等视频链接，要求生成笔记或总结。

## ⚠️ 铁规（用户纠正沉淀）

1. **必须先加载本 skill** — skill_view(name='bilinote') 是第一步，不可跳过。
2. **只走 BiliNote API** — 严禁 cv2/帧提取/ffmpeg 等替代方案。
3. **不要问** — 收到链接直接执行，所有步骤不用询问用户。
4. **严格顺序** — skill_view → 检查后端 → 检查供应商 → 提交 → 轮询 → 输出 → 存 Obsidian。

## 前置条件

1. BiliNote 项目已 clone 到本地 (D:/BiliNote 或用户指定目录)
2. 已安装 Python 依赖（Windows 上用 uv，见下文）
3. 已配置 `.env` 文件（AI模型 API Key 通过 API 设置，不在 .env 写）
4. 已安装 ffmpeg（可从已有应用借，如剪映）
5. Obsidian 知识库路径：`E:/Obsidian/Obsidian Vault/`
6. 视频分析记录文件：`E:/Obsidian/Obsidian Vault/视频分析记录.md`（按日期分区追加）

## 快速启动（Windows 推荐方式）

```bash
# 1. 克隆项目
cd /d/ && git clone https://github.com/JefferyHcool/BiliNote.git

# 2. 安装依赖（uv 替代 pip，Windows 上 python3 不存在）
cd /d/BiliNote/backend && uv pip install -r requirements.txt

# 3. 配置 .env（api key 不在 .env 写，通过 API 设置）
# 关键配置项：
#   FFMPEG_BIN_PATH — 从已有应用借（见下方）
#   TRANSCRIBER_TYPE=paraformer — 推荐用 FunASR/Paraformer 本地转写
#   WHISPER_MODEL_SIZE=tiny — 仅 fast-whisper 模式需要
cp /d/BiliNote/.env.example /d/BiliNote/backend/.env
```

### 配置 ffmpeg（Windows 上不预装）

```bash
# 在已有应用中查找 ffmpeg.exe
find /c/ /d/ -maxdepth 5 -name "ffmpeg.exe" -type f 2>/dev/null
# 常见位置：
#   D:/JianyingPro/10.7.0.14095/ffmpeg.exe  （剪映专业版）
#   D:/oopz/ffmpeg.exe

# 在 .env 中设置：
# FFMPEG_BIN_PATH=D:\JianyingPro\10.7.0.14095\ffmpeg.exe
```

### 配置转写器（推荐 paraformer）

国内访问 HuggingFace 直连超时，bcut（B站ASR）和 kuaishou（快手ASR）接口均已失效。**推荐使用 FunASR/Paraformer 本地转写**。

通过 API 切换（不需要重启）：

```bash
curl -s -X POST http://localhost:8483/api/transcriber_config \
  -H "Content-Type: application/json" \
  -d '{"transcriber_type": "paraformer"}'
```

### FunASR / Paraformer 本地转写（bcut/kuaishou 失效时的兜底方案）

当 bcut（B站ASR）和 kuaishou（快手ASR）均不可用时，使用阿里达摩院的 Paraformer 模型进行本地离线转写。模型通过 ModelScope（国内可访问）下载。

```bash
# 安装依赖
cd /d/BiliNote/backend && uv pip install funasr torchaudio addict av -i https://pypi.tuna.tsinghua.edu.cn/simple

# 首次运行会自动下载 ~944MB 模型（约 40-60 秒），后续使用从缓存加载
```

详见 `references/funasr-transcriber.md`。

### 启动（本用户已验证的 Windows 命令）

```bash
cd /d/BiliNote/backend && source $HOME/AppData/Local/hermes/hermes-agent/venv/Scripts/activate && PYTHONUNBUFFERED=1 python -u main.py
```

默认运行在 http://localhost:8483

健康检查：`curl -s -o /dev/null -w "%{http_code}" http://localhost:8483/`（返回 404 表示在跑）

### 配置 LLM API Key

部署完成后，通过 API 设置密钥（不需要前端界面）：

```bash
# 1. 查看已有供应商
curl -s http://localhost:8483/api/get_all_providers

# 2. 添加自定义供应商（推荐用 add_provider 而非 update_provider）
#    ⚠️ update_provider 有 mask 保护：key 含 '*' 会被过滤掉
curl -s -X POST http://localhost:8483/api/add_provider \
  -H "Content-Type: application/json" \
  -d '{"name": "MyProvider", "api_key": "sk-xxxx", "base_url": "https://api.deepseek.com", "logo": "Custom", "type": "custom"}'

# 3. 提交视频
curl -s -X POST http://localhost:8483/api/generate_note \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "https://www.douyin.com/video/7650179780817538323",
    "platform": "douyin",
    "quality": "medium",
    "model_name": "deepseek-chat",
    "provider_id": "<从步骤2返回的id>",
    "format": ["markdown"],
    "style": "",
    "extras": ""
  }'

# 4. 轮询状态
curl -s http://localhost:8483/api/task_status/<task_id>

# 5. 保存到 Obsidian（自动执行）
分析完成后，将摘要信息追加到 `E:/Obsidian/Obsidian Vault/视频分析记录.md`：
- 使用 `## YYYY-MM-DD` 日期标题，每个视频用 `---` 分隔
- 格式：标题、来源、作者、链接、时长、热度、标签、核心逻辑、转写方式
- 如果当天已有标题则直接追加，否则先写日期标题再追加
```

## 部署方式

### 方式 A: Docker 部署（推荐）

```bash
docker pull ghcr.io/jefferyhcool/bilinote:latest
docker run -d -p 8483:8483 \
  -v bilinote-data:/app/backend/data \
  -v bilinote-config:/app/backend/config \
  -v bilinote-static:/app/backend/static \
  -v bilinote-models:/app/backend/models \
  --name bilinote \
  ghcr.io/jefferyhcool/bilinote:latest
```

### 方式 B: 本地 Python 运行

见上方"快速启动"章节。

### 方式 C: 直接用 Web 版（无需部署）

https://www.bilinote.app/

注意：Web API 需要登录（返回 401），无法程序化调用。

## API 参考

### POST /api/generate_note

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| video_url | string | 是 | 视频链接 |
| platform | string | 是 | bilibili / youtube / xiaohongshu / douyin |
| quality | string | 是 | "fast" / "medium" / "slow"（注意不是 "default"） |
| model_name | string | 是 | AI 模型名 (如 gpt-4o-mini) |
| provider_id | string | 是 | **字符串** ID，不是数字（如 "openai"、"deepseek"） |
| screenshot | bool | 否 | 默认 false |
| link | bool | 否 | 默认 false |
| format | list | 否 | ["markdown"] |
| style | string | 否 | **不能传 null**，传空字符串 ""（Pydantic v2 严格模式） |
| extras | string | 否 | 同上 |
| prefetched_transcript | dict | 否 | 预取字幕 |

### GET /api/task_status/{task_id}

成功返回：
```json
{
  "code": 0,
  "data": {
    "status": "SUCCESS",
    "result": { "markdown": "# 笔记...", "title": "...", ... },
    "task_id": "xxx"
  }
}
```

### POST /api/transcriber_config

切换转写器类型（无需重启）：

```json
{"transcriber_type": "bcut"}
```

### POST /api/add_provider

添加 LLM 供应商（比 update_provider 更可靠）：

```json
{"name": "MyDeepSeek", "api_key": "sk-xxx", "base_url": "https://api.deepseek.com", "logo": "DeepSeek", "type": "custom"}
```

### GET /api/get_all_providers

列出所有供应商（api_key 已掩码）。

## 已知问题与注意事项

### Pydantic v2 兼容性问题
- `style: str = None` 在 Pydantic v2 中拒绝 None 值，请求时必须传空字符串 `""`
- `extras: Optional[str] = None` 同理
- `dict(model)` 在 v2 中已废弃，应使用 `model.model_dump()` — 但后端代码多处用了 `dict()`，导致 `/api/update_provider` 报 500 系统异常

### update_provider 的 mask 保护
`update_provider` 后端会检测 `api_key` 是否包含 `*`，如果包含则跳过更新（防止前端回传掩码后的key覆盖真实key）。因此如果通过 curl 传的是掩码 key 或者测试用的带星号的 key，实际不会更新。

**解决方案**：用 `/api/add_provider` 创建新供应商，不要用 `update_provider`。

### 端口冲突
```bash
# 检查端口占用
netstat -ano | grep 8483
# 强制杀掉
taskkill /F /PID <pid>
```

### 首次启动看不到日志
Stdout 可能被缓冲。用 `PYTHONUNBUFFERED=1 python -u main.py` 启动。

### 抖音视频解析
- BiliNote 内置的抖音下载器可直接工作（无需 cookie）
- 但抖音 API 有频率限制，短时间内多次请求同一视频可能被临时拦截
- 视频的章节信息（timestamp、标题）可从抖音 API 响应中的 `aweme_detail.chapter_list` 字段提取

### 转写器选择（按可靠性排序）
| 转写器 | 状态 | 说明 |
|--------|------|------|
| **paraformer** (FunASR) | **可用** | 通过 ModelScope 国内源，阿里达摩院中文 ASR，准确率高。需先下载 944MB 模型（`AutoModel(model="paraformer-zh")`），缓存后后续使用极快 |
| fast-whisper | 国内网络无法下载模型 | hf-mirror.com 404，cdn.openai.com / Azure CDN 连接重置 |
| bcut (B站ASR) | 服务端故障 | 返回 `139201 第三方服务异常`，可能持续数小时到数天 |
| kuaishou (快手ASR) | 接口已禁用 | 返回 `501 subtitle_generate 禁用` |
| groq | 需 API Key | 还需 ffmpeg 支持（压缩音频） |

### Paraformer 转写器集成
已在 BiliNote 后端新增 `app/transcriber/paraformer.py`，注册为 `"paraformer"` 类型。使用方法：
```bash
# 切换转写器
curl -s -X POST http://localhost:8483/api/transcriber_config \
  -H "Content-Type: application/json" \
  -d '{"transcriber_type": "paraformer"}'

# 提交视频任务（同正常流程）
curl -s -X POST http://localhost:8483/api/generate_note \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "...",
    "platform": "douyin",
    "quality": "medium",
    "model_name": "deepseek-chat",
    "provider_id": "<provider_id>",
    "format": ["markdown"],
    "style": "",
    "extras": ""
  }'
```
需安装依赖：`uv pip install funasr torchaudio addict -i https://pypi.tuna.tsinghua.edu.cn/simple`

### 生成笔记需要 LLM API Key
即使转写成功，笔记生成仍需要有效的 API Key。如果 Key 无效，任务会以 FAILED 结束，但转写结果缓存（`note_results/<task_id>_transcript.json`）保留可用。

## Pitfalls

1. **部署检查必须优先做** — 不要假定 BiliNote 已部署。调用 API 前先检查：
   - `curl -s http://localhost:8483/` 确认本地服务在跑
   - `ls <项目目录>/backend/` 确认代码已克隆
   - `docker ps | grep bilinote` 确认 Docker 容器在跑
2. **用户说"安装了"不等于在运行** — 技能可能只是安装到了 Hermes skills 目录，但实际需要部署（Docker 或 Python）才能用。先 check，再报结果，不要直接去操作桌面或鼠标键盘。
3. **不要用桌面控制代替 API** — 用户禁用了未经许可的鼠标键盘操作。正确做法：告知部署状态，询问是否要部署或找替代方案。
4. **Windows 没有 pip 时用 uv** — 检查 `which uv && uv --version`，用 `uv pip install -r requirements.txt` 代替 `pip install`。
5. **ffmpeg 可能未安装，从已有应用借** — 见上方配置章节。
6. **国内网络无法下载 Whisper 模型** — hf-mirror.com 404，cdn.openai.com / Azure CDN 连接重置。不要使用 fast-whisper，改用 paraformer（FunASR，ModelScope 国内源可访问）。
7. **kuaishou ASR 已禁用** — 快手 ASR API (`https://ai.kuaishou.com/api/effects/subtitle_generate`) 返回 `{"code":501,"msg":"效果subtitle_generate禁用"}`。不要尝试切换到 kuaishou 转写器。
8. **API Key 不要写 .env** — 通过 `/api/add_provider` 设置，写入 SQLite 数据库持久化。
9. **提交 API 时 Pydantic v2 参数校验** — `style`/`extras` 传空字符串而不是 null，`quality` 传 `"medium"` 而不是 `"default"`，`provider_id` 传字符串而不是数字。
10. **bcut error 139201（第三方服务异常）** — 分片上传成功后 `__commit_upload` 阶段返回 `{'code': 139201, 'message': '第三方服务异常'}`。这是百度云 ASR 服务端的限流/临时故障，不是频率限制问题。重试同一视频大概率同样失败。**此错误可能持续数小时甚至数天**，不要等待重试 bcut——立即走 fallback 策略或切换到 paraformer 转写器。

11. **bcut/kuaishou 失效时的 fallback 策略** — 按以下优先级依次尝试：

    **首选：FunASR/Paraformer 本地转写**（已验证可用）
    音频下载成功后（`_audio.json` 存在且 `file_path` 有效），用 FunASR 本地转写。Paraformer 模型从 ModelScope 下载（国内网络可访问），支持中文语音识别。详见 `references/funasr-transcriber.md`。

    **备选：yt-dlp 元数据 + AI 分析**
    如果本地转写也不可用，用 yt-dlp 提取完整元数据（点赞/转发/评论/作者/时长等），直接交给 AI 分析生成笔记，跳过音频转写步骤。详见 `references/douyin-fallback-extraction.md`。

12. **Paraformer 首次加载慢** — 首次切换 paraformer 转写器时，FunASR 会从 ModelScope 下载约 944MB 模型文件，下载约需 40-60 秒。缓存后后续加载只需几秒。如在 generate_note 任务中首次使用可能超时，建议先用独立脚本预热模型。

13. **Windows 上杀端口进程** — git-bash 的 `kill -9` 可能杀不掉 BiliNote 或其他 Python 进程（端口仍占用）。改用 Windows 原生 `taskkill.exe`：
    ```bash
    # 查端口占用
    netstat -ano | grep :8483
    # 强制杀进程（注意 //F 双斜杠语法在 git-bash 中生效）
    taskkill.exe //F //PID <进程号>
    ```

## 参考

- GitHub: https://github.com/JefferyHcool/BiliNote
- Web: https://www.bilinote.app/
- Docker: ghcr.io/jefferyhcool/bilinote:latest
- 本仓库的 references/api-details.md：API 返回体完整定义
- 本仓库的 references/funasr-transcriber.md：FunASR/Paraformer 本地转写方案
- 本仓库的 references/auto-workflow.md：**本用户专用自动工作流** — 包含完整执行顺序、API 模板、禁止操作
