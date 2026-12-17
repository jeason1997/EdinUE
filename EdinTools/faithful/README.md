# 原场景材质转换与离线渲染

[完整指南与可复用的 AI 提示词](Guide.zh-CN.md)

在完整检出目录运行，保留作者的 src、tools、manifests 及原项目的生成依赖。需要 Windows、Python 3.12、Blender 5.2、UE 5.8 和支持 DX12 硬件光追的显卡。命令脚本尝试发现安装目录，也可事先设置 BLENDER 和 UE_CMD。

| 命令 | 作用 |
| --- | --- |
| `EdinTools\Full.cmd build` | 下载与核验原素材，生成原工程，提取节点与几何，分批导入 UE，创建共享关卡 |
| `EdinTools\Full.cmd all 13 14 01` | 构建工程，缺少原图时渲染原版 Cycles，再离线路径追踪指定机位，生成滑块 |
| `EdinTools\Full.cmd render all` | 使用已生成的工程离线渲染全部机位 |
| `EdinTools\Full.cmd references 13 14` | 补齐缺少的原版图。默认使用 OptiX，设 CYCLES_BACKEND=NONE 可用 CPU |
| `EdinTools\Full.cmd gallery` | 刷新根目录 CompareCinema.html，仅列出两边都有结果的机位 |

双击 Full.cmd 默认构建工程。所有阶段都以后台命令行运行。输出是 EdinUE.uproject，启动地图为 FullView。Rebuild.cmd 转到 Full.cmd。正式离线渲染使用 CinemaView。旧低清队列仅在显式运行 `EdinTools\Full.cmd proof 01` 时使用。原版参考图沿用原工程分辨率与采样。离线命令只为路径追踪进程关闭网格距离场生成，关卡默认保留硬件 Lumen 设置。

## 如何核对

- extract.py 从原始 Prints 工程保存实际节点、灯光、相机、每个实例的材质替换和变换。取静帧求值网格，不输出可编辑骨架或动画。
- pack.py 和 ingest.py 保留原 UV，额外通道携带面属性、局部位置和包围盒坐标。audit.py 核对每一份网格记录和每个实例的材质槽。Work/Full/Audit.json 记录导入前后面数差和原始近零面积面数，后者只能辅助判断。
- translate.py 按实际节点生成 HLSL，materials.py 将参数接入 UE 材质。Work/Full/Graphs.json 是输入，Programs.json 是转换结果，Bindings.json 记录原名与 UE 实例路径。跨镜头共用，未将 Cycles 成片投射到模型上。
- 在已提取的目录中设置 EDIN_ROOT 为当前完整检出根目录后，可运行 `python EdinTools/faithful/pick.py 13,.5,.94 14,.08,.81`，输入为机位编号及从图像左上角起算的归一化坐标，输出沿射线最近的原物体与面材质。
- 中断后可按 geometry、materials、assemble 顺序续跑。重复 assemble 将重建生成地图中的物体及相机绑定，请在副本编辑。缓存适用于同一份原工程，换原始工程请在干净检出目录重新构建。

## 差异与限制

当前翻译器针对本项目已有节点。AO 输入暂取 1，Pointiness 暂取 0.5，未复刻 Sheen。透明与金属混合、半透明叶片、凹凸有限差分、法线贴图、Voronoi、盒式投影和物体随机种子有近似。灯光单位、色彩管理和去噪器也有差异。原作灯光与材质的对应关系需要在多个机位核验。该实验不保证跨渲染器像素一致。


## 本机验收记录与运行条件

可单独执行 `EdinTools\Full.cmd verify`，从磁盘重新打开地图并生成 Work/Full/LevelAudit.json。离线路径追踪进程限制加载并发，禁用仅供实时渲染的 Lumen 及距离场，保留完整关卡和原有路径追踪参数。可提交内存只剩约 19 GiB 时完整加载两次未完成。入口默认在低于 24 GiB 可提交余量时暂停，这只是保护阈值，并非成功保证。可通过 EDIN_MIN_FREE_GB 调整。不要把局部测试的 Trial 图当作完整场景对照。


## 湿面与透射核验

- 透明 BSDF 混合时，UE 的灰度透明度包含吸收。反射能量按原混合因子除以实际覆盖率换算，防止玻璃把透射损失全反射回来。彩色透射仍有近似。
- 依据原始 Coat Tint 和 Coat IOR 换算底色吸收与清漆权重。只有原节点图给出 Puddle boundary 的材质，才按该输入在空气、积水两种介质之间过渡，计算基底的相对折射率。这是 UE 适配，原作者没有写这段代码。水面几何仍由原工程生成。
- light.py 中的照度与天光比例是全场共用的校准值，未修改原作者的脚本。修改后可用 relight.py 在已有完整关卡统一更新。
- 运行 `python EdinTools/faithful/rain_audit.py` 对照 Cycles 原片，生成 Work/Full/RainAudit.json。有旧版 Surface 参数图时，分别统计蓝通道接近 1 的独立水面和蓝通道接近 0.916 的低粗糙度涂层。该掩码仅用于对照，覆盖范围是估算值。检查亮度绝对误差及有符号偏差之外，也需要目视核对形状、倒影和灯光。

## 原尺寸高清对照

在已构建的完整工程根目录运行 `EdinTools\Full.cmd render 01` 或 `EdinTools\Full.cmd render all`。命令会补齐缺少的参考图，重建电影队列并重新渲染指定机位。输出目录为 Work/Full/Cinema，根目录 CompareCinema.html 提供滑块。CompareHD.html 是旧版对照。

正式队列采用原始宽高、4 × 128 采样和最多 24 次反弹。内存保护会中止当前后台任务并限次重试，不改变采样和几何。CinemaView 已存在时会复用，实时地图手动修改不会自动同步。更换原始工程请使用干净构建目录。

## 编辑器内切换镜头

从根目录打开 EdinUE.uproject，默认进入 FullView。编辑模式在大纲的 Cameras 中查看相机。点击 Play 并让视口获得键盘焦点，Page Down 下一台，Page Up 上一台，首尾循环。WASD 移动，Q/E 下降和上升，按住鼠标右键转向，方向键亦可转向，Shift 加速，Ctrl 慢速，Z/X 变焦，R 恢复当前镜头。切换时恢复上一个镜头原始构图。只控制 Play 副本，不保存到关卡。保留构建生成的 Work/Full/Cameras.json 以按原作顺序排列相机。

## 分区预览

先用 Full.cmd build 生成完整场景，再在根目录运行 `EdinTools\Full.cmd zones`。重建单个分区可用 `EdinTools\Full.cmd zones 01`。这会覆盖指定的生成地图，人工编辑请另存。只提交脚本，生成资源保留在本地。

每个 Street01 至 Street14 关卡引用原模型及材质。离线射线检测覆盖比取景框宽高多 12% 的范围，分开处理透明和不透明物体，保留附近 12 米内物体及部分镜面反射命中物体。按可见表面采样点和灯光作用范围选灯。没有更改原材质、网格细节、灯光强度或采样，但遮挡检测和反射采样是近似的，镜头外物体的反射、间接光和阴影可能有差异。局部地图适合镜头附近浏览，走远或回头可能看到缺失区域。

双击 PreviewHW.cmd 从 Street01 开始，或用 `PreviewHW.cmd 13` 直接进入 Street13。完整漫游使用 `PreviewHW.cmd full`。局部地图不用于离线路径追踪，离线仍使用 CinemaView。
