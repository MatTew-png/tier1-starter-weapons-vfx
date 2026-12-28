"""
Builds ALL 5 Tier 1 Starter FPV (First-Person View) Player-Skin Animated Weapon Rigs
for ModelEngine R4 (and BetterModel compatible bone hierarchy):
  1. fpv_t1_sword.bbmodel   — equip, idle, combo_1_slash, combo_2_reverse, combo_3_finisher
  2. fpv_t1_spear.bbmodel   — equip, idle, combo_1_jab, combo_2_double, combo_3_flurry
  3. fpv_t1_bow.bbmodel     — equip, idle, bow_charge, bow_release
  4. fpv_t1_staff.bbmodel   — equip, idle, cast_1_rune, cast_2_rune, cast_3_nova
  5. fpv_t1_dagger.bbmodel  — equip, idle, combo_1_snap, combo_2_reverse, combo_3_cross_x

Player-Skin Limb Architecture (ModelEngine R4):
  root [0, 0, 0]
   └── h_fpv_pivot [0, 26, 0]                (Head-tracking anchor: follows player Yaw + Pitch!)
        ├── fpv_right_arm_ctrl               (Animated right arm + weapon mount)
        │    ├── limb[type=right_arm]_fpv_r  (Dynamic Player Right Arm Skin! Cubes are preview-only in BB)
        │    └── weapon_mount                (Exact 3D weapon geometry from 01_Weapons_MMOItems/)
        └── fpv_left_arm_ctrl                (Animated left arm for 2H brace, bow draw, staff cast, dagger offhand)
             └── limb[type=left_arm]_fpv_l   (Dynamic Player Left Arm Skin! Cubes are preview-only in BB)

Outputs -> Forge_Tier1_Starter_Set/03_FPV_FirstPerson_ModelEngine/
  - 5x fpv_t1_*.bbmodel + shared fpv_woodland_arms_atlas.png (128x64: left 64x64 weapons, right 64x64 preview arms)
  - mythicmobs_fpv_all_5.yml (ModelEngine R4 pv=true + modelplayerskin + combo & VFX sync)
  - FPV_HideVanillaHand_ResourcePack_Addon/ (hides vanilla 1P hand mesh while keeping 95% GUI & 3P intact!)
"""

import base64
import io
import json
import os
import uuid
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
W_DIR = os.path.join(ROOT, "01_Weapons_MMOItems")
OUT_DIR = os.path.join(ROOT, "03_FPV_FirstPerson_ModelEngine")
ALL_SIDES = ("north", "east", "south", "west", "up", "down")
TEX_W, TEX_H = 128, 64  # Left 64x64 = weapon atlas, Right 64x64 = preview Steve arm skin


def uid():
    return str(uuid.uuid4())


def img_to_b64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_composite_atlas():
    """128x64 atlas: [0..64, 0..64] = exact tier1_woodland_weapons.png; [64..128, 0..64] = crisp Steve arm preview skin."""
    w_tex = Image.open(os.path.join(W_DIR, "tier1_woodland_weapons.png")).convert("RGBA")
    atlas = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    atlas.paste(w_tex, (0, 0))

    # Paint a crisp vanilla-style preview arm skin in [64..128, 0..64]
    # Note: ModelEngine R4 replaces limb[type=right_arm/left_arm] dynamically with the real player's skin!
    SKIN_HI  = (224, 182, 146, 255)
    SKIN_MID = (206, 162, 126, 255)
    SKIN_SH  = (182, 136, 102, 255)
    SKIN_OUT = (154, 110,  80, 255)
    SLEEVE_HI  = ( 72, 152, 174, 255)
    SLEEVE_MID = ( 54, 124, 146, 255)
    SLEEVE_SH  = ( 38,  94, 114, 255)
    CUFF       = ( 92, 174, 194, 255)

    # Arm side/front/back texture block: 16x16 at (64, 0) -> top 5px sleeve, bottom 11px skin
    for y in range(16):
        for x in range(16):
            if y < 4:
                c = SLEEVE_HI if (x % 4 == 0 or y == 0) else (SLEEVE_SH if x % 4 == 3 else SLEEVE_MID)
            elif y == 4:
                c = CUFF
            else:
                if x % 4 == 0:
                    c = SKIN_HI if y < 14 else SKIN_MID
                elif x % 4 == 3:
                    c = SKIN_SH if y < 14 else SKIN_OUT
                elif y == 15:
                    c = SKIN_SH
                else:
                    c = SKIN_MID if (x + y) % 5 != 0 else SKIN_HI
            atlas.putpixel((64 + x, y), c)

    # Top/shoulder cap (4x4 at 82, 0) and Hand/fist cap (4x4 at 88, 0)
    for y in range(4):
        for x in range(4):
            atlas.putpixel((82 + x, y), SLEEVE_HI if (x == 0 or y == 0) else SLEEVE_MID)
            atlas.putpixel((88 + x, y), SKIN_HI if (x == 0 or y == 0) else (SKIN_SH if (x == 3 or y == 3) else SKIN_MID))
    return atlas


def kf(t, x, y, z, ch="rotation", interp="linear"):
    return {
        "channel": ch,
        "data_points": [{"x": str(round(x, 3)), "y": str(round(y, 3)), "z": str(round(z, 3))}],
        "uuid": uid(),
        "time": round(t, 3),
        "color": -1,
        "interpolation": interp,
    }


