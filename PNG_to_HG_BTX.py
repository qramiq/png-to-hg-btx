#!/usr/bin/env python3
"""Convert PNG images to hg-engine-compatible 4bpp PNG + JASC palette."""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable

from PIL import Image

MAX_COLORS = 16


def parse_rgb(value: str) -> tuple[int, int, int]:
    try:
        parts = [int(x.strip()) for x in value.split(",")]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("background must be R,G,B") from exc
    if len(parts) != 3 or any(x < 0 or x > 255 for x in parts):
        raise argparse.ArgumentTypeError("background must be R,G,B with values 0..255")
    return tuple(parts)  # type: ignore[return-value]


def rgb_pixels(image: Image.Image, background: tuple[int, int, int] | None) -> Image.Image:
    """Return RGB pixels; flatten alpha so the BTX tool receives opaque indexed pixels."""
    if image.mode in ("RGBA", "LA") or "transparency" in image.info:
        rgba = image.convert("RGBA")
        if background is None:
            # The top-left pixel is a useful default for sprite sheets with a flat backdrop.
            background = rgba.getpixel((0, 0))[:3]
        bg = Image.new("RGBA", rgba.size, (*background, 255))
        return Image.alpha_composite(bg, rgba).convert("RGB")
    return image.convert("RGB")


def make_palette_and_indices(image: Image.Image) -> tuple[list[tuple[int, int, int]], list[int]]:
    colors = [color for color, _count in Counter(image.getdata()).most_common()]
    if len(colors) <= MAX_COLORS:
        palette = colors
        lookup = {color: index for index, color in enumerate(palette)}
        indices = [lookup[color] for color in image.getdata()]
        return palette, indices

    # Median-cut quantization for arbitrary PNGs with more than 16 colors.
    reduced = image.quantize(colors=MAX_COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_palette = reduced.getpalette() or []
    palette = [tuple(raw_palette[i : i + 3]) for i in range(0, MAX_COLORS * 3, 3)]
    indices = list(reduced.getdata())
    return palette, indices


def convert(input_path: Path, output_png: Path, output_pal: Path, background: tuple[int, int, int] | None) -> None:
    with Image.open(input_path) as source:
        image = rgb_pixels(source, background)

    if image.width % 8 or image.height % 8:
        raise ValueError(
            f"{input_path.name}: dimensions must be multiples of 8 for hg-engine "
            f"(got {image.width}x{image.height})"
        )

    palette, indices = make_palette_and_indices(image)
    if len(palette) > MAX_COLORS:
        raise ValueError("image still contains more than 16 colors")
    palette += [(0, 0, 0)] * (MAX_COLORS - len(palette))

    indexed = Image.new("P", image.size)
    flat_palette: list[int] = []
    for color in palette:
        flat_palette.extend(color)
    indexed.putpalette(flat_palette + [0] * (768 - len(flat_palette)))
    indexed.putdata(indices)
    output_png.parent.mkdir(parents=True, exist_ok=True)
    indexed.save(output_png, format="PNG", bits=4, optimize=False)

    # The hg-engine BTX reader expects JASC-PAL text with CRLF line endings.
    pal_text = "JASC-PAL\n0100\n16\n" + "".join(
        f"{r} {g} {b}\n" for r, g, b in palette
    )
    output_pal.write_bytes(pal_text.replace("\n", "\r\n").encode("ascii"))


def gui_mode() -> int:
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
    except Exception:
        print("Please pass an input PNG on the command line.", file=sys.stderr)
        return 2

    root = tk.Tk()
    root.withdraw()
    selected = filedialog.askopenfilename(
        title="Select PNG to convert",
        filetypes=[("PNG images", "*.png"), ("All files", "*.*")],
    )
    if not selected:
        return 0
    source = Path(selected)
    target = filedialog.asksaveasfilename(
        title="Save converted 4bpp PNG",
        initialdir=str(source.parent),
        initialfile=f"{source.stem}_4bpp.png",
        defaultextension=".png",
        filetypes=[("PNG images", "*.png")],
    )
    if not target:
        return 0
    output_png = Path(target)
    output_pal = output_png.with_name(f"{output_png.stem}-hero.pal")
    try:
        convert(source, output_png, output_pal, None)
        messagebox.showinfo("Conversion complete", f"Created:\n{output_png}\n{output_pal}")
        return 0
    except Exception as exc:
        messagebox.showerror("Conversion failed", str(exc))
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert a PNG to hg-engine 4bpp indexed PNG and matching JASC-PAL."
    )
    parser.add_argument("input", nargs="?", type=Path, help="input PNG; omit to use a file dialog")
    parser.add_argument("--out-dir", type=Path, help="output directory (default: input directory)")
    parser.add_argument("--name", help="output base name without extension")
    parser.add_argument("--background", type=parse_rgb, help="RGB used behind transparent pixels, e.g. 192,184,144")
    parser.add_argument("--in-place", action="store_true", help="write <input>.png and <input>-hero.pal in the input directory")
    args = parser.parse_args()

    if args.input is None:
        return gui_mode()
    source = args.input
    if not source.exists():
        print(f"Input not found: {source}", file=sys.stderr)
        return 2
    out_dir = args.out_dir or source.parent
    base = args.name or (source.stem if args.in_place else f"{source.stem}_4bpp")
    output_png = out_dir / f"{base}.png"
    output_pal = out_dir / f"{base}-hero.pal"
    try:
        convert(source, output_png, output_pal, args.background)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"PNG: {output_png}")
    print(f"PAL: {output_pal}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
