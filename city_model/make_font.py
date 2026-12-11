# 从 Noto Sans CJK 子集化出 fonts/labels.otf（只含 spec 里标签用到的字），供 build_city_v2.py 打包进 .blend
import json, os, sys
from fontTools.ttLib import TTCollection
from fontTools import subset
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "city_spec_v2.json"), encoding="utf-8"))
txt = json.dumps(S, ensure_ascii=False) + "联络塔基干塔0123456789-() （）"
src = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
coll = TTCollection(src)
font = [f for f in coll.fonts if "SC" in f["name"].getDebugName(1)][0]
opt = subset.Options(); opt.layout_features = ["*"]; opt.name_IDs = ["*"]; opt.notdef_outline = True
sub = subset.Subsetter(opt); sub.populate(text="".join(sorted(set(txt)))); sub.subset(font)
font.save(os.path.join(HERE, "fonts", "labels.otf")); print("chars", len(set(txt)))
