---
name: blockbench-minecraft-weapon-vfx
description: End-to-end pipeline for creating, validating, and shipping Minecraft 3D custom weapons (java_block for MMOItems/Nexo/ItemsAdder/1.21.4+ Resource Pack) and ModelEngine R4 + MythicMobs combat VFX (.bbmodel bedrock), plus interactive Three.js 3D web testers and VfxSmith Base Tier 1 prompts. Enforces real Blockbench 0-Warning QA, 95% GUI slot fill math, 6-face .bbmodel invariants, and 20 TPS readable VFX pacing.
---

# Blockbench Minecraft Weapon & Combat VFX Studio

Use this skill when building, editing, or auditing Minecraft 3D weapons (`java_block`) and separate ModelEngine R4 combat VFX (`bedrock`), or when generating interactive Three.js web previews and VfxSmith pixel-art VFX references.

## 1. Architecture Separation (MMOItems + ModelEngine R4)

Never mix combat swing animations into MMOItems weapon models. Always split into two folders:
- `01_Weapons_MMOItems/` — Static `java_block` `.bbmodel` + `.json` (`"animations": []`), shared pixel-art atlas (`tier1_woodland_weapons.png`, strict uniform texel density `2 px/unit`), `ResourcePack_1.21.4+/` (`pack_format: 46`), MMOItems YAML, and Nexo/ItemsAdder YAML.
- `02_Combat_VFX_ModelEngine/` — Animated `bedrock` `.bbmodel` + `128x128` pixel-art `.png` textures for ModelEngine R4 + MythicMobs dummy mobs/skills + MythicLib skill bindings.

## 2. Mandatory Blockbench & Minecraft Style Invariants

1. **Uniform Texel Density (No Mixels):** Every face on an asset must share the same pixel density (e.g., `2 px/unit` on a `64x64` atlas).
2. **Zero Z-Fighting:** Step overlapping collars, guards, or cross-planes by at least `0.05–0.15` model units (`inflate`/`deflate` or explicit offsets).
3. **Java Format Limits:** Keep `java_block` elements within `[-16, 32]` bounds and single-axis rotations in `22.5°` / `45°` increments.
4. **All 6 Face Keys Required in `.bbmodel` (`bbmodel.js:501`):** Every cube and flat VFX plane MUST include all 6 keys (`north`, `east`, `south`, `west`, `up`, `down`). Set unused faces on planes to `{"uv": [0, 0, 0, 0], "texture": null}`. Omitting any face crashes Blockbench's face loader and leaves remaining faces untextured (yellow placeholder).
5. **Double-Sided Plane UV Alignment:**
   - Horizontal planes (`up`/`down`): flip `V` on `down` (`[u0, v1, u1, v0]`) so both sides align pixel-for-pixel along `-Z` (North).
   - Vertical Z-aligned beam/lance/arrow planes (`west`/`east`): use `[u0, v0, u1, v1]` on `west` and flip `U` on `east` (`[u1, v0, u0, v1]`) so `u0` (leading sharp tip) points strictly to North (`-Z` / Forward) on both sides.
6. **0 Blockbench Validator Warnings:** In Bedrock animations, avoid `catmullrom` interpolation with `< 4` keyframes (triggers `catmullrom_keyframes` warning). Use `"step"` (for frame-swapping bones so ModelEngine always starts on Frame 1) and `"linear"` keyframes.

## 3. Exact 95% Minecraft GUI Slot Fill Formula

Never eyeball `display.gui` scale (`0.62` makes swords look tiny in the hotbar). Always compute the rotated 2D projection of all element corners around `(8, 8, 8)`:
- Rotate by `rz = -45°` (swords, spears, staffs, daggers) or `-35°` (bows).
- Solve `scale = min(15.2 / span_x, 15.2 / span_y)` (`15.2 / 16 = 95%` fill inside `[-7.6, +7.6]`, zero clipping; use `~14.2` / `88.6%` for compact daggers).
- Center with `tx = -cx_rot`, `ty = -cy_rot`.
- Mirror `fixed` (Item Frame) scale and flip `tx` sign for `rotation: [0, 180, rz]`.

## 4. Real 20 TPS Minecraft VFX Pacing & MythicMobs Lifetimes

Minecraft runs at `20 TPS` (`0.05s/tick`) plus `delay 1` spawn sync before ModelEngine plays a state. Sub-`0.25s` VFX vanish in 1–2 visible frames.
- **Curve Design:** Fast snap-in (`15–18%` of duration for instant hit feel) → readable peak hold (`~60–75%`) → crisp dissolve out.
- **Recommended Durations:**
  - Dagger (fast): `0.30s / 0.30s / 0.46s` (`delay 13`)
  - Sword (standard 3-hit): `0.40s / 0.40s / 0.56s` (`delay 15`)
  - Spear (Planar Thrust Flurry): `0.40s / 0.50s / 0.72s` (`delay 18`)
  - Bow (Charge + Sonic Release): `0.58s / 0.62s` (`delay 16`)
  - Staff (Rune Cast + Nova): `0.48s / 0.48s / 0.64s` (`delay 16`)
