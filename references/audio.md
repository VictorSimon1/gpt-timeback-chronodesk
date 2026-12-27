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

## 让角色复用授权的参考音色

声音槽位按系列共享。先查找 项目/voices/音色名/ref.wav，找不到才查 assets/voices/音色名/ref.wav。仓库自带 student、teacher 两个完全合成的示例和对应 prompt.txt。模型使用 ref.wav 作为条件，prompt.txt 仅供人工核对。不会训练或修改权重。

```sh
python scripts/reference.py my-clean-recording.wav ../my-series/voices/host --start 1 --seconds 6 --transcript "填入与六秒干声一致的原文"
```

将 series.json 中 voices 的对应角色值改为 host。尽量截取 3 到 10 秒单人无配乐的音频，避免混响、停顿和多人串音。同一句话按参考音频内容与台词缓存到 takes/。换模型时移动旧 takes 后重新生成。若需单句测试，用 scripts/vox_local.py 输入独立的纯文本，每行以「口播｜」开头；该脚本不解析剧本表格。

## 配乐与操作声

audio.json 的 music 是片段数组，例如 `[{"file":"../../music/bed.wav","start":10,"end":21,"offset":2.5,"gain":0.35}]`。各时间单位是秒，offset 从源文件内指定位置开始。片段不会自动循环，素材不够长会提前结束。文件路径相对于本集，@demo.wav 专指工具自带的原创片段。默认对白时音乐降至原来的 36%。保留键鼠声，不让它盖过台词。

## 研究本地参考

```sh
python scripts/sample.py reference.mp4 study.jpg
python scripts/reference.py reference.mp4 ../my-series/private
```

提取的是完整 PCM 混音，后者不做源分离。不要直接把混音作为克隆参考。仅在具备使用与分发权时把声音带出私人工作目录。
