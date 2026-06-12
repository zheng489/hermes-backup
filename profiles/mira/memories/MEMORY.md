Created Hermes evolution dashboard at C:\Users\郑\hermes-evolution.html with daily cron job (schedule: 0 9 * * *, name: 进化档案每日更新, job_id: c956e508bf0d). Update script at ~/AppData/Local/hermes/scripts/update_evolution.py. Cron job uses script mode (not agent mode) since it's a pure data-collection Python script.
§
User's 小z desktop assistant has been deleted. User is currently trying to set up QQ Bot gateway integration. Her current Hermes platform-adventure history (WeChat→DingTalk→QQ) is documented in skill hermes-desktop-gui/references/user-platform-journey.md.
§
User is a software tester/developer comfortable with patching Electron apps (asar unpack/repack, CDP debugging, webRequest interception). Chinese-language technical communication preferred.
§
Windows 上注册 MCP server 时，如果 Python 路径包含中文字符，`hermes mcp add --command "python path/script.py"` 会失败（WinError 2 找不到文件）。必须用分离形式：`hermes mcp add <name> --command "<python.exe绝对路径>" --args "<script.py绝对路径>"`。脚本本身存放在中文路径下是 OK 的，因为被 Python 解释器打开而不是直接由 shell 启动。
§
Windows 桌面快捷方式创建：不能用 PowerShell inline -Command 模式（中文路径会 ParserError），必须用临时 .vbs 文件 + cscript 或 .ps1 文件（utf-8-sig 编码）。这个模式已写入 python-desktop-app skill 的 Phase 6 和 pyside6-desktop-app 的 Pitfalls 部分。
§
铁纪律：绝不把软件/工具/项目装到 C 盘，除非万不得已。优先装 D 盘或用户目录下的非系统分区。
§
guizang-ppt-skill installed (op7418/guizang-ppt-skill, 15K⭐)—歸藏's Swiss Style HTML web deck generator. Style B (IKB blue, Inter/Helvetica, 12-col grid, pure right angles) is the default for Chinese tech presentations. Load with skill_view(name='guizang-ppt'). PPTX export via python-pptx (see powerpoint skill references/python-pptx.md).