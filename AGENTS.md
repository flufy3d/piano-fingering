# AGENTS.md — 给在这个项目里工作的代理

项目:钢琴谱照片 → 抄成 `score.py` → 补全指法 → 指法谱 PDF、MusicXML、手指动画播放器、MP4 → GitHub Pages。
谱子主人会不断给新谱子。用中文交流。**项目相关的记忆写在这个文件或 `songs/<曲名>/NOTES.md`,不要写进代理自己的记忆目录。**

## 命令(Windows 用 `.\pf`,其它系统用 `python -X utf8 pf.py`)

| 命令 | 作用 |
|---|---|
| `pf new <曲名>` | 从 `songs/_template` 建新曲目录;曲名用小写英文加连字符 |
| `pf build <曲名>` | 校验 → 推指法 → 排版 → 播放器 → 手型检查 |
| `pf player <曲名>` | 只重新组装播放器(改了 `tools/player/` 后用,几秒) |
| `pf check <曲名>` | 在真 Chrome 里测播放器,并把 PDF 渲染成 `output/work/page-N.png` 供校对 |
| `pf video <曲名> [速度%]` | 导出 MP4,默认 70%,要几分钟,放后台跑 |
| `pf site` | 用所有 `PUBLISH = True` 的曲子重建 `docs/` |
| `python -X utf8 -m unittest discover tests` | 记谱解析测试,改了 `tools/notation.py`、`tools/musicxml.py` 必跑 |

## 加一首新曲子(按顺序做)

1. `pf new <曲名>`,照片放 `source/`,按页码命名(`p50.jpg`)。
2. 抄谱到 `score.py`。格式见 `tools/notation.py` 开头。
   - 照片放大,逐行、逐小节、左右手分开抄;加线附近的音最容易看错(蓝色多瑙河第 29 小节就把 A–D 看成过 A–C)。
   - 只录**印刷的**指法。铅笔字、看不清的地方记进 `NOTES.md`。
   - 抄上 `PAGE_STARTS`、`SYSTEM_STARTS`,让 PDF 的分页分行和原书一样,校对才方便。
3. `pf build`。时值、音序、指法个数的错误会一次列全。两个引擎意见不同会停下并给出可粘贴的 `EDITORIAL` 条目:参照谱上相同写法决定,**注释里写理由**。
4. `pf check`,然后把 `output/work/page-N.png` 和照片逐行对照,音、临时记号、指法、连线都看。这一步不能省,程序查不出抄错的音。
5. 要谱子主人拍板的事一次问完:铅笔改动是否采用、能否公开、有没有看不清的地方。
6. 同意公开后设 `PUBLISH = True`,填 `CREDIT`,跑 `pf site`,提交推送。推送后打开线上网址确认能播放。

## 规则

- 指法优先级:印刷(黑)> 重复处沿用(蓝)> 算法补(红)。算法不能改动印刷指法。
- 谱子照片(`source/`)、下载的参考谱(`reference/`)不进仓库,已在 `.gitignore`。公开新曲子前先问主人,并说明版本的版权情况。
- `docs/` 是生成的,不要手改;改 `tools/player/`、`tools/site/` 后重跑 `pf build` 和 `pf site`。
- 播放器必须是单个离线文件,不引用外部字体、CDN(国内打不开会卡住页面)。
- 提交用 GitHub 的 noreply 邮箱(本仓库已设 `user.email`),不要把真实邮箱写进公开内容。

## 代码结构

| 文件 | 内容 |
|---|---|
| `pf.py` | 命令入口 |
| `tools/config.py` | 外部程序路径(可用环境变量 `MUSESCORE`、`FFMPEG`、`NODE` 覆盖)、网站网址 |
| `tools/notation.py` | 记谱格式、校验、指法沿用、临时记号。时间单位一律是八分音符 |
| `tools/musicxml.py` | 事件 ↔ MusicXML |
| `tools/engines.py` | PianoPlayer(搜索)和 lumikey(神经网络);PianoPlayer 结果按输入哈希缓存 |
| `tools/build.py` | 流程和两个引擎的裁决 |
| `tools/engrave.py` | MuseScore 导出、光标位置、播放器组装 |
| `tools/player/hand.js` | 手模型(无绘图) |
| `tools/player/player.js` | 绘图、声音、控件 |
| `tools/player/check_hand.js` | 手型检查,`pf build` 会自动跑 |

## 手模型(`tools/player/hand.js`)

主人明确要求:**手指长度不能变,拇指要像真人那样短**。所以:
- 指骨长度是常数(`BONES`,毫米),手掌是刚体,够键只能靠弯曲、张开、移动手掌。不要为了够到键去拉伸手指。
- 每帧先用最小二乘求手掌位置和转角,零延迟平滑,再对每根手指做反向运动学。
- 必须保持:`off_key` 为 0,`bone_length_error_mm` 为 0。`fast_tip_frames` 是原速下的大跳,不为 0 正常,但明显变多说明动作变急了。
- 改了模型要看截图,至少看:八度和弦、拇指从掌下穿过、黑白键混合的和弦、单手视图、手机宽度。

## 播放器界面

主人主要在**微信里分享链接,对方用手机竖屏打开**,所以竖屏是第一优先:
- 竖屏(宽 ≤700px):右手、左手各一排放大的键盘,上下对应谱面两行;画面只到手腕,**不要露出长手臂**;速度和循环收进底栏上方的小面板。
- 横屏和电脑:一整排键盘。布局在 `player.js` 的 `size()`,样式在 `player.css` 的两个 `@media`。
- 音区超过 20 个白键时镜头会慢慢平移(`camera()`);`pf check` 会确认每个音都在画面内。
- 改了界面要看 `output/work/check-*.png`:电脑、手机、矮屏手机、横屏四种。

## 目前的限制(遇到再扩展,并补测试)

- 每只手一个声部;没有三连音;全曲一个拍号;反复记号要展开写;弱起小节前面用休止符补满
- 倚音的指法引擎不推,要在 `score.py` 里写
- 延长号播放时不拉长
