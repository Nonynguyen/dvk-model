"""A19 buoc 5: anh cuoi bang FBX va texture that cua dao, thanh, vu khi. Dung lai canh va vat lieu cua a16_render.py (chi doc, khong sua, khong luu Island.blend).
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P a19_render.py -- <thu muc ra> [ten anh ...]
Khac a16_render: vu khi co them Normal (DirectX) va AO; co = a16_grass_base.json ha theo grass_clear.json MOI (tinh trong bo nho, khong ghi file cua track Dao)."""
import os as _o; DVK = _o.path.abspath(__file__).replace('\\', '/')   # goc repo: thu muc chua .dvk_root
while DVK and not _o.path.exists(DVK+'/.dvk_root'): DVK = DVK.rpartition('/')[0]
import sys, os, json, math
SRC = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else DVK+r"/models/moi-truong/script"; sys.path.insert(0, SRC); sys.dont_write_bytecode = True
s = open(os.path.join(SRC, "a16_render.py"), encoding="utf-8").read(); i = s.index("LK = (-80+60")
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
s = s[:i]
one("t.l(o_.outputs[2], b.inputs['Metallic']);", "t.l(o_.outputs[2], b.inputs['Metallic']); a19_mat(t, im, o_, b);")
one("PLG = json.load(open(os.path.join(ROOT, \"Export\", \"placements_grass.json\")))", "PLG = a19_grass()")
def a19_mat(t, im, o_, b):
    cv = t.n('ShaderNodeRGBCurve'); c = cv.mapping.curves[1].points; c[0].location, c[1].location = (0, 1), (1, 0); cv.mapping.update(); nm = t.n('ShaderNodeNormalMap'); t.l(im("N", 1), cv.inputs[1]); t.l(cv.outputs[0], nm.inputs['Color']); t.l(nm.outputs[0], b.inputs['Normal'])
    mx = t.n('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .8; t.l(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); t.l(o_.outputs[0], mx.inputs[7]); t.l(mx.outputs[2], b.inputs['Base Color'])      # cong mau cua node Mix: 6, 7 -> 2
def a19_grass():
    """ha co goc theo grass_clear.json, chi trong bo nho; ban chinh thuc do track Dao tu chay a16_grassclear.py"""
    HG = {"SM_Grass_A": 32., "SM_Grass_B": 86., "SM_Grass_C": 59., "SM_Fern_A": 35., "SM_Bush_A": 58.}; C = json.load(open(DVK+r"/models/moi-truong/fbx/Weapons/grass_clear.json", encoding="utf-8"))["capsules"]; out, n = [], 0
    for g in json.load(open(os.path.join(SRC, "a16_grass_base.json"))):
        g = dict(g); m = 1e9
        for c in C:
            dx, dy = c["bx"] - c["ax"], c["by"] - c["ay"]; L = dx * dx + dy * dy; t = max(0, min(1, ((g["x"] - c["ax"]) * dx + (g["y"] - c["ay"]) * dy) / L)) if L > 1e-6 else 0
            if math.hypot(g["x"] - c["ax"] - t * dx, g["y"] - c["ay"] - t * dy) < c["r"] + 40: m = min(m, c["max_h"])
        if HG[g["asset"]] * g["scale"] > m:
            n += 1; k = m / HG[g["asset"]]
            if k < .6: g["asset"] = "SM_Grass_A"; g["scale"] = .8 + .2 * (g["x"] * 7.13 % 1)
            else: g["scale"] = k
        out.append(g)
    print("CO (bo nho) ha", n, "/", len(out)); return out
exec(compile(s, "a16_render(a19)", "exec"))
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; E.taa_render_samples = 64
_s = sc.render
def ten(n, *a, **k):
    if want and n not in want: return
    shot(n, *a, **k); p = os.path.join(OUT, n + ".jpg"); q = os.path.join(OUT, n + ".png")
    if os.path.exists(p): os.replace(p, q)
A_ = math.radians(38); LK = (-80 + 60 * math.cos(A_), -52 + 60 * math.sin(A_)); cx, cy, cz = -80 - 3.5 * math.cos(A_), -52 - 3.5 * math.sin(A_), gz(-80, -52)
ten("canh_P10", cx, cy, LK, 75, lz=17, z=cz + 2)                                           # dung camera P10_cam cua track Dao
ten("canh_P10_chan_troi_concept", cx, cy, LK, 75, lz=cz + 2 + 63.5 * math.tan(math.radians(1.5)), z=cz + 2)      # cung cho, cung do cao, ha truc nhin de chan troi ngang concept
ten("canh_P10_camera_thap", cx, cy, LK, 75, lz=cz + 1.05 + 63.5 * math.tan(math.radians(1.5)), z=cz + 1.05)        # tham khao: camera cao 1,05 m nhu concept
ten("canh_P14_ve_thanh", -70, 28, (-32, 6), 75, lz=14)
ten("canh_P14_mep_dong", -70, 28, (-87, 39), 75, lz=10)
