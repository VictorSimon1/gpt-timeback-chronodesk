# 声音工作流

## 三种输入

1. 自备录音最便携。放到本集 media/，audio.json 的 recordings 用对白起始秒字符串作键，例如 `{"recordings":{"0.4":"media/intro.wav"},"music":[],"master":null}`。整数键写 "3"。指定录音优先于生成缓存。
2. 逐角色离线合成。Apple Silicon、Python 3.11 运行下面的命令，准备本地 [VoxCPM2-4bit MLX 模型](https://modelscope.cn/models/mlx-community/VoxCPM2-4bit)。模型目录包含 config.json、tokenizer.json 和权重。无需把权重放入仓库。
3. 已有完整混音时，设置 `{"master":"media/full.m4a","music":[],"recordings":{}}`。总时长需与剧本相差不超过 150 毫秒。直接用该混音，跳过语音与操作声叠加。字幕按对白起点和下一句间隔估算，应另行校对。

```sh
python -m pip install mlx-audio==0.6.13 soundfile
python scripts/series.py voice "$EP" --model ~/Models/VoxCPM2-4bit
python scripts/series.py render "$EP"
```

## 直接使用角色音色

陈默用 student，周老师用 teacher，王老师用 wang。项目 voices/音色名/ref.wav 优先于内置 assets/voices/音色名/ref.wav。每个声音目录含参考 WAV 和文字 prompt.txt。模型只需 WAV。换音色后移走旧 takes 缓存。

## 配乐与操作声

在 audio.json 中使用 `{"music":[{"file":"@E003.flac","start":0,"end":12,"offset":25,"gain":0.35}],"master":null,"recordings":{}}` 即可从第 25 秒取 12 秒配乐。@demo.wav 是短版。其他路径相对本集。键鼠音效随时间轴触发。assets/E003-fx.m4a 是长版独立操作声轨，供试听和剪辑。
