# 视频背景音乐识别（Video Background Music Identification）

> 英文版说明：[README.md](README.md)

一个可复用的 Codex Skill / 插件，专门解决「这个视频的 BGM 是什么」——尤其是视频里混着风声、人声、机械声或音效、直接听歌识曲会出错的情况。

它会先看文字线索，再提取混合音轨，把音乐层从噪音中分离出来，在征得同意后提交指纹识别，最后用全曲互相关在本地独立验证候选歌曲，输出带证据的报告。

## 核心特点

- **先看最便宜的线索**：分析音频之前，先检查视频标题、描述、置顶评论、画面水印和片尾字幕——很多创作者会直接写明歌名。
- 用 FFmpeg 提取无损音轨和试听副本。
- 用 HPSS 分离出被风声等宽频噪音盖住的音乐层。
- 人声/歌声喧宾夺主时，可选 Demucs 生成无人声版本。
- 向 Shazam 提交指纹前必须获得用户明确同意。
- **多段交叉验证**：只有相邻片段识别出同一首歌才可信，单次命中视为噪音。
- **常识过滤**：候选歌曲的发行时间必须早于视频发布时间；歌手/渠道要符合创作者的版权音乐使用习惯，不符合的直接排除。
- 用严格的滑动归一化互相关（NCC）验证确切录音版本和时间点。
- 与似是而非的错误候选做对照，而不是盲信单一结果。
- 长视频只处理选定的片段；默认隐去本地绝对路径。
- 产出标签清晰的文件和带证据链的报告。

## 仓库结构

```text
.
├── .codex-plugin/
│   └── plugin.json                   # Codex 插件标准清单
├── .github/workflows/validate.yml    # CI 自动校验
├── skills/
│   └── video-background-music-identification/
│       ├── SKILL.md                  # 工作流与决策门（给 AI 读的指令，英文）
│       ├── agents/openai.yaml        # Skill 界面元数据
│       ├── scripts/                  # 提取、识别、验证脚本
│       ├── references/               # 方法原理、提示词库、完整案例
│       └── assets/report-template.md # 报告模板
├── tests/                            # 合成样本与隐私回归测试
├── CONTRIBUTING.md
├── LICENSE
├── README.md                         # 英文说明
└── README.zh-CN.md                   # 本文件
```

仓库遵循「给人看的文档」与「给 AI 读的 Skill 指令」分离的标准做法：理论和案例放在 `references/`，让核心的 `SKILL.md` 保持精简。

> **为什么 SKILL.md 是英文的？** SKILL.md 是给 AI 模型读的指令，不是给人读的文档。英文写法紧凑、节省 token，而且无论用户用什么语言提问，模型都能正常执行。触发词里已包含中文（如「这个视频的BGM是什么」），中文用户可以直接用中文提问来触发。

## 安装

### 方式一：让 Codex 从 GitHub 安装

```text
Use $skill-installer to install the video-background-music-identification skill from:
https://github.com/Snoop2023/video-background-music-identification-skill/tree/main/skills/video-background-music-identification
```

### 方式二：手动安装独立 Skill

```bash
git clone https://github.com/Snoop2023/video-background-music-identification-skill.git
mkdir -p ~/.agents/skills
cp -R video-background-music-identification-skill/skills/video-background-music-identification ~/.agents/skills/
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills"
Copy-Item -Recurse "video-background-music-identification-skill\skills\video-background-music-identification" "$HOME\.agents\skills\"
```

Codex 会自动检测 Skill 变更。如果新 Skill 没有立刻出现，重启 Codex 即可。

仓库还包含标准的 `.codex-plugin/plugin.json` 清单，可用于插件打包分发。

## 依赖

先创建虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-core.txt
```

安装 FFmpeg：macOS 用 `brew install ffmpeg`，Debian/Ubuntu 用 `sudo apt-get install ffmpeg`，Windows 用 `winget install Gyan.FFmpeg`。PowerShell 下用 `.venv\Scripts\Activate.ps1` 激活环境。

可选功能按需安装：

```bash
# 指纹识别
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-recognition.txt

