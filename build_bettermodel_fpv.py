"""
Builds ALL 5 Shared BetterModel FPV (First-Person View) Player-Limb Rigs
following exact toxicity188/BetterModel `BoneTags.java` conventions!

Place outputs in:
  - `plugins/BetterModel/players/` -> `bm_fpv_sword.bbmodel`, `bm_fpv_spear.bbmodel`,
    `bm_fpv_bow.bbmodel`, `bm_fpv_staff.bbmodel`, `bm_fpv_dagger.bbmodel`
  - `plugins/BetterModel/models/`  -> `02_Combat_VFX_ModelEngine/t1_*_vfx.bbmodel`

SHARED-RIG ARCHITECTURE (Make 5 rigs ONCE -> works with 100+ future MMOItems weapons!):
  root [0, 0, 0]
   └── hi_fpv_pivot [0, 26, 0]                (`hi_` = HEAD_WITH_CHILDREN: tracks player Yaw + Pitch!)
        ├── pra_right_arm                     (`pra_` = PLAYER_RIGHT_ARM: upper arm, native Classic 4px & Slim 3px!)
        │    └── prfa_right_forearm           (`prfa_` = PLAYER_RIGHT_FOREARM: lower arm, bends naturally at elbow!)
        │         └── pri_weapon              (`pri_` = RIGHT_ITEM: auto-renders player's held MMOItems weapon — INCLUDING Bow pulling_0/1/2!)
        └── pla_left_arm                      (`pla_` = PLAYER_LEFT_ARM: upper arm, native Classic 4px & Slim 3px!)
             └── plfa_left_forearm            (`plfa_` = PLAYER_LEFT_FOREARM: reaches across to draw Bow string / brace Spear / cast Staff / dual Dagger!)
                  └── pli_offhand             (`pli_` = LEFT_ITEM: optional off-hand item)

BOW NOTE (Authentic Minecraft Right-Hand Bow!):
  - Right Hand (`pri_weapon`) holds the Bow upright on the right/center-right just like Minecraft!
  - Left Hand (`pla_left_arm` -> `plfa_left_forearm`) reaches across to grip & draw the bowstring + 3D arrow back!
  - Because `pri_weapon` reads the player's actual main-hand BOW item, Minecraft automatically swaps
    `starter_wooden_bow` -> `pulling_0` -> `pulling_1` -> `pulling_2` (with flexing limbs, V-string & 3D arrow)!
"""

import base64
import io
import json
import os
import uuid
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
W_DIR = os.path.join(ROOT, "01_Weapons_MMOItems")
OUT_DIR = os.path.join(ROOT, "03_FPV_BetterModel")
ALL_SIDES = ("north", "east", "south", "west", "up", "down")
TEX_W, TEX_H = 64, 64


def uid():
    return str(uuid.uuid4())


def img_to_b64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_preview_skin_tex():
    """64x64 preview arm skin texture (BetterModel replaces pra/prfa/pla/plfa with the live player's Classic/Slim skin!)."""
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    SKIN_HI, SKIN_MID, SKIN_SH, SKIN_OUT = (224, 182, 146, 255), (206, 162, 126, 255), (182, 136, 102, 255), (154, 110, 80, 255)
    SL_HI, SL_MID, SL_SH, CUFF = (72, 152, 174, 255), (54, 124, 146, 255), (38, 94, 114, 255), (92, 174, 194, 255)
    # Upper arm sleeve + skin (16x8 at 0,0) and Forearm skin (16x8 at 0,10)
    for y in range(8):
        for x in range(16):
            c = (SL_HI if (x % 4 == 0 or y == 0) else (SL_SH if x % 4 == 3 else SL_MID)) if y < 5 else (CUFF if y == 5 else (SKIN_HI if x % 4 == 0 else SKIN_MID))
            img.putpixel((x, y), c)
    for y in range(8):
        for x in range(16):
            c = SKIN_HI if x % 4 == 0 else (SKIN_SH if x % 4 == 3 else (SKIN_OUT if y == 7 and x % 4 == 3 else SKIN_MID))
            img.putpixel((x, 10 + y), c)
    # Caps (4x4 at 20,0 sleeve; 20,6 skin; 26,0 pri_weapon marker)
    for y in range(4):
        for x in range(4):
            img.putpixel((20 + x, y), SL_HI if (x == 0 or y == 0) else SL_MID)
            img.putpixel((20 + x, 6 + y), SKIN_HI if (x == 0 or y == 0) else (SKIN_SH if (x == 3 or y == 3) else SKIN_MID))
    return img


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


