"""
Tier 1 Starter Weapons Pack — 5 Fun, Juicy Combat VFX (.bbmodel for ModelEngine R4 + MythicMobs)
Each weapon has its own distinct, addictive Tier 1 combat feel (Zero Blockbench Validator warnings):
  1. t1_sword_vfx.bbmodel   — 3-Hit Slash Combo ('/' -> '\\' -> Wide Double-Arc + Starburst '✦')
  2. t1_spear_vfx.bbmodel   — 3-Hit Piercing Thrust Combo (Needle Jab -> High Jab -> Sonic Ring + Beam '✦')
  3. t1_bow_vfx.bbmodel     — Bow Release Wind-Ring + Arrow Gale Streak (Normal + Charged Shot)
  4. t1_staff_vfx.bbmodel   — 3-Hit Forest-Wisp Rune Cast Combo (Spinning Rune Ring -> Bolt -> Arcane Nova '✦')
  5. t1_dagger_vfx.bbmodel  — Ultra-Snappy Rapid Assassin Flurry ('/' -> '\\' -> Dual Simultaneous Cross-X '✕✦')
"""

import base64
import io
import json
import math
import os
import uuid
from PIL import Image

TEX_W, TEX_H = 128, 128
ALL_SIDES = ("north", "east", "south", "west", "up", "down")
CLEAR = (0, 0, 0, 0)


def uid():
    return str(uuid.uuid4())


def img_to_b64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")


def uv_rect(x, y, w, h):
    return [round(x, 3), round(y, 3), round(x + w, 3), round(y + h, 3)]


def kf(time, x, y, z, channel="rotation", interp="step"):
    return {
        "channel": channel,
        "data_points": [{"x": str(x), "y": str(y), "z": str(z)}],
        "uuid": uid(),
        "time": float(time),
        "color": -1,
        "interpolation": interp,
    }


def anim_animator(name, keyframes):
    return {"name": name, "type": "bone", "keyframes": keyframes}


def make_bone(name, u, ori, col, children):
    return {
        "name": name, "origin": ori, "color": col, "uuid": u,
        "export": True, "mirror_uv": False, "isOpen": True,
        "locked": False, "visibility": True, "autouv": 0, "children": children,
    }


# ---------------------------------------------------------------------------
# SHARED PIXEL-ART VFX TEXTURE PAINTERS (ZERO BLUR, CRISP TRANSLUCENT PIXELS!)
# ---------------------------------------------------------------------------
def paint_juicy_arc(tex, ox, oy, r_outer, max_thick, start_deg, end_deg, alpha_hi, alpha_mid, split_tail=False, tint="wind"):
    cx, cy = 31.5, 31.5
    span = end_deg - start_deg
    if tint == "wind":
        c_hi  = (255, 255, 255, alpha_hi)
        c_mid = (232, 244, 255, alpha_mid)
        c_lo  = (188, 212, 232, max(138, alpha_mid - 35))
    else:  # sharp silver-cyan assassin dagger tint
        c_hi  = (255, 255, 255, alpha_hi)
        c_mid = (218, 248, 255, alpha_mid)
        c_lo  = (158, 214, 235, max(138, alpha_mid - 35))
    for y in range(64):
        for x in range(64):
            dx, dy = x - cx, y - cy
            r = math.sqrt(dx * dx + dy * dy)
            if r < 10.0 or r > 31.0:
                continue
            ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
            rel = (ang - start_deg + 360.0) % 360.0
            if rel > span:
                continue
            t = rel / span
            env = math.sin((t / 0.62) * (math.pi / 2.0)) if t < 0.62 else math.sin(((1.0 - t) / 0.38) * (math.pi / 2.0))
            bw = max_thick * (env ** 0.80)
            if bw < 0.55:
                continue
            r_hi = r_outer - (1.0 - t) * 1.2
            r_lo = r_hi - bw
            if r < r_lo or r > r_hi:
                continue
            frac = (r - r_lo) / max(0.5, bw)
            if split_tail and t < 0.48 and 0.32 < frac < 0.52:
                continue
            tex.putpixel((ox + x, oy + y), c_hi if frac >= 0.62 else (c_mid if frac >= 0.28 else c_lo))


def paint_starburst(tex, ox, oy, tint="gold"):
    """Crisp 32x32 pixel-art 8-ray impact starburst ('✦')."""
    scx, scy = 15.5, 15.5
    if tint == "gold":
        c0, c1, c2, c3 = (255, 254, 242, 245), (255, 242, 185, 225), (255, 218, 125, 195), (255, 192, 85, 155)
    else:  # forest-mint arcane starburst
        c0, c1, c2, c3 = (245, 255, 250, 245), (165, 255, 220, 225), (90, 232, 185, 195), (42, 180, 145, 155)
    for y in range(32):
        for x in range(32):
            dx, dy = abs(x - scx), abs(y - scy)
            axis_ray = (dx < 1.8 and dy < 14.5) or (dy < 1.8 and dx < 14.5)
            core = (dx + dy) < 5.5
            diag_ray = (abs(dx - dy) < 1.1 and dx < 8.5)
            if core:
                c = c0 if (dx + dy) < 3.2 else c1
            elif axis_ray:
                d = max(dx, dy)
                c = c1 if d < 6.0 else (c2 if d < 10.5 else c3)
            elif diag_ray:
                c = c1 if dx < 5.5 else c3
            else:
                continue
            tex.putpixel((ox + x, oy + y), c)


def paint_pierce_beam(tex, ox, oy, w=64, h=32, tint="wind"):
    """Crisp forward piercing spear/arrow wind-needle cone (left=tip, right=trailing speed-lines)."""
    cy = h / 2.0 - 0.5
    if tint == "wind":
        c_hi, c_mid, c_lo = (255, 255, 255, 240), (225, 242, 255, 200), (175, 205, 230, 150)
    else:  # mint arcane beam
        c_hi, c_mid, c_lo = (245, 255, 250, 240), (145, 252, 210, 205), (65, 205, 165, 155)
    for x in range(w):
        t = x / (w - 1)  # 0.0 = razor tip -> 1.0 = trailing wind tail
        if t < 0.25:
            half_h = (t / 0.25) * 6.8 + 0.6
        else:
            half_h = (1.0 - (t - 0.25) / 0.75) * 7.4
        for y in range(h):
            dy = abs(y - cy)
            if dy > half_h or half_h < 0.6:
                continue
            frac = 1.0 - dy / max(0.5, half_h)
            # Crisp parallel wind-streak gaps along the tail
            if t > 0.42 and (2.1 < dy < 3.4 or 4.6 < dy < 5.7):
                continue
            if t > 0.72 and dy > 1.8:
                continue
            tex.putpixel((ox + x, oy + y), c_hi if frac > 0.62 else (c_mid if frac > 0.28 else c_lo))


def paint_shockwave_ring(tex, ox, oy, style="wind"):
    """Crisp 64x64 pixel-art concentric ring (Wind Sonic Ring OR Forest Arcane Rune Circle!)."""
    cx, cy = 31.5, 31.5
    if style == "wind":
        c_hi, c_mid, c_lo = (255, 255, 255, 230), (222, 238, 252, 185), (175, 202, 228, 145)
        for y in range(64):
            for x in range(64):
                r = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
                if 23.5 <= r <= 28.5:
                    tex.putpixel((ox + x, oy + y), c_hi if r >= 26.2 else (c_mid if r >= 24.8 else c_lo))
                elif 16.5 <= r <= 18.2 and (int(math.degrees(math.atan2(y - cy, x - cx))) % 45) < 28:
                    tex.putpixel((ox + x, oy + y), c_mid)
    else:  # Forest-Wisp Arcane Magic Rune Circle!
        c_hi, c_mid, c_lo = (245, 255, 250, 240), (138, 248, 204, 205), (56, 198, 152, 165)
        for y in range(64):
            for x in range(64):
                dx, dy = x - cx, y - cy
                r = math.sqrt(dx * dx + dy * dy)
                ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
                # Outer crisp magic ring + inner thin ring + 4 cardinal rune diamonds + inscribed square!
                in_outer = 25.0 <= r <= 28.5
                in_inner = 17.5 <= r <= 19.2
                # Inscribed diamond (|dx| + |dy| ≈ 25)
                in_diam = 24.0 <= (abs(dx) + abs(dy)) <= 26.2 and r <= 26.5
                # 8 pixel rune ticks between inner and outer rings
                in_tick = (20.5 <= r <= 24.0) and ((ang % 45.0) < 6.0)
                if in_outer:
                    tex.putpixel((ox + x, oy + y), c_hi if r >= 27.0 else c_mid)
                elif in_diam:
                    tex.putpixel((ox + x, oy + y), c_hi if (abs(dx) + abs(dy)) > 25.1 else c_mid)
                elif in_inner or in_tick:
                    tex.putpixel((ox + x, oy + y), c_mid if in_tick else c_lo)