# 人声/歌声分离（下载量较大）
python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-speech.txt
```

## 使用

显式调用 Skill：

```text
Use $video-background-music-identification to identify and independently verify the background music in this video.
```

也可以直接用中文提问触发，例如「这个视频的BGM是什么」「帮我识别这段视频里的配乐」。

## 工作流程

```text
媒体输入
  -> 先看元数据 / 画面 / 描述里的文字线索
  -> 记录元数据 + SHA-256 指纹
  -> 提取未经处理的原始音轨
  -> 声音分层分析 + 频谱图
  -> HPSS 谐波分离
  -> 征得同意后提交指纹，获得候选
  -> 相邻片段一致性 + 常识过滤
  -> 查找官方或授权参照音频
  -> 全曲严格 NCC 对齐
  -> 错误候选对照
  -> 带证据的报告 + 官方播放链接
```

核心原则：每个识别结果都必须能解释用户所问的那层声音。在版本检查和独立本地证据支持之前，任何匹配都只是候选。

## 独立脚本用法

准备音频层：

```bash
python3 skills/video-background-music-identification/scripts/prepare_audio.py \
  INPUT.mp4 --start 120 --duration 60 --output-dir analysis
```

短视频可省略 `--start` 和 `--duration`。长视频建议先取 20–90 秒的代表片段，减少内存占用和识别噪音。

人声盖住音乐时，生成可选的无人声版本：

```bash
python3 skills/video-background-music-identification/scripts/separate_vocals.py \
  analysis/full_audio.wav --output-dir analysis
```

征得同意后提交指纹：

```bash
python3 skills/video-background-music-identification/scripts/recognize_shazam.py \
  analysis/music_harmonic_hpss.wav \
  --consent-to-external-fingerprint-submission \
  --output analysis/shazam.json
```

本地验证候选录音：

```bash
python3 skills/video-background-music-identification/scripts/compare_candidate.py \
  analysis/music_harmonic_hpss.wav candidate.m4a \
  --output analysis/comparison.json
```

参照音频特别长时，用 `--candidate-start` 和 `--candidate-duration` 限定范围。JSON 默认只存文件名；仅在做本地隐私审计时才加 `--include-paths`。

## 输出文件标签

| 文件 | 含义 |
|---|---|
| `full_audio.wav` | 未经处理的无损提取，包含所有混合声层 |
| `full_audio.mp3` | 原始音轨的试听副本 |
| `music_harmonic_hpss.wav` | 谐波增强的分析用音频 |
| `music_harmonic_hpss.mp3` | HPSS 版本的试听副本 |
| `music_no_vocals.wav` | 可选的 Demucs 无人声版本 |
| `manifest.json` | 来源元数据、哈希、参数与文件标注 |

外部下载的环境声预览必须保留其参照标签，不得冒充从源视频中分离出的音轨。

## 隐私默认设置

- 清单和对比 JSON 只存文件名，不存本地绝对路径。
- `--include-paths` 是本地隐私审计的显式开关。
- Demucs 在本地下载模型权重并处理音频。
- Shazam 指纹提交属于外部行为，需要同意标志。
- 源视频、商业音频、Cookie 和凭证一律不进仓库。

## 完整案例

仓库附带的[案例研究](skills/video-background-music-identification/references/case-study.md)记录了一段风声主导的录音：

- 直接指纹识别认出的是环境声那一层；
- HPSS 分离后暴露出用户真正想问的电影感弦乐；
- 全曲 NCC 把正确录音定位到 `02:16.48`；
- 一个似是而非的错误候选得分仅约 `0.0198`，被排除。

源视频、提取的商业音频、下载的母带、Cookie 和凭证均不包含在本仓库中。

## 校验

```bash
python3 /path/to/skill-creator/scripts/quick_validate.py \
  skills/video-background-music-identification

python3 /path/to/plugin-creator/scripts/validate_plugin.py .

python3 -m pip install -r skills/video-background-music-identification/scripts/requirements-dev.txt
python3 -m pytest -q
```

每次 push 和 PR 都会触发 GitHub Actions 运行测试。脚本也已对照完整案例实测。贡献要求见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

MIT。第三方服务、录音和元数据仍受其各自条款与权利约束。
