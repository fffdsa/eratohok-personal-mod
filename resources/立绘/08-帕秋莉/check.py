# -*- coding: utf-8 -*-
"""验收 09-帕秋莉-1 差分图层包。

    python check.py                      只做结构自检（不依赖外部文件）
    python check.py <参考变体目录>        另做逐像素验收

参考变体目录指去空白版的整图目录, 即 ...\\09-帕秋莉\\_flatten
"""
import os
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

HERE = os.path.dirname(os.path.abspath(__file__))
D_L = os.path.join(HERE, "差分")
D_B = os.path.join(HERE, "差分底图")


def main():
    with open(os.path.join(HERE, "manifest.tsv"), encoding="utf-8") as fp:
        head = fp.readline().rstrip("\n").split("\t")
        rows = [dict(zip(head, l.rstrip("\n").split("\t")))
                for l in fp if l.strip()]

    ref_dir = sys.argv[1] if len(sys.argv) > 1 else None

    err_struct, err_px, worst = [], [], 0
    for r in rows:
        pb, pl = os.path.join(D_B, r["主图"]), os.path.join(D_L, r["图层"])
        if not (os.path.exists(pb) and os.path.exists(pl)):
            err_struct.append(r["变体"] + " 文件缺失")
            continue

        lay = np.asarray(Image.open(pl).convert("RGBA"))
        if not set(np.unique(lay[..., 3]).tolist()) <= {0, 255}:
            err_struct.append(r["变体"] + " alpha 取值异常")

        base = np.asarray(Image.open(pb).convert("RGBA")).copy()
        if base.shape != lay.shape:
            err_struct.append(r["变体"] + " 尺寸与底图不符")
            continue

        # 合成: alpha>0 处四通道覆盖底图
        m = lay[..., 3] > 0
        base[m] = lay[m]

        if ref_dir:
            pref = os.path.join(ref_dir, r["变体"])
            if os.path.exists(pref):
                ref = np.asarray(Image.open(pref).convert("RGBA")).astype(int)
                d = int(np.abs(base.astype(int) - ref).max())
                worst = max(worst, d)
                if d > int(r["容差"]):
                    err_px.append("%s 误差 %d > 容差 %s" % (r["变体"], d, r["容差"]))

    print("manifest %d 行" % len(rows))
    print("结构异常 %d 项 %s" % (len(err_struct), err_struct[:5]))
    if ref_dir:
        print("逐像素: 最大误差 %d 级/255, 超差 %d 项 %s"
              % (worst, len(err_px), err_px[:5]))
    ok = not err_struct and not err_px
    print("结果:", "全部通过" if ok else "有异常")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
