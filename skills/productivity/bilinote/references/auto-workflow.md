# 视频分析自动工作流（本用户专用）

用户要求：收到视频链接后 **自动执行**，一步不用问。

## 完整执行顺序

1. `skill_view(name='bilinote')` — 必须先加载本 skill
2. `curl -s -o /dev/null -w "%{http_code}" http://localhost:8483/` — 检查 BiliNote 后端
   - 返回 404 → 在跑
   - 返回空/无响应 → 需要启动
3. 如未运行，启动：
   ```bash
   cd /d/BiliNote/backend && source $HOME/AppData/Local/hermes/hermes-agent/venv/Scripts/activate && PYTHONUNBUFFERED=1 python -u main.py
   ```
4. `curl -s http://localhost:8483/api/get_all_providers` — 检查 AI 供应商
5. 用 DeepSeekV4 提交（id: `9bbeb1a1-9dd0-4c80-9745-a0f0b7de0cb4`）
6. `POST /api/generate_note` — 提交任务
7. 轮询 `GET /api/task_status/{id}` 直到 SUCCESS
8. 输出完整笔记给用户
9. 保存摘要到 `E:/Obsidian/Obsidian Vault/视频分析记录.md`

## API 提交模板

```bash
curl -s -X POST http://localhost:8483/api/generate_note \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "<抖音短链或完整URL>",
    "platform": "douyin",
    "quality": "medium",
    "model_name": "deepseek-chat",
    "provider_id": "9bbeb1a1-9dd0-4c80-9745-a0f0b7de0cb4",
    "format": ["markdown"],
    "style": "",
    "extras": ""
  }'
```

## 禁止操作

- ❌ 不要用 cv2 提取视频帧
- ❌ 不要下载视频到本地分析
- ❌ 不要用 ffmpeg 处理音视频
- ❌ 不要问"要不要继续"、"要不要换方式"

## Obsidian 保存格式

文件路径：`E:/Obsidian/Obsidian Vault/视频分析记录.md`
标题格式：`## YYYY-MM-DD`
每条记录用 `---` 分隔
内容含：标题、来源、作者、链接、时长、热度（点赞/转发）、标签、核心逻辑、转写方式