- **Rule:** MythicMobs armor-stand dummy `- delay N` MUST be strictly greater than `ceil(max_anim_length * 20) + 3` ticks so the dummy is never removed mid-animation.

## 5. Real Blockbench Visual QA (Windows)

Always verify generated `.bbmodel` files inside real `Blockbench.exe` (`%LOCALAPPDATA%\Programs\Blockbench\Blockbench.exe`) and visually inspect screenshots:
- Filter process window strictly with `$_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like "*Blockbench*"` (avoids capturing Electron hover tooltips).
- Capture using Win32 `PrintWindow($hwnd, $hdc, 2)` after maximizing.
- Inspect the rendered PNG via `read_file` to confirm **0 Validator warnings** in the bottom status bar, zero missing yellow textures, and forward `-Z` (North) alignment.

## 6. Three.js Interactive 3D Web Tester Axis Rules

When building browser previewers (`test_all_5_weapons_3d.html` / `index.html`):
- **Crossed Z-axis beams (`makeZBeamPair`):** Never combine `rotation.y = -PI/2` and `rotation.x = +PI/2` in default `'XYZ'` Euler order (it points the second plane vertically along `Y`). Bake rotations into geometry:
  - Vertical `Y-Z` plane: `geo1.rotateY(-Math.PI / 2); geo1.translate(0, 0, -len / 2);`
  - Horizontal `X-Z` plane: `geo2.rotateX(-Math.PI / 2); geo2.rotateY(-Math.PI / 2); geo2.translate(0, 0, -len / 2);`
  - Keep `uTip = 0.0` → `uTail = 0.5` (do NOT invert U when using `rotateY(-PI/2)`).
- **Weapon Hold Rotation:** Models whose front faces `+X` (bow belly, staff crook) need `rotation.y = +Math.PI / 2` to face forward (`-Z`).
- Always run `node --check` on embedded `<script>` blocks and visually verify live in a browser (1P & 3P, Slow-Mo `0.15x`).

## 7. VfxSmith Base Tier 1 Prompt Formula

To keep Starter Tier 1 VFX crisp and grounded (matching VfxSmith's `Planar thrust flurry` & `Bow charge & sonic release` quality without end-game bloat):
1. **View + Tier:** `Top-down crisp pixel art [action] for a starter [weapon], lightweight tier 1 base attack VFX.`
2. **3–4 Crisp Layers Max:** Beveled streak/arc + `1-2px` sonic collar or dust ring + small 4-point impact glint + 3–5 pixel sparks.
3. **Restrained 6–8 Color Palette:** Pure white/cream core + 1 muted theme accent + dark `1px` rim.
4. **Guardrails:** `hard point-filtered pixels, crisp 1px rim, snappy 16-24 frames, restrained starter tier 1 scale, no heavy fire, no huge explosion, no soft glow blur.`

## 8. BetterModel Shared FPV Player-Limb Rigs & 4-Stage Bow Standard

When targeting **BetterModel** (`toxicity188/BetterModel`, NOT ModelEngine):
- **Folders:** `plugins/BetterModel/players/` for FPV/player rigs; `plugins/BetterModel/models/` for combat VFX.
- **Exact `BoneTags.java` Hierarchy (Shared Rig — 1 rig per weapon class scales to 100+ MMOItems weapons!):**
  - `hi_` (`HEAD_WITH_CHILDREN`): tracks player camera Yaw + Pitch with child arms.
  - `pra_` + `prfa_` (Right upper arm + forearm) and `pla_` + `plfa_` (Left upper arm + forearm): native Classic (`4px`) & Slim (`3px`) player skin rendering.
  - `pri_` / `pli_` (`RIGHT_ITEM` / `LEFT_ITEM`): auto-renders the player's actual held MMOItems weapon using `THIRDPERSON_RIGHTHAND` transform — so hiding `firstperson_righthand` (`scale: 0`) hides vanilla hand while keeping GUI `95%` and `pri_` visible!
- **MythicMobs Mechanic (`PlayLimbAnimMechanic`):** `- playlimbanim{m=bm_fpv_<class>;a=<anim>;mode=once|loop|hold;sp=1.0} @self` (remove with `r=true`).
- **Authentic Minecraft Bow:** Always hold the Bow in the **RIGHT HAND (`pri_weapon`)** while the **LEFT HAND** draws the bowstring back. Export 4 models (`bow`, `bow_pulling_0`, `bow_pulling_1`, `bow_pulling_2` with flexing limbs, V-string, and 3D nocked arrow) + standalone `arrow` + 1.21.4+ `items/*.json` (`minecraft:using_item` + `minecraft:use_duration` thresholds `0.65 / 0.90`).

## 9. Mandatory Compliance

Include the non-official disclaimer on every distributed README/pack per `docs/USAGE_GUIDELINES_COMPLIANCE.md`:
> **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
