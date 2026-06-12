# FunASR / Paraformer 本地转写方案

当 bcut（B站ASR）和 kuaishou（快手ASR）均不可用时，使用阿里达摩院的 Paraformer 模型进行本地离线转写。模型通过 ModelScope（阿里模型仓库，国内网络可访问）下载。

## 前置条件

- Python 环境（BiliNote 的 venv 可直接用）
- uv（替代 pip）

## 安装依赖

```bash
cd /d/BiliNote/backend

# 基础依赖
uv pip install funasr torchaudio addict -i https://pypi.tuna.tsinghua.edu.cn/simple

# 如果缺少 PyAV（用于 MP3→WAV 转换）
uv pip install av -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 转写脚本

```python
from funasr import AutoModel
import av, os

def transcribe_audio(mp3_path: str) -> str:
    """使用 Paraformer 转写中文音频，返回完整文本"""
    wav_path = mp3_path.replace('.mp3', '_asr.wav')

    # 转换为 16kHz 单声道 WAV（Paraformer 要求）
    with av.open(mp3_path) as container:
        output = av.open(wav_path, 'w', format='wav')
        out_stream = output.add_stream('pcm_s16le', rate=16000, layout='mono')
        for frame in container.decode(audio=0):
            frame.pts = None
            for packet in out_stream.encode(frame):
                output.mux(packet)
        for packet in out_stream.encode(None):
            output.mux(packet)
        output.close()

    # 加载模型（首次会下载 ~944MB，后续缓存）
    model = AutoModel(
        model='paraformer-zh',
        model_revision='v2.0.4',
        vad_model='fsmn-vad',
        vad_model_revision='v2.0.4',
        punc_model='ct-punc-c',
        punc_model_revision='v2.0.4',
        disable_update=True,  # 跳过版本检查
    )

    result = model.generate(input=wav_path, batch_size_s=300)

    # 提取文本
    text = ''
    if isinstance(result, list) and len(result) > 0:
        for item in result:
            if isinstance(item, dict):
                text += item.get('text', '') + '\n'
    elif isinstance(result, dict):
        text = result.get('text', '')

    # 清理临时文件
    if os.path.exists(wav_path):
        os.remove(wav_path)

    return text.strip()
```

## 模型信息

| 项目 | 说明 |
|------|------|
| **模型** | Paraformer-large (非自回归端到端语音识别) |
| **提供方** | 阿里达摩院 (DAMO Academy) |
| **ModelScope ID** | `iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch` |
| **模型大小** | ~944MB (model.pt) |
| **缓存路径** | `C:\Users\<user>\.cache\modelscope\hub\models\iic\speech_seaco_paraformer*` |
| **语言** | 中文普通话 |
| **采样率要求** | 16kHz 单声道 WAV |
| **额外组件** | VAD (`fsmn-vad`) + 标点恢复 (`ct-punc-c`) |

## 已知问题

1. **首次加载慢**：~944MB 模型下载需要几分钟（实测约 40 秒在 20MB/s 网络下）
2. **模型缓存不跨环境**：venv 重新创建后需重新下载
3. **依赖较多**：funasr 会安装 torch、transformers 等（总 ~1GB 额外空间）
4. **Paraformer 只支持中文**：英文视频需用其他方案（yt-dlp 元数据兜底或等待 whisper 模型能下载）
5. **CPU 推理慢**：此机器无 CUDA，均跑在 CPU 上。4分49秒音频转写约需 2-3 分钟。BiliNote 的转录阶段超时可能触发，需耐心等待（实测 20 次轮询 × 10 秒 = 200 秒内能完成）
6. **available_types 列表未更新**：BiliNote 的配置 API 返回的 `available_types` 列表是硬编码的，不会显示 `paraformer` 类型。但这不影响功能——`transcriber_config` 端到端正确切换后，调 `generate_note` 时会走 `get_transcriber("paraformer")` 分支。前端界面不会显示 paraformer 按钮，但不影响使用。

## 对比其他转写器

| 转写器 | 可用性 | 速度 | 质量 | 网络要求 |
|--------|--------|------|------|---------|
| bcut (B站ASR) | ❌ 已失效 | 快 | 好 | 需公网 |
| kuaishou | ❌ 已禁用 | 快 | 好 | 需公网 |
| fast-whisper | ❌ 模型下不了 | 快(GPU) | 好 | 离线 |
| **FunASR/Paraformer** | **✅ 可用** | 慢(CPU) | 很好 | 仅首次需网 |
| yt-dlp 元数据 | ✅ 始终可用 | 秒级 | N/A | 需公网 |

## 实测数据（此机器）

| 项目 | 实测值 |
|------|--------|
| 测试音频 | 抖音 4分49秒 MP3 (4.5MB) |
| 模型下载 | ~45秒完成 944MB (约 20MB/s) |
| 转写耗时 (CPU) | ~2分钟 (4分49秒音频) |
| 缓存路径 | `~/.cache/modelscope/hub/models/iic/speech_seaco_paraformer_large_asr_nat-zh-cn-16k-common-vocab8404-pytorch` |
| 转录质量 | 优秀（中文普通话，带标点，无错字漏句） |

## BiliNote 集成

在 BiliNote 中已注册为 `"paraformer"` 转写器类型：

- 模块：`D:/BiliNote/backend/app/transcriber/paraformer.py`
- 注册：`D:/BiliNote/backend/app/transcriber/transcriber_provider.py`
- 切换命令：
  ```bash
  curl -s -X POST http://localhost:8483/api/transcriber_config \
    -H "Content-Type: application/json" \
    -d '{"transcriber_type": "paraformer"}'
  ```

代码会全局单例缓存模型实例（`_funasr_model` 全局变量），多次调用只加载一次模型。每次调用时自动将 MP3 转为 16kHz WAV（通过 PyAV）后送入模型推理。
