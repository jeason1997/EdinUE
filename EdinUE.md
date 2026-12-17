> 以下是历史方案记录。当前请使用[完整街区构建说明](EdinTools/faithful/README.md)，旧版分镜命令已停用。

# EdinUE · 韦弗利桥

本仓库保留 [原作者 w1379 的项目](https://github.com/w1379/Edinburgh-Through-the-Lens) 和提交历史。基础版本为 [1bc5166](https://github.com/w1379/Edinburgh-Through-the-Lens/commit/1bc516634d71f6487d7174be3d831fadf5babc07)。原始代码和模型、渲染图的授权分别见 [LICENSE](LICENSE)、[THIRD_PARTY.md](THIRD_PARTY.md) 与 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。本分支新增 01 号机位的网格筛选、灯光转换、UE 材质、相机控制及渲染对比。

## 从干净的 Windows 目录开始

安装 Git、带 py 启动器的 64 位 CPython 3.12、Blender 5.2 LTS（测试版本 5.2.5）及 Epic 的 UE 5.8。需要 DX12、SM6 与硬件光追，默认使用 NVIDIA OptiX。首次运行需联网访问 PyPI 与 Poly Haven。建议使用短路径，关闭占用大量显存的应用。参考机器有 32 GB 内存、系统管理的分页文件和 RTX 5060 8 GB。原生图渲染可能用到共享内存。

在 PowerShell 运行以下命令。非默认安装路径需按实际情况设置两个环境变量。

```powershell
git clone https://github.com/jeason1997/EdinUE.git
Set-Location EdinUE
$env:BLENDER = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$env:UE_CMD = 'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
.\EdinTools\Rebuild.cmd
```

默认命令在 Work/venv 安装锁定版本的依赖，按 SHA-256 校验材质，生成 Blender 工程，导出几何和贴图，创建 UE 关卡与渲染预设，再依次渲染两张 2488 × 3106 图片。完成后打开根目录的 **CompareNative.html**。图片需保留在 Images 下。无 OptiX 时，可在运行前设置 `$env:CYCLES_BACKEND='NONE'` 使用 CPU 渲染 Blender。

## 分步运行

| 命令 | 作用 |
| --- | --- |
| `EdinTools\Rebuild.cmd build` | 只构建两套工程，跳过最终渲染 |
| `EdinTools\Rebuild.cmd prepare` | 准备上游材质、街区和 Prints 工程 |
| `EdinTools\Rebuild.cmd export` | 生成 UE 所需的 FBX、灯光和贴图 |
| `EdinTools\Rebuild.cmd ue` | 从导出结果生成 UE 资产与关卡 |
| `EdinTools\Rebuild.cmd proof` | 低清路径追踪，输出 Work/Tests/Proof_0000.png |
| `EdinTools\Rebuild.cmd lumen` | 低清硬件光追，输出 Work/Tests/LumenProof_0000.png |
| `EdinTools\Rebuild.cmd compare` | 用已有工程重新渲染两张原生图和滑块页 |

日志位于 Work/Logs。已有导出文件或关卡时，构建命令会停止以保护本地编辑。要完整重建，请新克隆到另一目录。若仅 UE 某组失败，先查 ueN.log，修复后使用 `EdinTools\Rebuild.cmd ue --resume-group N`。渲染预设在构建时写入当前工作目录的输出路径，移动目录后建议重新构建。

## 效果范围

打开 EdinUE.uproject，加载 BridgeView，在编辑器中 Play。WASD 平移，Q/E 升降，按住鼠标右键转向，Shift 加速，Ctrl 减速，Z/X 变焦，R 复位。相机控制只在 Play In Editor 生效。场景为 01 号机位的静帧重建，车辆和行人没有动画。自由视角会看到经裁剪的建筑和道路。

Blender 原生图使用未简化的 Prints 工程、原始贴图、倒角和 156 采样上限。只有 UE 转换阶段使用独立的临时导出设置，保留此前的车漆、玻璃、地面积水和灯光处理。UE 路径追踪使用 1024 空间采样、1 时间采样、12 次反弹和 2 × 2 分块。不同引擎的移轴、材质与照明有差异。显卡、驱动、软件补丁、着色器和随机采样可能改变个别像素。

仓库只新增代码、配置和页面模板。原作者已经跟踪的地理数据、示例和许可文件保留。生成的 .blend、FBX、贴图、.uasset、.umap、渲染结果和缓存均只存放在本机。
渲染后脚本自动输出参考图与本机结果的 8 位 RGB 像素校验结论。也可单独运行 `Work\venv\Scripts\python.exe EdinTools\check_frames.py`。MATCH 表示显示用的 RGB 像素相同。DIFFERENT 表示至少一个像素有差异，不能单凭哈希判断差异大小。PNG 元数据和 Blender 16 位图的低 8 位不参与此检查。
## 14 个固定机位的滑块对比

在完整克隆中先完成 `EdinTools\Rebuild.cmd build`。已经运行过 `all` 的工程可以直接运行下面的命令。请先保存工作并退出 UE 和 Blender，避免并发占用内存。

```bat
EdinTools\Rebuild.cmd album
```

打开根目录的 CompareAlbum.html。下拉菜单和左右键切换机位，拖动分界线比较，原始尺寸下按住 Shift 拖动画面。01 复用原始的 Blender 渲染图。全部 14 个机位的 UE 路径追踪图片都保存在 Images/Album。原 BridgeView 成片可在 CompareNative.html 中查看。命令按顺序渲染、导出、导入并创建关卡，每完成一对就更新页面。可在中断后重跑，已完成的原图会复用。新增机位的 UE 图会校验材质、灯光和关卡脚本的版本，版本变化时自动重新渲染。要测试改过的导出逻辑或材质，请使用全新克隆，避免复用旧缓存或旧帧。

Blender 在共享布景中按机位切换原相机、曝光、画幅和采样上限。UE 的 Content/Folio 下保存按机位筛选的几何体、City01 至 City14 关卡及对应序列和渲染预设。它们不改变 BridgeView 的默认启动方式。每个机位只覆盖取景范围及部分周边，建筑表面使用按机位投射的无光照底色，阴影、光照、反射和景深由 UE 路径追踪计算。橱窗、湿路、天空和自发光均为近似转换。09 号酒馆门窗以及 12 和 13 号前景灯罩使用从原几何中分离的半透明玻璃。不能把这些关卡视为完整的自由漫游城市。

### 天气和湿面检查

全部机位共享云层和有方向的车灯。补光球按原模型的发光体位置排重。02 至 14 号共用一套材质生成逻辑，按机位从 Blender 节点提取粗糙度、涂层粗糙度和涂层权重，作为无光照参数输入。用原场景可见天空的全景图控制云层，反射和间接光另由 UE 天光计算。City01 从 BridgeView 继承原有桥面贴图和几何，更新天空、相机和灯光，保留原启动关卡。

全部成片都检查尺寸、构图与色偏，记录可见天空和湿面统计。13、14 号额外检查云层位置、地面平均亮度和反射对比度。可用 `Work\venv\Scripts\python.exe EdinTools\album_audit.py` 单独复查。这些检查能发现明显退化，不能代替对灯罩透光、车灯形状和积水边界的目视比较。
