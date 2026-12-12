# North Pass · 冻原矿区晚班

[看五秒样片](https://zengzimo.cn/note?id=north-pass-blender&lang=zh) · [制作手记与对照实验](docs/making-of.md) · [让 AI 操作 Blender 的看片工作单](docs/review-loop.md) · [素材作者与许可](docs/sources.md)

镜头从挂着防滑链的矿车旁向后退，越过路障，露出维修车间和山前的供能站。这个仓库存的是生成镜头的代码。想看看脚本具体改了什么，可以只做一辆车，在同一个机位换一次矿料的覆霜强度，再决定要不要渲整段动画。

![North Pass，第 1 帧，Blender Cycles 渲染](examples/cab.webp)

## 先用浏览器看片

下载仓库后打开 `review.html`。用左右方向键逐帧定位，在 1、60、120 帧之间跳转；拖动分隔线比较同一机位的两档霜覆盖。记录问题时选择当前帧或材质对照，点击记录中的帧号或分隔位置即可回看。标记已解决后可筛选剩余问题，或导出全部 JSON 交给下一位审片人。

审片页使用随仓库提供的样片和对照图，不需要安装 Blender。批注保存在浏览器本地。需要稳定保存时请通过 `python3 -m http.server 8000 --bind 127.0.0.1` 提供页面，清理浏览器前导出批注。界面使用本地 [Pico CSS](https://picocss.com) 2.1.1，许可见 `vendor/pico-LICENSE.md`。

## 先拿一个不需要下载的资产试手

需要 `git`、`make` 和能从终端运行的 **Blender 4.5 LTS**。下面的命令在 Linux 测试。重建会写入或覆盖这个克隆里的 `assets/`、`review/`、`shot/` 和 `renders/`；请在新目录里试，不要在已有美术工程里运行。不会连接 AI 服务，不需要 MCP 或 API 密钥。

```bash
git clone https://github.com/lifelonglearnerAdam/north-pass-blender.git
cd north-pass-blender
make bridge
```

先看 `review/TransferBridge.jpg`，然后打开 `assets/TransferBridge.blend`。梁、托辊和走道都是 [`src/transfer.py`](src/transfer.py) 生成的。改一处尺寸再执行 `make bridge`，保留原相机就能比较。如果 Blender 不在 PATH，给 `make` 加 `BLENDER=/path/to/blender`。默认尝试 Cycles OptiX，没有可用设备则用 CPU；也可以 `NORTH_PASS_DEVICE=CPU make bridge`。

## 只做矿车，以及一次能退稿的材质试验

这条路线需要 Python 3.10+ 和约 14.4 MB 外部素材，不需要准备工厂、山脉或供能站。下载器读取固定清单并检查每个文件的 SHA-256。

```bash
make hauler-inputs
make hauler
make ore-study
```

`review/Hauler-clay.jpg` 用来看轮廓。打开 `review/ore-study/ore-a.jpg` 和 `ore-b.jpg` 看矿斗：两次使用相同的几何、岩面底色、相机、灯和采样种子，只改朝上表面的覆霜强度。具体值在同目录的 `settings.json`。这个实验不会保存改过的 `Hauler.blend`。它和[制作时的两张试渲](examples/ore-comparison.webp)不是同一对图：制作时还改过岩面的底色。要自己选两个值：

```bash
blender -b --factory-startup -Y --offline-mode --python-exit-code 1 assets/Hauler.blend \
  --python src/ore_study.py -- --frost 0.35 0.10
```

## 重建全场，再决定要不要拍完

全量路线另需 **Node.js 22.13+**（导出固定版本的行星发动机几何）、主机 Python 的 NumPy/Pillow（拼接地形，输出可选的进度板）。Blender 自带的 Python 需要 `bpy`、NumPy、OpenVDB 和 FFmpeg 支持；官方 Blender 4.5.17 LTS 发行包已包含这些组件。不要把 `bpy` 装进主机的 Python 来代替 Blender。

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make inputs PYTHON=python
make scene PYTHON=python
make stills           # 先看 renders/01-cab.png、02-crosswind.png 和 03-quarry.png
make preview          # 确认后再渲染 renders/NorthPass-preview.mp4
```

`make inputs` 从公开源取得并校验 78 份文件（共 229,130,442 字节），另取 [nova-fable/planet-engine 的指定提交](https://github.com/nova-fable/planet-engine/tree/33d59e3e0b6808477b7815800aa2a1599b4c79bb) 在本机导出几何。已取得并通过校验的文件会复用。若上游失效，按对应清单把同一文件放回指定位置，再运行 `make verify-inputs`；不要用外观相近但哈希不同的文件冒充原版。准备好输入后，建模与渲染都可离线进行。

公开前在空工作目录重新下载了全部 78 份输入，并用 Blender 4.5.17 LTS 重建了一次：八项资产的网格计数和[初次制作记录](examples/metrics.json)一致，三个 1920×804 静帧正常输出，重新编码的 5 秒 MP4 已从头解码到第 120 帧。没有以逐像素一致作为跨设备要求。

`make scene` 烘焙 48 帧循环体积、构建八个独立资产文件，再生成 `shot/NorthPass.blend`。构建结束会核对链接、图像、体积与帧范围。模型、相机和灯光要继续编辑，可直接打开生成的 `.blend`。八个资产和 `sources/` 应当和 `shot/` 一起移动。也可用 `make check` 重新检查。

| 要改什么 | 从这里读 |
|---|---|
| 六个轮组、轮链、矿料颜色 | [vehicle.py](src/vehicle.py)；[只改覆霜的实验](src/ore_study.py) |
| 分段砖墙、门口行车、锯齿屋顶 | [depot.py](src/depot.py) |
| 转运桥、塔吊、远景装置、山体高程 | [transfer.py](src/transfer.py)、[site_assets.py](src/site_assets.py) |
| 雪壳、车辙、近地扬雪 | [shot_ground.py](src/shot_ground.py)、[bake_fx.py](src/bake_fx.py) |
| 资产摆位、摄影机、对焦和灯 | [assemble.py](src/assemble.py) |
| 1920×804 静帧与 1280×536、24 fps 的 H.264 样片 | [render.py](src/render.py) |

## 在 Blender 里看片

完成资产与镜头构建后，`make board` 会生成 `review/live-progress.jpg`。用下列命令单开一个窗口：

```bash
blender -Y --offline-mode shot/NorthPass.blend --python src/show_progress.py
```

上半区保持三维视角，下半区显示检查图。渲完静帧后运行 `python src/progress_board.py final`，下半区会换图，不把人的视角拉回原位。这个看板不替人批准一稿，也不强制暂停渲染；`make stills` 和 `make preview` 是两个独立步骤。原片制作时用了 Pi 和 [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) 做交互试验，这个受限于本机的连接不是重建依赖。

## 许可与制作边界

本项目编写的代码和说明按 [MIT](LICENSE) 发布。公开的是脚本、素材清单、[检查图](examples/asset-register.jpg)和[带署名的五秒样片](examples/north-pass.mp4)，不是重新授权整座矿区。社区车辆、起重机和厂区模型保留 CC BY 4.0；Poly Haven 资产为 CC0；发动机保留上游许可及同人说明。请同时保留[素材署名](examples/CREDITS.txt)。仓库不分发第三方模型原件、影视素材、`.blend` 或 VDB 缓存。AI 辅助编写了建模及装配脚本；目标、参考选择以及退哪一稿由人决定。
