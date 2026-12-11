[English](README.md) | **中文**

# 少女终末旅行 · 阶层都市

用 Python 脚本在 Blender 中程序化生成的《少女终末旅行》（つくみず）阶层城市模型。

目标不是逐格还原，而是一座“可能存在过”的城市：大体对上主线剧情的旅程，大部分区域是简单或重复的楼房，和漫画、动画关键场景相关的地方做了精修。本仓库可以完整重建演示视频《阶层都市》所用的模型。

- 演示视频：[《阶层都市》（哔哩哔哩）](https://www.bilibili.com/video/BV12Up56LEo6/)
- 建好的模型（`city_render.blend`）：见 [Releases](../../releases)

> 非官方同人作品，与原作者、出版社及动画制作方无关。详见 [NOTICE.md](NOTICE.md)。

## 环境要求

- **Blender 4.5 或更新版本**。布尔运算用的是 MANIFOLD 求解器，旧版本没有。
- 可选（只有平面图需要）：Python 3 和 `matplotlib`（`pip install -r requirements.txt`）。
- 8 GB 内存足够。

## 快速开始

所有命令都在 `city_model/` 下运行，输出放在仓库根目录的 `build/`（不进 git）。

```bash
B=/path/to/blender      # macOS: /Applications/Blender.app/Contents/MacOS/Blender
cd city_model

# 1. 构建城市  ->  ../build/city_greybox_v2.blend
$B -b -P build_city_v2.py

# 2. 导出渲染用的干净场景  ->  ../build/city_render.blend
#    （隐藏路线标记、预留线框等辅助集合，不改几何）
$B -b -P make_render_blend.py -- ../build/city_greybox_v2.blend ../build/city_render.blend
```

构建结果是确定的：所有随机数都用固定种子，同样的代码生成同样的城市。构建日志里有一行 `LAYOUT FINGERPRINT`，可以用来对比两次构建。在普通笔记本上完整构建大约 5 分钟。

也可以在 Blender 界面里运行：Scripting → 打开 `build_city_v2.py` → Run Script。

本仓库只包含模型。演示视频的镜头、材质、灯光和剪辑不在本仓库里。

### 平面图与剖面图（可选）

```bash
pip install -r requirements.txt
python3 plan_maps.py          # -> ../build/maps/
```

### 验收检查（可选）

```bash
$B -b -P qa_check.py -- ../build/city_greybox_v2.blend ../build/qa    # 穿模与悬空检查
```

## 目录结构

```
city_model/
├─ build_city_v2.py       主构建脚本：读取 spec，生成 .blend
├─ city_spec_v2.json      城市的设计数据：层、轮廓、分区、章节地点、路线、连接、排水、机位……
├─ glt_geom.py            基础几何（盒体、梁、圆柱、脚手架、螺旋……）
├─ glt_detail.py          楼型、柱子、楼板边缘、管线
├─ scenes/                精修的关键场景，构建时按文件名顺序执行
├─ make_render_blend.py   导出渲染用场景
├─ qa_check.py, qa_graph.py   验收：穿模与悬空检查
├─ plan_maps.py           平面图与剖面图
├─ make_font.py, fonts/   标签字体（Noto Sans CJK 子集，只在改了标签文字时需要重新生成）
```

代码注释和 Blender 里的物体、集合名都是中文。部分脚本按名字查找物体，改名可能导致后续步骤出错。

## 许可

- 代码：**GPL-3.0-or-later**（[LICENSE](LICENSE)），因为脚本调用了 Blender 的 Python API，Blender 要求这样做。
- 城市设计数据、文档，以及由本仓库生成的模型、渲染图和视频：**CC BY-NC 4.0**（[LICENSE-ASSETS.txt](LICENSE-ASSETS.txt)）。
- **任何情况下都必须署名。** 请注明“*少女终末旅行 · 阶层都市*，作者 Zixuan Qin”，并附上本仓库链接。详见 [NOTICE.md](NOTICE.md)。
- 作者本人发布的视频（例如演示视频）**保留所有权利，未经许可禁止转载。** 欢迎分享原视频链接。

## 联系方式

如需转载许可、商用，或有其他问题：

- 哔哩哔哩私信：UID 94633706（https://space.bilibili.com/94633706）
- 邮箱：zixuanqin@yahoo.com

## AI 使用说明

本项目在开发中使用了 AI 模型：Claude Opus 5.5（Anthropic）和 ChatGPT 6 Astra（OpenAI）。设计方向、结果审查和最终决定由作者完成。

## 状态

本项目已经完成，作者不保证后续维护。欢迎提 issue 和 PR，但不一定会回复。
