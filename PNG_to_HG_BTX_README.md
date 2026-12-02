# PNG to HG-BTX Converter

This small GUI converts a PNG into the format expected by the hg-engine BTX importer:

- indexed PNG, Color Type 3
- 4 bits per pixel (4bpp)
- maximum 16 colors
- matching `JASC-PAL` palette
- Windows CRLF line endings in the `.pal` file
- identical palette order in the PNG and `.pal`

## Build the Windows executable

Install Python 3.10 or newer on Windows. Put these two files in the same folder:

- `png_to_hg_btx.py`
- `build_windows.bat`

Double-click `build_windows.bat`. The finished executable will be created at:

```text
dist\PNG_to_HG_BTX.exe
```

## Use the GUI

Double-click `PNG_to_HG_BTX.exe`, select a PNG, choose the output filename, and the program creates both:

```text
converted.png
converted-hero.pal
```

Copy them into the hg-engine folder as needed. For the standard overworld entry 0069, the files should ultimately be named:

```text
data\graphics\overworlds\0069.png
data\graphics\overworlds\0069-hero.pal
```

The input image must have dimensions divisible by 8, such as 32x768. If it has more than 16 colors, the tool reduces it to 16 colors without dithering. Transparent pixels are composited over the top-left pixel color by default.

## Command line mode

The same script also supports command line use:

```bat
png_to_hg_btx.py 0069.png --out-dir converted --name 0069
```

This creates `converted\0069.png` and `converted\0069-hero.pal`.
