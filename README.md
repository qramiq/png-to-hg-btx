# PNG to HG-BTX Converter

A small Windows-friendly GUI tool for converting sprite sheets into the exact image and palette format expected by the [hg-engine](https://github.com/BluRosie/hg-engine) BTX importer.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-image%20processing-8A2BE2)
![Format](https://img.shields.io/badge/output-4bpp%20%7C%2016%20colors-2ea44f)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white)

## What it does

The converter produces two matching files:

- an indexed **4bpp PNG** with Color Type 3 and at most 16 colors;
- a **JASC-PAL** palette with Windows CRLF line endings and the exact same palette order.

This avoids common hg-engine errors such as `unsupported color type`, `NUL character in file`, and `LF line endings aren't supported`.

## Choose how to run it

You can use the converter in either of two ways:

| Option | Best for | What you need |
| --- | --- | --- |
| **Python script** | Developers, modders, and anyone who wants the source directly | Python 3.10+ and Pillow |
| **Windows executable** | Users who want a double-click application | Nothing after downloading the `.exe` |

The Python script is the primary, editable version. The Windows `.exe` is only a convenient packaged option; both use the same converter logic.

### Downloads

- [Python source bundle](https://github.com/qramiq/png-to-hg-btx/releases/download/v1.0.0/PNG_to_HG_BTX-python-source.zip) — editable script, dependencies, and documentation
- [Windows executable](https://github.com/qramiq/png-to-hg-btx/releases/download/v1.0.0/PNG_to_HG_BTX-v1.0.0.exe) — ready to run without Python

### Option A: run the Python script

Install Python 3.10 or newer, then install Pillow and run:

```bash
python -m pip install -r requirements.txt
python PNG_to_HG_BTX.py
```

Without arguments, the script opens the small GUI. For command-line use, see [Command-line mode](#command-line-mode).

You can also download the script directly from [`PNG_to_HG_BTX.py`](PNG_to_HG_BTX.py).
For a ready-to-use bundle containing the script, `requirements.txt`, and the script documentation, download [`PNG_to_HG_BTX-python-source.zip`](https://github.com/qramiq/png-to-hg-btx/releases/download/v1.0.0/PNG_to_HG_BTX-python-source.zip).

### Option B: use the Windows executable

For the easiest setup, download the [pre-built Windows executable](https://github.com/qramiq/png-to-hg-btx/releases/download/v1.0.0/PNG_to_HG_BTX-v1.0.0.exe) from the latest release and double-click it.

To build the executable yourself:

1. Install [Python 3.10 or newer](https://www.python.org/downloads/windows/).
2. Download this repository and double-click `build_windows.bat`.
3. The finished application will be created at `dist\PNG_to_HG_BTX.exe`.

In either case, select a PNG and choose where to save the converted output. The matching `*-hero.pal` file is created next to it.

The executable has a small file-selection GUI and does not require a separate Python installation after it has been built.

## hg-engine example

For overworld entry `0069`, place the output files here:

```text
data\graphics\overworlds\0069.png
data\graphics\overworlds\0069-hero.pal
```

Then rebuild the project:

```bash
rm -f build/pokemonow/1_0069.btx0
make
```

## Sample output

The repository contains a compact converted sprite sample:

<img src="examples/sample-sprite.png" alt="Compact converted sprite sample" width="128">

- [Download the compact sample PNG](examples/sample-sprite.png)
- [Download the matching JASC-PAL palette](examples/0069-hero.pal)

### Palette preview

The 16 palette entries are shown below in the same order as the indexed PNG and the `.pal` file:

<img src="examples/0069-palette.png" alt="16-color palette preview" width="256">

The full-size converted test sheet is also available as [0069.png](examples/0069.png).

The compact sample is an indexed PNG with 4 bits per pixel and the same 16-color palette order as the `.pal` file. The palette uses CRLF line endings as required by hg-engine.

## Input requirements

The image width and height must be divisible by 8, for example `32x768`. Images with more than 16 colors are reduced to 16 colors without dithering. Transparent pixels are composited over the top-left pixel color by default, which works well for sprite sheets with a flat background.

## Command-line mode

The same converter can be used without the GUI:

```bash
python PNG_to_HG_BTX.py 0069.png --out-dir converted --name 0069
```

This creates:

```text
converted\0069.png
converted\0069-hero.pal
```

Useful options:

```text
--background 192,184,144   Background for transparent pixels
--in-place                 Use the input stem for the output PNG
--name NAME                Choose an output base name
--out-dir DIR              Choose an output directory
```

## Project files

```text
PNG_to_HG_BTX.py           Converter GUI and CLI
build_windows.bat          One-click Windows build
requirements.txt           Python dependency list
.github/workflows/         Automatic Windows build workflow
```

## Development

```bash
python -m pip install -r requirements.txt
python PNG_to_HG_BTX.py path\to\input.png
```

Pull requests and improvements are welcome.
