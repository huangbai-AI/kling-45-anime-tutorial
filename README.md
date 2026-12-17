# 黄白 · 可灵 4.5 动漫教程

[下载工程和素材](https://github.com/huangbai-AI/kling-45-anime-tutorial/releases/tag/v1.0)

| 要做什么 | 下载文件 |
| --- | --- |
| 继续在剪映剪辑 | [Kling-Jianying.zip](https://github.com/huangbai-AI/kling-45-anime-tutorial/releases/download/v1.0/Kling-Jianying.zip) · 内含 43 份源文件，按[恢复说明](docs/使用说明.md)操作 |
| 重新做配画、配音或查看前后版本 | [Kling-Production.zip](https://github.com/huangbai-AI/kling-45-anime-tutorial/releases/download/v1.0/Kling-Production.zip) · 解压后可打开 `outputs/v2/分段审看.html` |
| 只看新版审片 | [Kling-Review.mp4](https://github.com/huangbai-AI/kling-45-anime-tutorial/releases/download/v1.0/Kling-Review.mp4) · 720×960，约 100.7 秒 |

## 继续编辑

剪映工程为 3∶4 竖屏，60 帧。主时间线依次为开场与自我介绍、定风格、选模型、参考图、结尾。双击章节可看到独立的 26 段配画、19 段口播和 60 条字幕。各章底层的黄白照片预留给真人出镜。第 5 句采用实录，其他口播使用 Seed Audio 1.5。

## 官网与局部取景

![可灵官网输入面板与四段取景](docs/官网与竖屏对照.png)

工程包含黄白本人的声音与肖像。公开下载不代表授权仿制声音、肖像或代言。

## 制作过程

1. [原始脚本与画面说明](docs/脚本.md) · [分镜拼图提示词](work/broll/raw/可灵4.5_45秒多参拼图提示词.txt)
2. [配音调整记录](work/v2/voice/口播对照.md) · [逐句读法](work/v2/voice/逐句读法.md) · [新版字幕](outputs/v2/黄白教程-分章修订.srt)
3. [界面尺寸](work/v2/ui/尺寸核对.md) · [操作动画代码](work/v2/ui/render.mjs) · [拼图演示](work/v2/motion.py)
4. [逐段配画](work/v2/shots.json) · [剪映时间线](work/v2/timeline.json) · [分章建稿](work/v2/draft/build.py)
5. [制作包用法](制作说明.md) · [资料清单](docs/制作资料校验表.json) · [下载文件校验值](SHA256SUMS)

仓库首页可直接查阅代码与记录。GitHub 默认的源码压缩包只含仓库文件，请从上方发布页下载带视频和声音的附件。剪映包、制作包都可单独使用。制作包内含分章版审片。

## 版本与恢复

- 归档使用剪映打开并导出前的明文工程，保留五章及相对时间。43 份素材均与实际剪映工程逐一核对。电脑上的草稿索引、其他工程、账号配置、语音参考节点和缓存未打包。
- 已实测在独立目录还原工程并从制作资料重建五章。重新剪出的 19 份口播和四个界面末帧与原文件逐一一致。其他设备上的剪映兼容性仍需实际打开确认。
- 日常续剪无需重新生成任何媒体。若要重跑云端配音，在自己的工作副本配置 LibTV 的项目和授权音色，参考节点使用占位名 VOICE_REFERENCE。请先确认费用。历史脚本用于记录当时的制作方法，避免直接在唯一副本上运行。
