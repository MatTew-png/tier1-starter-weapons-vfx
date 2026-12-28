# Feature / Custom Asset Documentation Template

Adapted from the [Minecraft Wiki Feature Style Guide](https://minecraft.wiki/w/Minecraft_Wiki:Style_guide/Features) (`MCW:FEATURE`) for documenting custom items, weapons, blocks, mobs, and resource pack assets.

---

## `<Asset Name>`

> **Summary:** One-to-two sentence objective overview of what **`<Asset Name>`** is, its role, and target Minecraft edition/plugin (e.g., *Java Edition*, *ItemsAdder*, *Oraxen*, *MythicMobs*).

---

## Obtaining
*(Include only relevant subsections in this order)*
- **Crafting:** Recipe pattern / ingredients / station.
- **Mob Loot / Chest Loot:** Drop source, chance, or loot table.
- **Trading / Shop:** NPC / merchant cost or command.
- **Commands:**
  ```mcfunction
  /give @p <base_item>[custom_model_data=<id>] 1
  ```

## Usage
- Primary mechanics, attack/interaction behavior, and visual/display notes (First-person, Third-person, GUI).

## Behavior / Stats
| Stat / Property | Value | Notes |
| :--- | :--- | :--- |
| Format | `java_block` / Bedrock | |
| Texture Resolution | `16x16` / `32x32` | Uniform texel density |
| CustomModelData / ID | `<id>` | |
| Attributes / Damage | `<value>` | |

## Sounds & Particles
- Custom sound events or particle effects triggered on equip, swing, hit, or idle.

## Data Values
- **Namespace / Model ID:** `<namespace>:<model_id>`
- **Item Definition (`1.21.4+`):** `assets/<namespace>/items/<id>.json`
- **Legacy Override (`<1.21.4`):** `CustomModelData: <id>`

## History
| Version | Date (`YYYY-MM-DD`) | Changes |
| :--- | :--- | :--- |
| `1.0.0` | `YYYY-MM-DD` | Initial release. |

## Gallery
- Render previews, 3D turnarounds, or in-game screenshots.

---

*Disclaimer: NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.*