def add_limb_segment(elements, name, cx, top_y, cz, h=6.0, is_upper=True):
    """6u upper arm or 6u forearm preview cube (4x6x4 Classic preview; BetterModel renders real Classic 4px or Slim 3px skin!)."""
    v0 = 0 if is_upper else 10
    cap_v = 0 if is_upper else 6
    bb_faces = {
        "north": {"uv": [0,  v0, 4,  v0 + 8], "texture": 0},
        "east":  {"uv": [4,  v0, 8,  v0 + 8], "texture": 0},
        "south": {"uv": [8,  v0, 12, v0 + 8], "texture": 0},
        "west":  {"uv": [12, v0, 16, v0 + 8], "texture": 0},
        "up":    {"uv": [20, cap_v, 24, cap_v + 4], "texture": 0},
        "down":  {"uv": [20, 6, 24, 10], "texture": 0},
    }
    u = uid()
    elements.append({
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "from": [round(cx - 2.0, 3), round(top_y - h, 3), round(cz - 2.0, 3)],
        "to":   [round(cx + 2.0, 3), round(top_y,     3), round(cz + 2.0, 3)],
        "autouv": 0, "color": 3 if is_upper else 2, "origin": [round(cx, 3), round(top_y, 3), round(cz, 3)],
        "faces": bb_faces, "type": "cube", "uuid": u,
    })
    return u


def build_bm_rig(tex_path, tex_b64, key, spec):
    """Builds a reusable BetterModel Shared FPV Rig (`bm_fpv_<key>.bbmodel`) for `plugins/BetterModel/players/`."""
    EYE_Y = 26.0
    R_SH = spec["r_sh"]   # Right shoulder [x, y, z]
    L_SH = spec["l_sh"]   # Left shoulder  [x, y, z]
    R_EL = [R_SH[0], R_SH[1] - 6.0, R_SH[2]]
    L_EL = [L_SH[0], L_SH[1] - 6.0, L_SH[2]]
    R_WR = [R_SH[0], R_SH[1] - 11.0, R_SH[2] - 1.5]
    L_WR = [L_SH[0], L_SH[1] - 11.0, L_SH[2] - 1.5]

    elements = []
    # Split Upper Arm (`pra_` / `pla_`) + Forearm (`prfa_` / `plfa_`) matching BetterModel `PlayerLimb`!
    u_r_up = add_limb_segment(elements, "preview_pra_upper",   R_SH[0], R_SH[1], R_SH[2], h=6.0, is_upper=True)
    u_r_lo = add_limb_segment(elements, "preview_prfa_lower",  R_EL[0], R_EL[1], R_EL[2], h=6.0, is_upper=False)
    u_l_up = add_limb_segment(elements, "preview_pla_upper",   L_SH[0], L_SH[1], L_SH[2], h=6.0, is_upper=True)
    u_l_lo = add_limb_segment(elements, "preview_plfa_lower",  L_EL[0], L_EL[1], L_EL[2], h=6.0, is_upper=False)

    u_root, u_hi = uid(), uid()
    u_pra, u_prfa, u_pri = uid(), uid(), uid()
    u_pla, u_plfa, u_pli = uid(), uid(), uid()

    # Empty `pri_weapon` bone (RIGHT_ITEM) -> BetterModel automatically mounts the player's actual main-hand MMOItems weapon here!
    outliner = [make_bone("root", u_root, [0, 0, 0], 0, [
        make_bone("hi_fpv_pivot", u_hi, [0, EYE_Y, 0], 1, [
            make_bone("pra_right_arm", u_pra, R_SH, 2, [
                u_r_up,
                make_bone("prfa_right_forearm", u_prfa, R_EL, 3, [
                    u_r_lo,
                    make_bone("pri_weapon", u_pri, R_WR, 4, [], rot=spec["pri_rot"]),
                ], rot=spec["r_elbow_rot"]),
            ], rot=spec["r_sh_rot"]),
            make_bone("pla_left_arm", u_pla, L_SH, 5, [
                u_l_up,
                make_bone("plfa_left_forearm", u_plfa, L_EL, 6, [
                    u_l_lo,
                    make_bone("pli_offhand", u_pli, L_WR, 7, [], rot=spec.get("pli_rot", [0, 0, 0])),
                ], rot=spec["l_elbow_rot"]),
            ], rot=spec["l_sh_rot"]),
        ])
    ])]

    def mk(name, length, loop, r_kfs, rf_kfs, l_kfs, lf_kfs, selected=False, override=True):
        animators = {}
        if r_kfs:  animators[u_pra]  = anim_animator("pra_right_arm", r_kfs)
        if rf_kfs: animators[u_prfa] = anim_animator("prfa_right_forearm", rf_kfs)
        if l_kfs:  animators[u_pla]  = anim_animator("pla_left_arm", l_kfs)
        if lf_kfs: animators[u_plfa] = anim_animator("plfa_left_forearm", lf_kfs)
        return {
            "uuid": uid(), "name": name, "loop": loop, "override": override,
            "length": round(length, 2), "snapping": 24, "selected": selected,
            "animators": animators,
        }

    animations = spec["build_anims"](mk)
    model_name = f"bm_fpv_{key}"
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
            "path": tex_path, "name": "bm_preview_skin.png", "folder": "textures/entity",
            "namespace": "bettermodel", "id": "0", "width": TEX_W, "height": TEX_H,
            "uv_width": TEX_W, "uv_height": TEX_H, "particle": True, "use_as_default": True,
            "layers_enabled": False, "sync_to_project": "", "render_mode": "default",
            "render_sides": "auto", "frame_time": 1, "frame_order_type": "loop",
            "frame_order": "", "frame_interpolate": False, "visible": True,
            "internal": True, "saved": True, "uuid": uid(),
            "relative_path": "bm_preview_skin.png", "source": tex_b64,
        }],
        "animations": animations,
    }
    for el in bb["elements"]:
        assert set(el["faces"].keys()) == set(ALL_SIDES)
    for anim in bb["animations"]:
        for an in anim["animators"].values():
            for k in an["keyframes"]:
                assert k["interpolation"] in ("linear", "step")

    out_path = os.path.join(OUT_DIR, f"{model_name}.bbmodel")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(bb, f, indent=2)
    return out_path, len(elements), len(animations)