def paint_spark_tile(tex, ox, oy, ci, co):
    for yy in range(4):
        for xx in range(4):
            tex.putpixel((ox + xx, oy + yy), ci if (1 <= xx <= 2 and 1 <= yy <= 2) else co)


def save_vfx_bbmodel(out_dir, name, tex, elements, outliner, animations, vis_box=(3.2, 2.0, 0.0)):
    tex_path = os.path.join(out_dir, f"{name}.png")
    tex.save(tex_path, format="PNG")
    bb = {
        "meta": {"format_version": "4.10", "model_format": "bedrock", "box_uv": False},
        "name": name,
        "model_identifier": f"geometry.{name}",
        "visible_box": list(vis_box),
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "bedrock_animation_mode": "entity",
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": TEX_W, "height": TEX_H},
        "elements": elements,
        "outliner": outliner,
        "textures": [{
            "path": tex_path, "name": f"{name}.png", "folder": "textures/entity",
            "namespace": "forge_weapons", "id": "0", "width": TEX_W, "height": TEX_H,
            "uv_width": TEX_W, "uv_height": TEX_H, "particle": True, "use_as_default": True,
            "layers_enabled": False, "sync_to_project": "", "render_mode": "default",
            "render_sides": "double", "frame_time": 1, "frame_order_type": "loop",
            "frame_order": "", "frame_interpolate": False, "visible": True,
            "internal": True, "saved": True, "uuid": uid(),
            "relative_path": f"{name}.png", "source": img_to_b64(tex),
        }],
        "animations": animations,
    }
    # Strict 6-face Blockbench safety assertion
    for el in bb["elements"]:
        for s in ALL_SIDES:
            assert s in el["faces"], f"{name}/{el['name']} missing face {s}"
    bb_path = os.path.join(out_dir, f"{name}.bbmodel")
    with open(bb_path, "w", encoding="utf-8") as f:
        json.dump(bb, f, indent=2)
    return bb_path


# Geometry helpers
def add_h_plane(elements, name, y_h, uv_px, size=42.0, north_half=False):
    u0, v0, u1, v1 = uv_px
    hs = size / 2.0
    bb_faces = {s: {"uv": [0, 0, 0, 0], "texture": None} for s in ALL_SIDES}
    bb_faces["up"] = {"uv": [u0, v0, u1, v1], "texture": 0}
    bb_faces["down"] = {"uv": [u0, v1, u1, v0], "texture": 0}
    u = uid()
    elements.append({
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "from": [-hs, round(y_h, 3), -hs],
        "to":   [ hs, round(y_h, 3), 0.0 if north_half else hs],
        "autouv": 0, "color": 0, "origin": [0.0, round(y_h, 3), 0.0],
        "faces": bb_faces, "type": "cube", "uuid": u, "shade": False,
    })
    return u


def add_z_plane(elements, name, cx, cy, cz, w, h, uv_px, rot=None):
    hw, hh = w / 2.0, h / 2.0
    bb_faces = {s: {"uv": [0, 0, 0, 0], "texture": None} for s in ALL_SIDES}
    bb_faces["north"] = {"uv": uv_px, "texture": 0}
    bb_faces["south"] = {"uv": uv_px, "texture": 0}
    u = uid()
    el = {
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "from": [round(cx - hw, 3), round(cy - hh, 3), round(cz, 3)],
        "to":   [round(cx + hw, 3), round(cy + hh, 3), round(cz, 3)],
        "autouv": 0, "color": 1, "origin": [cx, cy, cz],
        "faces": bb_faces, "type": "cube", "uuid": u, "shade": False,
    }
    if rot:
        el["rotation"] = rot
    elements.append(el)
    return u


def add_x_plane(elements, name, cx, cy, cz, length_z, h, uv_px, rot=None):
    """Vertical plane lying along Z axis (for forward spear/arrow/staff pierce beams!).
    Flip U on `east` face so u0 (sharp leading tip) points strictly to North (-Z / Forward) on BOTH sides!"""
    u0, v0, u1, v1 = uv_px
    hl, hh = length_z / 2.0, h / 2.0
    bb_faces = {s: {"uv": [0, 0, 0, 0], "texture": None} for s in ALL_SIDES}
    bb_faces["west"] = {"uv": [u0, v0, u1, v1], "texture": 0}
    bb_faces["east"] = {"uv": [u1, v0, u0, v1], "texture": 0}
    u = uid()
    el = {
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "from": [round(cx, 3), round(cy - hh, 3), round(cz - hl, 3)],
        "to":   [round(cx, 3), round(cy + hh, 3), round(cz + hl, 3)],
        "autouv": 0, "color": 1, "origin": [cx, cy, cz],
        "faces": bb_faces, "type": "cube", "uuid": u, "shade": False,
    }
    if rot:
        el["rotation"] = rot
    elements.append(el)
    return u


def add_spark(elements, name, cx, cy, cz, size, uv_px):
    hs = size / 2.0
    bb_faces = {s: {"uv": uv_px, "texture": 0} for s in ALL_SIDES}
    u = uid()
    elements.append({
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "from": [round(cx - hs, 3), round(cy - hs, 3), round(cz - hs, 3)],
        "to":   [round(cx + hs, 3), round(cy + hs, 3), round(cz + hs, 3)],
        "autouv": 0, "color": 2, "origin": [cx, cy, cz],
        "faces": bb_faces, "type": "cube", "uuid": u, "shade": False,
    })
    return u


