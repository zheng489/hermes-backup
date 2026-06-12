# Douyin 视频元数据提取（bcut 失败时兜底）

当 bcut 转写返回错误码 139201（"第三方服务异常"）时，用以下两种方式之一提取视频元数据，然后直接交给 AI 分析生成笔记——跳过音频转写步骤。

## 方式 A（推荐）：yt-dlp 直接提取

yt-dlp 是 BiliNote 的依赖，已安装在 venv 中。它直接从 Douyin API 获取结构化元数据，比解析进程日志更可靠。

```bash
# 提取完整元数据
yt-dlp --dump-json "https://v.douyin.com/XXXXXX/" 2>/dev/null

# 或直接解析关键字段
yt-dlp --dump-json "https://v.douyin.com/XXXXXX/" 2>/dev/null | python -c "
import sys, json
d = json.load(sys.stdin)
print('标题:', d.get('title'))
print('作者:', d.get('uploader'))
print('频道:', d.get('channel'))
print('时长:', d.get('duration_string'))
print('发布日期:', d.get('upload_date'))
print('点赞:', d.get('like_count'))
print('转发:', d.get('repost_count'))
print('评论:', d.get('comment_count'))
print('描述:', d.get('description'))
"
```

### yt-dlp 提取的字段（抖音）

| 字段 | 说明 | 示例 |
|------|------|------|
| `title` | 完整标题（含 hashtag） | "怎么找到自己擅长且有人愿意付费的事？ #创业" |
| `description` | 视频描述（通常同 title） | — |
| `uploader` | 作者昵称 | "dontbesilent24" |
| `uploader_id` | 作者数字 ID | "58996063499" |
| `channel` | 频道名 | "dontbesilent聊赚钱" |
| `channel_url` | 频道主页 URL | https://www.douyin.com/user/... |
| `duration` | 时长（秒） | 289 |
| `duration_string` | 时长（格式化） | "4:49" |
| `upload_date` | 上传日期（YYYYMMDD） | "20260506" |
| `timestamp` | Unix 时间戳 | 1778064361 |
| `like_count` | 点赞数 | 12278 |
| `repost_count` | 转发数 | 2414 |
| `comment_count` | 评论数 | 294 |
| `view_count` | 播放量（抖音不公开，常为 0） | 0 |
| `thumbnail` | 封面图 URL | https://... |
| `formats` | 视频/音频下载链接列表 | [...] |
| `webpage_url` | 抖音网页链接 | https://www.douyin.com/video/... |

### 优势

- 无需等 BiliNote 下载完毕——yt-dlp 独立工作
- 元数据完整，包含点赞/转发/评论数据（BiliNote 的 audio.json 不包含这些）
- 即使 bcut 永不恢复也照样能提取可用信息
- 可用于所有抖音视频，不限平台

### 局限

- 不提取章节（chapter_list）信息——Douyin 视频很少用此功能
- 不提取视频文案类 caption（通常为空，只有 hashtag）
- 不能直接获得语音转写内容

## 方式 B（备用）：从 BiliNote 进程日志提取

BiliNote 的抖音下载器在下载阶段会请求 `aweme/v1/web/aweme/detail/` API，返回的完整 JSON 打印在进程 stdout 中。找到 `Response JSON: b'{...}'` 那段。

### 从进程日志提取

```bash
# 提取 caption（视频文案）
grep -oP '"caption":"\K[^"]*' /path/to/process_log.txt

# 提取 chapter_list
grep -oP '"chapter_list":\[.*?\]' /path/to/process_log.txt | python -c "import json,sys; d=json.loads(sys.stdin.read()); [print(f'{c[\"timestamp\"]//1000}s - {c[\"desc\"]}') for c in d]"

# 提取作者名
grep -oP '"nickname":"\K[^"]*' /path/to/process_log.txt | head -1

# 提取统计信息
grep -oP '(digg|comment|collect|share)_count":[0-9]*' /path/to/process_log.txt | tail -4
```

### 关键字段（在 aweme_detail 中）

| 字段路径 | 说明 | 示例 |
|---------|------|------|
| `author.nickname` | 作者昵称 | "Damon从0学ai" |
| `author.follower_count` | 粉丝数 | 1152 |
| `author.total_favorited` | 总获赞数 | 11002 |
| `caption` | 视频文案全文（可能为空） | "很多人用 AI 研究一个新行业..." |
| `desc` | 视频描述/标题 | "前端设计师的宝藏工具！" |
| `item_title` | 视频标题 | "前端设计师的宝藏工具！" |
| `chapter_list[].desc` | 章节标题 | "引言"、"搭建行业数据库" |
| `chapter_list[].detail` | 章节详细描述 | 含具体内容 |
| `chapter_list[].timestamp` | 章节时间戳（毫秒） | 16000 |
| `chapter_list[].url` | 章节封面图 URL | https://... |
| `video_tag[].tag_name` | 视频分类标签 | "科技 > 行业资讯 > 互联网资讯" |
| `statistics.digg_count` | 点赞数 | 22211 |
| `statistics.comment_count` | 评论数 | 333 |
| `statistics.collect_count` | 收藏数 | 22827 |
| `statistics.share_count` | 分享数 | 3644 |
| `risk_infos.type` | 风险标签（44=AI生成内容） | 44 |
| `duration` | 时长（毫秒） | 32207（≈32秒） |
| `create_time` | 发布时间（Unix时间戳） | 1778407200 |

### 注意事项

- caption 字段可能为空字符串（如视频没有文字文案），此时用 `desc` 或 `item_title` 替代
- chapter_list 字段可能为 null（短视频通常没有章节拆分）
- 进程日志很大（约 150KB+），用 grep 提取关键字段效率更高
- ⚠️ 注意：BiliNote 可能不会将 aweme_detail 写入 app.log（只输出到 stdout），此时 grep 无法提取到数据。**方式 A（yt-dlp）更可靠。**

## 提取后的处理流程

拿到元数据后（无论用方式 A 还是方式 B），交给 AI 分析生成笔记。如果 AI 本身是主题领域的知识模型，可以通过标题和标签推断视频的核心论述结构，整理为结构化的分析笔记（超出单纯的数据转述）。
