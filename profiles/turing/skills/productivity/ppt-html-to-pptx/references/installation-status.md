# PPT Skill 安装状态

最后更新：2026-06-08

| Skill | 来源 | ⭐ | 安装状态 | 说明 |
|-------|------|:--:|:--------:|------|
| guizang-ppt-skill | op7418/guizang-ppt-skill | 15K | ✅ | Swiss Style / 电子杂志风，HTML 横向翻页 |
| frontend-slides | zarazhangrui/frontend-slides | 20K | ✅ | 零依赖 HTML 幻灯片，12 种视觉预设 |
| frontend-transfer-pptx | DoTheWorkNow/frontend-transfer-pptx | 0 | ✅ | 将 frontend-slides HTML 转成可编辑 PPTX |
| ppt-master | hugohe3/ppt-master | — | ❌ 待重试 | AI 驱动原生 PPTX，网络问题未下载成功 |

## 安装方式

所有 skill 通过以下方式安装：
```
git clone --depth 1 <repo_url> ~/AppData/Local/hermes/skills/<name>
```

或使用 GitHub API zipball：
```
curl -skL "https://api.github.com/repos/<user>/<repo>/zipball/<branch>" -o /tmp/skill.zip
unzip -q /tmp/skill.zip -d /tmp/extract
cp -r /tmp/extract/<folder>/* ~/AppData/Local/hermes/skills/<name>/
```

## 网络问题

Windows 上 GitHub 连接不稳定：
- git clone 可能超时 → 改用 curl + zipball API
- Python urllib SSL 错误 → 改用 curl -sk（跳过 SSL 验证）
- 跨 terminal 调用时 /tmp 路径不持久 → 用 Python tempfile.gettempdir()