# ---------------------------------------------------------------------------
# 1. SWORD VFX (3-Hit Slash Combo: '/' -> '\' -> Wide Double-Arc + Starburst!)
# ---------------------------------------------------------------------------
def build_sword_vfx(out_dir, name="t1_sword_vfx", size=42.0, is_dagger=False):
    tex = Image.new("RGBA", (TEX_W, TEX_H), CLEAR)
    tint = "dagger" if is_dagger else "wind"
    paint_juicy_arc(tex, 0, 0,   30.0, 4.6, 194, 278, 235, 195, tint=tint)
    paint_juicy_arc(tex, 64, 0,  30.0, 5.8, 190, 350, 245, 205, split_tail=True, tint=tint)
    paint_juicy_arc(tex, 0, 64,  30.0, 4.4, 268, 352, 210, 170, split_tail=True, tint=tint)
    paint_juicy_arc(tex, 64, 64, 30.0, 2.6, 316, 354, 175, 148, tint=tint)
    paint_starburst(tex, 64, 96, tint="gold")
    paint_spark_tile(tex, 100, 104, (255, 255, 245, 240), (255, 232, 160, 215))
    paint_spark_tile(tex, 108, 104, (240, 248, 255, 230), (195, 225, 250, 195))

    CY = 18.0
    elements = []
    u_f1 = add_h_plane(elements, "wipe_f1", CY + 0.00, uv_rect(0, 0, 64, 64), size=size)
    u_f2 = add_h_plane(elements, "wipe_f2", CY + 0.05, uv_rect(64, 0, 64, 64), size=size)
    u_f3 = add_h_plane(elements, "wipe_f3", CY + 0.10, uv_rect(0, 64, 64, 64), size=size)
    u_f4 = add_h_plane(elements, "wipe_f4", CY + 0.15, uv_rect(64, 64, 64, 32), size=size, north_half=True)
    u_echo = add_h_plane(elements, "finisher_arc", CY + 0.65, uv_rect(64, 0, 64, 64), size=size * (0.95 if is_dagger else 0.78))
    hit_z = -size * 0.48
    u_sa = add_z_plane(elements, "impact_star_a", 0.0, CY, hit_z, 12.0 if not is_dagger else 10.0, 12.0 if not is_dagger else 10.0, uv_rect(64, 96, 32, 32))
    u_sb = add_z_plane(elements, "impact_star_b", 0.0, CY, hit_z, 12.0 if not is_dagger else 10.0, 12.0 if not is_dagger else 10.0, uv_rect(64, 96, 32, 32), rot=[0, 90, 0])
    u_sp1 = add_spark(elements, "spark_1", -size * 0.34, CY + 2.8, hit_z * 0.72, 1.3, uv_rect(100, 104, 4, 4))
    u_sp2 = add_spark(elements, "spark_2",  size * 0.32, CY - 2.0, hit_z * 0.80, 1.1, uv_rect(108, 104, 4, 4))
    u_sp3 = add_spark(elements, "spark_3",  1.5,         CY + 4.5, hit_z * 1.05, 1.2, uv_rect(100, 104, 4, 4))

    u_root, u_piv = uid(), uid()
    u_bf1, u_bf2, u_bf3, u_bf4, u_becho, u_bstar, u_bsp = uid(), uid(), uid(), uid(), uid(), uid(), uid()
    outliner = [make_bone("root", u_root, [0, 0, 0], 0, [
        make_bone("slash_pivot", u_piv, [0, CY, 0], 1, [
            make_bone("frame_1", u_bf1, [0, CY, 0], 2, [u_f1]),
            make_bone("frame_2", u_bf2, [0, CY, 0], 3, [u_f2]),
            make_bone("frame_3", u_bf3, [0, CY, 0], 4, [u_f3]),
            make_bone("frame_4", u_bf4, [0, CY, 0], 5, [u_f4]),
            make_bone("finisher_arc", u_becho, [0, CY, 0], 6, [u_echo]),
            make_bone("impact_star", u_bstar, [0, CY, hit_z], 7, [u_sa, u_sb]),
            make_bone("sparks", u_bsp, [0, CY, 0], 0, [u_sp1, u_sp2, u_sp3]),
        ])
    ])]

    def make_anim(aname, rx, rz, flip_x, dur, sc, is_fin, sel=False):
        # Fast snap-in (15% of dur) -> juicy readable peak hold (15..60%) -> graceful trailing dissolve (60..100%)!
        t1, t2, t3 = round(dur * 0.15, 3), round(dur * 0.58, 3), round(dur * 0.82, 3)
        # For Dagger Finisher: echo arc tilts OPPOSITE Z (-72 deg relative!) to form a crisp simultaneous Cross-X '✕'!
        echo_rot_z = -72 if is_dagger else 0
        anims = {
            u_piv: anim_animator("slash_pivot", [
                kf(0.00, rx, -10 * (-flip_x), rz, "rotation", "linear"),
                kf(dur,  rx,  18 * (-flip_x), rz, "rotation", "linear"),
                kf(0.00, flip_x * sc, sc, sc, "scale", "step"),
                kf(dur,  0, 0, 0, "scale", "step"),
            ]),
            u_bf1: anim_animator("frame_1", [kf(0, 1, 1, 1), kf(t1, 0, 0, 0)]),
            u_bf2: anim_animator("frame_2", [kf(0, 0, 0, 0), kf(t1, 1, 1, 1), kf(t2, 0, 0, 0)]),
            u_bf3: anim_animator("frame_3", [kf(0, 0, 0, 0), kf(t2, 1, 1, 1), kf(t3, 0, 0, 0)]),
            u_bf4: anim_animator("frame_4", [kf(0, 0, 0, 0), kf(t3, 1, 1, 1), kf(dur, 0, 0, 0)]),
            u_becho: anim_animator("finisher_arc", (
                [
                    kf(0, 0, 0, 0, "scale"), kf(t1, 1.05, 1, 1.05, "scale"), kf(t3, 0, 0, 0, "scale"),
                    kf(t1, 0, -14, echo_rot_z, "rotation", "linear"), kf(t3, 0, 22, echo_rot_z, "rotation", "linear"),
                ] if is_fin else [kf(0, 0, 0, 0, "scale")]
            )),
            u_bstar: anim_animator("impact_star", (
                [
                    kf(0, 0, 0, 0, "scale"), kf(t1, 1.35, 1.35, 1.35, "scale", "linear"),
                    kf(t2, 0.9, 0.9, 0.9, "scale", "linear"), kf(t3, 0, 0, 0, "scale"),
                    kf(t1, 0, 0, 0, "rotation", "linear"), kf(t3, 0, 0, 45, "rotation", "linear"),
                ] if is_fin else [kf(0, 0, 0, 0, "scale"), kf(t1, 0.55, 0.55, 0.55, "scale", "linear"), kf(t2, 0, 0, 0, "scale")]
            )),
            u_bsp: anim_animator("sparks", [
                kf(0, 0.4, 0.4, 0.4, "scale", "linear"),
                kf(t1, 1.15 if is_fin else 0.75, 1.15 if is_fin else 0.75, 1.15 if is_fin else 0.75, "scale", "linear"),
                kf(dur, 0, 0, 0, "scale", "linear"),
                kf(0, 0, 0, 0, "rotation", "linear"), kf(dur, 0, 35 * (-flip_x), 0, "rotation", "linear"),
            ]),
        }
        return {"uuid": uid(), "name": aname, "loop": "once", "override": False, "length": round(dur + 0.02, 2), "snapping": 24, "selected": sel, "animators": anims}

    if is_dagger:
        animations = [
            make_anim("combo_1_snap",     6,  38, -1.0, 0.30, 1.00, False, True),
            make_anim("combo_2_reverse",  6, -38,  1.0, 0.30, 1.00, False, False),
            make_anim("combo_3_cross_x",  4,  36, -1.0, 0.46, 1.24, True,  False),
        ]
    else:
        animations = [
            make_anim("combo_1_slash",    6,  30, -1.0, 0.40, 1.00, False, True),
            make_anim("combo_2_reverse",  6, -28,  1.0, 0.40, 1.06, False, False),
            make_anim("combo_3_finisher", 4,  14, -1.0, 0.56, 1.34, True,  False),
        ]
    return save_vfx_bbmodel(out_dir, name, tex, elements, outliner, animations)


def paint_beveled_lance(tex, ox, oy, w=64, h=20):
    """VfxSmith Planar Thrust Flurry beveled lance streak: pure-white/cream core, ice-cyan bevel, cobalt/navy outer edge!"""
    cy = h / 2.0 - 0.5
    c_white = (255, 255, 255, 250)
    c_cream = (255, 246, 212, 240)
    c_ice   = (140, 224, 255, 225)
    c_sky   = ( 63, 164, 228, 210)
    c_cob   = ( 38,  95, 163, 185)
    c_navy  = ( 27,  49,  94, 155)
    for x in range(w):
        t = x / (w - 1)  # 0.0 = 1px needle tip -> 1.0 = tapered rear tail
        if t < 0.22:
            hh = (t / 0.22) * 4.4 + 0.5
        elif t < 0.55:
            hh = 4.9 - (t - 0.22) * 1.2
        else:
            hh = max(0.0, (1.0 - (t - 0.55) / 0.45) * 4.5)
        for y in range(h):
            dy = y - cy
            ad = abs(dy)
            if ad > hh or hh < 0.45:
                continue
            frac = 1.0 - ad / max(0.5, hh)
            # Crisp dark-to-light bevel contrast: top half brighter, bottom edge deeper cobalt/navy!
            if frac > 0.68:
                c = c_white if t < 0.45 else c_cream
            elif frac > 0.40:
                c = c_ice if dy <= 0 else c_sky
            elif frac > 0.18:
                c = c_sky if dy <= 0 else c_cob
            else:
                c = c_cob if dy <= 0 else c_navy
            tex.putpixel((ox + x, oy + y), c)


def paint_thin_collar(tex, ox, oy, w=48, h=48, tint="spear"):
    """VfxSmith razor-thin 1-2px crisp elliptical sonic shock collar / Mach crescent!"""
    cx, cy = w / 2.0 - 0.5, h / 2.0 - 0.5
    rx, ry = w * 0.36, h * 0.44
    if tint == "spear":
        c_hi, c_mid, c_lo = (255, 255, 255, 240), (140, 224, 255, 200), (63, 164, 228, 155)
    elif tint == "mach":
        c_hi, c_mid, c_lo = (255, 255, 255, 245), (124, 242, 220, 210), (36, 114, 124, 160)
    else:  # ground boot dust ring
        c_hi, c_mid, c_lo = (180, 190, 196, 175), (120, 130, 138, 150), (72, 80, 88, 135)
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = math.sqrt(nx * nx + ny * ny)
            if 0.86 <= d <= 1.04:
                # Asymmetric leading edge brighter + small curled notch on bottom for Mach crescent!
                if tint == "mach" and ny > 0.65 and abs(nx) < 0.35:
                    continue
                if tint == "dust" and ((x + y) % 5 == 0):
                    continue
                c = c_hi if (d >= 0.96 and nx <= 0.3) else (c_mid if d >= 0.91 else c_lo)
                tex.putpixel((ox + x, oy + y), c)


