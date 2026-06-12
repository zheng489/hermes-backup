# 用户平台接入历程 (郑 — Windows 10 中文用户)

2026年6月，这位用户尝试了多种方式将 Hermes 接入桌面/手机聊天。以下是完整历程和教训。

## 0. 起点：桌面小z应用（已删除）

用户最初用 customtkinter 做了桌面小z应用，后来删掉了。详见 [user-preferences.md](user-preferences.md)。

## 1. 微信 (Weixin / WeChat) ❌ 失败

**方法：** `hermes gateway setup` → 选 #12 Weixin → 终端显示二维码 → 手机微信扫码

**遇到的问题：**
- 设置向导是交互式的，远程终端（PTY）无法自动操作
- 用户扫码后没有在手机上点「确认登录」→ 卡住
- 二维码有时效性，超时后需要重新获取
- 配置错位：`hermes config set` 把 weixin 放到了 `display.platforms.weixin` 而不是顶层的 `platforms.weixin`，导致网关报 "No messaging platforms enabled"

**修复：** 用 `hermes config set platforms.weixin.enabled true` 正确设置顶层配置。`display.platforms.weixin` 要设为 false 或删除。

**结论：** 微信个人账号接入对 Windows 用户不友好——需要扫码 + 手机上确认，两步缺一不可。

## 2. 钉钉 (DingTalk) — 未尝试，但已调研

**前提条件（门槛较高）：**
- 需要钉钉**企业/组织**（个人不能直接创建机器人）
- 需要去[钉钉开发者控制台](https://open-dev.dingtalk.com/)注册应用
- 需要拿到 **Client ID (AppKey)** 和 **Client Secret (AppSecret)**
- 需要钉钉组织管理员权限来查自己的**用户 ID**

**优点：**
- WebSocket 流模式，不需要公网 IP
- 不需要扫码，直接填凭证就行
- 支持私聊 + 群 @

## 3. QQ 机器人 — 当前计划

**前提条件：**
- 去 https://q.qq.com/ 注册机器人应用
- 拿到 **App ID** 和 **App Secret**
- 启用意图（Intents）：C2C 消息、群 @消息、频道消息

**配置方式：**
```
pip install aiohttp httpx
hermes gateway setup  → 选 QQ Bot
```

**环境变量：**
```
QQ_APP_ID=your-app-id
QQ_CLIENT_SECRET=****
QQ_ALLOW_ALL_USERS=true  # 或 QQ_ALLOWED_USERS=openid1,openid2
```

**优点：**
- 不需要企业组织，个人 QQ 就行
- WebSocket 长连接，不需要公网 IP
- 不需要扫码，直接填 App ID + Secret
- 支持私聊、群 @、语音消息（含 ASR 转录）

## 通用教训

### 配置位置错误
- `hermes config set` 默认把平台配置写到 `display.platforms.<name>` 下
- 但网关读的是顶层 `platforms.<name>`
- **必须用** `hermes config set platforms.<name>.enabled true` 来设置
- 同时要清理 `display.platforms.<name>` 下的错误配置（设为 false）

### 远程设置交互式向导
- `hermes gateway setup` 是交互式的，远程终端（PTY）无法自动输入
- 必须用户在本地终端上操作
- 替代方案：直接手动配置 `.env` 和 `config.yaml`

### 扫码类登录（微信）
- 二维码是向 iLink Bot API 实时请求的，动态 token
- 可以通过 Python 直接调用 `gateway.platforms.weixin.qr_login(hermes_home_path)` 获取二维码 URL
- 用户拿到 URL 后需在手机上打开 → 微信扫码 → **点确认登录**（最后一步最容易被忽略）

### Windows 中文用户的包安装
```
# 在 git-bash 中不能使用 %USERPROFILE% 变量
# 正确方式：
/c/Users/郑/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe -m pip install <package>
```