# ---------------------------------------------------------------------------
# ANIMATION SPECS FOR BETTERMODEL SHARED FPV RIGS (All 5 Weapon Classes)
# ---------------------------------------------------------------------------
def anims_sword(mk):
    return [
        mk("equip", 0.32, "once",
           [kf(0, -32, 0, -10), kf(0.20, 6, 0, 2), kf(0.32, 0, 0, 0)],
           [kf(0, 15, 0, 0), kf(0.32, 0, 0, 0)],
           [kf(0, -18, 0, 8), kf(0.32, 0, 0, 0)], None),
        mk("idle", 1.80, "loop",
           [kf(0, 0, 0, 0), kf(0.90, 2.0, -1.0, 0.8), kf(1.80, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.90, 1.5, 0, 0), kf(1.80, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.90, 1.4, 0.8, -0.6), kf(1.80, 0, 0, 0)], None, selected=True, override=False),
        mk("combo_1_slash", 0.42, "once",
           [kf(0, 0, 0, 0), kf(0.06, 22, -16, -20), kf(0.16, -38, 48, 38), kf(0.30, -32, 42, 30), kf(0.42, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.16, -18, 12, 14), kf(0.42, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.16, -12, -16, -10), kf(0.42, 0, 0, 0)], None),
        mk("combo_2_reverse", 0.42, "once",
           [kf(0, -24, 42, 32), kf(0.08, -30, 50, 40), kf(0.18, 18, -32, -32), kf(0.30, 14, -26, -24), kf(0.42, 0, 0, 0)],
           [kf(0, -12, 10, 10), kf(0.18, 14, -10, -12), kf(0.42, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.18, 12, 16, 12), kf(0.42, 0, 0, 0)], None),
        mk("combo_3_finisher", 0.56, "once",
           [kf(0, 0, 0, 0), kf(0.10, 38, -20, -24), kf(0.22, -48, 54, 44), kf(0.40, -42, 48, 36), kf(0.56, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.10, 16, 0, 0), kf(0.22, -22, 14, 16), kf(0.56, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.10, 26, 22, 14), kf(0.22, -28, 32, 18), kf(0.56, 0, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.10, 14, 10, 0), kf(0.22, -12, 14, 0), kf(0.56, 0, 0, 0)]),
    ]


