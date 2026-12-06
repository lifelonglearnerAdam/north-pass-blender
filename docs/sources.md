# 来源、改动与许可

本工程是个人学习用的非官方场景。没有使用电影正片、配乐、博主渲染帧或官方影视模型作输出素材。“可免费下载”和“允许再分发模型文件”不是一回事。

## 实际使用的社区模型

下列三项在原作者的 Sketchfab 条目上核对了可下载状态和 **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)** 许可。GLB 来自 [Allen Institute for AI 的公开 Objaverse 数据集](https://huggingface.co/datasets/allenai/objaverse)，不是从网页预览器提取。每个具体模型仍适用自己的许可。作者链接、下载地址和文件 SHA-256 在 `sources/community.json`。

| 来源 | 作者 | 在镜头中的改动 |
|---|---|---|
| [Dump Truck](https://sketchfab.com/3d-models/781c616da8f44982a59cb3fc3fa67f98) | [ElectroNick](https://sketchfab.com/ElectroNick) | 校准尺寸；保留原车身及纹理，把合批的轮组拆开并设滚动动画；另制防滑链、格栅、车牌、保险杠、工作灯和矿斗货载；调整玻璃与积霜。不是电影中的同款七轴车。 |
| [Liebherr tower crane](https://sketchfab.com/3d-models/0f8befc223734608a5d54aad4904951f) | [Cem Alagozlu](https://sketchfab.com/cem.alagozlu) | 保留实际塔吊几何、贴图和吊钩，作冬季表面处理，补障碍灯，调整在厂区的位置与机位。不是前一条视频中的斗轮挖掘机。 |
| [Small gas plant](https://sketchfab.com/3d-models/79e1daac0dbe4b9385e03e6842aabeaa) | [Jerez Felipe](https://sketchfab.com/fjerez) | 将公开的工业 CAD 布置归一至本场景尺度，调整保护漆、金属、积霜与照明，用作后排工艺区。 |

**供能站：** [nova-fable/planet-engine](https://github.com/nova-fable/planet-engine/tree/33d59e3e0b6808477b7815800aa2a1599b4c79bb)，固定提交 `33d59e3e0b6808477b7815800aa2a1599b4c79bb`。使用其独立编写的程序化几何，包括外壳、平台、管路、散热结构和检修设备；把实例变换转换为 Blender 坐标，调整宽高比例、材质、霜层及镜头尺度。运行 [`tools/prepare_engine.py`](../tools/prepare_engine.py) 会获取该提交，在本机用 [`src/extract_engine.mjs`](../src/extract_engine.mjs) 转换实例，并核对导出内容的 SHA-256。生成的 `sources/geometry/engine-meshes.json.gz` 不在 Git 中。上游 MIT 许可和关于 Three.js、同人设定及非商业技术演示的原文保存在 `sources/licenses/planet-engine-MIT.txt`。这不是影视权利方提供或授权的生产资产；MIT 软件许可不授予影视 IP 权利。

## 实际使用的 Poly Haven 资产

[Poly Haven 说明](https://polyhaven.com/license)：资产为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。下载时按官方 API 的大小和 MD5 核验。`sources/polyhaven.json` 保留每个文件的 URL、作者和校验值。

| 来源 | 作者 | 用途 |
|---|---|---|
| [Modular Factory Facade](https://polyhaven.com/a/modular_factory_facade) | James Ray Cock | 挑选配对的实墙、窗洞和窗框逐段建车间，不把素材目录整片摆进镜头 |
| [Overhead Crane](https://polyhaven.com/a/overhead_crane) | Timothy3D | 车间门内的行车及葫芦 |
| [Portable Generator](https://polyhaven.com/a/portable_generator)、[Flood Lights](https://polyhaven.com/a/flood_lights) | James Ray Cock | 门口设备、灯具实物；局部取用灯头，另配灯杆与光源 |
| [Concrete Road Barrier 02](https://polyhaven.com/a/concrete_road_barrier_02) | Amal Kumar | 混凝土路障，变换间距、朝向与积雪 |
| [Rock Face 02](https://polyhaven.com/a/rock_face_02) | Dario Barresi、Rico Cilliers | 路肩近景岩石 |
| [Snow 02](https://polyhaven.com/a/snow_02)、[Asphalt Snow](https://polyhaven.com/a/asphalt_snow) | Rob Tuytel；eye-candy.xyz | 雪壳、车辙与融雪路面，按世界尺寸混合扫描颜色、粗糙度和高度 |
| [Rock Boulder Cracked](https://polyhaven.com/a/rock_boulder_cracked) | Dario Barresi、Dimitrios Savva | 矿石表面和山体裸岩 |
| [Industrial Sunset 02 (Pure Sky)](https://polyhaven.com/a/industrial_sunset_02_puresky) | Jarod Guest、Sergej Majboroda | 4K 实拍 HDRI，最终天空及反射，共用一个方向 |

`rollershutter_door`、`rusty_metal_04` 和 `snow_field_2` 曾用于选材，最终成片未采用。公开版下载清单已排除这三个候选项。

## 地形和特效

`Range.blend` 取美国华盛顿州雷尼尔山附近的 [Mapzen / AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) 高程瓦片，拼接 12 张 z13 Terrarium 高程图，再调整比例和落点，作为虚构矿区的背景。不是对中国某一地点的实测复原。瓦片坐标、原始 URL 和 SHA-256 在 `sources/dem/tiles.json`。**United States 3DEP (formerly NED) and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey.** 原始标注说明附于 `sources/licenses/terrain-attribution.md`。

车链、格栅改装、货载布置、输送桥、厂房装配与锯齿顶、夹雪道路、风雪、VDB 密度动画、摄影机运动、灯光和镜头合成是本工程新增部分。风雪没有使用视频作者的缓存。

## 看过但没有拿来当素材

- [making-truck](https://github.com/18689970116-create/making-truck)：与相同参考视频相关的矿卡建模项目。README 说明非商业学习，未见独立的模型再分发许可，本工程没有使用其中的 `.blend`、代码或纹理。
- [oxomkbk/Wandering-Earth](https://github.com/oxomkbk/Wandering-Earth)：行星发动机、地球和轨道场景的实时展示；仅作比较，没有导入其几何或图像。
- [kirillmay 的科幻矿车](https://sketchfab.com/3d-models/28d2ccb922f245a383af04b6d08f5ad5)：标注 Free Standard，不等同于开放模型许可，本工程没有分发它。

分享示例渲染时请一同提供 [examples/CREDITS.txt](../examples/CREDITS.txt)。根目录的 [MIT 许可](../LICENSE)适用于本项目编写的脚本和文档，不重新许可上游模型、贴图、第三方引文、影片设定或含有这些素材的画面。公开仓库不分发模型原件、派生几何包或 `.blend`。
