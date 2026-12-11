# -*- coding: utf-8 -*-
"""从构建好的 .blend 另存一份“渲染用”的干净场景（渲染阶段的起点）。
用法：$B -b -P make_render_blend.py -- in.blend out.blend
  - 辅助集合（90 路线与标记、95 精修预留、96 …占位）排除出渲染、视口里隐藏；98 总览相机、99 机位只是相机，留着（相机本身不出图）。
  - 检查：除了这些集合，还有没有示意用的物体（标签、标记、预留线框、占位面、蓝色排水示意）会进画面；有的话打印出来。
  - 往文件里放一个文本块“辅助集合开关.py”：在 Blender 的 Scripting 里点 Run Script，就能一键把辅助集合切回可见 / 再切回隐藏。
不改任何几何。"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
HELPERS = ("85", "90", "95", "96")
def walk(lc):
    yield lc
    for c in lc.children:
        yield from walk(c)
n = 0
for c in bpy.data.collections:
    if c.name.startswith(HELPERS):
        c.hide_render = True; c.hide_viewport = True; n += 1
for lc in walk(bpy.context.view_layer.layer_collection):
    if lc.name.startswith(HELPERS):
        lc.exclude = True
# 进画面的示意物体检查：不在辅助集合里、但名字像示意物体的
SUS = ("标签", "标记", "预留", "占位", "排水管与明渠", "cutter", "_tmp")
helper_obs = {o.name for c in bpy.data.collections if c.name.startswith(HELPERS) for o in c.all_objects}
bad = [o.name for o in bpy.data.objects if o.name not in helper_obs and o.type in ("MESH", "CURVE", "FONT") and any(k in o.name for k in SUS)]
print("render-clean: helper collections", n, "| suspicious objects outside helpers:", bad or "none")
txt = bpy.data.texts.get("辅助集合开关.py") or bpy.data.texts.new("辅助集合开关.py")
txt.from_string('''# 一键切换辅助集合（85/90/95/96：路线与标记、精修预留、占位）的显示和渲染。在 Scripting 里打开本文本，点 Run Script。
import bpy
H = ("85", "90", "95", "96")
cs = [c for c in bpy.data.collections if c.name.startswith(H)]
show = all(c.hide_render for c in cs)
def walk(lc):
    yield lc
    for c in lc.children:
        yield from walk(c)
for lc in walk(bpy.context.view_layer.layer_collection):
    if lc.name.startswith(H):
        lc.exclude = not show
for c in cs:
    c.hide_render = not show; c.hide_viewport = not show
print("辅助集合：", "显示" if show else "隐藏（渲染用）")
''')
bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
print("saved", a[1])
