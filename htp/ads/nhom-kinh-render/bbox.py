"""Find the door or window in a scene render: the dark low-saturation aluminium in the middle of the wall.
Columns with long dark runs give the jambs (x); the longest dark run down the jambs gives the head and sill (y)."""
import numpy as np
from PIL import Image

def frame_box(src):
    """src: a path or a PIL image; the box is in that image's pixels."""
    im = np.asarray((Image.open(src) if isinstance(src, str) else src).convert("RGB")).astype(np.float32) / 255
    mx, mn = im.max(2), im.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    mask = (mx < 0.48) & (sat < 0.22)
    h, w = mask.shape
    m = mask.copy()
    m[:, : int(w * 0.08)] = False
    m[:, int(w * 0.92):] = False
    m[: int(h * 0.2)] = False
    m[int(h * 0.92):] = False
    xs = np.where(m.sum(0) > h * 0.12)[0]
    if not len(xs):
        return None
    x0, x1 = int(xs.min()), int(xs.max())
    best = (0, 0, 0)
    for x in (x0, x1):
        band = mask[:, max(0, x - 2): x + 9 if x == x0 else x + 3].any(1) if x == x0 else mask[:, x - 8: x + 3].any(1)
        run_start = None
        for y in range(h + 1):
            on = y < h and band[y]
            if on and run_start is None:
                run_start = y
            elif not on and run_start is not None:
                if y - run_start > best[0]:
                    best = (y - run_start, run_start, y - 1)
                run_start = None
    y0 = best[1]
    dark = mx < 0.35  # a transom or arch head backlit by the warm room fails the saturation test; the wall is far lighter
    while y0 > 0 and dark[y0 - 1, x0:x1 + 1].any():  # follow the frame up past the jambs to the head or the arch's crown
        y0 -= 1
    return x0, y0, x1, best[2]

if __name__ == "__main__":
    import sys, os
    for n in sys.argv[1:]:
        print(n, frame_box(os.path.join("gen-raw", n + ".png")))
