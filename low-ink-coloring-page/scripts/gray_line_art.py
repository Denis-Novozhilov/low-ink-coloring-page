#!/usr/bin/env python3
"""Normalize neutral ink tones for low-ink printing, with optional color preservation."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageStat


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Clamp neutral ink tones and clean a near-white background, "
            "with optional preservation of colored hatching."
        )
    )
    parser.add_argument("input", type=Path, help="Source JPG/PNG line-art image")
    parser.add_argument("output", type=Path, help="Destination PNG path")
    parser.add_argument(
        "--preserve-color",
        action="store_true",
        help="Keep chromatic hatch pixels and gray neutral ink",
    )
    parser.add_argument(
        "--chroma-threshold",
        type=int,
        default=8,
        help="Maximum RGB channel spread treated as neutral with --preserve-color (default: 8)",
    )
    parser.add_argument(
        "--ink-gray",
        type=int,
        default=136,
        help="Darkest permitted output value, 0-254 (default: 136 / #888888)",
    )
    parser.add_argument(
        "--white-threshold",
        type=int,
        default=248,
        help="Input luminance at or above this value becomes white (default: 248)",
    )
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    if not 0 <= args.chroma_threshold <= 255:
        raise SystemExit("--chroma-threshold must be between 0 and 255")
    if not 0 <= args.ink_gray <= 254:
        raise SystemExit("--ink-gray must be between 0 and 254")
    if not 1 <= args.white_threshold <= 255:
        raise SystemExit("--white-threshold must be between 1 and 255")
    if args.ink_gray >= args.white_threshold:
        raise SystemExit("--ink-gray must be lower than --white-threshold")
    if args.output.suffix.lower() != ".png":
        raise SystemExit("Output must use the .png extension")


def load_on_white(path: Path) -> Image.Image:
    with Image.open(path) as image:
        if "A" in image.getbands() or "transparency" in image.info:
            rgba = image.convert("RGBA")
            white = Image.new("RGBA", rgba.size, "white")
            return Image.alpha_composite(white, rgba).convert("RGB")
        return image.convert("RGB")


def process(image: Image.Image, ink_gray: int, white_threshold: int) -> Image.Image:
    lut = [
        255 if luminance >= white_threshold else max(luminance, ink_gray)
        for luminance in range(256)
    ]
    return image.point(lut, mode="L")


def average_ink_load(image: Image.Image) -> float:
    mean_luminance = ImageStat.Stat(image).mean[0]
    return (255.0 - mean_luminance) / 255.0 * 100.0


def main() -> None:
    args = parse_args()
    validate_args(args)
    original = load_on_white(args.input)
    source = original.convert("L")
    output = process(source, args.ink_gray, args.white_threshold)
    if args.preserve_color:
        red, green, blue = original.split()
        largest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        smallest = ImageChops.darker(ImageChops.darker(red, green), blue)
        chroma = ImageChops.subtract(largest, smallest).point(
            lambda difference: 255 if difference > args.chroma_threshold else 0
        )
        output = Image.composite(original, output.convert("RGB"), chroma)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.save(args.output, format="PNG", optimize=True)

    print(f"saved={args.output}")
    print(f"size={output.width}x{output.height}")
    print(f"darkest_pixel={output.getextrema()[0]}")
    print(f"estimated_ink_load_before={average_ink_load(source):.2f}%")
    print(f"estimated_ink_load_after={average_ink_load(output.convert('L')):.2f}%")


if __name__ == "__main__":
    main()
