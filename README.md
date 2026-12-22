# 钢琴指法动画

把钢琴谱变成完整的指法谱,并生成能看到十根手指怎么动的动画网页。

**在线播放:https://flufy3d.github.io/piano-fingering/**

[![播放器截图](docs/blue-danube/cover.jpg)](https://flufy3d.github.io/piano-fingering/blue-danube/)

- 乐谱光标、琴键、双手手指和钢琴声同步
- 可调速(25%–120%)、分左右手练习、循环小节、节拍器、点谱面跳转
- 手按真人骨骼比例建模:指骨长度固定,够键靠弯曲、张开和移动手掌
- 每首曲子是一个网页文件,下载后不联网也能用

## 指法从哪来

| 颜色 | 来源 |
|---|---|
| 黑 | 原谱印刷的指法,一律保留 |
| 蓝 | 没印但和前面相同的地方,沿用前面印的 |
| 红 | 其余由 [PianoPlayer](https://github.com/marcomusy/pianoplayer) 和 [lumikey](https://www.npmjs.com/package/@lumikey/piano-fingering-model) 各推一遍,一致才采用,不一致由人决定 |

## 自己运行

需要 Python 3、Node、[MuseScore 4](https://musescore.org)、Chrome、ffmpeg(导出视频用)。

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
npm install --prefix tools/lumikey

.\pf new my-song        # 建新曲子,填 songs/my-song/score.py
.\pf build my-song      # 生成 PDF、MusicXML、播放器,在 songs/my-song/output/
.\pf video my-song 70   # 导出 70% 速度的 MP4
```

加新曲子的完整步骤和代码说明见 [AGENTS.md](AGENTS.md)。

## 许可

代码:[GPL-3.0](LICENSE)。钢琴采样取自 MuseScore 自带的 MS Basic 音色库(MIT)。

许可证不包括 `songs/` 和 `docs/` 里的乐谱内容。《蓝色多瑙河》的原曲和 Streabbog 改编已是公版,印刷指法参照 Maxwell Eckstein 校订版(Carl Fischer, 1943)。权利人如有异议,请提 issue,会尽快处理。
