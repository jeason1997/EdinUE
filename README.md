# 爱丁堡老城 · Blender 三维重建

> **EdinUE · UE 5.8**　本仓库基于 [w1379/Edinburgh-Through-the-Lens](https://github.com/w1379/Edinburgh-Through-the-Lens)。完整街区共用一套场景，支持 14 个机位。请先读[完整指南与 AI 提示词](EdinTools/faithful/Guide.zh-CN.md)和[构建说明](EdinTools/faithful/README.md)，在 Windows 仓库根目录运行 `.\EdinTools\Full.cmd all 01` 构建并对比首个机位。生成的 UE 资源不随源码提交。构建后打开根目录的 EdinUE.uproject，默认加载 FullView。[早期单机位与分镜方案](EdinUE.md)另行保留。以下为上游项目说明。

*Edinburgh Old Town — A Blender Reconstruction*

**GPT-6.3 Astra · Codex · Blender · Python**

**简体中文** · [English](README.en.md)

**[走进爱丁堡老城 · Explore Edinburgh’s Old Town](https://w1379.com/works/edinburgh/)**

在线观看 44 秒短片《爱丁堡之花》，翻看七幅街景，或在韦弗利桥和科克本街转动视角，环顾雨后的老城。

雨停了，韦弗利桥上还有人撑着伞。隔着车流望去，老城的窗台、屋脊和烟囱层层叠在一起。走到桥头，才看见一条路绕过街角的圆塔，沿着山坡蜿蜒而上。

我在 Codex 中使用 GPT-6.3 Astra 编写 Python 脚本，在 Blender 里重建了从韦弗利桥到皇家一英里的这段路。先读取街道和高程数据，再逐段搭出桥梁、站房、砂岩立面、石阶与屋顶。十四幅静帧和十四段运镜共用这座街区。打开工程，可以走下桥，也可以转过身，沿着刚才的路望回去。

**[下载 44 秒短片 · 1080p / 24 fps](https://github.com/w1379/Edinburgh-Through-the-Lens/releases/download/v1.0.0/The.Flowers.of.Edinburgh.mp4)**　·　[创作提示词](docs/prompt.md)　·　[影片与配乐](docs/film.md)　·　[重建工程](#build)　·　[制作记录](docs/process.md)

<p align="center">
  <a href="docs/gallery/01-waverley-bridge.webp"><img src="docs/gallery/01-waverley-bridge.webp" width="640" alt="01 从雨后的 Waverley Bridge 南望，红色出租车、两座角塔与圣吉尔斯王冠依次展开"></a>
  <br>
  <strong>01　雨停在桥上</strong>　·　Waverley Bridge　·　107.6 mm
</p>

## 从桥头出发

<p align="center">
  <a href="docs/gallery/04-cockburn-hotel.webp"><img src="docs/gallery/04-cockburn-hotel.webp" width="37%" alt="04 旧 Cockburn Hotel 圆角入口上方层层挑出的石托"></a>
  <a href="docs/gallery/14-princes-street.webp"><img src="docs/gallery/14-princes-street.webp" width="61%" alt="14 从 Market Street 回望桥面、王子街和司各特纪念碑"></a>
</p>

**04　旧 Cockburn Hotel**　·　22.4 mm　　 **14　桥的另一头**　·　40.2 mm

站在旧旅馆门前，抬头能看见圆塔上挑出的层层石托。转过身，桥面一直伸向王子街，左手边是花园里的司各特纪念碑。

<p align="center">
  <a href="docs/gallery/06-malt-shovel.webp"><img src="docs/gallery/06-malt-shovel.webp" width="58%" alt="06 Cockburn Street 上坡，The Malt Shovel 的金字招牌映在湿地上"></a>
  <a href="docs/gallery/09-devils-advocate.webp"><img src="docs/gallery/09-devils-advocate.webp" width="40%" alt="09 从 Advocate’s Close 石阶旁望向旧泵房敞开的木门"></a>
</p>

**06　The Malt Shovel**　·　35.5 mm　　 **09　The Devil’s Advocate**　·　20.5 mm

Cockburn Street 还留着天光。转进窄巷，门上的两盏壁灯已经照亮了石板。

## 高街与窄巷

<p align="center">
  <a href="docs/gallery/11-st-giles.webp"><img src="docs/gallery/11-st-giles.webp" width="62%" alt="11 圣吉尔斯大教堂的石窗与沿高街展开的湿石板路"></a>
  <a href="docs/gallery/13-scott-monument.webp"><img src="docs/gallery/13-scott-monument.webp" width="36%" alt="13 一盏巷灯旁，司各特纪念碑从旧城石墙之间露出尖顶"></a>
</p>

**11　圣吉尔斯大教堂**　·　27.5 mm　　 **13　回望新城**　·　55.7 mm

走上高街，抬头就能看清圣吉尔斯大教堂高窗上的石雕花格。转进窄巷，沿石阶往下望，桥边那座纪念碑的尖顶又出现在两面石墙之间。

[七个精选机位](manifests/selection.json) 保留原工程的机位编号。点击图片可查看长边 1920 像素的 WebP。静帧和影片使用 Blender Cycles 渲染，经 NVIDIA DLSS 5 处理。参考照片只用于取景和色调比对。

<a id="build"></a>

## 在 Blender 里重建街区

*Edinburgh Through the Lens is a procedural reconstruction of Edinburgh’s Old Town. Build two editable Blender projects from the same street geometry, one for the stills and one for the camera moves. The native Cycles workflow runs without a DLSS add-on.*

在仓库根目录使用 Python 3.12 和 Blender 5.2 LTS。以下命令适用于 Windows PowerShell。如果 `blender` 已在 PATH，省去第一行即可。

```powershell
$env:BLENDER = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
python -m pip install -r requirements.txt
python tools/assets.py fetch
python tools/build.py prepare
python tools/build.py prints
python tools/build.py preview --view 01
```

打开 **`Waverley Bridge - Prints.blend`**，右上角可以切换 14 个场景。精选机位带 ★，相机自定义属性 `Selection` 记录[静帧原顺序](manifests/selection.json)，与本页的展示顺序略有不同。数字键盘 0 可进出相机，F12 可渲染当前机位。最后一条命令生成低采样校样 `iterations/proof-01.png`。

```powershell
python tools/build.py reel
```

打开 **`The Flowers of Edinburgh - Camera Reel.blend`**，在第 1 至 1000 帧之间拖动时间轴。A 到 N 为十四台动画相机，人物、车辆、旗帜和混音已就位。成片另有片尾字幕和后期快门。两个构建命令都会重新打开工程检查打包资源和镜头。

| 想看什么 | 从这里读起 |
| --- | --- |
| 桥上的原机位与实地资料 | [五点定位](docs/camera.md) · [建筑与高程依据](docs/survey.md) |
| 石材、窗洞与湿地反射 | [砂岩](src/stone.py) · [立面风化](src/weather.py) · [路面](src/roadsurface.py) · [积水](src/rainbed.py) |
| 从取景到剪辑 | [静帧](src/folio.py) · [分镜](src/itinerary.py) · [运镜](src/choreography.py) · [编曲](sound/flowers.py) |
| 运行、改模和核验 | [构建说明](AGENTS.md) · [复现记录](docs/verification.md) · [数据及素材署名](THIRD_PARTY.md) |

街区围绕静帧机位与运镜路线建模，远景主要保留天际线与遮挡关系，部分商铺只做了橱窗后的进深。数据来自 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 和 Scottish Public Sector LiDAR。材质与天空来自 [Poly Haven](https://polyhaven.com/)。

## 许可与署名

本项目的原创代码和配套文档文字采用 [MIT 许可证](LICENSE)。你可以修改、分发或商用这些代码和文字。复制全部或实质性部分时，请保留版权声明和许可声明。

原创三维模型与场景设计、渲染图、短片、编曲及最终混音采用 [CC BY 4.0（署名）](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。**允许转载、改编和商用，无需另行询问。** 分享时请注明作者和来源、附上许可链接，并标明所做的修改。

署名示例（请按实际使用情况修改）

```text
Edinburgh Through the Lens — w1379
https://github.com/w1379/Edinburgh-Through-the-Lens
CC BY 4.0 — https://creativecommons.org/licenses/by/4.0/
修改：已裁剪
```

地图、高程、字体、材质和声音素材各有许可。请同时保留所用素材要求的署名，详见[授权范围与第三方署名](THIRD_PARTY.md)。
