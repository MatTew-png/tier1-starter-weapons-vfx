# Tier 1 Starter 5-Weapon Set + Fun Combat VFX & BetterModel FPV Pack (MMOItems + MythicMobs + BetterModel)

- **Live 3D Interactive Tester (เปิดเทสผ่านเว็บได้ทันที — รองรับแขน Classic/Slim & ธนู 4 สเตจ + ลูกธนู 3D):** https://mattew-png.github.io/tier1-starter-weapons-vfx/
- **Download Team Pack (.zip):** [Tier1_Starter_5Weapons_MMOItems_VFX_Pack.zip](./Tier1_Starter_5Weapons_MMOItems_VFX_Pack.zip)

ชุดอาวุธเริ่มต้นครบทั้ง **5 สาย (`Sword`, `Spear`, `Bow`, `Staff`, `Dagger`)** สไตล์ Woodland Oak & Walnut (คุม Texel Density สม่ำเสมอ `2 px/unit`, GUI เต็มกรอบ `95%`) แยกไฟล์โมเดลอาวุธนิ่ง (`java_block` ไม่มี Animation พร้อมธนูง้าง 4 สเตจ `pulling_0/1/2` + ลูกธนู 3D), ไฟล์ VFX คอมโบ (`bedrock`), และ **Shared BetterModel FPV Rigs (`03_FPV_BetterModel/` ใช้ `pri_weapon` + `pra_/prfa_/pla_/plfa_` รองรับสกิน Classic 4px & Slim 3px อัตโนมัติ และใช้ซ้ำได้กับอาวุธ 100+ ชิ้น!)** ผ่านการตรวจใน Blockbench จริงแบบ **0 Warnings ทุกชิ้น**

### Previews (Verified in Blockbench — 0 Warnings)

| 5 Static Weapons (`java_block`) | 4-Stage Bow Full Draw + 3D Arrow (`pulling_2`) | BetterModel Shared FPV Rig (`bm_fpv_bow`) |
|---|---|---|
| ![5 Weapons QA](previews/qa_grid_5_weapons.png) | ![Bow Pulling 2](previews/bb_bow_pulling_2.png) | ![BetterModel FPV Bow](previews/bb_bm_fpv_bow.png) |

---

## รายการอาวุธ, BetterModel Shared FPV Rigs และ VFX ทั้ง 5 ชิ้น

| อาวุธ | โมเดล Static (`01_Weapons_MMOItems/`) | Shared BetterModel FPV (`03_FPV_BetterModel/`) | Combat VFX (`02_Combat_VFX_ModelEngine/`) |
|---|---|---|---|
| **1. Sword** | `starter_wooden_sword` (7 cubes) | `bm_fpv_sword` (`pri_weapon` + 2 แขน Classic/Slim) | `t1_sword_vfx` — คอมโบ 3 ฮิต: ฟัน `/` → สวน `\` → Finisher คลื่น 2 ชั้น + `✦` |
| **2. Spear** | `starter_wooden_spear` (6 cubes) | `bm_fpv_spear` (`pri_weapon` + แทงรัว 4 จังหวะ) | `t1_spear_vfx` — **Planar Thrust Flurry**: หอก 4 เส้นเหลื่อมจังหวะ + วงโซนิค `◎` + `✦` |
| **3. Bow** | `starter_wooden_bow` + `pulling_0/1/2` + `starter_wooden_arrow` | `bm_fpv_bow` (มือขวาถือธนู `pri_weapon`, มือซ้ายดึงสาย!) | `t1_bow_vfx` — **Bow Charge & Sonic Release**: ลมวนชาร์จ `✦` → Mach 2 ชั้น + ฝุ่นใต้เท้า + เส้นลมลูกธนู |
| **4. Staff** | `starter_wooden_staff` (10 cubes) | `bm_fpv_staff` (`pri_weapon` + ร่าย 2 มือ) | `t1_staff_vfx` — ร่ายเวท 3 ฮิต: วงแหวนรูนป่าหมุน → สลับทิศ → Arcane Nova 2 วง + `✦` |
| **5. Dagger** | `starter_wooden_dagger` (5 cubes) | `bm_fpv_dagger` (`pri_weapon` + ไขว้ 2 มือ `✕`) | `t1_dagger_vfx` — คอมโบไวพิเศษ 3 ฮิต: `/` → `\` → Dual Cross-X `✕` + `✦` |

---

## วิธีติดตั้งบนเซิร์ฟเวอร์ (BetterModel + MythicMobs + MMOItems)

1. **BetterModel (FPV Rigs + VFX):**
   - ก๊อปไฟล์ `bm_fpv_*.bbmodel` ทั้ง 5 ตัวใน `03_FPV_BetterModel/` ไปวางใน **`plugins/BetterModel/players/`**
   - ก๊อปไฟล์ `t1_*_vfx.bbmodel` ทั้ง 5 ตัวใน `02_Combat_VFX_ModelEngine/` ไปวางใน **`plugins/BetterModel/models/`**
   - รัน `/bm reload` (BetterModel สร้างแขนสกิน Classic `4px` และ Slim `3px` ให้อัตโนมัติ)
2. **MythicMobs:** นำ Mobs/Skills จาก `02_Combat_VFX_ModelEngine/mythicmobs_all_5_vfx.yml` และ `03_FPV_BetterModel/mythicmobs_bettermodel_all_5.yml` (`playlimbanim`) ไปวางใน `plugins/MythicMobs/` แล้วรัน `/mm reload`
3. **MythicLib:** นำ `02_Combat_VFX_ModelEngine/mythiclib_all_5_skills.yml` ไปวางใน `plugins/MythicLib/skill/` แล้วรัน `/ml reload`
4. **MMOItems + Resource Pack:**
   - นำไอเทมจาก `01_Weapons_MMOItems/mmoitems_all_5_weapons.yml` ไปใส่ใน `plugins/MMOItems/item/` แล้วรัน `/mi reload`
   - โหลดโมเดล + เท็กซ์เจอร์ `tier1_woodland_weapons.png` ผ่าน Nexo (`nexo_and_itemsadder.yml` รองรับ `pulling_models` แล้ว), ItemsAdder หรือ `01_Weapons_MMOItems/ResourcePack_1.21.4+` (รองรับ `minecraft:use_duration` 4 สเตจครบ)
   - *(Optional สำหรับ FPV)* วาง `03_FPV_BetterModel/FPV_HideVanillaHand_ResourcePack_Addon/` ทับด้านบน เพื่อซ่อนมือ Vanilla 1st-Person โดยที่ไอคอน GUI `95%` และ `pri_weapon` (`THIRDPERSON_RIGHTHAND`) ยังแสดงผลครบปกติ

---

> **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
