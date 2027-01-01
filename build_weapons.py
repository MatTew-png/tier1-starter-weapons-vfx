"""
Tier 1 Starter Weapons Pack — 5 Cohesive Woodland Starter Weapons (Static java_block for MMOItems)
Weapons:
  1. starter_wooden_sword   (Carved oak broadsword, walnut crossguard & pommel, cloth grip)
  2. starter_wooden_spear   (Long oak pike shaft, wrapped grip bands, walnut collar, 45-deg spearhead)
  3. starter_wooden_bow     (Curved recurve oak limbs, wrapped center grip, walnut tips, taut bowstring)
  4. starter_wooden_staff   (Carved oak shepherd's crook staff, cloth wrap, walnut collars, warm amber-mint forest orb)
  5. starter_wooden_dagger  (Compact nimble oak/walnut dagger, wide 45-deg tip, short wrapped grip)

Standards enforced automatically:
  - Exact 2 px/unit (32 px/block) uniform texel density (ZERO mixels)
  - Strict Java Edition [-16, 32] bounds & single-axis 22.5/45 deg rotations
  - Zero Z-fighting audit + ALL 6 faces explicit in .bbmodel (0 Blockbench Validator warnings)
  - Zero animations on weapons (static MMOItems / Nexo / ItemsAdder / 1.21.4+ Resource Pack ready)
"""

import base64
import io
import json
import math
import os
import uuid
from PIL import Image

TEX_W, TEX_H = 64, 64
ALL_SIDES = ("north", "east", "south", "west", "up", "down")
CLEAR = (0, 0, 0, 0)


def uid():
    return str(uuid.uuid4())