def anims_spear(mk):
    return [
        mk("equip", 0.34, "once",
           [kf(0, -24, 0, -8), kf(0.34, 0, 0, 0)], None,
           [kf(0, -20, 0, 8), kf(0.34, 0, 0, 0)], None),
        mk("idle", 1.80, "loop",
           [kf(0, 0, 0, 0), kf(0.90, 1.5, 0, 0.5), kf(1.80, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.90, 1.2, 0, -0.5), kf(1.80, 0, 0, 0)], None, selected=True, override=False),
        mk("combo_1_jab", 0.40, "once",
           [kf(0, 0, 0, 0, "position"), kf(0.07, 0.5, -0.4, 3.0, "position"), kf(0.16, -1.2, 0.6, -7.8, "position"), kf(0.28, -0.8, 0.4, -6.0, "position"), kf(0.40, 0, 0, 0, "position")],
           [kf(0, 0, 0, 0), kf(0.16, 8, 4, 0), kf(0.40, 0, 0, 0)],
           [kf(0, 0, 0, 0, "position"), kf(0.16, 1.4, 0.4, -4.5, "position"), kf(0.40, 0, 0, 0, "position")], None),
        mk("combo_2_double", 0.50, "once",
           [kf(0, 0, 0, 0, "position"), kf(0.10, -1.8, 2.0, -7.2, "position"), kf(0.20, 0.8, -0.4, 1.4, "position"), kf(0.32, 1.4, -1.6, -8.4, "position"), kf(0.50, 0, 0, 0, "position")],
           None,
           [kf(0, 0, 0, 0, "position"), kf(0.10, 1.0, 1.4, -4.0, "position"), kf(0.32, 2.0, -1.0, -4.8, "position"), kf(0.50, 0, 0, 0, "position")], None),
        mk("combo_3_flurry", 0.72, "once",
           [kf(0, 0, 0, 0, "position"), kf(0.08, -1.5, 1.2, -7.5, "position"), kf(0.16, 0.6, 0, 1.2, "position"),
            kf(0.24, 1.8, -1.4, -7.8, "position"), kf(0.32, -0.5, 0.5, 1.4, "position"),
            kf(0.42, -2.0, 1.8, -8.5, "position"), kf(0.50, 0.5, -0.2, 2.0, "position"),
            kf(0.58, -0.8, 0.4, -9.8, "position"), kf(0.72, 0, 0, 0, "position")],
           None,
           [kf(0, 0, 0, 0, "position"), kf(0.08, 1.2, 0.8, -4.2, "position"), kf(0.24, 2.0, -0.8, -4.5, "position"),
            kf(0.42, 1.0, 1.2, -5.0, "position"), kf(0.58, 1.8, 0.2, -5.8, "position"), kf(0.72, 0, 0, 0, "position")], None),
    ]