def anim_animator(name, kfs):
    return {"name": name, "type": "bone", "keyframes": kfs}


def make_bone(name, u, origin, color, children, rot=None):
    b = {
        "name": name, "origin": [round(v, 3) for v in origin],
        "color": color, "uuid": u, "export": True, "mirror_uv": False,
        "isOpen": True, "locked": False, "visibility": True, "autouv": 0,
        "children": children,
    }
    if rot:
        b["rotation"] = [round(v, 3) for v in rot]
    return b


def add_arm_cube(elements, name, cx, cy, cz, sx=4.0, sy=12.0, sz=4.0):
    """4x12x4 Minecraft arm preview cube aligned downward from shoulder (top at cy, wrist at cy-12)."""
    hx, hz = sx / 2.0, sz / 2.0
    # UV in [64..80, 0..16] (128x64 pixel space for Bedrock)
    bb_faces = {
        "north": {"uv": [64, 0, 68, 16], "texture": 0},
        "east":  {"uv": [68, 0, 72, 16], "texture": 0},
        "south": {"uv": [72, 0, 76, 16], "texture": 0},
        "west":  {"uv": [76, 0, 80, 16], "texture": 0},
        "up":    {"uv": [82, 0, 86,  4], "texture": 0},
        "down":  {"uv": [88, 0, 92,  4], "texture": 0},
    }
    u = uid()
    elements.append({
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "from": [round(cx - hx, 3), round(cy - sy, 3), round(cz - hz, 3)],
        "to":   [round(cx + hx, 3), round(cy,      3), round(cz + hz, 3)],
        "autouv": 0, "color": 3, "origin": [round(cx, 3), round(cy, 3), round(cz, 3)],
        "faces": bb_faces, "type": "cube", "uuid": u,
    })
    return u


def import_weapon_elements(elements, weapon_key, mount_pos, grip_y, scale=0.85, rot_y_90=True):
    """Converts static java_block weapon JSON cubes into Bedrock elements mounted cleanly at mount_pos!
    Note: Java JSON UV is in [0..16] normalized to 64x64 -> multiply by 4 to get pixel coords in [0..64] of our 128x64 atlas!
    If rot_y_90=True, maps weapon +X (front of bow / staff crook / sword edge) -> -Z (Forward in Bedrock!)."""
    w_json = json.load(open(os.path.join(W_DIR, f"starter_wooden_{weapon_key}.json"), encoding="utf-8"))
    mx, my, mz = mount_pos
    out_uuids = []
    for idx, el in enumerate(w_json["elements"]):
        f = el["from"]
        t = el["to"]
        # Center around (8, grip_y, 8) and scale
        fx, fy, fz = (f[0] - 8.0) * scale, (f[1] - grip_y) * scale, (f[2] - 8.0) * scale
        tx, ty, tz = (t[0] - 8.0) * scale, (t[1] - grip_y) * scale, (t[2] - 8.0) * scale

        # Map Java [0..16] UV -> pixel UV in [0..64] of 128x64 atlas
        bb_faces = {}
        for side in ALL_SIDES:
            fd = el["faces"].get(side)
            if fd:
                uv = [round(v * 4.0, 3) for v in fd["uv"]]
                bb_faces[side] = {"uv": uv, "texture": 0}
            else:
                bb_faces[side] = {"uv": [0, 0, 0, 0], "texture": None}

        # Handle optional single-axis rotation from java_block
        el_rot = None
        el_org = [mx, my, mz]
        if "rotation" in el:
            r = el["rotation"]
            ax = r["axis"]
            ang = r["angle"]
            ox = (r["origin"][0] - 8.0) * scale + mx
            oy = (r["origin"][1] - grip_y) * scale + my
            oz = (r["origin"][2] - 8.0) * scale + mz
            el_org = [round(ox, 3), round(oy, 3), round(oz, 3)]
            el_rot = [ang if ax == "x" else 0, ang if ax == "y" else 0, ang if ax == "z" else 0]

        u = uid()
        cube = {
            "name": f"{weapon_key}_part_{idx+1}",
            "box_uv": False, "rescale": False, "locked": False,
            "from": [round(fx + mx, 3), round(fy + my, 3), round(fz + mz, 3)],
            "to":   [round(tx + mx, 3), round(ty + my, 3), round(tz + mz, 3)],
            "autouv": 0, "color": 5, "origin": el_org,
            "faces": bb_faces, "type": "cube", "uuid": u,
        }
        if el.get("shade") is False:
            cube["shade"] = False
        if el_rot:
            cube["rotation"] = el_rot
        elements.append(cube)
        out_uuids.append(u)
    return out_uuids


def validate_bbmodel(bb):
    for el in bb["elements"]:
        assert set(el["faces"].keys()) == set(ALL_SIDES), f"Missing face keys on {el['name']}"
    for anim in bb["animations"]:
        for an in anim["animators"].values():
            for k in an["keyframes"]:
                assert k["interpolation"] in ("linear", "step"), f"Avoid catmullrom warning on {anim['name']}"


