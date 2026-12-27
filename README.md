# GPT TimeBack ChronoDesk · AI 穿越短剧视频制作 Skill

用一个 Markdown 表格编排一集桌面电影。聊天、AI 回复、文件、鼠标、键盘、配乐和对白都用同一条秒级时间轴。可作为 Codex Skill 安装，也能只运行 Python 脚本。

**唯一示例是第三集。** [80 秒精剪](examples/series/episodes/E003/精剪.mp4) · [剧本](examples/series/episodes/E003/剧本.md) · [连续性](examples/series/episodes/E003/连续性.md) · [长版拆解](references/episode-03.md)

[11 分 28 秒长版预览（音乐和操作声，无人声）](https://github.com/VictorSimon1/gpt-timeback-chronodesk/releases/download/v0.6.0/ChronoDesk-E003.mp4) · [长版源码和时码](examples/long) · [13 张关键帧](examples/long/frames)

| 校园网页 | 研究任务 | 结尾 |
|---|---|---|
| ![校园](examples/long/frames/613.jpg) | ![进度](examples/long/frames/031.jpg) | ![结尾](examples/long/frames/682.jpg) |

**可直接使用的素材**　[陈默](assets/voices/student/ref.wav) · [周老师](assets/voices/teacher/ref.wav) · [王老师](assets/voices/wang/ref.wav) · [原创配乐](assets/music/E003.flac) · [操作声轨](assets/E003-fx.m4a)

三条参考声均为独立合成。续集从 [Agent 交接指令](HANDOFF.md) 开始，无需准备原视频。

## 画面库

下载后打开 [gallery/index.html](gallery/index.html)，切换系统、助手、场景，点击画面查看原图。把复制的字段合并到单集 episode.json 或全剧 series.json。默认使用 Windows 7 和 ChatGPT。若要指定模型名，显式填写 model。切换助手时移除旧的 model 可自动选用新名称。剧本文字和对白仍由作者决定。

```json
{"system":"xp","assistant":"claude","model":"Claude Sonnet"}
```

[4 套桌面](gallery/systems.jpg) · [12 种助手组合](gallery/assistants.jpg) · [8 种应用窗口](gallery/scenes.jpg)

system 可选 xp、win7、win10、win11。assistant 可选 chatgpt、claude、gemini。配置作用于 Markdown 渲染器。已导出的影片和 examples/long 专用绘制脚本保持原样。界面为剧情用程序绘图。运行 python scripts/gallery.py 可重新绘制预览。

## 跑通示例

下载 [最新发布包](https://github.com/VictorSimon1/gpt-timeback-chronodesk/releases/latest)，解压后进入 gpt-timeback-chronodesk 目录，或直接克隆仓库。

```sh
git clone https://github.com/VictorSimon1/gpt-timeback-chronodesk.git
cd gpt-timeback-chronodesk
```

准备 Python 3.11+、FFmpeg（含 libx264、AAC）和 ffprobe。macOS 默认系统黑体。Linux 或 Windows 设置 CJK_FONT 指向支持中文的字体文件，字体合集用 FONT_INDEX 选择简体中文。Noto Sans CJK 常用索引 2。以下命令在仓库根目录运行。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/series.py check examples/series/episodes/E003
python scripts/series.py render examples/series/episodes/E003
```

已附 5 条预生成对白和音效。上述流程无需模型、账号或 API 密钥。输出在本集 build/ 下，包含 film.mp4、captions.srt、timeline.json、board-*.jpg，以及对白、音乐、操作声和混音 WAV。1280 × 720，30 fps。用完整混音 master 时只输出合成视频、字幕、时间轴和分镜。

## 给新 Agent

将含 SKILL.md 的整个目录放到 ~/.codex/skills/gpt-timeback-chronodesk，遇到已有安装先备份；也可以直接让 Agent 阅读本目录的 SKILL.md。不要把安装目录当剧集目录。复制 [交接指令](HANDOFF.md) 即可开始。项目没有预写下一集。

## 从剧本开始

```sh
cp -R examples/series ../my-series
python scripts/series.py new ../my-series 4 "待定"
```

编辑新建的剧本.md 和 audio.json。复制过来的 series.json 记录全剧角色、模型和起始时间。每集可用 episode.json 覆盖 date 等字段。更换音色时在新集覆盖整个 voices 字典。新集不会覆盖旧集。

```sh
EP=../my-series/episodes/E004
python scripts/series.py check "$EP"
python scripts/series.py board "$EP"
python scripts/series.py render "$EP" --preview
```

预览在 build/preview 下，仅有屏幕、字幕、音效和配置的背景音乐。按 [音频指南](references/audio.md) 生成或导入对白，再运行 `python scripts/series.py render "$EP"`。全片应留出读屏和输入时间，避免用加速掩盖对白越界。

## 工程结构

| 文件 | 作用 |
|---|---|
| SKILL.md、agents/openai.yaml | Agent 入口及界面元信息 |
| templates/ | 空白剧本、系列与声音配置 |
| examples/series/episodes/E003/ | 第三集精剪的可运行工程及连续性记录 |
| scripts/series.py | 建集、检查、时间轴解析和本地克隆 |
| scripts/desktop_ui.py、stage.py、studio.py | 复古桌面、窗口、输入、混音和成片 |
| examples/long/ | 长版专用场景源码、字幕、对白、关键帧和配乐生成程序 |
| assets/ | 可重用的声音样本、音效、图标和原创配乐片段 |
| references/ | [轨道格式](references/timeline.md)、[配音](references/audio.md)、[第三集分析](references/episode-03.md) |

## 许可

见 [LICENSE](LICENSE) 和 [素材清单](NOTICE.md)。MIT 覆盖本项目代码。原片、第三方音乐、私人音色和模型权重不在开源包里。故事示例和品牌展示的适用范围另见素材清单。