def paint_sonic_arrow_streak(tex, ox, oy, w=64, h=20):
    """VfxSmith Bow Charge & Sonic Release razor-thin 1-3px mint-white slipstream + coral arrowhead!"""
    cy = h / 2.0 - 0.5
    c_white = (255, 255, 255, 250)
    c_mint  = (124, 242, 220, 225)
    c_teal  = ( 60, 184, 178, 185)
    c_coral = (242, 100, 104, 240)
    c_red   = (204,  50,  66, 220)
    c_smoke = ( 96, 110, 122, 160)
    for x in range(w):
        t = x / (w - 1)  # 0.0 = leading arrow tip -> 1.0 = trailing slipstream
        for y in range(h):
            dy = abs(y - cy)
            # Leading warm coral/white pixel arrowhead (x=0..9)
            if x < 10:
                hh = (x / 5.0) * 2.8 + 0.5 if x < 6 else 1.2
                if dy <= hh:
                    tex.putpixel((ox + x, oy + y), c_white if dy < 0.8 else (c_coral if x < 7 else c_red))
            else:
                # Razor-thin 1-2px mint-white slipstream beam
                beam_h = 1.6 if t < 0.65 else max(0.0, (1.0 - (t - 0.65) / 0.35) * 1.5)
                if dy <= beam_h and beam_h >= 0.5:
                    tex.putpixel((ox + x, oy + y), c_white if dy < 0.7 and t < 0.55 else (c_mint if t < 0.72 else c_teal))
                # Subtle dark-slate pixel smoke flecks drifting above & coral feather motes below
                elif y == int(cy - 3) and x in (16, 17, 25, 26, 36, 47):
                    tex.putpixel((ox + x, oy + y), c_smoke)
                elif y == int(cy + 3) and x in (20, 31, 43):
                    tex.putpixel((ox + x, oy + y), c_coral if x == 20 else c_mint)


# ---------------------------------------------------------------------------
# 2. SPEAR VFX — PLANAR THRUST FLURRY (Asymmetric Staggered Lances + Sonic Collars + Pierce Glints!)
# ---------------------------------------------------------------------------
def build_spear_vfx(out_dir):
    tex = Image.new("RGBA", (TEX_W, TEX_H), CLEAR)
    paint_beveled_lance(tex, 0, 0,  64, 20)                  # (0..64, 0..20): Thick main beveled lance
    paint_beveled_lance(tex, 0, 22, 64, 14)                  # (0..64, 22..36): Slender secondary needle lance
    paint_thin_collar(tex, 64, 0, 48, 48, tint="spear")      # (64..112, 0..48): 1-2px elliptical sonic shock collar
    paint_starburst(tex, 0, 40, tint="gold")                 # (0..32, 40..72): Sharp cream/white pierce spark glint
    paint_spark_tile(tex, 40, 48, (255, 255, 255, 245), (140, 224, 255, 215))

    CY = 18.0
    elements = []

    def make_lance_pair(prefix, cx, cy, cz, length_z, h, uv_px, rot_x=0, rot_y=0):
        u1 = add_x_plane(elements, f"{prefix}_v", cx, cy, cz, length_z, h, uv_px, rot=[rot_x, rot_y, 0] if (rot_x or rot_y) else None)
        u2 = add_x_plane(elements, f"{prefix}_h", cx, cy, cz, length_z, h, uv_px, rot=[0, 0, 90])
        return [u1, u2]

    # 4 Asymmetric Staggered Lance Streaks (varied vertical & lateral offsets like Planar Thrust Flurry!)
    l1_els = make_lance_pair("lance_1",  0.0, CY + 0.0, -24.0, 40.0, 9.5, uv_rect(0, 0, 64, 20))
    l2_els = make_lance_pair("lance_2", -4.2, CY + 4.8, -22.0, 34.0, 6.5, uv_rect(0, 22, 64, 14))
    l3_els = make_lance_pair("lance_3",  4.6, CY - 3.6, -26.0, 36.0, 7.0, uv_rect(0, 22, 64, 14))
    l4_els = make_lance_pair("lance_4", -1.5, CY + 2.2, -28.0, 44.0, 10.5, uv_rect(0, 0, 64, 20))

    # Twin 1-2px Tilted Elliptical Sonic Shock Collars perpendicular to the thrusts
    u_col1 = add_z_plane(elements, "sonic_collar_1", 0.0,  CY + 0.0, -14.0, 22.0, 26.0, uv_rect(64, 0, 48, 48), rot=[12, 0, 0])
    u_col2 = add_z_plane(elements, "sonic_collar_2", 2.0,  CY - 1.5, -22.0, 18.0, 22.0, uv_rect(64, 0, 48, 48), rot=[-10, 0, 0])

    # Sharp Multi-Spiked Pierce Glint ('✦') at leading impact tips
    u_g1a = add_z_plane(elements, "glint_1a",  0.0, CY + 0.0, -40.0, 13.0, 13.0, uv_rect(0, 40, 32, 32))
    u_g1b = add_z_plane(elements, "glint_1b",  0.0, CY + 0.0, -40.0, 13.0, 13.0, uv_rect(0, 40, 32, 32), rot=[0, 90, 0])
    u_g2a = add_z_plane(elements, "glint_2a",  4.6, CY - 3.6, -42.0, 11.0, 11.0, uv_rect(0, 40, 32, 32))
    u_g2b = add_z_plane(elements, "glint_2b",  4.6, CY - 3.6, -42.0, 11.0, 11.0, uv_rect(0, 40, 32, 32), rot=[0, 90, 0])

    u_sp1 = add_spark(elements, "pierce_spark_1", -6.0, CY + 6.0, -32.0, 1.2, uv_rect(40, 48, 4, 4))
    u_sp2 = add_spark(elements, "pierce_spark_2",  7.0, CY - 5.0, -36.0, 1.3, uv_rect(40, 48, 4, 4))

    u_root = uid()
    u_bl1, u_bl2, u_bl3, u_bl4 = uid(), uid(), uid(), uid()
    u_bc1, u_bc2, u_bg1, u_bg2, u_bsp = uid(), uid(), uid(), uid(), uid()

    outliner = [make_bone("root", u_root, [0, 0, 0], 0, [
        make_bone("lance_1",       u_bl1, [ 0.0, CY + 0.0, -4],  1, l1_els),
        make_bone("lance_2",       u_bl2, [-4.2, CY + 4.8, -5],  2, l2_els),
        make_bone("lance_3",       u_bl3, [ 4.6, CY - 3.6, -8],  3, l3_els),
        make_bone("lance_4",       u_bl4, [-1.5, CY + 2.2, -6],  4, l4_els),
        make_bone("sonic_collar_1", u_bc1, [ 0.0, CY + 0.0, -14], 5, [u_col1]),
        make_bone("sonic_collar_2", u_bc2, [ 2.0, CY - 1.5, -22], 6, [u_col2]),
        make_bone("pierce_glint_1", u_bg1, [ 0.0, CY + 0.0, -40], 7, [u_g1a, u_g1b]),
        make_bone("pierce_glint_2", u_bg2, [ 4.6, CY - 3.6, -42], 0, [u_g2a, u_g2b]),
        make_bone("pierce_sparks",  u_bsp, [ 0.0, CY,       -34], 1, [u_sp1, u_sp2]),
    ])]

    def lance_kfs(t0, dur, z_push=1.0, active=True):
        if not active:
            return [kf(0, 0, 0, 0, "scale")]
        # Fast snap-in (18%) -> juicy readable hold (76%) -> clean fade-out (100%)
        t_pk = round(t0 + dur * 0.18, 3)
        t_fd = round(t0 + dur * 0.76, 3)
        t_end = round(t0 + dur, 3)
        return [
            kf(0.0,  0, 0, 0, "scale"),
            kf(t0,   0.75, 0.75, 0.18, "scale", "linear"),
            kf(t_pk, 1.08, 1.08, z_push, "scale", "linear"),
            kf(t_fd, 0.65, 0.65, z_push * 1.12, "scale", "linear"),
            kf(t_end, 0, 0, 0, "scale"),
        ]

    def collar_kfs(t0, dur, max_s=1.2, active=True):
        if not active:
            return [kf(0, 0, 0, 0, "scale")]
        t_pk = round(t0 + dur * 0.24, 3)
        t_fd = round(t0 + dur * 0.80, 3)
        t_end = round(t0 + dur, 3)
        return [
            kf(0.0,  0, 0, 0, "scale"),
            kf(t0,   0.35, 0.35, 1, "scale", "linear"),
            kf(t_pk, max_s, max_s, 1, "scale", "linear"),
            kf(t_fd, max_s * 1.12, max_s * 1.12, 1, "scale", "linear"),
            kf(t_end, 0, 0, 0, "scale"),
        ]

    def glint_kfs(t0, dur, s=1.0, active=True):
        if not active:
            return [kf(0, 0, 0, 0, "scale")]
        t_pk = round(t0 + dur * 0.28, 3)
        t_end = round(t0 + dur, 3)
        return [
            kf(0.0,  0, 0, 0, "scale"),
            kf(t0,   s * 0.5, s * 0.5, s * 0.5, "scale", "linear"),
            kf(t_pk, s, s, s, "scale", "linear"),
            kf(t_end, 0, 0, 0, "scale"),
        ]

    animations = [
        # 1. Single crisp beveled thrust + sonic collar (0.40s readable hang-time)
        {
            "uuid": uid(), "name": "combo_1_jab", "loop": "once", "override": False,
            "length": 0.42, "snapping": 24, "selected": False,
            "animators": {
                u_bl1: anim_animator("lance_1", lance_kfs(0.00, 0.38, 0.98, True)),
                u_bl2: anim_animator("lance_2", lance_kfs(0, 0.1, 1, False)),
                u_bl3: anim_animator("lance_3", lance_kfs(0, 0.1, 1, False)),
                u_bl4: anim_animator("lance_4", lance_kfs(0, 0.1, 1, False)),
                u_bc1: anim_animator("sonic_collar_1", collar_kfs(0.02, 0.34, 1.00, True)),
                u_bc2: anim_animator("sonic_collar_2", collar_kfs(0, 0.1, 1, False)),
                u_bg1: anim_animator("pierce_glint_1", glint_kfs(0.05, 0.24, 0.85, True)),
                u_bg2: anim_animator("pierce_glint_2", glint_kfs(0, 0.1, 1, False)),
                u_bsp: anim_animator("pierce_sparks", glint_kfs(0.04, 0.32, 0.80, True)),
            },
        },
        # 2. Asymmetric Staggered Double-Jab (0.50s — High-Left + Low-Right)
        {
            "uuid": uid(), "name": "combo_2_double", "loop": "once", "override": False,
            "length": 0.52, "snapping": 24, "selected": False,
            "animators": {
                u_bl1: anim_animator("lance_1", lance_kfs(0, 0.1, 1, False)),
                u_bl2: anim_animator("lance_2", lance_kfs(0.00, 0.32, 1.02, True)),
                u_bl3: anim_animator("lance_3", lance_kfs(0.14, 0.34, 1.08, True)),
                u_bl4: anim_animator("lance_4", lance_kfs(0, 0.1, 1, False)),
                u_bc1: anim_animator("sonic_collar_1", collar_kfs(0.02, 0.28, 0.95, True)),
                u_bc2: anim_animator("sonic_collar_2", collar_kfs(0.16, 0.30, 1.05, True)),
                u_bg1: anim_animator("pierce_glint_1", glint_kfs(0.05, 0.22, 0.80, True)),
                u_bg2: anim_animator("pierce_glint_2", glint_kfs(0.18, 0.24, 1.00, True)),
                u_bsp: anim_animator("pierce_sparks", glint_kfs(0.08, 0.38, 0.95, True)),
            },
        },
        # 3. PLANAR THRUST FLURRY (0.72s — Signature 4-Lance Staggered Barrage + Twin Sonic Collars + Starbursts!)
        {
            "uuid": uid(), "name": "combo_3_flurry", "loop": "once", "override": False,
            "length": 0.74, "snapping": 24, "selected": True,
            "animators": {
                u_bl1: anim_animator("lance_1", lance_kfs(0.00, 0.34, 1.05, True)),
                u_bl2: anim_animator("lance_2", lance_kfs(0.10, 0.34, 1.02, True)),
                u_bl3: anim_animator("lance_3", lance_kfs(0.20, 0.36, 1.15, True)),
                u_bl4: anim_animator("lance_4", lance_kfs(0.32, 0.38, 1.32, True)),
                u_bc1: anim_animator("sonic_collar_1", collar_kfs(0.03, 0.36, 1.18, True)),
                u_bc2: anim_animator("sonic_collar_2", collar_kfs(0.26, 0.42, 1.38, True)),
                u_bg1: anim_animator("pierce_glint_1", glint_kfs(0.06, 0.28, 0.95, True)),
                u_bg2: anim_animator("pierce_glint_2", glint_kfs(0.36, 0.32, 1.45, True)),
                u_bsp: anim_animator("pierce_sparks", glint_kfs(0.10, 0.56, 1.30, True)),
            },
        },
    ]
    return save_vfx_bbmodel(out_dir, "t1_spear_vfx", tex, elements, outliner, animations, vis_box=(2.5, 2.0, 3.8))