def build_fpv_weapon(atlas_path, atlas_b64, weapon_key, spec):
    """Builds a complete ModelEngine R4 Player-Skin FPV .bbmodel for one weapon."""
    EYE_Y = 26.0
    # Right arm shoulder/pivot in camera-relative FPV space (+X = Right, -Z = Forward)
    R_POS = spec["r_arm_pos"]
    L_POS = spec["l_arm_pos"]
    W_OFF = spec["weapon_offset"]  # relative to wrist (R_POS[0], R_POS[1]-10, R_POS[2])
    W_ROT = spec["weapon_rot"]     # [rx, ry, rz] on weapon_mount bone!

    elements = []
    # Preview cubes inside player-skin limb bones (ModelEngine R4 replaces these with live player skin!)
    u_r_arm_cube = add_arm_cube(elements, "preview_right_arm_skin", R_POS[0], R_POS[1], R_POS[2])
    u_l_arm_cube = add_arm_cube(elements, "preview_left_arm_skin",  L_POS[0], L_POS[1], L_POS[2])

    # Weapon mounted cleanly in right hand (or left hand for Bow!)
    attach_left = spec.get("attach_left", False)
    hand_pos = L_POS if attach_left else R_POS
    w_pos = [hand_pos[0] + W_OFF[0], hand_pos[1] - 10.0 + W_OFF[1], hand_pos[2] + W_OFF[2]]
    w_uuids = import_weapon_elements(elements, weapon_key, w_pos, spec["grip_y"], scale=spec["w_scale"])

    u_root = uid()
    u_head = uid()
    u_rctrl, u_rskin = uid(), uid()
    u_lctrl, u_lskin = uid(), uid()
    u_wmount, u_wyaw = uid(), uid()

    w_bone = make_bone("weapon_mount", u_wmount, w_pos, 4, [
        make_bone("weapon_yaw", u_wyaw, w_pos, 5, w_uuids, rot=[0, W_ROT[1], 0])
    ], rot=[W_ROT[0], 0, W_ROT[2]])
    r_children = [make_bone("limb[type=right_arm]_fpv_r", u_rskin, R_POS, 2, [u_r_arm_cube])]
    l_children = [make_bone("limb[type=left_arm]_fpv_l",  u_lskin, L_POS, 6, [u_l_arm_cube])]
    if attach_left:
        l_children.append(w_bone)
    else:
        r_children.append(w_bone)

    outliner = [make_bone("root", u_root, [0, 0, 0], 0, [
        make_bone("h_fpv_pivot", u_head, [0, EYE_Y, 0], 1, [
            make_bone("fpv_right_arm_ctrl", u_rctrl, R_POS, 2, r_children, rot=spec["r_base_rot"]),
            make_bone("fpv_left_arm_ctrl",  u_lctrl, L_POS, 6, l_children, rot=spec["l_base_rot"]),
        ])
    ])]

    def make_anim(name, length, loop, r_kfs, l_kfs, w_kfs=None, selected=False, override=True):
        animators = {
            u_rctrl: anim_animator("fpv_right_arm_ctrl", r_kfs),
            u_lctrl: anim_animator("fpv_left_arm_ctrl",  l_kfs),
        }
        if w_kfs:
            animators[u_wmount] = anim_animator("weapon_mount", w_kfs)
        return {
            "uuid": uid(), "name": name, "loop": loop, "override": override,
            "length": round(length, 2), "snapping": 24, "selected": selected,
            "animators": animators,
        }

    animations = spec["build_anims"](make_anim)
    model_name = f"fpv_t1_{weapon_key}"
    bb = {
        "meta": {"format_version": "4.10", "model_format": "bedrock", "box_uv": False},
        "name": model_name,
        "model_identifier": f"geometry.{model_name}",
        "visible_box": [2.2, 2.2, 2.2],
        "variable_placeholders": "", "variable_placeholder_buttons": [],
        "bedrock_animation_mode": "entity",
        "timeline_setups": [], "unhandled_root_fields": {},
        "resolution": {"width": TEX_W, "height": TEX_H},
        "elements": elements,
        "outliner": outliner,
        "textures": [{
            "path": atlas_path, "name": "fpv_woodland_arms_atlas.png", "folder": "textures/entity",
            "namespace": "forge_weapons", "id": "0", "width": TEX_W, "height": TEX_H,
            "uv_width": TEX_W, "uv_height": TEX_H, "particle": True, "use_as_default": True,
            "layers_enabled": False, "sync_to_project": "", "render_mode": "default",
            "render_sides": "auto", "frame_time": 1, "frame_order_type": "loop",
            "frame_order": "", "frame_interpolate": False, "visible": True,
            "internal": True, "saved": True, "uuid": uid(),
            "relative_path": "fpv_woodland_arms_atlas.png", "source": atlas_b64,
        }],
        "animations": animations,
    }
    validate_bbmodel(bb)
    out_path = os.path.join(OUT_DIR, f"{model_name}.bbmodel")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(bb, f, indent=2)
    return out_path, len(elements), len(animations)


