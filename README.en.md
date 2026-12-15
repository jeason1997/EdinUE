# Edinburgh Old Town — A Blender Reconstruction

**GPT-6.3 Astra · Codex · Blender · Python**

[简体中文](README.md) · **English**

**[Watch the film and explore the Old Town](https://w1379.com/works/edinburgh/)** · [Download the film (MP4, 1080p, 24 fps)](https://github.com/w1379/Edinburgh-Through-the-Lens/releases/download/v1.0.0/The.Flowers.of.Edinburgh.mp4) · [Build the Blender projects](#build)

The interactive gallery brings together a 44-second film, *The Flowers of Edinburgh*, seven stills and two panoramic views. Stand on Waverley Bridge or Cockburn Street and turn to look around.

The rain has stopped, but a few umbrellas are still up on Waverley Bridge. Beyond the traffic, rows of windows, rooftops and chimneys rise one behind another. Only when you reach the end of the bridge can you see the street curling round a turret and winding uphill.

I used GPT-6.3 Astra in Codex to write the Python scripts that recreate the walk from Waverley Bridge to the Royal Mile in Blender. The scripts read street maps and elevation data, then build the bridge, station buildings, sandstone façades, stone steps and rooftops in sections. All fourteen stills and fourteen moving shots share the same streets. Open either project and you can walk off the bridge, turn around and look back the way you came.

<p align="center">
  <a href="docs/gallery/01-waverley-bridge.webp"><img src="docs/gallery/01-waverley-bridge.webp" width="640" alt="Looking south from Waverley Bridge past a red taxi and two corner towers to the crown spire of St Giles’ Cathedral"></a>
  <br>
  <strong>01 &nbsp; After the Rain</strong> · Waverley Bridge · 107.6 mm
</p>

## At the end of the bridge

<p align="center">
  <a href="docs/gallery/04-cockburn-hotel.webp"><img src="docs/gallery/04-cockburn-hotel.webp" width="37%" alt="Tiers of stone corbels above the rounded entrance to the former Cockburn Hotel"></a>
  <a href="docs/gallery/14-princes-street.webp"><img src="docs/gallery/14-princes-street.webp" width="61%" alt="Looking back from Market Street across Waverley Bridge towards Princes Street and the Scott Monument"></a>
</p>

**04 &nbsp; The Former Cockburn Hotel** · 22.4 mm &emsp; **14 &nbsp; The Far End of the Bridge** · 40.2 mm

Look up from the hotel entrance and you’ll see how each tier of stone corbels projects a little further over the pavement. Turn around and the bridge stretches all the way to Princes Street, with the Scott Monument rising from the gardens on your left.

<p align="center">
  <a href="docs/gallery/06-malt-shovel.webp"><img src="docs/gallery/06-malt-shovel.webp" width="58%" alt="The gold lettering of The Malt Shovel reflected on the wet cobbles of Cockburn Street"></a>
  <a href="docs/gallery/09-devils-advocate.webp"><img src="docs/gallery/09-devils-advocate.webp" width="40%" alt="An open wooden door in the old pump house beside the steps of Advocate’s Close"></a>
</p>

**06 &nbsp; The Malt Shovel** · 35.5 mm &emsp; **09 &nbsp; The Devil’s Advocate** · 20.5 mm

There’s still daylight on Cockburn Street. A few steps into Advocate’s Close, two lamps by the door are already lighting up the flagstones.

## The High Street and the closes

<p align="center">
  <a href="docs/gallery/11-st-giles.webp"><img src="docs/gallery/11-st-giles.webp" width="62%" alt="The stone tracery of St Giles’ Cathedral above the wet paving of the High Street"></a>
  <a href="docs/gallery/13-scott-monument.webp"><img src="docs/gallery/13-scott-monument.webp" width="36%" alt="The spire of the Scott Monument framed by stone walls beside a lamp in the Old Town"></a>
</p>

**11 &nbsp; St Giles’ Cathedral** · 27.5 mm &emsp; **13 &nbsp; Looking Back Towards the New Town** · 55.7 mm

From the High Street you can pick out the stone tracery high in the windows of St Giles’. Turn into one of the narrow lanes, known here as closes, and look down the steps. Between the stone walls, the tip of the Scott Monument comes into view again.

The [seven selected views](manifests/selection.json) keep their numbers from the original series. Click any image to open a WebP measuring 1,920 pixels on its long edge. I rendered the stills and film in Blender Cycles and finished them with NVIDIA DLSS 5. I used reference photographs only to check framing and colour.

## The film and its music

*The Flowers of Edinburgh* takes its name from the traditional Scottish dance tune I arranged for the film. A solo violin and an alto recorder take turns carrying the melody. I timed the cuts to the musical phrases. Listen for tyres on the wet bridge, footsteps on stone and the clink of glasses in the pub.

[Full film mix (stereo WAV, 48 kHz, 24-bit)](sound/Edinburgh%20-%20Film%20Mix.wav) · [Arrangement](sound/flowers.py) · [Shot list and score notes (Chinese)](docs/film.md)

<a id="build"></a>

## Build the Blender projects

The stills and the film each have an editable Blender project. Both use the same geometry and render in Cycles without a DLSS add-on. The film project includes the final mix.

Use **Python 3.12** and **Blender 5.2 LTS**. Allow at least 3 GB of free disk space. The asset step downloads about 296 MiB of textures and skies from Poly Haven.

### Rendered stills

Run these commands in Windows PowerShell from the repository root. Skip the first line if `blender` is already on your `PATH`.

```powershell
$env:BLENDER = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
python -m pip install -r requirements.txt
python tools/assets.py fetch
python tools/build.py prepare
python tools/build.py prints
python tools/build.py preview --view 01
```

Open **`Waverley Bridge - Prints.blend`** and use the scene selector at the top right to switch between the 14 views. A ★ marks the seven selected views. Each selected camera’s `Selection` property gives its place in the [original series](manifests/selection.json), which differs slightly from the order on this page.

Press **Numpad 0** to enter or leave the camera view and **F12** to render the current scene. The last command above saves a low-sample preview to `iterations/proof-01.png`.

### Camera reel

After the `prepare` step, run the following command to build the animated project.

```powershell
python tools/build.py reel
```

Open **`The Flowers of Edinburgh - Camera Reel.blend`** and scrub through frames 1–1,000. Cameras A–N cover the fourteen shots. The people, vehicles and flags are animated, and the soundtrack is in sync. The released film also includes end titles and a shutter effect added in post-production.

Both `prints` and `reel` reopen the files they create to check the packed assets and cameras. To rebuild either project, move the previous `.blend` file out of the way first.

## Inside the project

The accompanying guides and production notes are in Chinese.

| Topic | Files and notes |
| --- | --- |
| Reconstructing the view from the bridge | [Five-point camera alignment](docs/camera.md) · [Architecture and elevation data](docs/survey.md) |
| Sandstone and rain | [Stone](src/stone.py) · [Façade weathering](src/weather.py) · [Road surfaces](src/roadsurface.py) · [Puddles](src/rainbed.py) |
| Framing and editing | [Stills](src/folio.py) · [Shot plan](src/itinerary.py) · [Camera moves](src/choreography.py) · [Arrangement](sound/flowers.py) |
| Making the film | [Original prompt](docs/prompt.md) · [Production journal](docs/process.md) · [Film and score](docs/film.md) |
| Building and checking the projects | [Build guide](AGENTS.md) · [Verification notes](docs/verification.md) · [Sources and credits](THIRD_PARTY.md) |

I modelled the streets in detail along the camera routes. Further away, I simplified the buildings to preserve the skyline and the way one rooftop hides the next. Some shop interiors extend only a short way beyond the window.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Elevation data from Scottish Public Sector LiDAR. Textures and skies from [Poly Haven](https://polyhaven.com/).

## Licensing and credits

The [MIT License](LICENSE) covers the project’s original code and accompanying documentation text. You may modify, distribute and use them commercially. Keep the copyright and permission notices in all copies or substantial portions.

The original 3D models, scene designs, renders, film, musical arrangement and final mix are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). **You may share and adapt them for any purpose, including commercial use, without asking first.** When sharing, credit the creator, link to the source and licence, and indicate any changes.

Example credit (adjust the description of changes as needed)

```text
Edinburgh Through the Lens — w1379
https://github.com/w1379/Edinburgh-Through-the-Lens
CC BY 4.0 — https://creativecommons.org/licenses/by/4.0/
Changes: cropped
```

Maps, elevation data, fonts, textures and sound samples carry their own terms. Keep any required credits for the materials you use. See [licensing scope and third-party credits](THIRD_PARTY.md).
