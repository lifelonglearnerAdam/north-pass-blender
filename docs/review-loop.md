# 让助手动手，给自己留一次改稿机会

下面是复现用的工作单，不是制作时的逐字聊天记录。先在新克隆里工作：`make hauler` 会重建资产，手工改过的文件请先另存。

## 一台本机 Blender，两种操作方式

只想重复一次实验，用[README 的矿车命令](../README.md)就够了，无需 AI、账号或插件。想让助手操作正在看的三维场景，另可安装第三方 [MCP for Blender](https://github.com/ahujasid/mcp-for-blender)。制作时使用 MCP 服务端 2.5.0 和 Blender 4.5.17 LTS。

已有 `uvx` 和 Blender 时，可用 `uvx --from mcp-for-blender==2.5.0 mcp-for-blender install-addon` 安装该版本配套插件，再按上游说明在 Blender 偏好设置里启用。只绑定回环地址，不开远程连接；这个本地服务能执行 Blender Python。先保存手头的工作，只打开准备做实验的副本。一次只让一个 Blender 实例占用插件端口。

Pi 用户可把下列 `blender` 条目**合并**进 `mcpServers`，不要用它覆盖其他服务。`uvx` 需在 Pi 的 PATH 里；已有独立环境时也能把 `command` 换成已安装的 `mcp-for-blender` 并去掉 `args`。运行 `/reload` 后在 `/mcp` 检查连接。

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["--from", "mcp-for-blender==2.5.0", "mcp-for-blender"],
      "env": {
        "BLENDER_HOST": "127.0.0.1",
        "BLENDER_PORT": "9876",
        "BLENDER_MCP_SAFE_MODE": "1",
        "DISABLE_TELEMETRY": "true"
      },
      "exposure": "hidden",
      "toolExposure": {
        "get_addon_status": "direct",
        "get_scene_info": "direct",
        "look": "direct",
        "execute_blender_code": "direct"
      }
    }
  }
}
```

脚本检查是 MCP 路径上的防护，不是 Blender 进程的操作系统沙箱。这份仓库没有捆绑插件、用户配置或第三方 API 密钥。

## 可执行的交接

1. **先读回。** 让助手用 `get_scene_info` 返回打开的文件、场景和活动相机。模型名相同不等于文件相同；如果读到别的项目，先停，不让助手存盘或清空场景。
2. **约定只改哪一样。** 例如：用 `Hauler.blend` 的检查相机输出两张矿斗裁切；几何、灯、底色、帧号和采样种子保持不动；只改霜层；不覆盖输入工程。[实验脚本](../src/ore_study.py)能执行并记录这项约定。正式批渲走 CLI，不需要把后台命令塞进交互插件。
3. **把图拿回同一处。** 完成 `make ore-study` 后，用有 Pillow 的 Python 运行 `python src/progress_board.py ore`，再单开 `blender -Y --offline-mode assets/Hauler.blend --python src/show_progress.py`。上半是可以转动的车，下半显示 A、B 两个版本和各自的霜值。再换参数时只刷新看板，不重置人的机位。
4. **人选下一步。** 如果两张都还是雪堆，不要自动进入全场渲染。先选一个霜值，再单改底色；如果不带材质的白模就像棉花团，应回到石块轮廓。这个分岔需要看图的人作决定，`make test` 不能替代。若只是确认文件齐全，直接让脚本跑校验即可。

在完整分镜里，`make stills` 和 `make preview` 故意分开。得到三张关键帧不意味着已经批准了视频；决定继续以后才运行后一条。这是操作约定，不是自动审批系统。