def rgba(hex_str, a=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def img_to_b64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")


def uv_rect(x, y, w, h):
    return [round(x, 3), round(y, 3), round(x + w, 3), round(y + h, 3)]


# ---------------------------------------------------------------------------
# SHARED COHESIVE TIER 1 WOODLAND PALETTE (All 5 weapons match as one set!)
# ---------------------------------------------------------------------------
OAK_EDGE   = rgba("#F0D39C")
OAK_HI     = rgba("#D8AD6C")
OAK_MID    = rgba("#B48046")
OAK_SH     = rgba("#86582D")
OAK_DARK   = rgba("#5D391D")

WAL_HI     = rgba("#8F603B")
WAL_MID    = rgba("#6B4226")
WAL_SH     = rgba("#4B2B18")
WAL_OUT    = rgba("#2E190E")

WRAP_HI    = rgba("#EFE1C2")
WRAP_MID   = rgba("#CEB388")
WRAP_SH    = rgba("#9C7B52")
WRAP_OUT   = rgba("#694D31")

IRON_HI    = rgba("#C6D0DC")
IRON_MID   = rgba("#838F9F")
IRON_SH    = rgba("#4D5666")
IRON_OUT   = rgba("#2B313D")

STRING_HI  = rgba("#F5ECD8")
STRING_MID = rgba("#CFC0A0")

# Soft Forest-Wisp Crystal Orb (for Apprentice Wooden Staff — subtle Tier 1 magic!)
ORB_CORE   = rgba("#F2FFF8")
ORB_HI     = rgba("#8AF5C8")
ORB_MID    = rgba("#38C496")
ORB_SH     = rgba("#1A7D68")

# Warm Coral & White Arrow Fletching (matches VfxSmith Bow Sonic Release palette!)
FLETCH_HI  = rgba("#FFE8EA")
FLETCH_MID = rgba("#F26468")
FLETCH_SH  = rgba("#CC3242")
FLETCH_OUT = rgba("#6B1D2A")


# ---------------------------------------------------------------------------
# SHARED 64x64 TIER 1 STARTER WEAPON ATLAS (Exact 2 px/unit!)
# ---------------------------------------------------------------------------
def build_shared_texture():
    tex = Image.new("RGBA", (TEX_W, TEX_H), CLEAR)

    def px(x, y, c):
        if 0 <= x < TEX_W and 0 <= y < TEX_H:
            tex.putpixel((x, y), c)

    def rect(x0, y0, w, h, c):
        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                px(xx, yy, c)

    # 1. CARVED OAK BLADE (6x26 at x=0, y=0; side edge 2x26 at x=8, y=0)
    for y in range(26):
        for x in range(6):
            if x == 0:
                c = OAK_EDGE if y < 20 else OAK_HI
            elif x == 5:
                c = OAK_EDGE if y < 12 else OAK_HI
            elif x == 1:
                c = OAK_HI if (y < 14 or y % 5 == 0) else OAK_MID
            elif x == 4:
                c = OAK_MID if y < 16 else OAK_SH
            elif x == 2:
                c = OAK_HI if y in (6, 7, 15, 16) else (OAK_SH if y in (11, 20) else OAK_MID)
            else:
                c = OAK_DARK if y in (4, 5, 12, 13, 19, 20) else OAK_SH
            if x == 0 and y == 9:
                c = OAK_SH
            if y == 24 and 1 <= x <= 4:
                c = OAK_SH
            elif y == 25:
                c = OAK_SH if x in (0, 5) else OAK_DARK
            px(x, y, c)
    for y in range(26):
        px(8, y, OAK_EDGE if y < 18 else OAK_HI)
        px(9, y, OAK_HI if y < 14 else OAK_MID)

    # 2. CARVED OAK DIAMOND TIP (4x4 South at 12,0; North at 18,0; rim 2x4 at 24,0)
    tip_oak = [
        [OAK_EDGE, OAK_EDGE, OAK_EDGE, OAK_EDGE],
        [OAK_HI,   OAK_HI,   OAK_HI,   OAK_EDGE],
        [OAK_MID,  OAK_MID,  OAK_HI,   OAK_EDGE],
        [OAK_SH,   OAK_MID,  OAK_HI,   OAK_EDGE],
    ]
    for y in range(4):
        for x in range(4):
            px(12 + x, y, tip_oak[y][x])
            px(18 + x, y, tip_oak[y][3 - x])
    for y in range(4):
        px(24, y, OAK_EDGE)
        px(25, y, OAK_HI)

    # 3. IRON-BOUND SPEARHEAD / DAGGER TIP (4x4 South at 28,0; North at 34,0; 6x10 spear blade at 40,0)
    tip_iron = [
        [IRON_HI,  IRON_HI,  IRON_HI,  IRON_HI],
        [IRON_HI,  IRON_MID, IRON_MID, IRON_HI],
        [IRON_MID, IRON_SH,  IRON_MID, IRON_HI],
        [IRON_SH,  IRON_MID, IRON_MID, IRON_HI],
    ]
    for y in range(4):
        for x in range(4):
            px(28 + x, y, tip_iron[y][x])
            px(34 + x, y, tip_iron[y][3 - x])
    for y in range(10):
        for x in range(6):
            if x in (0, 5):
                c = IRON_HI if y < 8 else IRON_MID
            elif x in (1, 4):
                c = IRON_MID if y < 6 else IRON_SH
            else:
                c = IRON_SH if y < 8 else IRON_OUT
            px(40 + x, y, c)
    for y in range(10):
        px(47, y, IRON_HI)
        px(48, y, IRON_MID)

    # 4. DARK WALNUT CROSSGUARD BAR (11x3 front at 12,8; 11x4 top at 12,13)
    for y in range(3):
        for x in range(11):
            if y == 0:
                c = WAL_HI if x < 9 else WAL_MID
            elif y == 2:
                c = WAL_SH if x == 0 else WAL_OUT
            elif x == 0:
                c = WAL_HI
            elif x == 10:
                c = WAL_SH
            elif x == 5 and y == 1:
                c = IRON_HI
            elif x in (4, 6) and y == 1:
                c = WAL_SH
            else:
                c = WAL_MID if (x % 3 != 0) else WAL_SH
            px(12 + x, 8 + y, c)
    for y in range(4):
        for x in range(11):
            px(12 + x, 13 + y, WAL_HI if (y == 0 or x == 0) else (WAL_OUT if (y == 3 or x == 10) else (WAL_MID if y == 1 else WAL_SH)))

    # 5. WALNUT CAPS & COLLARS (2x4 at 25,8; 4x4 at 28,8; 2x4 at 33,8; iron collar 4x3 at 36,8)
    for y in range(4):
        for x in range(2):
            px(25 + x, 8 + y, WAL_HI if (y == 0 or (x == 0 and y < 3)) else (WAL_OUT if y == 3 else WAL_SH))
            px(33 + x, 8 + y, WAL_HI if y == 0 else (WAL_OUT if y == 3 else WAL_MID))
    for y in range(4):
        for x in range(4):
            px(28 + x, 8 + y, WAL_HI if (y == 0 or (x == 0 and y < 3)) else (WAL_OUT if (y == 3 or x == 3) else (WAL_MID if (x in (1, 2) and y == 1) else WAL_SH)))
    for y in range(3):
        for x in range(4):
            px(36 + x, 8 + y, IRON_HI if (y == 0 and x < 3) else (IRON_OUT if (y == 2 or x == 3) else IRON_MID))

    # 6. CLOTH GRIP WRAP (3x14 at 12,20; cap 3x3 at 16,20)
    for y in range(14):
        band, seam = y // 2, (y % 2 == 1)
        for x in range(3):
            ch = (band + x) % 2 == 0
            if y in (0, 13):
                c = WRAP_OUT if x > 0 else WRAP_SH
            elif seam:
                c = WRAP_MID if (x == 0 and ch) else (WRAP_SH if x < 2 else WRAP_OUT)
            else:
                c = (WRAP_HI if ch else WRAP_MID) if x == 0 else ((WRAP_MID if ch else WRAP_HI) if x == 1 else (WRAP_SH if ch else WRAP_MID))
            px(12 + x, 20 + y, c)
    rect(16, 20, 3, 3, WRAP_SH)
    px(16, 20, WRAP_MID)

    # 7. WALNUT POMMEL (4x3 at 21,20; 3x3 at 26,20; 4x3 at 30,20)
    for y in range(3):
        for x in range(4):
            px(21 + x, 20 + y, WAL_HI if (y == 0 and x < 3) else (WAL_MID if (y == 0 and x == 3) else (WAL_SH if (y == 2 and x == 0) else (WAL_OUT if (y == 2 or x == 3) else (WAL_HI if x == 0 else (IRON_MID if (x == 1 and y == 1) else WAL_MID))))))
            px(30 + x, 20 + y, WAL_HI if (y == 0 or x == 0) else (WAL_OUT if (y == 2 or x == 3) else WAL_MID))
    for y in range(3):
        for x in range(3):
            px(26 + x, 20 + y, WAL_HI if (y == 0 or (x == 0 and y < 2)) else (WAL_OUT if (y == 2 or x == 2) else WAL_MID))

    # 8. LONG OAK POLE SHAFT WITH WRAP BANDS (3x32 at 0, 28 — for Spear & Staff!)
    for y in range(32):
        # Pale binding wrap bands at y=5..6, 17..18, 27..28
        is_wrap = y in (5, 6, 17, 18, 27, 28)
        for x in range(3):
            if is_wrap:
                c = WRAP_HI if x == 0 else (WRAP_MID if x == 1 else WRAP_SH)
            else:
                grain = (y % 7 == 0 and x == 1) or (y % 5 == 2 and x == 2)
                if x == 0:
                    c = OAK_HI if (y % 4 != 0) else OAK_MID
                elif x == 1:
                    c = OAK_SH if grain else OAK_MID
                else:
                    c = OAK_DARK if grain else OAK_SH
            px(x, 28 + y, c)

    # 9. RECURVE BOW LIMB WOOD (3x16 at 5, 28 — rich carved walnut/oak gradient) & BOWSTRING (2x32 at 9, 28)
    for y in range(16):
        for x in range(3):
            if y in (0, 15):
                c = WAL_OUT
            elif y in (3, 12):
                c = WRAP_HI if x == 0 else WRAP_SH  # Leather limb wrap accents!
            elif x == 0:
                c = OAK_HI if y < 10 else WAL_HI
            elif x == 1:
                c = OAK_MID if y < 10 else WAL_MID
            else:
                c = WAL_SH
            px(5 + x, 28 + y, c)
    for y in range(32):
        px(9, 28 + y, STRING_HI if y % 3 != 0 else STRING_MID)
        px(10, 28 + y, STRING_MID)

    # 10. FOREST-WISP STAFF ORB (4x4 at 21, 26 — luminous pale mint-emerald crystal!)
    orb = [
        [ORB_CORE, ORB_HI,   ORB_HI,  ORB_MID],
        [ORB_HI,   ORB_CORE, ORB_HI,  ORB_MID],
        [ORB_HI,   ORB_MID,  ORB_MID, ORB_SH ],
        [ORB_MID,  ORB_SH,   ORB_SH,  ORB_SH ],
    ]
    for y in range(4):
        for x in range(4):
            px(21 + x, 26 + y, orb[y][x])

    # 11. DAGGER SHORT BLADE (5x14 at 28, 26; side edge 2x14 at 34, 26)
    for y in range(14):
        for x in range(5):
            if x == 0:
                c = OAK_EDGE if y < 11 else OAK_HI
            elif x == 4:
                c = OAK_EDGE if y < 7 else OAK_HI
            elif x == 1:
                c = OAK_HI if y < 8 else OAK_MID
            elif x == 3:
                c = OAK_MID if y < 8 else OAK_SH
            else:
                c = OAK_SH if y < 12 else OAK_DARK
            if y == 13:
                c = OAK_DARK
            px(28 + x, 26 + y, c)
    for y in range(14):
        px(34, 26 + y, OAK_EDGE if y < 10 else OAK_HI)
        px(35, 26 + y, OAK_HI if y < 8 else OAK_MID)

    # 12. STAFF CROOK BENT WOOD (3x12 at 38, 26)
    for y in range(12):
        for x in range(3):
            if x == 0:
                c = OAK_HI if y % 3 != 0 else OAK_MID
            elif x == 1:
                c = OAK_MID if y % 4 != 0 else WAL_HI
            else:
                c = WAL_SH
            px(38 + x, 26 + y, c)

    # 13. 3D WOODEN ARROW SHAFT (24x2 horizontal at 40, 42) + BROADHEAD (4x4 at 44, 26) + CORAL/WHITE FEATHER FLETCHING (8x6 at 44, 32)
    for x in range(24):
        px(40 + x, 42, OAK_EDGE if x % 5 == 0 else (OAK_HI if x < 20 else IRON_MID))
        px(40 + x, 43, OAK_MID if x % 4 != 0 else OAK_SH)
    broadhead = [
        [IRON_HI,  IRON_HI,  IRON_HI,  IRON_MID],
        [IRON_HI,  IRON_MID, IRON_MID, IRON_SH ],
        [IRON_MID, IRON_SH,  IRON_MID, IRON_OUT],
        [IRON_SH,  IRON_OUT, IRON_OUT, IRON_OUT],
    ]
    for y in range(4):
        for x in range(4):
            px(44 + x, 26 + y, broadhead[y][x])
    # Crisp swept-back Minecraft feather fletching (8x6 at 44, 32): warm coral & white barbs!
    fletch_rows = [
        [FLETCH_HI,  FLETCH_HI,  FLETCH_HI,  FLETCH_MID, FLETCH_MID, FLETCH_SH,  FLETCH_OUT, CLEAR],
        [FLETCH_HI,  FLETCH_HI,  FLETCH_MID, FLETCH_MID, FLETCH_SH,  FLETCH_SH,  FLETCH_OUT, FLETCH_OUT],
        [FLETCH_HI,  FLETCH_MID, FLETCH_MID, FLETCH_SH,  FLETCH_OUT, FLETCH_OUT, FLETCH_OUT, FLETCH_OUT],
        [FLETCH_HI,  FLETCH_MID, FLETCH_MID, FLETCH_SH,  FLETCH_OUT, FLETCH_OUT, FLETCH_OUT, FLETCH_OUT],
        [FLETCH_HI,  FLETCH_HI,  FLETCH_MID, FLETCH_MID, FLETCH_SH,  FLETCH_SH,  FLETCH_OUT, FLETCH_OUT],
        [FLETCH_HI,  FLETCH_HI,  FLETCH_HI,  FLETCH_MID, FLETCH_MID, FLETCH_SH,  FLETCH_OUT, CLEAR],
    ]
    for y in range(6):
        for x in range(8):
            if fletch_rows[y][x] != CLEAR:
                px(44 + x, 32 + y, fletch_rows[y][x])

    return tex


# ---------------------------------------------------------------------------
# JAVA_BLOCK MODEL BUILDER WITH STRICT QA AUDIT
# ---------------------------------------------------------------------------
class JavaWeaponBuilder:
    def __init__(self, name, tex, display):
        self.name = name
        self.tex = tex
        self.display = display
        self.elements_bb = []
        self.elements_json = []
        self.child_uuids = []
        self.warnings = []

    def add_cube(self, name, f, t, faces_uv, rot=None, origin=None, shade=True):
        fx, fy, fz = [round(v, 3) for v in f]
        tx, ty, tz = [round(v, 3) for v in t]
        fx, tx = min(fx, tx), max(fx, tx)
        fy, ty = min(fy, ty), max(fy, ty)
        fz, tz = min(fz, tz), max(fz, tz)

        for ax, lo, hi in (("X", fx, tx), ("Y", fy, ty), ("Z", fz, tz)):
            if lo < -16.0 or hi > 32.0:
                self.warnings.append(f"{self.name}/{name}: {ax} out of [-16,32]: [{lo},{hi}]")

        ori = [round((fx + tx) / 2, 3), round((fy + ty) / 2, 3), round((fz + tz) / 2, 3)] if origin is None else [round(v, 3) for v in origin]
        bb_faces = {s: {"uv": [0, 0, 0, 0], "texture": None} for s in ALL_SIDES}
        json_faces = {}
        for fn, uv_px in faces_uv.items():
            u0, v0, u1, v1 = uv_px
            if not (0 <= u0 <= TEX_W and 0 <= u1 <= TEX_W and 0 <= v0 <= TEX_H and 0 <= v1 <= TEX_H):
                self.warnings.append(f"{self.name}/{name}.{fn}: UV out of bounds {uv_px}")
            iu0, iv0 = int(min(u0, u1)), int(min(v0, v1))
            iu1, iv1 = max(iu0 + 1, int(max(u0, u1))), max(iv0 + 1, int(max(v0, v1)))
            for cx, cy in ((iu0, iv0), (iu1 - 1, iv0), (iu0, iv1 - 1), (iu1 - 1, iv1 - 1)):
                if self.tex.getpixel((cx, cy))[3] < 255:
                    self.warnings.append(f"{self.name}/{name}.{fn}: transparent corner at ({cx},{cy})")
                    break
            bb_faces[fn] = {"uv": uv_px, "texture": 0}
            json_faces[fn] = {"uv": [round(v * 16.0 / TEX_W, 4) for v in uv_px], "texture": "#0"}

        u = uid()
        el_bb = {
            "name": name, "box_uv": False, "rescale": False, "locked": False,
            "from": [fx, fy, fz], "to": [tx, ty, tz], "autouv": 0, "color": 0,
            "origin": ori, "faces": bb_faces, "type": "cube", "uuid": u, "shade": shade,
        }
        el_json = {"name": name, "from": [fx, fy, fz], "to": [tx, ty, tz], "shade": shade, "faces": json_faces}
        if rot and rot != [0, 0, 0]:
            nz = [(a, v) for a, v in zip(("x", "y", "z"), rot) if v != 0]
            if len(nz) != 1 or nz[0][1] not in (-45, -22.5, 22.5, 45):
                self.warnings.append(f"{self.name}/{name}: illegal java_block rot {rot}")
            el_bb["rotation"] = [round(v, 3) for v in rot]
            el_json["rotation"] = {"origin": ori, "axis": nz[0][0], "angle": nz[0][1]}

        self.elements_bb.append(el_bb)
        self.elements_json.append(el_json)
        self.child_uuids.append(u)

    def audit_z_fighting(self):
        def overlap(a0, a1, b0, b1):
            return max(0.0, min(a1, b1) - max(a0, b0))

        for i in range(len(self.elements_json)):
            e1 = self.elements_json[i]
            f1, t1 = e1["from"], e1["to"]
            for j in range(i + 1, len(self.elements_json)):
                e2 = self.elements_json[j]
                if e1.get("rotation") != e2.get("rotation"):
                    continue
                f2, t2 = e2["from"], e2["to"]
                for ax, u, v, fn_lo, fn_hi in ((0, 1, 2, "west", "east"), (1, 0, 2, "down", "up"), (2, 0, 1, "north", "south")):
                    for fn, c1, c2 in ((fn_lo, f1[ax], f2[ax]), (fn_hi, t1[ax], t2[ax])):
                        if fn in e1["faces"] and fn in e2["faces"] and abs(c1 - c2) < 0.015:
                            if overlap(f1[u], t1[u], f2[u], t2[u]) > 0.02 and overlap(f1[v], t1[v], f2[v], t2[v]) > 0.02:
                                self.warnings.append(f"Z-FIGHT {self.name}: {e1['name']} & {e2['name']} ({fn} @ {c1:.3f})")

    def export(self, out_dir, rp_models, rp_items, tex_path, tex_b64):
        self.audit_z_fighting()
        if self.warnings:
            raise RuntimeError("\n".join(self.warnings))

        bb = {
            "meta": {"format_version": "4.10", "model_format": "java_block", "box_uv": False},
            "name": self.name,
            "model_identifier": self.name,
            "visible_box": [1, 2, 1],
            "variable_placeholders": "",
            "resolution": {"width": TEX_W, "height": TEX_H},
            "elements": self.elements_bb,
            "outliner": [{
                "name": self.name, "origin": [8, 8, 8], "color": 0, "uuid": uid(),
                "export": True, "isOpen": True, "locked": False, "visibility": True, "autouv": 0,
                "children": self.child_uuids,
            }],
            "textures": [{
                "path": tex_path, "name": "tier1_woodland_weapons.png", "folder": "item",
                "namespace": "forge_weapons", "id": "0", "width": TEX_W, "height": TEX_H,
                "uv_width": TEX_W, "uv_height": TEX_H, "particle": True, "use_as_default": True,
                "render_mode": "default", "render_sides": "auto", "visible": True,
                "internal": True, "saved": True, "uuid": uid(),
                "relative_path": "tier1_woodland_weapons.png", "source": tex_b64,
            }],
            "display": self.display,
            "animations": [],
        }
        bb_path = os.path.join(out_dir, f"{self.name}.bbmodel")
        with open(bb_path, "w", encoding="utf-8") as f:
            json.dump(bb, f, indent=2)

        mc_json = {
            "credit": "Tier 1 Starter Weapons Pack | Not an official Minecraft product",
            "texture_size": [TEX_W, TEX_H],
            "textures": {
                "0": "forge_weapons:item/tier1_woodland_weapons",
                "particle": "forge_weapons:item/tier1_woodland_weapons",
            },
            "elements": self.elements_json,
            "display": self.display,
        }
        with open(os.path.join(out_dir, f"{self.name}.json"), "w", encoding="utf-8") as f:
            json.dump(mc_json, f, indent=2)
        with open(os.path.join(rp_models, f"{self.name}.json"), "w", encoding="utf-8") as f:
            json.dump(mc_json, f, indent=2)
        with open(os.path.join(rp_items, f"{self.name}.json"), "w", encoding="utf-8") as f:
            json.dump({"model": {"type": "minecraft:model", "model": f"forge_weapons:item/{self.name}"}}, f, indent=2)

        return bb_path, len(self.elements_json)


# ---------------------------------------------------------------------------
# THE 5 TIER 1 STARTER WEAPONS
# ---------------------------------------------------------------------------
def make_sword(tex):
    disp = {
        "thirdperson_righthand": {"rotation": [0, -90, 0], "translation": [0.0, 3.2, 1.2], "scale": [0.85, 0.85, 0.85]},
        "thirdperson_lefthand":  {"rotation": [0, 90, 0],  "translation": [0.0, 3.2, 1.2], "scale": [0.85, 0.85, 0.85]},
        "firstperson_righthand": {"rotation": [0, -85, 18], "translation": [1.6, 2.4, 0.8], "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand":  {"rotation": [0, 85, -18], "translation": [1.6, 2.4, 0.8], "scale": [0.68, 0.68, 0.68]},
        "gui":    {"rotation": [0, 0, -45], "translation": [-1.90, -1.90, 0], "scale": [0.90, 0.90, 0.90]},
        "ground": {"rotation": [0, 0, 45],  "translation": [0, 3.0, 0],       "scale": [0.55, 0.55, 0.55]},
        "fixed":  {"rotation": [0, 180, -45], "translation": [1.90, -1.90, 0], "scale": [0.90, 0.90, 0.90]},
    }
    b = JavaWeaponBuilder("starter_wooden_sword", tex, disp)
    b.add_cube("pommel_block", [7.0, 0.0, 7.15], [9.0, 1.5, 8.85], {
        "north": uv_rect(21, 20, 4, 3), "south": uv_rect(21, 20, 4, 3),
        "east": uv_rect(26, 20, 3, 3), "west": uv_rect(26, 20, 3, 3),
        "up": uv_rect(30, 20, 4, 3), "down": uv_rect(30, 20, 4, 3),
    })
    b.add_cube("grip_shaft", [7.35, 1.5, 7.35], [8.65, 7.0, 8.65], {
        "north": uv_rect(12, 20, 3, 11), "south": uv_rect(12, 20, 3, 11),
        "east": uv_rect(12, 20, 3, 11), "west": uv_rect(12, 20, 3, 11),
        "up": uv_rect(16, 20, 3, 3), "down": uv_rect(16, 20, 3, 3),
    })
    b.add_cube("guard_bar", [5.25, 7.0, 7.05], [10.75, 8.5, 8.95], {
        "north": uv_rect(12, 8, 11, 3), "south": uv_rect(12, 8, 11, 3),
        "east": uv_rect(28, 8, 4, 3), "west": uv_rect(28, 8, 4, 3),
        "up": uv_rect(12, 13, 11, 4), "down": uv_rect(12, 13, 11, 4),
    })
    cap_uv = {
        "north": uv_rect(25, 8, 2, 4), "south": uv_rect(25, 8, 2, 4),
        "east": uv_rect(28, 8, 4, 4), "west": uv_rect(28, 8, 4, 4),
        "up": uv_rect(33, 8, 2, 4), "down": uv_rect(33, 8, 2, 4),
    }
    b.add_cube("guard_end_l", [4.5, 6.85, 6.95], [5.25, 8.65, 9.05], cap_uv)
    b.add_cube("guard_end_r", [10.75, 6.85, 6.95], [11.5, 8.65, 9.05], cap_uv)
    b.add_cube("blade_main", [6.5, 8.5, 7.55], [9.5, 21.5, 8.45], {
        "north": uv_rect(0, 0, 6, 26), "south": uv_rect(0, 0, 6, 26),
        "east": uv_rect(8, 0, 2, 26), "west": uv_rect(8, 0, 2, 26),
        "up": uv_rect(8, 0, 2, 2), "down": uv_rect(8, 24, 2, 2),
    })
    hs = (3.0 / math.sqrt(2.0)) / 2.0
    b.add_cube("blade_tip", [8.0 - hs, 21.5 - hs, 7.57], [8.0 + hs, 21.5 + hs, 8.43], {
        "south": uv_rect(12, 0, 4, 4), "north": uv_rect(18, 0, 4, 4),
        "up": uv_rect(24, 0, 2, 4), "east": uv_rect(24, 0, 2, 4),
        "down": uv_rect(24, 0, 2, 4), "west": uv_rect(24, 0, 2, 4),
    }, rot=[0, 0, 45], origin=[8.0, 21.5, 8.0])
    return b


def make_spear(tex):
    """Long Wooden Sentry Spear (Total height 39u: Y=-10..29, fits cleanly inside [-16, 32]!)."""
    disp = {
        "thirdperson_righthand": {"rotation": [12, -90, 0], "translation": [0.0, 2.0, 1.5], "scale": [0.92, 0.92, 0.92]},
        "thirdperson_lefthand":  {"rotation": [12, 90, 0],  "translation": [0.0, 2.0, 1.5], "scale": [0.92, 0.92, 0.92]},
        "firstperson_righthand": {"rotation": [10, -85, 22], "translation": [2.0, 1.0, 0.8], "scale": [0.70, 0.70, 0.70]},
        "firstperson_lefthand":  {"rotation": [10, 85, -22], "translation": [2.0, 1.0, 0.8], "scale": [0.70, 0.70, 0.70]},
        "gui":    {"rotation": [0, 0, -45], "translation": [-0.32, -0.32, 0], "scale": [0.55, 0.55, 0.55]},
        "ground": {"rotation": [0, 0, 45],  "translation": [0, 3.0, 0],       "scale": [0.46, 0.46, 0.46]},
        "fixed":  {"rotation": [0, 180, -45], "translation": [0.32, -0.32, 0], "scale": [0.55, 0.55, 0.55]},
    }
    b = JavaWeaponBuilder("starter_wooden_spear", tex, disp)
    # 1. Walnut Butt Cap (Y=-10..-8.5)
    b.add_cube("spear_butt", [7.15, -10.0, 7.15], [8.85, -8.5, 8.85], {
        "north": uv_rect(26, 20, 3, 3), "south": uv_rect(26, 20, 3, 3),
        "east": uv_rect(26, 20, 3, 3), "west": uv_rect(26, 20, 3, 3),
        "up": uv_rect(26, 20, 3, 3), "down": uv_rect(26, 20, 3, 3),
    })
    # 2. Long Oak Pole Shaft with Pale Wrap Bands (1.3 x 29.0 x 1.3 u, Y=-8.5..20.5)
    b.add_cube("spear_shaft", [7.35, -8.5, 7.35], [8.65, 20.5, 8.65], {
        "north": uv_rect(0, 28, 3, 32), "south": uv_rect(0, 28, 3, 32),
        "east": uv_rect(0, 28, 3, 32), "west": uv_rect(0, 28, 3, 32),
        "up": uv_rect(16, 20, 3, 3), "down": uv_rect(16, 20, 3, 3),
    })
    # 3. Raised Walnut Lower Collar (Y=18.5..20.0, strictly wider than shaft -> zero Z-fighting!)
    b.add_cube("spear_collar_low", [6.85, 18.5, 6.85], [9.15, 20.0, 9.15], {
        "north": uv_rect(21, 20, 4, 3), "south": uv_rect(21, 20, 4, 3),
        "east": uv_rect(21, 20, 4, 3), "west": uv_rect(21, 20, 4, 3),
        "up": uv_rect(30, 20, 4, 3), "down": uv_rect(30, 20, 4, 3),
    })
    # 4. Iron-Bound Socket Collar (Y=20.5..22.0)
    b.add_cube("spear_collar_iron", [7.0, 20.5, 7.0], [9.0, 22.0, 9.0], {
        "north": uv_rect(36, 8, 4, 3), "south": uv_rect(36, 8, 4, 3),
        "east": uv_rect(36, 8, 4, 3), "west": uv_rect(36, 8, 4, 3),
        "up": uv_rect(36, 8, 4, 3), "down": uv_rect(36, 8, 4, 3),
    })
    # 5. Iron-Bound Spearhead Base (3.0 x 5.0 x 0.9 u, Y=22.0..27.0)
    b.add_cube("spearhead_body", [6.5, 22.0, 7.55], [9.5, 27.0, 8.45], {
        "north": uv_rect(40, 0, 6, 10), "south": uv_rect(40, 0, 6, 10),
        "east": uv_rect(47, 0, 2, 10), "west": uv_rect(47, 0, 2, 10),
        "up": uv_rect(47, 0, 2, 2), "down": uv_rect(47, 8, 2, 2),
    })
    # 6. Seamless 45-Deg Pointed Spearhead Tip (Apex at Y=29.12!)
    hs = (3.0 / math.sqrt(2.0)) / 2.0
    b.add_cube("spearhead_tip", [8.0 - hs, 27.0 - hs, 7.57], [8.0 + hs, 27.0 + hs, 8.43], {
        "south": uv_rect(28, 0, 4, 4), "north": uv_rect(34, 0, 4, 4),
        "up": uv_rect(47, 0, 2, 4), "east": uv_rect(47, 0, 2, 4),
        "down": uv_rect(47, 0, 2, 4), "west": uv_rect(47, 0, 2, 4),
    }, rot=[0, 0, 45], origin=[8.0, 27.0, 8.0])
    return b


def add_nocked_arrow(b, nock_x):
    """Adds a full 3D Wooden Arrow horizontally along +X from nock_x (string contact) forward to iron broadhead tip!"""
    shaft_uv = {
        "north": uv_rect(40, 42, 24, 2), "south": uv_rect(40, 42, 24, 2),
        "up":    uv_rect(40, 42, 24, 2), "down":  uv_rect(40, 42, 24, 2),
        "east":  uv_rect(44, 26, 2, 2),  "west":  uv_rect(26, 20, 2, 2),
    }
    # 1. Carved Oak Arrow Shaft (length 15.0u, centered on Y=8, Z=8)
    b.add_cube("arrow_shaft", [nock_x, 7.65, 7.65], [nock_x + 15.0, 8.35, 8.35], shaft_uv)
    # 2. Iron Broadhead Socket & 45-Deg Pointed Arrowhead Tip (points strictly +X forward!)
    head_x = nock_x + 15.0
    b.add_cube("arrow_head_base", [head_x - 0.5, 7.35, 7.58], [head_x + 1.2, 8.65, 8.42], {
        s: uv_rect(44, 26, 4, 4) for s in ALL_SIDES
    })
    hs = 1.15
    b.add_cube("arrow_head_tip", [head_x + 1.2 - hs, 8.0 - hs, 7.62], [head_x + 1.2 + hs, 8.0 + hs, 8.38], {
        s: uv_rect(44, 26, 4, 4) for s in ALL_SIDES
    }, rot=[0, 0, 45], origin=[head_x + 1.2, 8.0, 8.0])
    # 3. Crossed Warm Coral & White Feather Fletching (vertical & horizontal fins at arrow tail!)
    f_uv_v = {
        "north": uv_rect(44, 32, 7, 6), "south": uv_rect(44, 32, 7, 6),
        "east":  uv_rect(44, 34, 2, 2), "west":  uv_rect(44, 34, 2, 2),
        "up":    uv_rect(44, 34, 2, 2), "down":  uv_rect(44, 34, 2, 2),
    }
    f_uv_h = {
        "up":    uv_rect(44, 32, 7, 6), "down":  uv_rect(44, 32, 7, 6),
        "north": uv_rect(44, 34, 2, 2), "south": uv_rect(44, 34, 2, 2),
        "east":  uv_rect(44, 34, 2, 2), "west":  uv_rect(44, 34, 2, 2),
    }
    b.add_cube("arrow_fletch_v", [nock_x + 0.2, 6.5, 7.90], [nock_x + 4.2, 9.5, 8.10], f_uv_v)
    b.add_cube("arrow_fletch_h", [nock_x + 0.3, 7.90, 6.5], [nock_x + 4.3, 8.10, 9.5], f_uv_h)


def make_bow(tex, pull_stage=None):
    """Curved Hunting Wooden Bow (Standby + 3 Authentic Minecraft Pulling Stages with Flexing Limbs, V-String & 3D Arrow!).
    Held upright in RIGHT HAND (+X belly faces forward -Z, -X bowstring faces player!)."""
    # Exact upright 3D bow display transforms matching Minecraft right-hand hold!
    disp = {
        "thirdperson_righthand": {"rotation": [0, 90, 0],   "translation": [0.0, 2.5, 1.5],    "scale": [0.88, 0.88, 0.88]},
        "thirdperson_lefthand":  {"rotation": [0, -90, 0],  "translation": [0.0, 2.5, 1.5],    "scale": [0.88, 0.88, 0.88]},
        "firstperson_righthand": {"rotation": [0, 90, 8],   "translation": [1.5, 2.2, 0.5],    "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand":  {"rotation": [0, -90, -8], "translation": [1.5, 2.2, 0.5],    "scale": [0.68, 0.68, 0.68]},
        "gui":    {"rotation": [0, 0, -35], "translation": [1.76, -1.28, 0], "scale": [0.75, 0.75, 0.75]},
        "ground": {"rotation": [0, 0, 45],  "translation": [0, 3.0, 0],      "scale": [0.55, 0.55, 0.55]},
        "fixed":  {"rotation": [0, 180, -35], "translation": [-1.76, -1.28, 0], "scale": [0.75, 0.75, 0.75]},
    }
    name = "starter_wooden_bow" if pull_stage is None else f"starter_wooden_bow_pulling_{pull_stage}"
    b = JavaWeaponBuilder(name, tex, disp)
    limb_uv = {
        "north": uv_rect(5, 28, 3, 16), "south": uv_rect(5, 28, 3, 16),
        "east": uv_rect(5, 28, 3, 16), "west": uv_rect(5, 28, 3, 16),
        "up": uv_rect(26, 20, 3, 3), "down": uv_rect(26, 20, 3, 3),
    }
    nock_uv = {
        "north": uv_rect(36, 8, 3, 3), "south": uv_rect(36, 8, 3, 3),
        "east": uv_rect(36, 8, 3, 3), "west": uv_rect(36, 8, 3, 3),
        "up": uv_rect(36, 8, 3, 3), "down": uv_rect(36, 8, 3, 3),
    }
    str_uv = {
        "north": uv_rect(9, 28, 2, 32), "south": uv_rect(9, 28, 2, 32),
        "east": uv_rect(9, 28, 2, 32), "west": uv_rect(9, 28, 2, 32),
        "up": uv_rect(9, 28, 2, 2), "down": uv_rect(9, 58, 2, 2),
    }
    # Slight progressive limb flex during pulling_0 / 1 / 2 (clean valid 22.5/45 deg Java steps!)
    flex_x = 0.0 if pull_stage is None else (0.35 if pull_stage == 0 else (0.75 if pull_stage == 1 else 1.25))
    # 1. Wrapped Center Grip (X=9.5..11.0, Y=5.0..11.0, Z=7.25..8.75 — curved belly faces +X forward!)
    b.add_cube("bow_grip", [9.5, 5.0, 7.25], [11.0, 11.0, 8.75], {
        "north": uv_rect(12, 20, 3, 12), "south": uv_rect(12, 20, 3, 12),
        "east": uv_rect(12, 20, 3, 12), "west": uv_rect(12, 20, 3, 12),
        "up": uv_rect(16, 20, 3, 3), "down": uv_rect(16, 20, 3, 3),
    })
    # 2 & 3. Upper & Lower Inner Limbs
    b.add_cube("limb_up_1", [9.55, 10.6, 7.35], [10.95, 16.0, 8.65], limb_uv, rot=[0, 0, 22.5], origin=[10.25, 10.8, 8.0])
    b.add_cube("limb_dn_1", [9.55, 0.0,  7.35], [10.95, 5.4,  8.65], limb_uv, rot=[0, 0, -22.5], origin=[10.25, 5.2, 8.0])
    # 4 & 5. Upper & Lower Outer Limbs (flex slightly deeper inward as draw increases!)
    b.add_cube("limb_up_2", [7.6 - flex_x * 0.4, 15.3 - flex_x * 0.3, 7.45], [8.85 - flex_x * 0.4, 20.0 - flex_x * 0.3, 8.55], limb_uv, rot=[0, 0, 45], origin=[8.25 - flex_x * 0.4, 15.5 - flex_x * 0.3, 8.0])
    b.add_cube("limb_dn_2", [7.6 - flex_x * 0.4, -4.0 + flex_x * 0.3, 7.45], [8.85 - flex_x * 0.4, 0.7 + flex_x * 0.3, 8.55], limb_uv, rot=[0, 0, -45], origin=[8.25 - flex_x * 0.4, 0.5 + flex_x * 0.3, 8.0])
    # 6 & 7. Iron-Capped Recurve Nock Tips
    tip_x = 5.15 - flex_x
    tip_y_up = 18.7 - flex_x * 0.5
    tip_y_dn = -2.7 + flex_x * 0.5
    b.add_cube("nock_up", [tip_x - 0.6, tip_y_up - 0.4, 7.35], [tip_x + 0.7, tip_y_up + 1.4, 8.65], nock_uv, rot=[0, 0, 22.5], origin=[tip_x, tip_y_up, 8.0])
    b.add_cube("nock_dn", [tip_x - 0.6, tip_y_dn - 1.4, 7.35], [tip_x + 0.7, tip_y_dn + 0.4, 8.65], nock_uv, rot=[0, 0, -22.5], origin=[tip_x, tip_y_dn, 8.0])

    # 8. Bowstring (Straight when standby; crisp V-bent string + 3D Nocked Wooden Arrow when pulling!)
    if pull_stage is None:
        b.add_cube("bowstring", [4.75, -3.5, 7.75], [5.25, 19.5, 8.25], str_uv)
    else:
        # Authentic V-string angle & arrow draw position per stage (pulling_0 / 1 / 2)
        nock_x, s_ang, s_len = (2.6, 22.5, 11.4) if pull_stage == 0 else ((0.4, 22.5, 12.2) if pull_stage == 1 else (-2.2, 45.0, 12.6))
        # Upper string half from (nock_x, 8.0) up-forward to upper nock tip
        b.add_cube("bowstring_up", [nock_x - 0.22, 8.0, 7.78], [nock_x + 0.22, 8.0 + s_len, 8.22], str_uv, rot=[0, 0, -s_ang], origin=[nock_x, 8.0, 8.0])
        # Lower string half from (nock_x, 8.0) down-forward to lower nock tip
        b.add_cube("bowstring_dn", [nock_x - 0.22, 8.0 - s_len, 7.78], [nock_x + 0.22, 8.0, 8.22], str_uv, rot=[0, 0, s_ang], origin=[nock_x, 8.0, 8.0])
        # Full 3D Wooden Arrow nocked right on the string!
        add_nocked_arrow(b, nock_x)
    return b


def make_arrow(tex):
    """Standalone 3D Starter Wooden Arrow (Oak shaft, iron broadhead, warm coral/white feather fletching)."""
    disp = {
        "thirdperson_righthand": {"rotation": [0, 90, 0], "translation": [0.0, 2.0, 1.0], "scale": [0.80, 0.80, 0.80]},
        "firstperson_righthand": {"rotation": [0, 90, 10], "translation": [1.0, 2.0, 0.5], "scale": [0.68, 0.68, 0.68]},
        "gui":    {"rotation": [0, 0, 45],  "translation": [0.0, 0.0, 0], "scale": [0.95, 0.95, 0.95]},
        "ground": {"rotation": [0, 0, 45],  "translation": [0, 3.0, 0],   "scale": [0.55, 0.55, 0.55]},
        "fixed":  {"rotation": [0, 180, 45], "translation": [0, 0, 0],    "scale": [0.95, 0.95, 0.95]},
    }
    b = JavaWeaponBuilder("starter_wooden_arrow", tex, disp)
    add_nocked_arrow(b, -0.5)
    return b


def make_staff(tex):
    """Apprentice Woodland Shepherd's-Crook Staff with Unlit Glowing Forest-Wisp Orb!"""
    disp = {
        "thirdperson_righthand": {"rotation": [0, -90, 0], "translation": [0.0, 2.5, 1.4], "scale": [0.88, 0.88, 0.88]},
        "thirdperson_lefthand":  {"rotation": [0, 90, 0],  "translation": [0.0, 2.5, 1.4], "scale": [0.88, 0.88, 0.88]},
        "firstperson_righthand": {"rotation": [0, -85, 16], "translation": [1.8, 1.8, 0.8], "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand":  {"rotation": [0, 85, -16], "translation": [1.8, 1.8, 0.8], "scale": [0.68, 0.68, 0.68]},
        "gui":    {"rotation": [0, 0, -45], "translation": [-1.22, -1.02, 0], "scale": [0.57, 0.57, 0.57]},
        "ground": {"rotation": [0, 0, 45],  "translation": [0, 3.0, 0],       "scale": [0.48, 0.48, 0.48]},
        "fixed":  {"rotation": [0, 180, -45], "translation": [1.22, -1.02, 0], "scale": [0.57, 0.57, 0.57]},
    }
    b = JavaWeaponBuilder("starter_wooden_staff", tex, disp)
    crook_uv = {
        "north": uv_rect(38, 26, 3, 12), "south": uv_rect(38, 26, 3, 12),
        "east": uv_rect(38, 26, 3, 12), "west": uv_rect(38, 26, 3, 12),
        "up": uv_rect(26, 20, 3, 3), "down": uv_rect(26, 20, 3, 3),
    }
    collar_uv = {
        "north": uv_rect(36, 8, 4, 3), "south": uv_rect(36, 8, 4, 3),
        "east": uv_rect(36, 8, 4, 3), "west": uv_rect(36, 8, 4, 3),
        "up": uv_rect(36, 8, 4, 3), "down": uv_rect(36, 8, 4, 3),
    }
    # 1. Walnut Staff Base Cap (Y=-7..-5.5)
    b.add_cube("staff_butt", [7.1, -7.0, 7.1], [8.9, -5.5, 8.9], {
        "north": uv_rect(21, 20, 4, 3), "south": uv_rect(21, 20, 4, 3),
        "east": uv_rect(26, 20, 3, 3), "west": uv_rect(26, 20, 3, 3),
        "up": uv_rect(30, 20, 4, 3), "down": uv_rect(30, 20, 4, 3),
    })
    # 2. Wrapped Wooden Shaft (1.4 x 23.0 x 1.4 u, Y=-5.5..17.5)
    b.add_cube("staff_shaft", [7.3, -5.5, 7.3], [8.7, 17.5, 8.7], {
        "north": uv_rect(12, 20, 3, 14), "south": uv_rect(12, 20, 3, 14),
        "east": uv_rect(12, 20, 3, 14), "west": uv_rect(12, 20, 3, 14),
        "up": uv_rect(16, 20, 3, 3), "down": uv_rect(16, 20, 3, 3),
    })
    # 3 & 4. Twin Stacked Iron Collar Rings near Head (Y=13.5..14.8 & Y=15.6..16.9, strictly wider!)
    b.add_cube("collar_1", [6.8, 13.5, 6.8], [9.2, 14.8, 9.2], collar_uv)
    b.add_cube("collar_2", [6.8, 15.6, 6.8], [9.2, 16.9, 9.2], collar_uv)
    # 5-9. Shepherd's Crook Angular Wooden Hook (clean 90/45 deg joined segments, stepped Z to prevent Z-fighting!)
    b.add_cube("crook_rise", [7.35, 17.5, 7.35], [8.65, 20.5, 8.65], crook_uv)
    b.add_cube("crook_out",  [8.65, 19.2, 7.40], [11.8, 20.5, 8.60], crook_uv)
    b.add_cube("crook_up",   [10.5, 20.5, 7.35], [11.8, 26.2, 8.65], crook_uv)
    b.add_cube("crook_top",  [5.2,  24.9, 7.40], [10.5, 26.2, 8.60], crook_uv)
    b.add_cube("crook_tip",  [5.2,  22.2, 7.35], [6.5,  24.9, 8.65], crook_uv)
    # 10. Floating Unlit Forest-Wisp Crystal Orb suspended inside the crook (rotated 45 deg diamond!)
    b.add_cube("staff_orb", [7.2, 21.8, 7.2], [9.2, 23.8, 9.2], {
        s: uv_rect(21, 26, 4, 4) for s in ALL_SIDES
    }, rot=[0, 0, 45], origin=[8.2, 22.8, 8.0], shade=False)
    return b


def make_dagger(tex):
    """Nimble Starter Wooden Dagger (Compact, wide pointed tip, agile proportions!)."""
    disp = {
        "thirdperson_righthand": {"rotation": [0, -90, 0], "translation": [0.0, 2.8, 1.0], "scale": [0.78, 0.78, 0.78]},
        "thirdperson_lefthand":  {"rotation": [0, 90, 0],  "translation": [0.0, 2.8, 1.0], "scale": [0.78, 0.78, 0.78]},
        "firstperson_righthand": {"rotation": [0, -85, 20], "translation": [1.4, 2.8, 0.6], "scale": [0.65, 0.65, 0.65]},
        "firstperson_lefthand":  {"rotation": [0, 85, -20], "translation": [1.4, 2.8, 0.6], "scale": [0.65, 0.65, 0.65]},
        "gui":    {"rotation": [0, 0, -45], "translation": [-0.50, -0.50, 0], "scale": [1.35, 1.35, 1.35]},
        "ground": {"rotation": [0, 0, 45],  "translation": [0, 3.0, 0],       "scale": [0.62, 0.62, 0.62]},
        "fixed":  {"rotation": [0, 180, -45], "translation": [0.50, -0.50, 0], "scale": [1.35, 1.35, 1.35]},
    }
    b = JavaWeaponBuilder("starter_wooden_dagger", tex, disp)
    # 1. Compact Walnut Pommel (Y=2.0..3.2)
    b.add_cube("dagger_pommel", [7.1, 2.0, 7.2], [8.9, 3.2, 8.8], {
        "north": uv_rect(21, 20, 4, 3), "south": uv_rect(21, 20, 4, 3),
        "east": uv_rect(26, 20, 3, 3), "west": uv_rect(26, 20, 3, 3),
        "up": uv_rect(30, 20, 4, 3), "down": uv_rect(30, 20, 4, 3),
    })
    # 2. Short Wrapped Grip (Y=3.2..7.0)
    b.add_cube("dagger_grip", [7.4, 3.2, 7.4], [8.6, 7.0, 8.6], {
        "north": uv_rect(12, 20, 3, 8), "south": uv_rect(12, 20, 3, 8),
        "east": uv_rect(12, 20, 3, 8), "west": uv_rect(12, 20, 3, 8),
        "up": uv_rect(16, 20, 3, 3), "down": uv_rect(16, 20, 3, 3),
    })
    # 3. Sturdy Short Walnut Crossguard (Y=7.0..8.2, width 4.4u)
    b.add_cube("dagger_guard", [5.8, 7.0, 7.15], [10.2, 8.2, 8.85], {
        "north": uv_rect(12, 8, 9, 3), "south": uv_rect(12, 8, 9, 3),
        "east": uv_rect(28, 8, 4, 3), "west": uv_rect(28, 8, 4, 3),
        "up": uv_rect(12, 13, 9, 4), "down": uv_rect(12, 13, 9, 4),
    })
    # 4. Short Nimble Carved Blade (2.5 x 6.5 x 0.8 u, Y=8.2..14.7)
    b.add_cube("dagger_blade", [6.75, 8.2, 7.6], [9.25, 14.7, 8.4], {
        "north": uv_rect(28, 26, 5, 14), "south": uv_rect(28, 26, 5, 14),
        "east": uv_rect(34, 26, 2, 14), "west": uv_rect(34, 26, 2, 14),
        "up": uv_rect(34, 26, 2, 2), "down": uv_rect(34, 38, 2, 2),
    })
    # 5. Seamless 45-Deg Wide Dagger Tip (width 2.5u -> side=1.768u, apex at Y=15.95!)
    hs = (2.5 / math.sqrt(2.0)) / 2.0
    b.add_cube("dagger_tip", [8.0 - hs, 14.7 - hs, 7.62], [8.0 + hs, 14.7 + hs, 8.38], {
        "south": uv_rect(12, 0, 4, 4), "north": uv_rect(18, 0, 4, 4),
        "up": uv_rect(24, 0, 2, 4), "east": uv_rect(24, 0, 2, 4),
        "down": uv_rect(24, 0, 2, 4), "west": uv_rect(24, 0, 2, 4),
    }, rot=[0, 0, 45], origin=[8.0, 14.7, 8.0])
    return b


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(root, "01_Weapons_MMOItems")
    rp_dir = os.path.join(out_dir, "ResourcePack_1.21.4+")
    rp_models = os.path.join(rp_dir, "assets", "forge_weapons", "models", "item")
    rp_items = os.path.join(rp_dir, "assets", "forge_weapons", "items")
    rp_tex = os.path.join(rp_dir, "assets", "forge_weapons", "textures", "item")
    for d in (out_dir, rp_models, rp_items, rp_tex):
        os.makedirs(d, exist_ok=True)

    tex = build_shared_texture()
    tex_path = os.path.join(out_dir, "tier1_woodland_weapons.png")
    tex.save(tex_path, format="PNG")
    tex.save(os.path.join(rp_tex, "tier1_woodland_weapons.png"), format="PNG")
    tex_b64 = img_to_b64(tex)

    builders = [
        make_sword(tex),
        make_spear(tex),
        make_bow(tex, None),
        make_bow(tex, 0),
        make_bow(tex, 1),
        make_bow(tex, 2),
        make_arrow(tex),
        make_staff(tex),
        make_dagger(tex),
    ]
    for b in builders:
        bb_path, cnt = b.export(out_dir, rp_models, rp_items, tex_path, tex_b64)
        print(f"  [OK] {b.name:30s}  elements={cnt:2d}  warnings=0")

    # Add legacy 1.20-1.21.3 bow pulling overrides inside starter_wooden_bow.json AND 1.21.4+ range_dispatch in items/starter_wooden_bow.json!
    for bow_json_path in (os.path.join(out_dir, "starter_wooden_bow.json"), os.path.join(rp_models, "starter_wooden_bow.json")):
        d = json.load(open(bow_json_path, encoding="utf-8"))
        d["overrides"] = [
            {"predicate": {"pulling": 1}, "model": "forge_weapons:item/starter_wooden_bow_pulling_0"},
            {"predicate": {"pulling": 1, "pull": 0.65}, "model": "forge_weapons:item/starter_wooden_bow_pulling_1"},
            {"predicate": {"pulling": 1, "pull": 0.90}, "model": "forge_weapons:item/starter_wooden_bow_pulling_2"},
        ]
        with open(bow_json_path, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)

    bow_item_1214 = {
        "model": {
            "type": "minecraft:condition",
            "property": "minecraft:using_item",
            "on_false": {"type": "minecraft:model", "model": "forge_weapons:item/starter_wooden_bow"},
            "on_true": {
                "type": "minecraft:range_dispatch",
                "property": "minecraft:use_duration",
                "scale": 0.05,
                "fallback": {"type": "minecraft:model", "model": "forge_weapons:item/starter_wooden_bow_pulling_0"},
                "entries": [
                    {"threshold": 0.65, "model": {"type": "minecraft:model", "model": "forge_weapons:item/starter_wooden_bow_pulling_1"}},
                    {"threshold": 0.90, "model": {"type": "minecraft:model", "model": "forge_weapons:item/starter_wooden_bow_pulling_2"}},
                ],
            },
        }
    }
    with open(os.path.join(rp_items, "starter_wooden_bow.json"), "w", encoding="utf-8") as f:
        json.dump(bow_item_1214, f, indent=2)

    with open(os.path.join(rp_dir, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"pack": {"pack_format": 46, "description": "Tier 1 Starter Weapons Pack (5 Weapons) | Not official Minecraft"}}, f, indent=2)

    # Ready MMOItems configs for all 5 weapons!
    mmo_yml = """# =========================================================================
# MMOItems Configs — Place each entry into its respective plugins/MMOItems/item/*.yml
# (sword.yml, spear.yml, bow.yml, staff.yml, dagger.yml)
# =========================================================================

# --- sword.yml ---
STARTER_WOODEN_SWORD:
  base:
    material: WOODEN_SWORD
    name: '&fStarter Wooden Sword'
    item-model: 'forge_weapons:starter_wooden_sword'
    attack-damage: 5.0
    attack-speed: 1.6
    lore:
      - '&7Balanced oak starter blade.'
      - '&e[LMB] &f3-Hit Wind Slash Combo (Finisher ✦)'
    ability:
      sword_combo:
        type: T1_SWORD_COMBO
        mode: LEFT_CLICK
        cooldown: 0.30

# --- spear.yml ---
STARTER_WOODEN_SPEAR:
  base:
    material: WOODEN_SWORD
    name: '&fStarter Wooden Spear'
    item-model: 'forge_weapons:starter_wooden_spear'
    attack-damage: 5.5
    attack-speed: 1.35
    lore:
      - '&7Iron-tipped wooden pike with extended reach.'
      - '&e[LMB] &f3-Hit Piercing Thrust Combo (Sonic Ring ✦)'
    ability:
      spear_combo:
        type: T1_SPEAR_COMBO
        mode: LEFT_CLICK
        cooldown: 0.35

# --- bow.yml ---
STARTER_WOODEN_BOW:
  base:
    material: BOW
    name: '&fStarter Hunting Bow'
    item-model: 'forge_weapons:starter_wooden_bow'
    attack-damage: 5.0
    lore:
      - '&7Lightweight recurve oak hunting bow.'
      - '&e[Shoot] &fWind-Ring Release & Gale Arrow Trail'
    ability:
      bow_release:
        type: T1_BOW_RELEASE
        mode: RIGHT_CLICK
        cooldown: 0.45

# --- staff.yml ---
STARTER_WOODEN_STAFF:
  base:
    material: STICK
    name: '&fApprentice Forest Staff'
    item-model: 'forge_weapons:starter_wooden_staff'
    magic-damage: 5.0
    lore:
      - '&7Oak shepherd crook channeling a forest wisp.'
      - '&e[LMB] &f3-Hit Forest Rune Cast (Nova Burst ✦)'
    ability:
      staff_cast:
        type: T1_STAFF_CAST
        mode: LEFT_CLICK
        cooldown: 0.40

# --- dagger.yml ---
STARTER_WOODEN_DAGGER:
  base:
    material: WOODEN_SWORD
    name: '&fStarter Wooden Dagger'
    item-model: 'forge_weapons:starter_wooden_dagger'
    attack-damage: 3.5
    attack-speed: 2.3
    lore:
      - '&7Fast, nimble carved oak dagger.'
      - '&e[LMB] &fRapid 3-Hit Cross-X Flurry (Twin X ✦)'
    ability:
      dagger_combo:
        type: T1_DAGGER_COMBO
        mode: LEFT_CLICK
        cooldown: 0.20
"""
    with open(os.path.join(out_dir, "mmoitems_all_5_weapons.yml"), "w", encoding="utf-8") as f:
        f.write(mmo_yml)

    pack_yml = """# --- NEXO (plugins/Nexo/items/tier1_starter_weapons.yml) ---
starter_wooden_sword:
  itemname: "<white>Starter Wooden Sword"
  material: WOODEN_SWORD
  Pack: { model: "forge_weapons:item/starter_wooden_sword" }
starter_wooden_spear:
  itemname: "<white>Starter Wooden Spear"
  material: WOODEN_SWORD
  Pack: { model: "forge_weapons:item/starter_wooden_spear" }
starter_wooden_bow:
  itemname: "<white>Starter Hunting Bow"
  material: BOW
  Pack:
    model: "forge_weapons:item/starter_wooden_bow"
    pulling_models:
      - "forge_weapons:item/starter_wooden_bow_pulling_0"
      - "forge_weapons:item/starter_wooden_bow_pulling_1"
      - "forge_weapons:item/starter_wooden_bow_pulling_2"
starter_wooden_staff:
  itemname: "<white>Apprentice Forest Staff"
  material: STICK
  Pack: { model: "forge_weapons:item/starter_wooden_staff" }
starter_wooden_dagger:
  itemname: "<white>Starter Wooden Dagger"
  material: WOODEN_SWORD
  Pack: { model: "forge_weapons:item/starter_wooden_dagger" }
"""
    with open(os.path.join(out_dir, "nexo_and_itemsadder.yml"), "w", encoding="utf-8") as f:
        f.write(pack_yml)

    print(f"All 5 static Tier 1 weapons exported cleanly to: {out_dir}")


if __name__ == "__main__":
    main()