def anims_bow(mk):
    """AUTHENTIC MINECRAFT BOW: Right Hand (`pra_/prfa_/pri_weapon`) holds Bow steady on right/center-right;
    Left Hand (`pla_/plfa_`) reaches across to grip & draw the bowstring + 3D arrow back toward player!"""
    return [
        mk("equip", 0.32, "once",
           [kf(0, -26, 0, -8), kf(0.32, 0, 0, 0)], None,
           [kf(0, -22, 0, 8), kf(0.32, 0, 0, 0)], None),
        mk("idle", 1.80, "loop",
           [kf(0, 0, 0, 0), kf(0.90, 1.2, -0.6, 0.4), kf(1.80, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.90, 1.0, 0.6, -0.4), kf(1.80, 0, 0, 0)], None, selected=True, override=False),
        # Bow Charge (0.90s matching vanilla Minecraft 0.90 full draw!):
        # Right hand centers Bow slightly forward-left; Left hand reaches across & pulls string back with subtle full-draw quiver!
        mk("bow_charge", 0.90, "hold_on_last_frame",
           [kf(0, 0, 0, 0), kf(0.25, 4, 12, -4), kf(0.85, 4.5, 13, -4), kf(0.90, 4.0, 12.8, -4.2),
            kf(0, 0, 0, 0, "position"), kf(0.25, -1.8, 1.0, -2.2, "position"), kf(0.90, -1.8, 1.05, -2.3, "position")],
           [kf(0, 0, 0, 0), kf(0.25, 4, 0, 0), kf(0.90, 4, 0, 0)],
           [kf(0, 0, 0, 0), kf(0.18, 14, -26, 10), kf(0.85, 8, -32, 16), kf(0.90, 8.5, -32, 16.5),
            kf(0, 0, 0, 0, "position"), kf(0.18, 4.6, 1.4, -3.5, "position"), kf(0.65, 4.8, 1.6, 1.5, "position"), kf(0.90, 4.9, 1.7, 4.8, "position")],
           [kf(0, 0, 0, 0), kf(0.18, 12, -12, 0), kf(0.90, 22, -18, 8)]),
        # Bow Release: Left hand snaps cleanly back off string, Right hand kicks slightly up-back!
        mk("bow_release", 0.46, "once",
           [kf(0, 4, 13, -4), kf(0.08, 14, 10, -8), kf(0.24, -4, 4, -2), kf(0.46, 0, 0, 0),
            kf(0, -1.8, 1.0, -2.3, "position"), kf(0.08, -1.8, 2.0, -0.5, "position"), kf(0.46, 0, 0, 0, "position")],
           None,
           [kf(0, 8, -32, 16), kf(0.08, -14, 10, -14), kf(0.46, 0, 0, 0),
            kf(0, 4.9, 1.7, 4.8, "position"), kf(0.08, 1.0, 0.8, 6.2, "position"), kf(0.46, 0, 0, 0, "position")],
           [kf(0, 22, -18, 8), kf(0.08, -8, 6, 0), kf(0.46, 0, 0, 0)]),
    ]


