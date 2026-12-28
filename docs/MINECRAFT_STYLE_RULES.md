# Blockbench & Minecraft Art Style Rules

Synthesized from the [Blockbench Minecraft Style Guide](https://blockbench.net/wiki/guides/minecraft-style-guide/) and `u/SirIkaros` pixel-texturing principles.

---

## 1. 3D Modeling Rules

### Element Budget & Silhouette
- **Coarse Geometry, Detailed Textures:** Define the macro silhouette with simple cuboids; express fine surface details (rivets, wraps, engravings, wood grain) in the texture.
- **Keep Element Count Low:** Merge unnecessary micro-cubes.
- **No Stair-Stepping or Curve Chaining:** Use justified element rotations for slants, but do **not** chain multiple rotated cubes side-by-side to force a smooth curve.
- **Round Objects:** Translate vanilla-style cylindrical/spherical forms (barrels, logs, gourds) into consolidated cuboids rather than high-poly meshes (unless building explicitly for non-vanilla/freeform mesh formats).
- **Thin / Organic Parts:** Use **flat 2D planes** (2-faced elements) with full alpha transparency for leaves, stems, cloth edges, or ribbons instead of clusters of tiny 3D cubes.

### Scale, Bounds & Z-Fighting
- **Grid Standard:** `16 × 16 × 16` units = 1 Minecraft block.
- **Java Edition Limits (`java_block`):** Standard bounds are `[-16, 32]` per axis; rotations are single-axis only in `22.5°` increments (`-45°`, `-22.5°`, `0°`, `22.5°`, `45°`).
- **Z-Fighting Prevention:** Never leave coplanar/overlapping faces at identical coordinates. Offset elements slightly or use Blockbench **Inflate / Deflate** (`±0.01` to `±0.1`) on one element.

---

## 2. UV Mapping & Texel Density ("No Mixels")

- **No Mixels (Mixed Pixels):**
  - Never create elements smaller than 1 pixel unit (or overly inflated parts that distort pixel size).
  - Never upscale a texture just to paint finer detail on one part of a model. Keep texel density uniform across the entire asset/pack (e.g., `16px/block` or `32px/block` everywhere).
- **Proportional UVs:** UV island dimensions must match the 3D face proportions so pixels remain square (no stretching or squishing).
- **UV Reuse:** Overlap UVs for symmetrical parts (left/right limbs, identical sides) to save texture space.
- **Entity Models:** Use **Box UV mapping** via Blockbench texture templates.

---

## 3. Color Theory & Pixel Texturing

### HSV & Hue-Shifted 4-Shade Ramps
Avoid straight value-only ramps (which look muddy/dull). Build each material using a **4-Shade Hue-Shifted Ramp**:
1. **Highlight** — Brightest, shifted toward warmer hues (e.g., yellow/warm tint).
2. **Base / Midtone** — Primary material color.
3. **Shadow** — Darker, shifted toward cooler hues (e.g., blue/purple/deep red).
4. **Colored Outline / AO** — Darkest, tinted to match the material (avoid flat pure-black `#000000` outlines).

### Tools & Deliberate Pixel Placement
- Use **crisp pixel tools only** (Pencil, Shape, Fill Bucket, Eraser). Never use soft/anti-aliased brushes that introduce random noise.
- Every pixel must be intentional.

### Artifacts to Avoid
- **Jaggies:** Unintentional rough corners/steps along curves or diagonal lines. Keep diagonal pixel steps geometrically consistent.
- **Pillow Shading:** Shading concentrically from dark edges toward a bright center without respecting a directional light source.
- **Banding:** Lining up shades sequentially in straight rows ("fat pixels"), diagonals ("staircase banding"), or hugging corners—which exposes the pixel grid and flattens form.
- **Over-Dithering:** Avoid checkerboard dithering across large areas when clean shade clusters read better.

---

## 4. Application-Specific Workflows

### Item Textures (`16×16` or `32×32`)
- **Light Source:** Strictly **top-left corner** (`↘` shadow direction). Outlines must also follow this lighting (brighter top-left, darker bottom-right).
- **4-Step Process:**
  1. Block out silhouette in midtone with a darker colored outline.
  2. Place primary highlight and shadow clusters.
  3. Expand palette with secondary highlights/shadows.
  4. Add material cues (metallic speculars, leather folds, cracks, translucency).

### Block Textures
- Must read cleanly both individually and when tiled.
- **3×3 Tiling Check:** Preview on a **3×3 block wall** early using only 2–3 shades to catch grid seams before detailed shading.

### Entity Textures
- **Box UV** template first.
- **Directional Lighting:** **Top** and **Front** faces must be brighter than **Bottom** and **Back** faces.
- Clean up banding and silhouette readability at the end.

---

## 5. Rigging & Animation (When Applicable)

- **Pivot Hierarchy:** Place group pivots at true anatomical/mechanical joints (e.g., shoulder, hip, hilt grip) with clean parent-child nesting.
- **Graph Editor & Molang:** Use easing curves in the Graph Editor for keyframed motion, and **Molang** expressions (degree-based trigonometry like `math.sin(query.anim_time * 90)`) for procedural idle/breathing/swaying loops.

---

## 6. Pre-Export Quality Checklist

- [ ] **No Mixels:** Texel density is uniform across every cube/face.
- [ ] **No Z-Fighting:** Zero flickering or coplanar overlapping faces.
- [ ] **Clean Silhouette:** Macro shape reads clearly at 16×16 / inventory scale.
- [ ] **Directional Shading:** Top-left light source respected; no pillow shading, banding, or jaggies.
- [ ] **Display Settings:** First-person, Third-person, GUI, Ground, and Head transforms verified.
- [ ] **Format Compliance:** Bounds/rotations valid for target (`java_block`, Bedrock, GeckoLib, ModelEngine).
