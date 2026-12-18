# On-board reference check: run packaged input/ through PyBSNN, compare with ref_output/ (int8 codes).
# Board output tensors are reordered to the layout of the packaged ref (DWH in memory: channel fastest).
import glob, json, os, sys
import numpy as np
from pybsnn import BSNNLite
root, ref = sys.argv[1], sys.argv[2]   # .../model/c1200, dir with <variant>/input and <variant>/ref_output
for v in sorted(os.listdir(ref)):
    md = os.path.join(root, f"{v}-c1200")
    meta = json.load(open(glob.glob(md + "/*.meta")[0]))
    x = np.fromfile(glob.glob(f"{ref}/{v}/input/*.bin")[0], dtype=np.uint8)
    refs = [np.fromfile(f, dtype=np.int8) for f in sorted(glob.glob(f"{ref}/{v}/ref_output/*.bin"),
            key=lambda p: int(os.path.basename(p).split("_tid")[1].split(".")[0]))]
    m = BSNNLite(md)
    outs = m.inference([x])
    for i, r in enumerate(refs):
        sc = meta["out_tensors"][f"tensor_{i}"]["dequant_scale"]
        o = np.asarray(outs[i], dtype=np.float32)
        shp = list(o.shape)
        c = shp.index(255)
        o = o.transpose([d for d in range(len(shp)) if d != c] + [c])
        q = np.round(o / np.array(sc, dtype=np.float32)).astype(np.int32).reshape(-1)  # per-channel scale, channel last
        d = np.abs(q - r.astype(np.int32))
        print(f"{v} out{i}: shape={shp} elems={q.size} diff_elems={int((d > 0).sum())} max_abs_diff={int(d.max())}", flush=True)
    del m