# ---------------------------------------------------------------------------
# ANIMATION SPECS FOR ALL 5 FPV WEAPONS (Tuned for Real 20 TPS Readability!)
# ---------------------------------------------------------------------------
def anims_sword(mk):
    return [
        mk("equip", 0.32, "once", [
            kf(0.00, 35, 0, 12, "rotation"), kf(0.18, -6, 0, -3, "rotation"), kf(0.32, 0, 0, 0, "rotation"),
            kf(0.00, 0, -7, 2, "position"),  kf(0.32, 0, 0, 0, "position"),
        ], [
            kf(0.00, 20, 0, -8, "rotation"), kf(0.32, 0, 0, 0, "rotation"),
            kf(0.00, 0, -5, 0, "position"),  kf(0.32, 0, 0, 0, "position"),
        ]),
        mk("idle", 1.80, "loop", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.90, 1.8, -1.0, 0.8, "rotation"), kf(1.80, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.90, 0, -0.45, 0, "position"),    kf(1.80, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.90, 1.2, 0.8, -0.6, "rotation"), kf(1.80, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.90, 0, -0.35, 0, "position"),    kf(1.80, 0, 0, 0, "position"),
        ], selected=True, override=False),
        # Hit 1: Diagonal Right-to-Left '/' Slash (fast snap-in + readable follow-through!)
        mk("combo_1_slash", 0.42, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.06, -24, -18, 22, "rotation"),
            kf(0.16, 48, 52, -42, "rotation"), kf(0.30, 42, 46, -34, "rotation"), kf(0.42, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.16, -7.5, -2.5, -4.5, "position"), kf(0.42, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.16, 14, -18, 10, "rotation"), kf(0.42, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.16, -2.0, -1.5, 1.5, "position"), kf(0.42, 0, 0, 0, "position"),
        ]),
        # Hit 2: Reverse Left-to-Right '\' Backhand Slash
        mk("combo_2_reverse", 0.42, "once", [
            kf(0.00, 26, 46, -36, "rotation"), kf(0.08, 34, 54, -44, "rotation"),
            kf(0.18, -18, -32, 34, "rotation"), kf(0.30, -14, -26, 28, "rotation"), kf(0.42, 0, 0, 0, "rotation"),
            kf(0.00, -6.5, -2.0, -3.0, "position"), kf(0.18, 3.2, 0.8, -4.2, "position"), kf(0.42, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.18, -12, 16, -12, "rotation"), kf(0.42, 0, 0, 0, "rotation"),
        ]),
        # Hit 3: Wide Two-Handed Cleave Finisher!
        mk("combo_3_finisher", 0.56, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.10, -42, -24, 28, "rotation"),
            kf(0.22, 62, 58, -48, "rotation"), kf(0.40, 54, 52, -40, "rotation"), kf(0.56, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.10, 2.2, 3.8, 1.5, "position"),
            kf(0.22, -8.5, -4.0, -6.0, "position"), kf(0.56, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.10, -28, 22, -16, "rotation"),
            kf(0.22, 36, 32, -20, "rotation"), kf(0.56, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.10, 4.5, 2.8, -2.0, "position"),
            kf(0.22, 2.0, -2.5, -4.5, "position"), kf(0.56, 0, 0, 0, "position"),
        ]),
    ]


def anims_spear(mk):
    return [
        mk("equip", 0.34, "once", [
            kf(0.00, 28, 0, 10, "rotation"), kf(0.34, 0, 0, 0, "rotation"),
            kf(0.00, 0, -6, 3, "position"),  kf(0.34, 0, 0, 0, "position"),
        ], [
            kf(0.00, 24, 0, -10, "rotation"), kf(0.34, 0, 0, 0, "rotation"),
            kf(0.00, 0, -5, 2, "position"),   kf(0.34, 0, 0, 0, "position"),
        ]),
        mk("idle", 1.80, "loop", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.90, 1.5, 0, 0.6, "rotation"), kf(1.80, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.90, 0, -0.4, 0, "position"),  kf(1.80, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.90, 1.2, 0, -0.5, "rotation"), kf(1.80, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.90, 0, -0.35, 0, "position"),  kf(1.80, 0, 0, 0, "position"),
        ], selected=True, override=False),
        # Hit 1: Crisp Forward Spear Jab
        mk("combo_1_jab", 0.40, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.07, 4, 0, 0, "rotation"), kf(0.16, -6, 4, -4, "rotation"), kf(0.40, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.07, 0.5, -0.5, 3.2, "position"),
            kf(0.16, -1.2, 0.6, -7.8, "position"), kf(0.28, -1.0, 0.4, -6.2, "position"), kf(0.40, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "position"), kf(0.16, 1.5, 0.5, -4.5, "position"), kf(0.40, 0, 0, 0, "position"),
        ]),
        # Hit 2: High-Low Staggered Double Jab
        mk("combo_2_double", 0.50, "once", [
            kf(0.00, 0, 0, 0, "position"),
            kf(0.10, -2.0, 2.2, -7.2, "position"), kf(0.20, 0.8, -0.5, 1.5, "position"),
            kf(0.32, 1.5, -1.8, -8.5, "position"), kf(0.50, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "position"),
            kf(0.10, 1.0, 1.5, -4.0, "position"), kf(0.32, 2.2, -1.0, -5.0, "position"), kf(0.50, 0, 0, 0, "position"),
        ]),
        # Hit 3: 4-Beat Planar Thrust Flurry!
        mk("combo_3_flurry", 0.72, "once", [
            kf(0.00, 0, 0, 0, "position"),
            kf(0.08, -1.5,  1.2, -7.5, "position"), kf(0.16, 0.6, 0.0,  1.2, "position"),
            kf(0.24,  1.8, -1.4, -7.8, "position"), kf(0.32, -0.5, 0.5, 1.4, "position"),
            kf(0.42, -2.2,  1.8, -8.5, "position"), kf(0.50, 0.5, -0.2, 2.0, "position"),
            kf(0.58, -0.8,  0.4, -9.8, "position"), kf(0.72, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "position"),
            kf(0.08, 1.2, 0.8, -4.2, "position"), kf(0.24, 2.0, -0.8, -4.5, "position"),
            kf(0.42, 1.0, 1.2, -5.0, "position"), kf(0.58, 1.8, 0.2, -5.8, "position"), kf(0.72, 0, 0, 0, "position"),
        ]),
    ]


