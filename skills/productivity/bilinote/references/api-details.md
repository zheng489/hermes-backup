# BiliNote API 详细参考

基于源码 `backend/app/routers/note.py` 分析。

## /api/generate_note (POST)

### 请求体 (VideoRequest)

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| video_url | string | 是 | 视频链接 |
| platform | string | 是 | bilibili / youtube / xiaohongshu / douyin |
| quality | string | 是 | 下载质量 (DownloadQuality) |
| model_name | string | 是 | AI 模型名 (如 gpt-4o-mini) |
| provider_id | string | 是 | LLM 供应商 ID |
| screenshot | bool | 否 | 是否截图 (默认 false) |
| link | bool | 否 | 是否添加链接 (默认 false) |
| task_id | string | 否 | 重试时复用 |
| format | list | 否 | 输出格式，如 ["markdown"] |
| style | string | 否 | 笔记样式 |
| extras | string | 否 | 额外参数 |
| video_understanding | bool | 否 | 视频理解 |
| video_interval | int | 否 | 截图间隔 |
| grid_size | list | 否 | 截图网格 |
| prefetched_transcript | dict | 否 | 客户端预取字幕 \{language, full_text, segments\} |

### 返回值

```json
{
  "code": 0,
  "msg": "success",
  "data": {
    "task_id": "uuid-string"
  }
}
```

## /api/task_status/{task_id} (GET)

### 返回值 (成功时)

```json
{
  "code": 0,
  "data": {
    "status": "SUCCESS",
    "result": {
      "task_id": "xxx",
      "video_id": "xxx",
      "platform": "bilibili",
      "markdown": "# 笔记标题\n\n笔记内容...",
      "screenshots": [],
      "title": "视频标题",
      "cover": "封面URL",
      "duration": 1234
    },
    "task_id": "xxx"
  }
}
```

### 返回值 (处理中)

```json
{
  "code": 0,
  "data": {
    "status": "PENDING",
    "message": "任务排队中",
    "task_id": "xxx"
  }
}
```

## /api/delete_task (POST)

删除笔记记录。

```json
{
  "video_id": "xxx",
  "platform": "bilibili"
}
```

## /api/image_proxy (GET)

代理 B站图片（处理 Referer 防盗链）。

参数: `url` — 图片地址。

## 核心流程

1. `generate_note` 接收视频链接 → 提取 video_id → 生成 task_id
2. 后台任务 `run_note_task`:
   - 下载音频 → 用 Transcriber (fast-whisper/bcut/kuaishou) 转写
   - 调用 AI LLM 生成笔记
   - 生成本地截图
   - 保存结果到 `note_results/{task_id}.json`
3. 客户端轮询 `task_status` 直到 SUCCESS

## 转写器配置 (.env)

```
TRANSCRIBER_TYPE=fast-whisper   # fast-whisper / bcut / kuaishou
WHISPER_MODEL_SIZE=base          # tiny / base / small / medium / large-v3
```

note_results 和缓存文件输出目录默认为 `./note_results/`。