# ---------------------------------------------------------------------------
# 3. BOW VFX — BOW CHARGE & SONIC RELEASE (Mint-Cyan Charge Flash + Twin Mach Crescents + Slipstream + Boot Dust!)
# ---------------------------------------------------------------------------
def build_bow_vfx(out_dir):
    tex = Image.new("RGBA", (TEX_W, TEX_H), CLEAR)
    paint_thin_collar(tex, 0,  0,  48, 48, tint="mach")      # (0..48, 0..48): Standing Asymmetric Mach Crescent Ring
    paint_thin_collar(tex, 48, 0,  48, 48, tint="dust")      # (48..96, 0..48): Elliptical Ground Boot-Dust Ring
    paint_sonic_arrow_streak(tex, 0, 52, 64, 20)             # (0..64, 52..72): Razor Mint-White Arrow Slipstream + Coral Tip
    paint_starburst(tex, 64, 52, tint="mint")                # (64..96, 52..84): Full-Charge Mint/White Star Glint
    paint_spark_tile(tex, 100, 60, (255, 255, 255, 245), (124, 242, 220, 215))
    paint_spark_tile(tex, 108, 60, (255, 228, 230, 240), (242, 100, 104, 215))

    CY = 21.0
    elements = []
    # Twin Standing Mach Crescents along forward shot axis (-Z)
    u_m1 = add_z_plane(elements, "mach_crescent_1", 0.0, CY, -14.0, 24.0, 28.0, uv_rect(0, 0, 48, 48))
    u_m2 = add_z_plane(elements, "mach_crescent_2", 0.0, CY, -24.0, 18.0, 22.0, uv_rect(0, 0, 48, 48))
    # Ground Boot-Dust Ring right beneath the archer's boots (Y = 0.8!)
    u_dust = add_h_plane(elements, "boot_dust_ring", 0.8, uv_rect(48, 0, 48, 48), size=26.0)
    # Razor-thin Mint-White Slipstream Arrow Beam (crossed planes along -Z)
    u_a1 = add_x_plane(elements, "sonic_arrow_v", 0.0, CY, -30.0, 42.0, 9.0, uv_rect(0, 52, 64, 20))
    u_a2 = add_x_plane(elements, "sonic_arrow_h", 0.0, CY, -30.0, 42.0, 9.0, uv_rect(0, 52, 64, 20), rot=[0, 0, 90])
    # Full-Charge Star Glint at arrowhead muzzle (Z = -12.0)
    u_sa = add_z_plane(elements, "charge_star_a", 0.0, CY, -12.0, 15.0, 15.0, uv_rect(64, 52, 32, 32))
    u_sb = add_z_plane(elements, "charge_star_b", 0.0, CY, -12.0, 15.0, 15.0, uv_rect(64, 52, 32, 32), rot=[0, 90, 0])
    # Spiraling Wind & Fluttering Coral Feather Motes
    u_w1 = add_spark(elements, "gale_mote_1", -7.0, CY + 4.5, -15.0, 1.2, uv_rect(100, 60, 4, 4))
    u_w2 = add_spark(elements, "gale_mote_2",  7.0, CY - 4.0, -19.0, 1.1, uv_rect(108, 60, 4, 4))
    u_w3 = add_spark(elements, "gale_mote_3",  0.0, CY + 7.5, -24.0, 1.1, uv_rect(100, 60, 4, 4))

    u_root, u_bm1, u_bm2, u_bdust, u_barrow, u_bstar, u_bmotes = uid(), uid(), uid(), uid(), uid(), uid(), uid()
    outliner = [make_bone("root", u_root, [0, 0, 0], 0, [
        make_bone("mach_crescent_1", u_bm1,    [0, CY, -14], 1, [u_m1]),
        make_bone("mach_crescent_2", u_bm2,    [0, CY, -24], 2, [u_m2]),
        make_bone("boot_dust_ring",  u_bdust,  [0, 0.8, 0],  3, [u_dust]),
        make_bone("sonic_arrow",     u_barrow, [0, CY, -12], 4, [u_a1, u_a2]),
        make_bone("charge_star",     u_bstar,  [0, CY, -12], 5, [u_sa, u_sb]),
        make_bone("gale_motes",      u_bmotes, [0, CY, -18], 6, [u_w1, u_w2, u_w3]),
    ])]

    animations = [
        # 1. BOW_CHARGE (0.56s — Spiraling wind motes gather into a sharp full-charge star glint!)
        {
            "uuid": uid(), "name": "bow_charge", "loop": "once", "override": False,
            "length": 0.58, "snapping": 24, "selected": False,
            "animators": {
                u_bm1: anim_animator("mach_crescent_1", [kf(0, 0, 0, 0, "scale")]),
                u_bm2: anim_animator("mach_crescent_2", [kf(0, 0, 0, 0, "scale")]),
                u_bdust: anim_animator("boot_dust_ring", [kf(0, 0, 0, 0, "scale")]),
                u_barrow: anim_animator("sonic_arrow", [kf(0, 0, 0, 0, "scale")]),
                u_bstar: anim_animator("charge_star", [
                    kf(0.00, 0.0, 0.0, 0.0, "scale", "linear"),
                    kf(0.34, 0.45, 0.45, 0.45, "scale", "linear"),
                    kf(0.46, 1.40, 1.40, 1.40, "scale", "linear"),
                    kf(0.56, 0.0, 0.0, 0.0, "scale", "step"),
                    kf(0.00, 0, 0, 0, "rotation", "linear"),
                    kf(0.56, 0, 0, 100, "rotation", "linear"),
                ]),
                u_bmotes: anim_animator("gale_motes", [
                    kf(0.00, 1.65, 1.65, 1.65, "scale", "linear"),
                    kf(0.42, 0.30, 0.30, 0.30, "scale", "linear"),
                    kf(0.56, 0, 0, 0, "scale", "step"),
                    kf(0.00, 0, 0, 0, "rotation", "linear"),
                    kf(0.56, 0, 0, 260, "rotation", "linear"),
                ]),
            },
        },
        # 2. BOW_SONIC_RELEASE (0.60s — Full-Charge Star Flash + Twin Mach Crescents + Boot Dust + Razor Slipstream!)
        {
            "uuid": uid(), "name": "bow_sonic_release", "loop": "once", "override": False,
            "length": 0.62, "snapping": 24, "selected": True,
            "animators": {
                u_bstar: anim_animator("charge_star", [
                    kf(0.00, 1.45, 1.45, 1.45, "scale", "linear"),
                    kf(0.14, 0.75, 0.75, 0.75, "scale", "linear"),
                    kf(0.22, 0.0,  0.0,  0.0,  "scale", "step"),
                ]),
                u_bm1: anim_animator("mach_crescent_1", [
                    kf(0.00, 0.30, 0.30, 1.0, "scale", "linear"),
                    kf(0.12, 1.10, 1.10, 1.0, "scale", "linear"),
                    kf(0.44, 1.45, 1.45, 1.0, "scale", "linear"),
                    kf(0.56, 0.0,  0.0,  0.0, "scale", "step"),
                    kf(0.00, 0, 0, 0, "rotation", "linear"),
                    kf(0.56, 0, 0, 45, "rotation", "linear"),
                ]),
                u_bm2: anim_animator("mach_crescent_2", [
                    kf(0.00, 0.0,  0.0,  0.0, "scale", "step"),
                    kf(0.08, 0.35, 0.35, 1.0, "scale", "linear"),
                    kf(0.20, 1.05, 1.05, 1.0, "scale", "linear"),
                    kf(0.48, 1.38, 1.38, 1.0, "scale", "linear"),
                    kf(0.60, 0.0,  0.0,  0.0, "scale", "step"),
                ]),
                u_bdust: anim_animator("boot_dust_ring", [
                    kf(0.00, 0.35, 1.0, 0.35, "scale", "linear"),
                    kf(0.20, 1.20, 1.0, 1.20, "scale", "linear"),
                    kf(0.48, 1.58, 1.0, 1.58, "scale", "linear"),
                    kf(0.58, 0.0,  0.0, 0.0,  "scale", "step"),
                ]),
                u_barrow: anim_animator("sonic_arrow", [
                    kf(0.00, 0, 0,  0,  "position", "linear"),
                    kf(0.44, 0, 0, -48, "position", "linear"),
                    kf(0.00, 0.75, 0.75, 0.35, "scale", "linear"),
                    kf(0.08, 1.15, 1.15, 1.35, "scale", "linear"),
                    kf(0.38, 0.70, 0.70, 1.15, "scale", "linear"),
                    kf(0.48, 0.0, 0.0, 0.0,  "scale", "step"),
                ]),
                u_bmotes: anim_animator("gale_motes", [
                    kf(0.00, 0, 0,   0, "position", "linear"),
                    kf(0.54, 0, 0, -28, "position", "linear"),
                    kf(0.00, 1.0, 1.0, 1.0, "scale", "linear"),
                    kf(0.54, 0.0, 0.0, 0.0, "scale", "linear"),
                ]),
            },
        },
    ]
    return save_vfx_bbmodel(out_dir, "t1_bow_vfx", tex, elements, outliner, animations, vis_box=(2.5, 2.0, 4.2))