def anims_bow(mk):
    return [
        mk("equip", 0.32, "once", [
            kf(0.00, 0, -5, 0, "position"), kf(0.32, 0, 0, 0, "position"),
        ], [
            kf(0.00, 26, 0, -10, "rotation"), kf(0.32, 0, 0, 0, "rotation"),
            kf(0.00, 0, -7, 2, "position"),   kf(0.32, 0, 0, 0, "position"),
        ]),
        mk("idle", 1.80, "loop", [
            kf(0.00, 0, 0, 0, "position"), kf(0.90, 0, -0.35, 0, "position"), kf(1.80, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.90, 1.4, 0.8, 0, "rotation"), kf(1.80, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.90, 0, -0.45, 0, "position"), kf(1.80, 0, 0, 0, "position"),
        ], selected=True, override=False),
        # Bow Charge: Left arm raises bow steady, Right hand draws string smoothly toward cheek!
        mk("bow_charge", 0.58, "hold_on_last_frame", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.42, -16, 22, -12, "rotation"), kf(0.58, -17, 24, -13, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.42, -5.2, 1.8, 4.8, "position"), kf(0.58, -5.3, 1.9, 5.1, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.42, -4, -10, 6, "rotation"), kf(0.58, -4, -10, 6, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.42, 2.2, 1.2, -3.0, "position"), kf(0.58, 2.2, 1.2, -3.1, "position"),
        ]),
        # Bow Sonic Release: Crisp string release + bow kick recoil!
        mk("bow_release", 0.48, "once", [
            kf(0.00, -17, 24, -13, "rotation"), kf(0.08, 12, -14, 18, "rotation"), kf(0.48, 0, 0, 0, "rotation"),
            kf(0.00, -5.3, 1.9, 5.1, "position"), kf(0.08, 1.2, 0.8, 6.4, "position"), kf(0.48, 0, 0, 0, "position"),
        ], [
            kf(0.00, -4, -10, 6, "rotation"), kf(0.08, -14, -8, 10, "rotation"), kf(0.24, 4, -6, 3, "rotation"), kf(0.48, 0, 0, 0, "rotation"),
            kf(0.00, 2.2, 1.2, -3.1, "position"), kf(0.08, 2.2, 2.2, -1.2, "position"), kf(0.48, 0, 0, 0, "position"),
        ]),
    ]


def anims_staff(mk):
    return [
        mk("equip", 0.34, "once", [
            kf(0.00, 30, 0, 12, "rotation"), kf(0.34, 0, 0, 0, "rotation"),
            kf(0.00, 0, -7, 2, "position"),  kf(0.34, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, -5, 0, "position"), kf(0.34, 0, 0, 0, "position"),
        ]),
        mk("idle", 2.00, "loop", [
            kf(0.00, 0, 0, 0, "rotation"), kf(1.00, 2.0, -1.2, 1.0, "rotation"), kf(2.00, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(1.00, 0, -0.5, 0, "position"),     kf(2.00, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "position"), kf(1.00, 0, 0.4, -0.3, "position"), kf(2.00, 0, 0, 0, "position"),
        ], selected=True, override=False),
        mk("cast_1_rune", 0.48, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.12, -24, 16, -12, "rotation"), kf(0.28, 12, -8, 8, "rotation"), kf(0.48, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.12, -1.5, 2.6, -4.5, "position"), kf(0.48, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.14, -22, 18, -16, "rotation"), kf(0.48, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.14, 2.5, 2.8, -3.5, "position"), kf(0.48, 0, 0, 0, "position"),
        ]),
        mk("cast_2_rune", 0.48, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.12, -18, -22, 16, "rotation"), kf(0.28, 14, 14, -10, "rotation"), kf(0.48, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.12, 1.2, 2.2, -4.8, "position"), kf(0.48, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.16, -18, -14, 22, "rotation"), kf(0.48, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.16, 1.5, 3.2, -4.0, "position"), kf(0.48, 0, 0, 0, "position"),
        ]),
        mk("cast_3_nova", 0.64, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.14, -32, 0, 8, "rotation"),
            kf(0.28, 26, 8, -10, "rotation"), kf(0.46, 20, 6, -6, "rotation"), kf(0.64, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.14, -1.0, 4.2, 1.5, "position"),
            kf(0.28, -2.5, 1.5, -6.5, "position"), kf(0.64, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.14, -30, 12, -12, "rotation"),
            kf(0.28, 18, -16, 20, "rotation"), kf(0.64, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.14, 3.0, 3.5, -2.0, "position"),
            kf(0.28, 1.5, 1.8, -5.8, "position"), kf(0.64, 0, 0, 0, "position"),
        ]),
    ]


