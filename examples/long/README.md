# 第三集 · 11 分 28 秒

[直接播放或下载长版](https://github.com/VictorSimon1/gpt-timeback-chronodesk/releases/download/v0.6.0/ChronoDesk-E003.mp4) · [全部关键帧](frames) · [上集结束时的事实](../series/episodes/E003/连续性.md)

长版预览含字幕、原创配乐和操作声，留出人声位置。带现成对白的版本见 [80 秒精剪](../series/episodes/E003/精剪.mp4)。

| 时间 | 画面 | 绘制入口 |
|---|---|---|
| 00:10 | [校园前情](frames/010.jpg) | avenue.py |
| 00:31 | [研究组进度](frames/031.jpg) | base.py |
| 03:30 | [老师来电](frames/210.jpg) | new.py |
| 10:13 | [校园网页](frames/613.jpg) | avenue.py |
| 11:22 | [两位老师的邀请](frames/682.jpg) | new.py |

文件名数字为全片秒数。镜头.txt 按起始秒组织屏幕内容。cues.json 是字幕，lines.json 每行依次为编号、开始秒、结束秒、音色、朗读文本。events.json 包含鼠标、键盘和提示音时码。长版有专用场景和硬编码时间。续集请用仓库根目录的 Markdown 工作流。

## 本地重建

进入 examples/long 目录，在已安装 FFmpeg 和中文字体的环境中执行。字体设置见[根目录说明](../../README.md)。

```sh
python -m pip install -r requirements.txt
python -c "from new import actual; actual(613).save('build-campus.jpg')"
python mix.py
python render_all.py
```

mix.py 默认读取内置 E003.flac，缺少的对白位置留空。render_all.py 会重绘 20640 帧并输出第三集_独立制作.mp4。只需要改配乐时可编辑 score.py 并运行，生成原创配乐.wav，替换混音脚本中的音乐路径。

如需三人对白，按[声音指南](../../references/audio.md)准备本地模型，在混音前运行 python dub.py。默认模型路径为 ~/Models/VoxCPM2-4bit。也可以按编号放入 48 kHz 单声道 WAV，例如 takes/000.wav。替换台词或音色后移走对应缓存，混音时检查 long 提示及排音.json。