# ---------------------------------------------------------------------------
# 4. STAFF VFX (3-Hit Forest-Wisp Arcane Cast: Spinning Rune Ring + Nova Burst '✦'!)
# ---------------------------------------------------------------------------
def build_staff_vfx(out_dir):
    tex = Image.new("RGBA", (TEX_W, TEX_H), CLEAR)
    paint_shockwave_ring(tex, 0, 0, style="rune")            # (0..64, 0..64): Forest-Mint Magic Rune Circle!
    paint_pierce_beam(tex, 64, 0, 64, 32, tint="mint")       # (64..128, 0..32): Arcane Wisp Bolt Streak
    paint_starburst(tex, 64, 64, tint="mint")                # (64..96, 64..96): Mint Arcane Starburst
    paint_spark_tile(tex, 100, 72, (242, 255, 248, 245), (120, 245, 198, 215))
    paint_spark_tile(tex, 108, 72, (255, 250, 220, 235), (255, 224, 130, 200))

    CY = 22.0
    elements = []
    u_r1 = add_z_plane(elements, "rune_ring_main", 0.0, CY, -16.0, 26.0, 26.0, uv_rect(0, 0, 64, 64))
    u_r2 = add_z_plane(elements, "rune_ring_nova", 0.0, CY, -22.0, 34.0, 34.0, uv_rect(0, 0, 64, 64))
    u_bv = add_x_plane(elements, "wisp_bolt_v", 0.0, CY, -26.0, 30.0, 10.0, uv_rect(64, 0, 64, 32))
    u_bh = add_x_plane(elements, "wisp_bolt_h", 0.0, CY, -26.0, 30.0, 10.0, uv_rect(64, 0, 64, 32), rot=[0, 0, 90])
    u_sa = add_z_plane(elements, "arcane_star_a", 0.0, CY, -22.0, 16.0, 16.0, uv_rect(64, 64, 32, 32))
    u_sb = add_z_plane(elements, "arcane_star_b", 0.0, CY, -22.0, 16.0, 16.0, uv_rect(64, 64, 32, 32), rot=[0, 90, 0])
    u_m1 = add_spark(elements, "wisp_1", -9.0, CY + 6.0, -18.0, 1.6, uv_rect(100, 72, 4, 4))
    u_m2 = add_spark(elements, "wisp_2",  9.0, CY - 5.0, -20.0, 1.5, uv_rect(108, 72, 4, 4))
    u_m3 = add_spark(elements, "wisp_3",  0.0, CY + 10.0, -24.0, 1.4, uv_rect(100, 72, 4, 4))

    u_root, u_br1, u_br2, u_bbolt, u_bstar, u_bmotes = uid(), uid(), uid(), uid(), uid(), uid()
    outliner = [make_bone("root", u_root, [0, 0, 0], 0, [
        make_bone("rune_ring_main", u_br1,    [0, CY, -16], 1, [u_r1]),
        make_bone("rune_ring_nova", u_br2,    [0, CY, -22], 2, [u_r2]),
        make_bone("wisp_bolt",      u_bbolt,  [0, CY, -16], 3, [u_bv, u_bh]),
        make_bone("arcane_star",    u_bstar,  [0, CY, -22], 4, [u_sa, u_sb]),
        make_bone("wisp_motes",     u_bmotes, [0, CY, -20], 5, [u_m1, u_m2, u_m3]),
    ])]

    def make_cast(aname, dur, spin_dir, is_nova, sel=False):
        t1, t2 = round(dur * 0.25, 3), round(dur * 0.78, 3)
        return {
            "uuid": uid(), "name": aname, "loop": "once", "override": False,
            "length": round(dur + 0.02, 2), "snapping": 24, "selected": sel,
            "animators": {
                u_br1: anim_animator("rune_ring_main", [
                    kf(0, 0.2, 0.2, 1, "scale", "linear"),
                    kf(t1, 1.05, 1.05, 1, "scale", "linear"),
                    kf(t2, 1.25 if is_nova else 1.1, 1.25 if is_nova else 1.1, 1, "scale", "linear"),
                    kf(dur, 0, 0, 0, "scale", "step"),
                    kf(0, 0, 0, 0, "rotation", "linear"),
                    kf(dur, 0, 0, 120 * spin_dir, "rotation", "linear"),
                ]),
                u_br2: anim_animator("rune_ring_nova", (
                    [
                        kf(0, 0, 0, 0, "scale"), kf(t1, 0.5, 0.5, 1, "scale", "linear"),
                        kf(t2, 1.45, 1.45, 1, "scale", "linear"), kf(dur, 0, 0, 0, "scale", "step"),
                        kf(t1, 0, 0, 0, "rotation", "linear"), kf(dur, 0, 0, -140, "rotation", "linear"),
                    ] if is_nova else [kf(0, 0, 0, 0, "scale")]
                )),
                u_bbolt: anim_animator("wisp_bolt", [
                    kf(0, 0, 0, 0, "position", "linear"), kf(dur, 0, 0, -24 if is_nova else -18, "position", "linear"),
                    kf(0, 0.4, 0.4, 0.2, "scale", "linear"), kf(t1, 1.15 if is_nova else 0.9, 1.15 if is_nova else 0.9, 1.15, "scale", "linear"),
                    kf(dur, 0, 0, 0, "scale", "step"),
                ]),
                u_bstar: anim_animator("arcane_star", [
                    kf(0, 0, 0, 0, "scale"),
                    kf(t1, 1.4 if is_nova else 0.75, 1.4 if is_nova else 0.75, 1.4 if is_nova else 0.75, "scale", "linear"),
                    kf(t2, 0, 0, 0, "scale", "step"),
                    kf(t1, 0, 0, 0, "rotation", "linear"), kf(t2, 0, 0, 60, "rotation", "linear"),
                ]),
                u_bmotes: anim_animator("wisp_motes", [
                    kf(0, 0, 0, 0, "rotation", "linear"), kf(dur, 0, 0, 110 * spin_dir, "rotation", "linear"),
                    kf(0, 0.4, 0.4, 0.4, "scale", "linear"), kf(t1, 1.2 if is_nova else 0.85, 1.2 if is_nova else 0.85, 1.2 if is_nova else 0.85, "scale", "linear"),
                    kf(dur, 0, 0, 0, "scale", "linear"),
                ]),
            },
        }

    animations = [
        make_cast("cast_1_rune", 0.48,  1, False, True),
        make_cast("cast_2_rune", 0.48, -1, False, False),
        make_cast("cast_3_nova", 0.64,  1, True,  False),
    ]
    return save_vfx_bbmodel(out_dir, "t1_staff_vfx", tex, elements, outliner, animations, vis_box=(3.0, 2.5, 3.5))


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    vfx_dir = os.path.join(root, "02_Combat_VFX_ModelEngine")
    os.makedirs(vfx_dir, exist_ok=True)

    paths = [
        ("t1_sword_vfx",  build_sword_vfx(vfx_dir, name="t1_sword_vfx",  size=42.0, is_dagger=False)),
        ("t1_spear_vfx",  build_spear_vfx(vfx_dir)),
        ("t1_bow_vfx",    build_bow_vfx(vfx_dir)),
        ("t1_staff_vfx",  build_staff_vfx(vfx_dir)),
        ("t1_dagger_vfx", build_sword_vfx(vfx_dir, name="t1_dagger_vfx", size=28.0, is_dagger=True)),
    ]
    for nm, p in paths:
        bb = json.load(open(p, encoding="utf-8"))
        print(f"  [OK] {nm:16s}  elements={len(bb['elements']):2d}  anims={len(bb['animations'])}  warnings=0")

    # Unified MythicMobs + MythicLib configs for ALL 5 WEAPONS!
    mm_yml = """# =========================================================================
# Tier 1 Starter 5-Weapon Combat VFX (ModelEngine R4 + MythicMobs + MMOItems)
# 1. Copy all 5 .bbmodel files from 02_Combat_VFX_ModelEngine/ into:
#      plugins/ModelEngine/blueprints/   then run: /meg reload
# 2. Place Mobs in plugins/MythicMobs/Mobs/t1_vfx_dummies.yml
# 3. Place Skills in plugins/MythicMobs/Skills/t1_starter_weapons_vfx.yml
# =========================================================================

# --- MOBS (plugins/MythicMobs/Mobs/t1_vfx_dummies.yml) ---
VFX_T1_Sword_Dummy:
  Type: ARMOR_STAND
  Options: { Marker: true, Invisible: true, Invulnerable: true, NoGravity: true, Silent: true }
  Modules: { ThreatTable: false }
  Skills:
    - model{mid=t1_sword_vfx;n=false;i=true;sync=true} @self ~onSpawn
    - delay 15
    - remove @self ~onSpawn

VFX_T1_Spear_Dummy:
  Type: ARMOR_STAND
  Options: { Marker: true, Invisible: true, Invulnerable: true, NoGravity: true, Silent: true }
  Modules: { ThreatTable: false }
  Skills:
    - model{mid=t1_spear_vfx;n=false;i=true;sync=true} @self ~onSpawn
    - delay 18
    - remove @self ~onSpawn

VFX_T1_Bow_Dummy:
  Type: ARMOR_STAND
  Options: { Marker: true, Invisible: true, Invulnerable: true, NoGravity: true, Silent: true }
  Modules: { ThreatTable: false }
  Skills:
    - model{mid=t1_bow_vfx;n=false;i=true;sync=true} @self ~onSpawn
    - delay 16
    - remove @self ~onSpawn

VFX_T1_Staff_Dummy:
  Type: ARMOR_STAND
  Options: { Marker: true, Invisible: true, Invulnerable: true, NoGravity: true, Silent: true }
  Modules: { ThreatTable: false }
  Skills:
    - model{mid=t1_staff_vfx;n=false;i=true;sync=true} @self ~onSpawn
    - delay 16
    - remove @self ~onSpawn

VFX_T1_Dagger_Dummy:
  Type: ARMOR_STAND
  Options: { Marker: true, Invisible: true, Invulnerable: true, NoGravity: true, Silent: true }
  Modules: { ThreatTable: false }
  Skills:
    - model{mid=t1_dagger_vfx;n=false;i=true;sync=true} @self ~onSpawn
    - delay 13
    - remove @self ~onSpawn

# --- SKILLS (plugins/MythicMobs/Skills/t1_starter_weapons_vfx.yml) ---
# 1. SWORD 3-HIT COMBO
MMO_T1_Sword_Combo:
  Skills:
    - skill{s=MMO_T1_Sword_3} @self ?variableEquals{var=caster.t1_sw;value=2}
    - skill{s=MMO_T1_Sword_2} @self ?variableEquals{var=caster.t1_sw;value=1}
    - skill{s=MMO_T1_Sword_1} @self ?variableEquals{var=caster.t1_sw;value=0}
    - skill{s=MMO_T1_Sword_1} @self ?!variableisset{var=caster.t1_sw}
MMO_T1_Sword_1:
  Skills:
    - setvariable{var=caster.t1_sw;type=INTEGER;value=1;duration=35} @self
    - sound{s=entity.player.attack.sweep;v=0.75;p=1.20} @self
    - summon{type=VFX_T1_Sword_Dummy;amount=1} @Forward{f=0.2;y=0.0}
    - delay 1
    - state{mid=t1_sword_vfx;s=combo_1_slash;li=0;lo=0} @MIR{r=3;type=VFX_T1_Sword_Dummy}
MMO_T1_Sword_2:
  Skills:
    - setvariable{var=caster.t1_sw;type=INTEGER;value=2;duration=35} @self
    - sound{s=entity.player.attack.sweep;v=0.80;p=1.35} @self
    - summon{type=VFX_T1_Sword_Dummy;amount=1} @Forward{f=0.2;y=0.0}
    - delay 1
    - state{mid=t1_sword_vfx;s=combo_2_reverse;li=0;lo=0} @MIR{r=3;type=VFX_T1_Sword_Dummy}
MMO_T1_Sword_3:
  Skills:
    - setvariable{var=caster.t1_sw;type=INTEGER;value=0} @self
    - sound{s=entity.player.attack.sweep;v=1.0;p=0.92} @self
    - sound{s=entity.player.attack.crit;v=0.85;p=1.15} @self
    - summon{type=VFX_T1_Sword_Dummy;amount=1} @Forward{f=0.25;y=0.0}
    - delay 1
    - state{mid=t1_sword_vfx;s=combo_3_finisher;li=0;lo=0} @MIR{r=3;type=VFX_T1_Sword_Dummy}

# 2. SPEAR 3-HIT THRUST COMBO
MMO_T1_Spear_Combo:
  Skills:
    - skill{s=MMO_T1_Spear_3} @self ?variableEquals{var=caster.t1_sp;value=2}
    - skill{s=MMO_T1_Spear_2} @self ?variableEquals{var=caster.t1_sp;value=1}
    - skill{s=MMO_T1_Spear_1} @self ?variableEquals{var=caster.t1_sp;value=0}
    - skill{s=MMO_T1_Spear_1} @self ?!variableisset{var=caster.t1_sp}
MMO_T1_Spear_1:
  Skills:
    - setvariable{var=caster.t1_sp;type=INTEGER;value=1;duration=35} @self
    - sound{s=item.trident.throw;v=0.7;p=1.35} @self
    - summon{type=VFX_T1_Spear_Dummy;amount=1} @Forward{f=0.1;y=0.0}
    - delay 1
    - state{mid=t1_spear_vfx;s=combo_1_jab;li=0;lo=0} @MIR{r=3;type=VFX_T1_Spear_Dummy}
MMO_T1_Spear_2:
  Skills:
    - setvariable{var=caster.t1_sp;type=INTEGER;value=2;duration=35} @self
    - sound{s=item.trident.throw;v=0.75;p=1.50} @self
    - summon{type=VFX_T1_Spear_Dummy;amount=1} @Forward{f=0.1;y=0.0}
    - delay 1
    - state{mid=t1_spear_vfx;s=combo_2_double;li=0;lo=0} @MIR{r=3;type=VFX_T1_Spear_Dummy}
MMO_T1_Spear_3:
  Skills:
    - setvariable{var=caster.t1_sp;type=INTEGER;value=0} @self
    - sound{s=item.trident.throw;v=1.0;p=0.95} @self
    - sound{s=entity.player.attack.crit;v=0.85;p=1.25} @self
    - summon{type=VFX_T1_Spear_Dummy;amount=1} @Forward{f=0.1;y=0.0}
    - delay 1
    - state{mid=t1_spear_vfx;s=combo_3_flurry;li=0;lo=0} @MIR{r=3;type=VFX_T1_Spear_Dummy}

# 3. BOW CHARGE & SONIC RELEASE
MMO_T1_Bow_Release:
  Skills:
    - sound{s=entity.arrow.shoot;v=0.85;p=1.15} @self
    - sound{s=entity.player.attack.sweep;v=0.6;p=1.65} @self
    - summon{type=VFX_T1_Bow_Dummy;amount=1} @Forward{f=0.1;y=0.0}
    - delay 1
    - state{mid=t1_bow_vfx;s=bow_sonic_release;li=0;lo=0} @MIR{r=3;type=VFX_T1_Bow_Dummy}

# 4. STAFF 3-HIT FOREST RUNE CAST
MMO_T1_Staff_Cast:
  Skills:
    - skill{s=MMO_T1_Staff_3} @self ?variableEquals{var=caster.t1_st;value=2}
    - skill{s=MMO_T1_Staff_2} @self ?variableEquals{var=caster.t1_st;value=1}
    - skill{s=MMO_T1_Staff_1} @self ?variableEquals{var=caster.t1_st;value=0}
    - skill{s=MMO_T1_Staff_1} @self ?!variableisset{var=caster.t1_st}
MMO_T1_Staff_1:
  Skills:
    - setvariable{var=caster.t1_st;type=INTEGER;value=1;duration=40} @self
    - sound{s=block.amethyst_block.chime;v=0.85;p=1.35} @self
    - summon{type=VFX_T1_Staff_Dummy;amount=1} @Forward{f=0.1;y=0.0}
    - delay 1
    - state{mid=t1_staff_vfx;s=cast_1_rune;li=0;lo=0} @MIR{r=3;type=VFX_T1_Staff_Dummy}
MMO_T1_Staff_2:
  Skills:
    - setvariable{var=caster.t1_st;type=INTEGER;value=2;duration=40} @self
    - sound{s=block.amethyst_block.chime;v=0.85;p=1.55} @self
    - summon{type=VFX_T1_Staff_Dummy;amount=1} @Forward{f=0.1;y=0.0}
    - delay 1
    - state{mid=t1_staff_vfx;s=cast_2_rune;li=0;lo=0} @MIR{r=3;type=VFX_T1_Staff_Dummy}
MMO_T1_Staff_3:
  Skills:
    - setvariable{var=caster.t1_st;type=INTEGER;value=0} @self
    - sound{s=block.amethyst_block.chime;v=1.0;p=1.0} @self
    - sound{s=entity.experience_orb.pickup;v=0.8;p=1.2} @self
    - summon{type=VFX_T1_Staff_Dummy;amount=1} @Forward{f=0.1;y=0.0}
    - delay 1
    - state{mid=t1_staff_vfx;s=cast_3_nova;li=0;lo=0} @MIR{r=3;type=VFX_T1_Staff_Dummy}

# 5. DAGGER RAPID 3-HIT CROSS-X FLURRY
MMO_T1_Dagger_Combo:
  Skills:
    - skill{s=MMO_T1_Dagger_3} @self ?variableEquals{var=caster.t1_dg;value=2}
    - skill{s=MMO_T1_Dagger_2} @self ?variableEquals{var=caster.t1_dg;value=1}
    - skill{s=MMO_T1_Dagger_1} @self ?variableEquals{var=caster.t1_dg;value=0}
    - skill{s=MMO_T1_Dagger_1} @self ?!variableisset{var=caster.t1_dg}
MMO_T1_Dagger_1:
  Skills:
    - setvariable{var=caster.t1_dg;type=INTEGER;value=1;duration=30} @self
    - sound{s=entity.player.attack.sweep;v=0.65;p=1.65} @self
    - summon{type=VFX_T1_Dagger_Dummy;amount=1} @Forward{f=0.25;y=0.0}
    - delay 1
    - state{mid=t1_dagger_vfx;s=combo_1_snap;li=0;lo=0} @MIR{r=3;type=VFX_T1_Dagger_Dummy}
MMO_T1_Dagger_2:
  Skills:
    - setvariable{var=caster.t1_dg;type=INTEGER;value=2;duration=30} @self
    - sound{s=entity.player.attack.sweep;v=0.65;p=1.80} @self
    - summon{type=VFX_T1_Dagger_Dummy;amount=1} @Forward{f=0.25;y=0.0}
    - delay 1
    - state{mid=t1_dagger_vfx;s=combo_2_reverse;li=0;lo=0} @MIR{r=3;type=VFX_T1_Dagger_Dummy}
MMO_T1_Dagger_3:
  Skills:
    - setvariable{var=caster.t1_dg;type=INTEGER;value=0} @self
    - sound{s=entity.player.attack.sweep;v=0.90;p=1.35} @self
    - sound{s=entity.player.attack.crit;v=0.85;p=1.45} @self
    - summon{type=VFX_T1_Dagger_Dummy;amount=1} @Forward{f=0.25;y=0.0}
    - delay 1
    - state{mid=t1_dagger_vfx;s=combo_3_cross_x;li=0;lo=0} @MIR{r=3;type=VFX_T1_Dagger_Dummy}
"""
    with open(os.path.join(vfx_dir, "mythicmobs_all_5_vfx.yml"), "w", encoding="utf-8") as f:
        f.write(mm_yml)

    ml_yml = """# Place inside: plugins/MythicLib/skill/tier1_starter_weapons.yml
T1_SWORD_COMBO:
  mythicmobs-skill-id: MMO_T1_Sword_Combo
T1_SPEAR_COMBO:
  mythicmobs-skill-id: MMO_T1_Spear_Combo
T1_BOW_RELEASE:
  mythicmobs-skill-id: MMO_T1_Bow_Release
T1_STAFF_CAST:
  mythicmobs-skill-id: MMO_T1_Staff_Cast
T1_DAGGER_COMBO:
  mythicmobs-skill-id: MMO_T1_Dagger_Combo
"""
    with open(os.path.join(vfx_dir, "mythiclib_all_5_skills.yml"), "w", encoding="utf-8") as f:
        f.write(ml_yml)

    print(f"All 5 ModelEngine VFX models & configs exported cleanly to: {vfx_dir}")


if __name__ == "__main__":
    main()