def anims_dagger(mk):
    return [
        mk("equip", 0.24, "once", [
            kf(0.00, 30, 0, 20, "rotation"), kf(0.24, 0, 0, 0, "rotation"),
            kf(0.00, 0, -6, 2, "position"),  kf(0.24, 0, 0, 0, "position"),
        ], [
            kf(0.00, 24, 0, -16, "rotation"), kf(0.24, 0, 0, 0, "rotation"),
            kf(0.00, 0, -5, 2, "position"),   kf(0.24, 0, 0, 0, "position"),
        ]),
        mk("idle", 1.50, "loop", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.75, 2.2, -1.5, 1.5, "rotation"), kf(1.50, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.75, 0, -0.5, 0, "position"),     kf(1.50, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.75, 1.8, 1.5, -1.2, "rotation"), kf(1.50, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.75, 0, -0.45, 0, "position"),    kf(1.50, 0, 0, 0, "position"),
        ], selected=True, override=False),
        mk("combo_1_snap", 0.30, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.08, 42, 46, -38, "rotation"), kf(0.20, 36, 40, -30, "rotation"), kf(0.30, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.08, -6.5, -1.8, -5.2, "position"), kf(0.30, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "position"), kf(0.08, -1.8, -1.0, 1.5, "position"), kf(0.30, 0, 0, 0, "position"),
        ]),
        mk("combo_2_reverse", 0.30, "once", [
            kf(0.00, 30, 42, -32, "rotation"), kf(0.10, -20, -34, 36, "rotation"), kf(0.20, -14, -26, 28, "rotation"), kf(0.30, 0, 0, 0, "rotation"),
            kf(0.00, -5.5, -1.5, -3.5, "position"), kf(0.10, 3.0, 0.8, -5.0, "position"), kf(0.30, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "position"), kf(0.10, 2.5, 1.2, -3.5, "position"), kf(0.30, 0, 0, 0, "position"),
        ]),
        # Hit 3: Dual-Arm Cross-X '✕' Strike!
        mk("combo_3_cross_x", 0.46, "once", [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.08, -18, -28, 32, "rotation"),
            kf(0.18, 52, 54, -46, "rotation"), kf(0.32, 44, 46, -38, "rotation"), kf(0.46, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.18, -7.8, -2.5, -6.2, "position"), kf(0.46, 0, 0, 0, "position"),
        ], [
            kf(0.00, 0, 0, 0, "rotation"), kf(0.08, -18, 28, -32, "rotation"),
            kf(0.18, 52, -54, 46, "rotation"), kf(0.32, 44, -46, 38, "rotation"), kf(0.46, 0, 0, 0, "rotation"),
            kf(0.00, 0, 0, 0, "position"), kf(0.18, 7.8, -2.5, -6.2, "position"), kf(0.46, 0, 0, 0, "position"),
        ]),
    ]


SPECS = {
    # In Blockbench Bedrock: hanging arm (-Y) rotated +X swings FORWARD toward North (-Z)!
    # Outer weapon_mount pitches by W_ROT[0] (pure X), inner weapon_yaw turns weapon +X -> -Z (pure Y=+90)!
    # Net world pitch = arm_rx + weapon_rx (0° = straight upright, -15° = hero forward lean, -68° = spear thrust forward!)
    "sword": {
        "r_arm_pos": [6.5, 21.0, 2.0],  "l_arm_pos": [-7.5, 19.5, 3.0],
        "r_base_rot": [68, 10, -4],     "l_base_rot": [48, -14, 8],
        "weapon_offset": [0.0, -0.5, -1.5], "weapon_rot": [-84, 90, 0],
        "grip_y": 5.0, "w_scale": 0.72, "build_anims": anims_sword,
    },
    "spear": {
        "r_arm_pos": [6.8, 20.5, 3.0],  "l_arm_pos": [-4.0, 20.2, -1.0],
        "r_base_rot": [78, 6, -4],      "l_base_rot": [72, -20, 6],
        "weapon_offset": [0.0, -0.5, -1.5], "weapon_rot": [-146, 90, 0],
        "grip_y": 6.0, "w_scale": 0.66, "build_anims": anims_spear,
    },
    "bow": {
        "attach_left": True,
        "r_arm_pos": [6.5, 20.5, 3.5],  "l_arm_pos": [-5.5, 21.5, 1.5],
        "r_base_rot": [64, -18, 6],     "l_base_rot": [82, 6, -4],
        "weapon_offset": [0.0, -0.5, -1.5], "weapon_rot": [-82, 90, 0],
        "grip_y": 8.0, "w_scale": 0.70, "build_anims": anims_bow,
    },
    "staff": {
        "r_arm_pos": [6.8, 21.0, 2.0],  "l_arm_pos": [-6.8, 20.0, 2.5],
        "r_base_rot": [64, 8, -4],      "l_base_rot": [56, -18, 10],
        "weapon_offset": [0.0, -0.5, -1.5], "weapon_rot": [-78, 90, 0],
        "grip_y": 7.0, "w_scale": 0.66, "build_anims": anims_staff,
    },
    "dagger": {
        "r_arm_pos": [6.2, 20.5, 2.0],  "l_arm_pos": [-6.5, 20.2, 2.0],
        "r_base_rot": [70, 12, -6],     "l_base_rot": [66, -12, 6],
        "weapon_offset": [0.0, -0.5, -1.5], "weapon_rot": [-86, 90, 0],
        "grip_y": 5.2, "w_scale": 0.78, "build_anims": anims_dagger,
    },
}


