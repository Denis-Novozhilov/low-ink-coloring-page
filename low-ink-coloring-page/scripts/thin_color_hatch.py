#!/usr/bin/env python3
"""Source-preserving low-ink conversion; requires Pillow, NumPy and SciPy.

Inspect source first. Optional JSON config: fill_boxes (x0,y0,x1,y1),
reverse_boxes for white-on-dark digits, protect_boxes for tiny text.
Use tight color_boxes for intentional hues missed by automatic detection.
Coordinates always refer to the original image. Review the result visually.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from gray_line_art import load_on_white


def skeletonize(mask):
    a = np.pad(mask.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            p = [a[:-2,1:-1], a[:-2,2:], a[1:-1,2:], a[2:,2:],
                 a[2:,1:-1], a[2:,:-2], a[1:-1,:-2], a[:-2,:-2]]
            b = sum(p)
            transitions = sum(((p[i] == 0) & (p[(i+1)%8] == 1)).astype(np.uint8) for i in range(8))
            if step == 0:
                cond = (p[0]*p[2]*p[4] == 0) & (p[2]*p[4]*p[6] == 0)
            else:
                cond = (p[0]*p[2]*p[6] == 0) & (p[0]*p[4]*p[6] == 0)
            erase = (a[1:-1,1:-1] == 1) & (b >= 2) & (b <= 6) & (transitions == 1) & cond
            if erase.any():
                a[1:-1,1:-1][erase] = 0
                changed = True
        if not changed:
            return a[1:-1,1:-1].astype(bool)


def box_mask(shape, boxes):
    mask = np.zeros(shape, bool)
    for x0,y0,x1,y1 in boxes:
        mask[y0:y1,x0:x1] = True
    return mask


def render(source, config):
    rgb = np.asarray(source.convert('RGB')).astype(np.float32)
    lum = rgb @ np.array([.299,.587,.114], dtype=np.float32)
    hi,lo = rgb.max(2),rgb.min(2)
    chroma = (hi-lo > 12) & (hi > 25) & (lo < 245)
    labels, _ = ndi.label(chroma)
    sizes = np.bincount(labels.ravel())
    chroma &= sizes[labels] >= 24
    selected_colors = box_mask(lum.shape, config.get('color_boxes', [])) & (hi > lo)
    chroma |= selected_colors
    color_exempt = selected_colors | box_mask(lum.shape, config.get('dark_color_boxes', []))
    dark = (lum < 190) & (~chroma | ((lum < 135) & ~color_exempt))
    chroma &= ~dark
    fill = np.zeros(lum.shape, bool)
    for box in config.get('fill_boxes', []):
        x0,y0,x1,y1 = box
        local = dark[y0:y1,x0:x1]
        radius = config.get('fill_radius', 5)
        dy,dx = np.ogrid[-radius:radius+1,-radius:radius+1]
        disk = dx*dx+dy*dy <= radius*radius
        opened = ndi.binary_opening(local, structure=disk)
        # Limit extension into attached contours instead of flooding components.
        local_fill = ndi.binary_dilation(opened, iterations=2) & local
        fill[y0:y1,x0:x1] |= local_fill
    reverse = box_mask(lum.shape, config.get('reverse_boxes', [])) & (lum > 110)
    # Reverse only explicitly selected digits. Preserve all other white highlights.
    fill &= ~ndi.binary_dilation(reverse, iterations=2)
    edge = fill & ~ndi.binary_erosion(fill)
    strokes = (dark & ~ndi.binary_erosion(fill,iterations=1)) | edge | reverse
    # Repair only palette boundaries, not colored art or holes around its digits.
    palette = box_mask(lum.shape, config.get('palette_boxes', []))
    color_shapes = ndi.binary_fill_holes(ndi.binary_closing(chroma & palette,iterations=2))
    strokes |= color_shapes & ~ndi.binary_erosion(color_shapes)
    # No stroke skeleton through the middle of a filled area.
    strokes[ndi.binary_erosion(fill)] = False
    skel = skeletonize(strokes)
    distance = ndi.distance_transform_edt(~skel)
    width = config.get('line_width', 2.4)
    alpha = np.clip(width/2 + .5 - distance, 0, 1)
    protect = box_mask(lum.shape, config.get('protect_boxes', []))
    # Tiny numerals retain source antialiasing and geometry, with gray ink.
    if protect.any():
        labs,n = ndi.label(dark)
        counts = np.bincount(labs.ravel())
        protect &= (counts[labs] < 350) & dark
        alpha[protect] = np.clip((255-lum[protect])/119,0,1)
    yy,xx = np.indices(lum.shape)
    period = config.get('hatch_period', 14)
    phase = (xx+yy) % period
    hatch = np.clip(1.8 - np.minimum(phase,period-phase),0,1)
    neutral = np.maximum(alpha, hatch*fill)
    result = np.repeat((255-119*neutral)[...,None],3,axis=2)
    # Keep the original local hue; never grayscale palette keys or colored art.
    ca = hatch*chroma
    color_result = 255-(255-rgb)*ca[...,None]
    result = np.minimum(result,color_result)
    result = np.clip(np.rint(result),0,255).astype(np.uint8)
    return Image.fromarray(result)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--config',type=Path)
    args=p.parse_args()
    config=json.loads(args.config.read_text()) if args.config else {}
    source = load_on_white(args.input)
    result=render(source,config)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    result.save(args.output,optimize=True)
    print(json.dumps({'output':str(args.output),'size':list(result.size)}))


if __name__ == '__main__':
    main()