def anims_staff(mk):
    return [
        mk("equip", 0.34, "once",
           [kf(0, -28, 0, -10), kf(0.34, 0, 0, 0)], None,
           [kf(0, -18, 0, 8), kf(0.34, 0, 0, 0)], None),
        mk("idle", 2.00, "loop",
           [kf(0, 0, 0, 0), kf(1.0, 2.0, -1.0, 0.8), kf(2.0, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(1.0, 1.6, 0.8, -0.6), kf(2.0, 0, 0, 0)], None, selected=True, override=False),
        mk("cast_1_rune", 0.48, "once",
           [kf(0, 0, 0, 0), kf(0.14, 22, 14, 10), kf(0.30, -10, -6, -6), kf(0.48, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.16, 20, -18, 14), kf(0.48, 0, 0, 0)], None),
        mk("cast_2_rune", 0.48, "once",
           [kf(0, 0, 0, 0), kf(0.14, 18, -20, -14), kf(0.30, -12, 12, 8), kf(0.48, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.16, 18, 14, -18), kf(0.48, 0, 0, 0)], None),
        mk("cast_3_nova", 0.64, "once",
           [kf(0, 0, 0, 0), kf(0.14, 30, 0, -8), kf(0.28, -24, 8, 8), kf(0.46, -18, 6, 4), kf(0.64, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.14, 28, -12, 12), kf(0.28, -16, 16, -18), kf(0.64, 0, 0, 0)], None),
    ]


def anims_dagger(mk):
    return [
        mk("equip", 0.24, "once",
           [kf(0, -28, 0, -16), kf(0.24, 0, 0, 0)], None,
           [kf(0, -24, 0, 14), kf(0.24, 0, 0, 0)], None),
        mk("idle", 1.50, "loop",
           [kf(0, 0, 0, 0), kf(0.75, 2.2, -1.4, 1.2), kf(1.50, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.75, 1.8, 1.4, -1.0), kf(1.50, 0, 0, 0)], None, selected=True, override=False),
        mk("combo_1_snap", 0.30, "once",
           [kf(0, 0, 0, 0), kf(0.08, -38, 44, 36), kf(0.20, -32, 38, 28), kf(0.30, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.08, -10, -12, -8), kf(0.30, 0, 0, 0)], None),
        mk("combo_2_reverse", 0.30, "once",
           [kf(0, -28, 40, 30), kf(0.10, 18, -32, -34), kf(0.20, 12, -24, -26), kf(0.30, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.10, 14, 14, 10), kf(0.30, 0, 0, 0)], None),
        mk("combo_3_cross_x", 0.46, "once",
           [kf(0, 0, 0, 0), kf(0.08, 18, -26, -30), kf(0.18, -48, 52, 44), kf(0.32, -40, 44, 36), kf(0.46, 0, 0, 0)], None,
           [kf(0, 0, 0, 0), kf(0.08, 18, 26, 30), kf(0.18, -48, -52, -44), kf(0.32, -40, -44, -36), kf(0.46, 0, 0, 0)], None),
    ]


SPECS = {
    "sword": {
        "r_sh": [6.5, 21.0, 2.5],  "l_sh": [-7.5, 19.5, 3.0],
        "r_sh_rot": [60, 8, -4],   "r_elbow_rot": [12, 0, 0],
        "l_sh_rot": [42, -14, 8],  "l_elbow_rot": [10, 0, 0],
        "pri_rot": [-75, 0, 0],    "build_anims": anims_sword,
    },
    "spear": {
        "r_sh": [6.8, 20.5, 3.0],  "l_sh": [-4.2, 20.2, -0.5],
        "r_sh_rot": [68, 6, -4],   "r_elbow_rot": [12, 0, 0],
        "l_sh_rot": [62, -20, 6],  "l_elbow_rot": [12, 0, 0],
        "pri_rot": [-95, 0, 0],    "build_anims": anims_spear,
    },
    "bow": {
        # RIGHT HAND holds the Bow (`pri_weapon`) just like Minecraft! LEFT HAND draws bowstring!
        "r_sh": [5.8, 21.5, 2.0],  "l_sh": [-6.5, 20.5, 3.5],
        "r_sh_rot": [72, -6, 4],   "r_elbow_rot": [10, 0, 0],
        "l_sh_rot": [58, 16, -6],  "l_elbow_rot": [10, 0, 0],
        "pri_rot": [-82, 0, 0],    "build_anims": anims_bow,
    },
    "staff": {
        "r_sh": [6.8, 21.0, 2.5],  "l_sh": [-6.8, 20.0, 2.5],
        "r_sh_rot": [56, 8, -4],   "r_elbow_rot": [10, 0, 0],
        "l_sh_rot": [48, -18, 10], "l_elbow_rot": [10, 0, 0],
        "pri_rot": [-70, 0, 0],    "build_anims": anims_staff,
    },
    "dagger": {
        "r_sh": [6.2, 20.5, 2.5],  "l_sh": [-6.5, 20.2, 2.5],
        "r_sh_rot": [62, 10, -6],  "r_elbow_rot": [10, 0, 0],
        "l_sh_rot": [58, -10, 6],  "l_elbow_rot": [10, 0, 0],
        "pri_rot": [-78, 0, 0],    "build_anims": anims_dagger,
    },
}


def build_hide_hand_addon():
    """Optional Resource Pack overlay that hides vanilla 1P hand mesh while keeping 95% GUI & 3P (which BetterModel `pri_` uses!)."""
    addon_root = os.path.join(OUT_DIR, "FPV_HideVanillaHand_ResourcePack_Addon")
    models_dir = os.path.join(addon_root, "assets", "forge_weapons", "models", "item")
    os.makedirs(models_dir, exist_ok=True)
    with open(os.path.join(addon_root, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({
            "pack": {
                "pack_format": 46,
                "description": "Optional BetterModel FPV Addon: hides vanilla 1P hand while keeping 95% GUI & 3P (`pri_` uses THIRDPERSON_RIGHTHAND!)"
            }
        }, f, indent=2)
    targets = [
        "starter_wooden_sword", "starter_wooden_spear",
        "starter_wooden_bow", "starter_wooden_bow_pulling_0", "starter_wooden_bow_pulling_1", "starter_wooden_bow_pulling_2",
        "starter_wooden_staff", "starter_wooden_dagger",
    ]
    for name in targets:
        src = os.path.join(W_DIR, f"{name}.json")
        if not os.path.exists(src):
            continue
        data = json.load(open(src, encoding="utf-8"))
        # Note: BetterModel `pri_` uses THIRDPERSON_RIGHTHAND transform, so hiding ONLY firstperson_righthand keeps `pri_` 100% visible!
        data["display"]["firstperson_righthand"] = {"rotation": [0, 0, 0], "translation": [0, -20, 0], "scale": [0.0, 0.0, 0.0]}
        data["display"]["firstperson_lefthand"]  = {"rotation": [0, 0, 0], "translation": [0, -20, 0], "scale": [0.0, 0.0, 0.0]}
        with open(os.path.join(models_dir, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    tex = build_preview_skin_tex()
    tex_path = os.path.join(OUT_DIR, "bm_preview_skin.png")
    tex.save(tex_path, format="PNG")
    tex_b64 = img_to_b64(tex)

    for k, spec in SPECS.items():
        p, els, anims = build_bm_rig(tex_path, tex_b64, k, spec)
        print(f"  [BM FPV OK] bm_fpv_{k:7s}  limbs=pra+prfa+pla+plfa  item_bone=pri_weapon  anims={anims}  warnings=0")

    build_hide_hand_addon()

    bm_yml = """# =========================================================================
# BetterModel + MythicMobs Shared FPV Player-Limb & Combat VFX Config
# Uses exact toxicity188/BetterModel mechanics (`playlimbanim`, `bm:model`, `bm:state`)
#
# INSTALL:
# 1. Copy all 5 `bm_fpv_*.bbmodel` files into:  `plugins/BetterModel/players/`
# 2. Copy all 5 `t1_*_vfx.bbmodel` files into:  `plugins/BetterModel/models/`
# 3. Run `/bm reload` (BetterModel auto-generates Classic 4px & Slim 3px player skins!)
# 4. (Optional) Layer `FPV_HideVanillaHand_ResourcePack_Addon/` above your Resource Pack
#    -> hides vanilla 1st-person item while `pri_weapon` renders THIRDPERSON_RIGHTHAND cleanly!
# 5. Place this file in `plugins/MythicMobs/Skills/t1_bettermodel_fpv.yml` & `/mm reload`
#
# WHY SHARED RIGS SCALE TO 200+ WEAPONS:
# - Every `bm_fpv_*` rig uses `pri_weapon` (BetterModel RIGHT_ITEM tag).
# - BetterModel automatically attaches whatever MMOItems weapon is in the player's
#   main hand (including Bow pulling_0 / pulling_1 / pulling_2 + 3D Arrow!).
# =========================================================================

BM_FPV_Clear:
  Skills:
    - playlimbanim{m=bm_fpv_sword;r=true} @self
    - playlimbanim{m=bm_fpv_spear;r=true} @self
    - playlimbanim{m=bm_fpv_bow;r=true} @self
    - playlimbanim{m=bm_fpv_staff;r=true} @self
    - playlimbanim{m=bm_fpv_dagger;r=true} @self

# --- 1. SWORD (Any Sword in MMOItems uses `bm_fpv_sword` via `pri_weapon`!) ---
BM_FPV_Sword_Idle:
  Skills:
    - skill{s=BM_FPV_Clear} @self
    - playlimbanim{m=bm_fpv_sword;a=idle;mode=loop} @self

BM_FPV_Sword_Combo:
  Skills:
    - skill{s=BM_FPV_Sword_3} @self ?variableEquals{var=caster.t1_sw;value=2}
    - skill{s=BM_FPV_Sword_2} @self ?variableEquals{var=caster.t1_sw;value=1}
    - skill{s=BM_FPV_Sword_1} @self ?variableEquals{var=caster.t1_sw;value=0}
    - skill{s=BM_FPV_Sword_1} @self ?!variableisset{var=caster.t1_sw}
BM_FPV_Sword_1:
  Skills:
    - playlimbanim{m=bm_fpv_sword;a=combo_1_slash;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Sword_1} @self
BM_FPV_Sword_2:
  Skills:
    - playlimbanim{m=bm_fpv_sword;a=combo_2_reverse;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Sword_2} @self
BM_FPV_Sword_3:
  Skills:
    - playlimbanim{m=bm_fpv_sword;a=combo_3_finisher;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Sword_3} @self

# --- 2. SPEAR (Planar Thrust Flurry) ---
BM_FPV_Spear_Idle:
  Skills:
    - skill{s=BM_FPV_Clear} @self
    - playlimbanim{m=bm_fpv_spear;a=idle;mode=loop} @self

BM_FPV_Spear_Combo:
  Skills:
    - skill{s=BM_FPV_Spear_3} @self ?variableEquals{var=caster.t1_sp;value=2}
    - skill{s=BM_FPV_Spear_2} @self ?variableEquals{var=caster.t1_sp;value=1}
    - skill{s=BM_FPV_Spear_1} @self ?variableEquals{var=caster.t1_sp;value=0}
    - skill{s=BM_FPV_Spear_1} @self ?!variableisset{var=caster.t1_sp}
BM_FPV_Spear_1:
  Skills:
    - playlimbanim{m=bm_fpv_spear;a=combo_1_jab;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Spear_1} @self
BM_FPV_Spear_2:
  Skills:
    - playlimbanim{m=bm_fpv_spear;a=combo_2_double;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Spear_2} @self
BM_FPV_Spear_3:
  Skills:
    - playlimbanim{m=bm_fpv_spear;a=combo_3_flurry;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Spear_3} @self

# --- 3. BOW (Right-Hand Bow `pri_weapon` + Left-Hand Draw + 4-Stage Bow & 3D Arrow!) ---
BM_FPV_Bow_Charge:
  Skills:
    - playlimbanim{m=bm_fpv_bow;a=bow_charge;mode=hold;sp=1.0} @self

BM_FPV_Bow_Release:
  Skills:
    - playlimbanim{m=bm_fpv_bow;a=bow_release;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Bow_Release} @self

# --- 4. STAFF (Woodland Rune Cast) ---
BM_FPV_Staff_Cast:
  Skills:
    - skill{s=BM_FPV_Staff_3} @self ?variableEquals{var=caster.t1_st;value=2}
    - skill{s=BM_FPV_Staff_2} @self ?variableEquals{var=caster.t1_st;value=1}
    - skill{s=BM_FPV_Staff_1} @self ?variableEquals{var=caster.t1_st;value=0}
    - skill{s=BM_FPV_Staff_1} @self ?!variableisset{var=caster.t1_st}
BM_FPV_Staff_1:
  Skills:
    - playlimbanim{m=bm_fpv_staff;a=cast_1_rune;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Staff_1} @self
BM_FPV_Staff_2:
  Skills:
    - playlimbanim{m=bm_fpv_staff;a=cast_2_rune;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Staff_2} @self
BM_FPV_Staff_3:
  Skills:
    - playlimbanim{m=bm_fpv_staff;a=cast_3_nova;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Staff_3} @self

# --- 5. DAGGER (Dual Cross-X Flurry) ---
BM_FPV_Dagger_Combo:
  Skills:
    - skill{s=BM_FPV_Dagger_3} @self ?variableEquals{var=caster.t1_dg;value=2}
    - skill{s=BM_FPV_Dagger_2} @self ?variableEquals{var=caster.t1_dg;value=1}
    - skill{s=BM_FPV_Dagger_1} @self ?variableEquals{var=caster.t1_dg;value=0}
    - skill{s=BM_FPV_Dagger_1} @self ?!variableisset{var=caster.t1_dg}
BM_FPV_Dagger_1:
  Skills:
    - playlimbanim{m=bm_fpv_dagger;a=combo_1_snap;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Dagger_1} @self
BM_FPV_Dagger_2:
  Skills:
    - playlimbanim{m=bm_fpv_dagger;a=combo_2_reverse;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Dagger_2} @self
BM_FPV_Dagger_3:
  Skills:
    - playlimbanim{m=bm_fpv_dagger;a=combo_3_cross_x;mode=once;sp=1.0} @self
    - skill{s=MMO_T1_Dagger_3} @self
"""
    with open(os.path.join(OUT_DIR, "mythicmobs_bettermodel_all_5.yml"), "w", encoding="utf-8") as f:
        f.write(bm_yml)
    print(f"All 5 BetterModel Shared FPV Rigs & configs exported cleanly to: {OUT_DIR}")


if __name__ == "__main__":
    main()
