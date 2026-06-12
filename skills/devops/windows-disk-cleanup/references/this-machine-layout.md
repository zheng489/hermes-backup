# 郑的 C 盘已知布局 (2026-06-12 发现)

## 分区概况
- 总量: 200 GB
- 首次检查: 134 GB 已用 / 67 GB 剩余
- 清理后: 123 GB 已用 / 78 GB 剩余
- 清理释放: ~11 GB (回收站521MB + Temp 2.3GB + NVIDIA 4.5GB + CrashDumps 140MB + DISM ~3GB)

## 安装软件清单
### Program Files
- 7-Zip, Git, Node.js, WSL
- Google Chrome
- Microsoft Office (4.5 GB), OneDrive (534 MB)
- BlueStacks (安卓模拟器), MuMuVMMVbox
- Riot Vanguard + AntiCheatExpert (反作弊)
- Electronic Arts, Rockstar Games (游戏平台)
- Logitech G HUB (467 MB), Tobii (眼动追踪)
- Tencent (2.7 GB), TencentDocs
- NVIDIA GPU 驱动 (911 MB)
- DAUM (PotPlayer, 180 MB)

### Program Files (x86)
- Kingsoft/WPS Office
- Lenovo HiSuite (1.8 GB), LeiGod_Acc (雷电模拟器, 1.7 GB)
- Razer (970 MB)
- Adobe 组件, X-Rite 色彩管理
- Tencent (160 MB), Netease 网易
- EasyAntiCheat_EOS (Epic)

### ProgramData 大目录
- NVIDIA Corporation (4.6 GB, 主在 NVIDIA app/UpdateFramework)
- Adobe (2.3 GB, CameraRaw 配置/模型)
- LGHUB (1.8 GB)
- Tencent (1.5 GB)
- Lenovo (685 MB)
- Razer (640 MB)
- Microsoft (579 MB)
- NVIDIA (498 MB, 驱动相关)

## 常见大文件
- pagefile.sys: 2 GB (虚拟内存, 正常)
- MRT.exe: 213 MB (恶意软件移除工具, 随更新增大)

## 桌面文件 (共 5.2 GB)
- 和一盐预设包.zip: 2 GB (已清理到回收站)
- 信托课程实习作业 (DOC 6.7 MB)
- 六级备考资料文件夹
- 证券投资学实习、公司金融 课程文件夹
- 电子书/刷题/软件 等文件夹

## 用户目录
- OneDrive: 基本未使用 (14 KB)
- 常用工具: .hermes, .claude, .cursor, PycharmProjects
- 开发项目: projects/, scripts/
- 学习资料: 公司金融, 信托, 证券投资学实习

## 特殊路径
- C:\c\Users\ — 符号链接 junction
- C:\venv\ — Python 虚拟环境 (17 MB)
- C:\tmp_pip\ — pip 缓存 (41 MB, 可清理)