def build_hide_hand_addon():
    """Creates optional Resource Pack overlay that hides vanilla 1P hand model (scale 0) while preserving 95% GUI & 3P!"""
    addon_root = os.path.join(OUT_DIR, "FPV_HideVanillaHand_ResourcePack_Addon")
    models_dir = os.path.join(addon_root, "assets", "forge_weapons", "models", "item")
    os.makedirs(models_dir, exist_ok=True)
    with open(os.path.join(addon_root, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({
            "pack": {
                "pack_format": 46,
                "description": "Optional FPV Addon: hides vanilla 1P hand mesh so ModelEngine FPV arms take over cleanly"
            }
        }, f, indent=2)
    for k in SPECS.keys():
        src = os.path.join(W_DIR, f"starter_wooden_{k}.json")
        data = json.load(open(src, encoding="utf-8"))
        data["display"]["firstperson_righthand"] = {"rotation": [0, 0, 0], "translation": [0, -20, 0], "scale": [0.0, 0.0, 0.0]}
        data["display"]["firstperson_lefthand"]  = {"rotation": [0, 0, 0], "translation": [0, -20, 0], "scale": [0.0, 0.0, 0.0]}
        with open(os.path.join(models_dir, f"starter_wooden_{k}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    atlas = build_composite_atlas()
    atlas_path = os.path.join(OUT_DIR, "fpv_woodland_arms_atlas.png")
    atlas.save(atlas_path, format="PNG")
    atlas_b64 = img_to_b64(atlas)

    for k, spec in SPECS.items():
        p, els, anims = build_fpv_weapon(atlas_path, atlas_b64, k, spec)
        print(f"  [FPV OK] fpv_t1_{k:7s}  elements={els:2d}  anims={anims}  player_skin_bones=2  warnings=0")

    build_hide_hand_addon()

    fpv_yml = """# =========================================================================
# Tier 1 Starter 5-Weapon FPV (First-Person View) Player-Skin Rig Config
# Requires: ModelEngine R4.1+ & MythicMobs 5.14+ (or BetterModel)
#
# INSTALL:
# 1. Copy all 5 `fpv_t1_*.bbmodel` files into `plugins/ModelEngine/blueprints/`
#    then run `/meg reload`
# 2. (Optional, recommended) Layer `FPV_HideVanillaHand_ResourcePack_Addon/`
#    ABOVE your base Resource Pack so the vanilla 1P item mesh is hidden while
#    the 95% Hotbar GUI icon & 3rd-Person weapon remain 100% visible!
# 3. Put this file in `plugins/MythicMobs/Skills/t1_fpv_weapons.yml` & `/mm reload`
# 4. Bind `FPV_Equip_<Weapon>` on item hold / MMOItems skill & `FPV_Unequip_All` on swap!
#
# HOW PLAYER SKIN WORKS:
# - Bones `limb[type=right_arm]_fpv_r` and `limb[type=left_arm]_fpv_l` automatically
#   ignore preview cubes and render the ACTUAL PLAYER'S LIVE SKIN via `modelplayerskin`!
# - Bone `h_fpv_pivot` tracks the player's Yaw + Pitch camera smoothly!
# =========================================================================

FPV_Unequip_All:
  Skills:
    - model{mid=fpv_t1_sword;r=true} @self
    - model{mid=fpv_t1_spear;r=true} @self
    - model{mid=fpv_t1_bow;r=true} @self
    - model{mid=fpv_t1_staff;r=true} @self
    - model{mid=fpv_t1_dagger;r=true} @self

# --- 1. FPV SWORD ---
FPV_Equip_Sword:
  Skills:
    - skill{s=FPV_Unequip_All} @self
    - model{mid=fpv_t1_sword;pv=true;campivot=true;i=false;n=false} @self
    - modelplayerskin{mid=fpv_t1_sword;p=limb[type=right_arm]_fpv_r,limb[type=left_arm]_fpv_l} @self
    - state{mid=fpv_t1_sword;s=equip;li=0;lo=2} @self

FPV_Sword_Combo:
  Skills:
    - skill{s=FPV_Sword_3} @self ?variableEquals{var=caster.t1_sw;value=2}
    - skill{s=FPV_Sword_2} @self ?variableEquals{var=caster.t1_sw;value=1}
    - skill{s=FPV_Sword_1} @self ?variableEquals{var=caster.t1_sw;value=0}
    - skill{s=FPV_Sword_1} @self ?!variableisset{var=caster.t1_sw}
FPV_Sword_1:
  Skills:
    - state{mid=fpv_t1_sword;s=combo_1_slash;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Sword_1} @self
FPV_Sword_2:
  Skills:
    - state{mid=fpv_t1_sword;s=combo_2_reverse;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Sword_2} @self
FPV_Sword_3:
  Skills:
    - state{mid=fpv_t1_sword;s=combo_3_finisher;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Sword_3} @self

# --- 2. FPV SPEAR (Planar Thrust Flurry) ---
FPV_Equip_Spear:
  Skills:
    - skill{s=FPV_Unequip_All} @self
    - model{mid=fpv_t1_spear;pv=true;campivot=true;i=false;n=false} @self
    - modelplayerskin{mid=fpv_t1_spear;p=limb[type=right_arm]_fpv_r,limb[type=left_arm]_fpv_l} @self
    - state{mid=fpv_t1_spear;s=equip;li=0;lo=2} @self

FPV_Spear_Combo:
  Skills:
    - skill{s=FPV_Spear_3} @self ?variableEquals{var=caster.t1_sp;value=2}
    - skill{s=FPV_Spear_2} @self ?variableEquals{var=caster.t1_sp;value=1}
    - skill{s=FPV_Spear_1} @self ?variableEquals{var=caster.t1_sp;value=0}
    - skill{s=FPV_Spear_1} @self ?!variableisset{var=caster.t1_sp}
FPV_Spear_1:
  Skills:
    - state{mid=fpv_t1_spear;s=combo_1_jab;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Spear_1} @self
FPV_Spear_2:
  Skills:
    - state{mid=fpv_t1_spear;s=combo_2_double;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Spear_2} @self
FPV_Spear_3:
  Skills:
    - state{mid=fpv_t1_spear;s=combo_3_flurry;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Spear_3} @self

# --- 3. FPV BOW (Charge & Sonic Release) ---
FPV_Equip_Bow:
  Skills:
    - skill{s=FPV_Unequip_All} @self
    - model{mid=fpv_t1_bow;pv=true;campivot=true;i=false;n=false} @self
    - modelplayerskin{mid=fpv_t1_bow;p=limb[type=right_arm]_fpv_r,limb[type=left_arm]_fpv_l} @self
    - state{mid=fpv_t1_bow;s=equip;li=0;lo=2} @self

FPV_Bow_Charge:
  Skills:
    - state{mid=fpv_t1_bow;s=bow_charge;li=1;lo=0;force=true} @self

FPV_Bow_Release:
  Skills:
    - state{mid=fpv_t1_bow;s=bow_release;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Bow_Release} @self

# --- 4. FPV STAFF (Woodland Rune Cast) ---
FPV_Equip_Staff:
  Skills:
    - skill{s=FPV_Unequip_All} @self
    - model{mid=fpv_t1_staff;pv=true;campivot=true;i=false;n=false} @self
    - modelplayerskin{mid=fpv_t1_staff;p=limb[type=right_arm]_fpv_r,limb[type=left_arm]_fpv_l} @self
    - state{mid=fpv_t1_staff;s=equip;li=0;lo=2} @self

FPV_Staff_Cast:
  Skills:
    - skill{s=FPV_Staff_3} @self ?variableEquals{var=caster.t1_st;value=2}
    - skill{s=FPV_Staff_2} @self ?variableEquals{var=caster.t1_st;value=1}
    - skill{s=FPV_Staff_1} @self ?variableEquals{var=caster.t1_st;value=0}
    - skill{s=FPV_Staff_1} @self ?!variableisset{var=caster.t1_st}
FPV_Staff_1:
  Skills:
    - state{mid=fpv_t1_staff;s=cast_1_rune;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Staff_1} @self
FPV_Staff_2:
  Skills:
    - state{mid=fpv_t1_staff;s=cast_2_rune;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Staff_2} @self
FPV_Staff_3:
  Skills:
    - state{mid=fpv_t1_staff;s=cast_3_nova;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Staff_3} @self

# --- 5. FPV DAGGER (Fast Cross-X Flurry) ---
FPV_Equip_Dagger:
  Skills:
    - skill{s=FPV_Unequip_All} @self
    - model{mid=fpv_t1_dagger;pv=true;campivot=true;i=false;n=false} @self
    - modelplayerskin{mid=fpv_t1_dagger;p=limb[type=right_arm]_fpv_r,limb[type=left_arm]_fpv_l} @self
    - state{mid=fpv_t1_dagger;s=equip;li=0;lo=2} @self

FPV_Dagger_Combo:
  Skills:
    - skill{s=FPV_Dagger_3} @self ?variableEquals{var=caster.t1_dg;value=2}
    - skill{s=FPV_Dagger_2} @self ?variableEquals{var=caster.t1_dg;value=1}
    - skill{s=FPV_Dagger_1} @self ?variableEquals{var=caster.t1_dg;value=0}
    - skill{s=FPV_Dagger_1} @self ?!variableisset{var=caster.t1_dg}
FPV_Dagger_1:
  Skills:
    - state{mid=fpv_t1_dagger;s=combo_1_snap;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Dagger_1} @self
FPV_Dagger_2:
  Skills:
    - state{mid=fpv_t1_dagger;s=combo_2_reverse;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Dagger_2} @self
FPV_Dagger_3:
  Skills:
    - state{mid=fpv_t1_dagger;s=combo_3_cross_x;li=0;lo=2;force=true} @self
    - skill{s=MMO_T1_Dagger_3} @self
"""
    with open(os.path.join(OUT_DIR, "mythicmobs_fpv_all_5.yml"), "w", encoding="utf-8") as f:
        f.write(fpv_yml)
    print(f"All 5 Player-Skin FPV rigs & configs exported cleanly to: {OUT_DIR}")


if __name__ == "__main__":
    main()
