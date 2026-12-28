# Tier 1 Starter 5-Weapon Set + Fun Combat VFX Pack (MMOItems + MythicMobs + ModelEngine)

- **Live 3D Interactive Tester (เปิดเทสผ่านเว็บได้ทันที):** https://mattew-png.github.io/tier1-starter-weapons-vfx/
- **Download Team Pack (.zip):** [Tier1_Starter_5Weapons_MMOItems_VFX_Pack.zip](./Tier1_Starter_5Weapons_MMOItems_VFX_Pack.zip)

ชุดอาวุธเริ่มต้นครบทั้ง **5 สาย (`Sword`, `Spear`, `Bow`, `Staff`, `Dagger`)** สไตล์ Woodland Oak & Walnut (คุม Texel Density สม่ำเสมอ `2 px/unit`) แยกไฟล์โมเดลอาวุธนิ่ง (`java_block` ไม่มี Animation) ออกจากไฟล์ VFX อนิเมชันคอมโบ (`bedrock` สำหรับ ModelEngine R4) ผ่านการตรวจใน Blockbench จริงแบบ **0 Warnings ทุกชิ้น**

### Previews (Verified in Blockbench — 0 Warnings)

| 5 Static Weapons (`java_block`) | Upgraded Combat VFX (`bedrock` ModelEngine) | 5 FPV Player-Skin Rigs (`03_FPV_FirstPerson_ModelEngine/`) |
|---|---|---|
| ![5 Weapons QA](previews/qa_grid_5_weapons.png) | ![Combat VFX QA](previews/qa_grid_4_new_vfx.png) | ![5 FPV Rigs QA](previews/qa_grid_5_fpv.png) |

---

## รายการอาวุธและสไตล์ VFX ทั้ง 5 ชิ้น

| อาวุธ | โมเดล Static (`01_Weapons_MMOItems/`) | คอมโบ / Combat VFX (`02_Combat_VFX_ModelEngine/`) |
|---|---|---|
| **1. Sword** | `starter_wooden_sword` (7 cubes) | `t1_sword_vfx` — คอมโบ 3 ฮิต: ฟัน `/` → สวน `\` → Finisher คลื่น 2 ชั้น + Starburst `✦` |
| **2. Spear** | `starter_wooden_spear` (6 cubes) | `t1_spear_vfx` — สไตล์ **Planar Thrust Flurry**: แทงเดี่ยว → แทงคู่สลับมุม → รัวหอก 4 เส้นเหลื่อมจังหวะ (Ice-Blue Beveled Lances) + วงคลื่นโซนิค 2 วง `◎` + `✦` |
| **3. Bow** | `starter_wooden_bow` (8 cubes) | `t1_bow_vfx` — สไตล์ **Bow Charge & Sonic Release**: ลมวนชาร์จเต็ม `✦` → วงคลื่นเสียง Mach Crescent 2 ชั้น + วงฝุ่นใต้เท้า + เส้นลมลูกธนูปลายแดงคอรัล |
| **4. Staff** | `starter_wooden_staff` (10 cubes) | `t1_staff_vfx` — ร่ายเวท 3 ฮิต: วงแหวนรูนป่าหมุน → สลับทิศ → Arcane Nova 2 วง + `✦` |
| **5. Dagger** | `starter_wooden_dagger` (5 cubes) | `t1_dagger_vfx` — คอมโบไวพิเศษ 3 ฮิต: `/` → `\` → Dual Cross-X `✕` + Starburst `✦` |

---

## วิธีติดตั้งบนเซิร์ฟเวอร์ (4 ขั้นตอน)

1. **ModelEngine:** ก๊อปไฟล์ `.bbmodel` ทั้ง 5 ตัวใน `02_Combat_VFX_ModelEngine/` ไปวางใน `plugins/ModelEngine/blueprints/` แล้วรัน `/meg reload`
2. **MythicMobs:** นำ Mobs และ Skills จาก `02_Combat_VFX_ModelEngine/mythicmobs_all_5_vfx.yml` ไปวางใน `plugins/MythicMobs/Mobs/` และ `plugins/MythicMobs/Skills/` แล้วรัน `/mm reload`
3. **MythicLib:** นำ `02_Combat_VFX_ModelEngine/mythiclib_all_5_skills.yml` ไปวางใน `plugins/MythicLib/skill/` แล้วรัน `/ml reload`
4. **MMOItems + Resource Pack:**
   - นำไอเทมจาก `01_Weapons_MMOItems/mmoitems_all_5_weapons.yml` ไปใส่ใน `plugins/MMOItems/item/` ตามประเภทอาวุธ แล้วรัน `/mi reload`
   - โหลดโมเดล 5 ชิ้น + เท็กซ์เจอร์ `tier1_woodland_weapons.png` ผ่าน Nexo (`nexo_and_itemsadder.yml`), ItemsAdder หรือ `01_Weapons_MMOItems/ResourcePack_1.21.4+`

---

> **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
