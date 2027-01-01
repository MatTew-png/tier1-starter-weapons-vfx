"""
Builds the Unified Interactive 5-Weapon 3D Combat Tester (test_all_5_weapons_3d.html).
Embeds ALL 5 exact starter weapon JSONs + shared woodland texture + ALL 5 exact VFX textures as base64.
Supports keys [1..5] to swap weapons, LMB / Space to execute each weapon's full combo/cast VFX,
1st-Person & 3rd-Person cameras, Slow-Mo, Scale, and Opacity sliders.
"""

import base64
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
W_DIR = os.path.join(ROOT, "01_Weapons_MMOItems")
V_DIR = os.path.join(ROOT, "02_Combat_VFX_ModelEngine")
OUT_HTML = os.path.join(ROOT, "test_all_5_weapons_3d.html")


def b64_png(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


weapons_json = {
    "sword":  json.load(open(os.path.join(W_DIR, "starter_wooden_sword.json"),  encoding="utf-8")),
    "spear":  json.load(open(os.path.join(W_DIR, "starter_wooden_spear.json"),  encoding="utf-8")),
    "bow":    json.load(open(os.path.join(W_DIR, "starter_wooden_bow.json"),    encoding="utf-8")),
    "staff":  json.load(open(os.path.join(W_DIR, "starter_wooden_staff.json"),  encoding="utf-8")),
    "dagger": json.load(open(os.path.join(W_DIR, "starter_wooden_dagger.json"), encoding="utf-8")),
}
bow_stages_json = [
    json.load(open(os.path.join(W_DIR, "starter_wooden_bow.json"), encoding="utf-8")),
    json.load(open(os.path.join(W_DIR, "starter_wooden_bow_pulling_0.json"), encoding="utf-8")),
    json.load(open(os.path.join(W_DIR, "starter_wooden_bow_pulling_1.json"), encoding="utf-8")),
    json.load(open(os.path.join(W_DIR, "starter_wooden_bow_pulling_2.json"), encoding="utf-8")),
]
arrow_json = json.load(open(os.path.join(W_DIR, "starter_wooden_arrow.json"), encoding="utf-8"))

weapon_tex_b64 = b64_png(os.path.join(W_DIR, "tier1_woodland_weapons.png"))
vfx_tex_b64 = {
    "sword":  b64_png(os.path.join(V_DIR, "t1_sword_vfx.png")),
    "spear":  b64_png(os.path.join(V_DIR, "t1_spear_vfx.png")),
    "bow":    b64_png(os.path.join(V_DIR, "t1_bow_vfx.png")),
    "staff":  b64_png(os.path.join(V_DIR, "t1_staff_vfx.png")),
    "dagger": b64_png(os.path.join(V_DIR, "t1_dagger_vfx.png")),
}

html = f"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<title>Tier 1 Starter 5-Weapon Set — Interactive 3D Combat & VFX Tester</title>
<style>
  * {{ box-sizing: border-box; user-select: none; }}
  body {{ margin: 0; overflow: hidden; background: #0d1510; font-family: 'Segoe UI', Tahoma, sans-serif; color: #e2e8f0; }}
  #canvas {{ width: 100vw; height: 100vh; display: block; cursor: crosshair; }}
  #hud {{
    position: fixed; top: 14px; left: 14px; width: 332px;
    background: rgba(14, 22, 28, 0.88); backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.12); border-radius: 12px;
    padding: 14px 16px; box-shadow: 0 12px 32px rgba(0,0,0,0.55);
  }}
  h1 {{ font-size: 15px; margin: 0 0 3px; color: #f8fafc; }}
  .sub {{ font-size: 11.5px; color: #94a3b8; margin: 0 0 10px; }}
  .weapon-bar {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; margin-bottom: 10px; }}
  .row {{ display: flex; gap: 7px; margin-bottom: 9px; }}
  button {{
    padding: 7px 6px; border-radius: 7px; border: 1px solid rgba(255,255,255,0.16);
    background: #1e293b; color: #f1f5f9; font-weight: 600; font-size: 11.5px; cursor: pointer;
    transition: background 0.12s, transform 0.08s;
  }}
  button:hover {{ background: #334155; }}
  button.active {{ background: #e2e8f0; color: #0f172a; border-color: #fff; }}
  button.primary {{ flex: 1; background: #2563eb; border-color: #60a5fa; color: #fff; font-size: 12.5px; padding: 8px; }}
  button.primary:hover {{ background: #3b82f6; }}
  .slider-row {{ margin-bottom: 7px; font-size: 11.5px; }}
  .slider-row label {{ display: flex; justify-content: space-between; color: #cbd5e1; margin-bottom: 2px; }}
  input[type=range] {{ width: 100%; accent-color: #7dd3fc; }}
  #status {{
    margin-top: 8px; padding: 8px 10px; border-radius: 8px;
    background: rgba(0,0,0,0.38); font-family: Consolas, monospace; font-size: 11.5px;
    color: #93c5fd; display: flex; justify-content: space-between;
  }}
  #crosshair {{
    position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%);
    pointer-events: none; width: 16px; height: 16px; opacity: 0.72;
  }}
  #crosshair::before, #crosshair::after {{ content: ""; position: absolute; background: #fff; }}
  #crosshair::before {{ left: 7px; top: 0; width: 2px; height: 16px; }}
  #crosshair::after  {{ left: 0; top: 7px; width: 16px; height: 2px; }}
  #hint {{
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%);
    background: rgba(14, 22, 28, 0.84); padding: 8px 16px; border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.14); font-size: 12.5px; color: #e2e8f0; pointer-events: none;
  }}
</style>
</head>
<body>
<canvas id="canvas"></canvas>
<div id="crosshair"></div>
<div id="hud">
  <h1>Tier 1 Starter 5-Weapon Set</h1>
  <p class="sub" id="wDesc">Sword: 3-Hit Wind Slash Combo (Finisher ✦)</p>

  <div class="weapon-bar">
    <button id="wb-sword"  class="active" onclick="selectWeapon('sword')">1 Sword</button>
    <button id="wb-spear"  onclick="selectWeapon('spear')">2 Spear</button>
    <button id="wb-bow"    onclick="selectWeapon('bow')">3 Bow</button>
    <button id="wb-staff"  onclick="selectWeapon('staff')">4 Staff</button>
    <button id="wb-dagger" onclick="selectWeapon('dagger')">5 Dagger</button>
  </div>

  <div class="row">
    <button id="btn1p" class="active" style="flex:1" onclick="setCam('1p')">1st Person (FPV)</button>
    <button id="btn3p" style="flex:1" onclick="setCam('3p')">3rd Person</button>
  </div>
  <div class="row" style="align-items:center;">
    <input id="skinInput" type="text" value="TewTus" placeholder="Minecraft IGN (e.g. TewTus)" style="flex:1;padding:6px 8px;border-radius:7px;border:1px solid rgba(255,255,255,0.18);background:#0f172a;color:#f1f5f9;font-size:11.5px;outline:none;">
    <button onclick="loadPlayerSkin()" style="padding:6px 8px;">สกิน</button>
    <button id="btnSlim" onclick="toggleSlimSkin()" style="padding:6px 7px;">Classic</button>
    <button id="btnFpvArms" class="active" onclick="toggleFpvArms()" style="padding:6px 7px;">แขน</button>
  </div>
  <div class="row">
    <button class="primary" onclick="triggerAttack()">คลิกตี / ยิง / ร่าย (LMB / Space)</button>
  </div>

  <div class="slider-row">
    <label><span>ความเร็ว (Slow-Mo เช็ก VFX)</span><span id="lblSpeed">1.00x</span></label>
    <input id="slSpeed" type="range" min="0.15" max="1.5" step="0.05" value="1.0" oninput="updateSliders()">
  </div>
  <div class="slider-row">
    <label><span>ขนาด VFX (Scale)</span><span id="lblScale">1.00x</span></label>
    <input id="slScale" type="range" min="0.6" max="1.6" step="0.05" value="1.0" oninput="updateSliders()">
  </div>
  <div class="slider-row">
    <label><span>ความทึบ (Opacity)</span><span id="lblAlpha">100%</span></label>
    <input id="slAlpha" type="range" min="0.3" max="1.0" step="0.05" value="1.0" oninput="updateSliders()">
  </div>

  <div id="status">
    <span id="stMove">Ready (LMB)</span>
    <span id="stCombo">Hit: -</span>
  </div>
  <a href="./Tier1_Starter_5Weapons_MMOItems_VFX_Pack.zip" download style="display:block;margin-top:8px;padding:7px 10px;border-radius:7px;background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#6ee7b7;text-align:center;text-decoration:none;font-size:12px;font-weight:600;">⬇ Download Team Pack (.zip)</a>
</div>
<div id="hint">กด 1–5 สลับอาวุธ | คลิกซ้าย หรือ Spacebar เพื่อฟัน/แทง/ยิง/ร่าย | โหมด 3rd Person ลากเมาส์หมุนกล้องได้</div>

<script src="https://unpkg.com/three@0.158.0/build/three.min.js"></script>
<script>
const WEAPONS_JSON = {json.dumps(weapons_json)};
const BOW_STAGES_JSON = {json.dumps(bow_stages_json)};
const ARROW_JSON = {json.dumps(arrow_json)};
const WEAPON_TEX_URL = "{weapon_tex_b64}";
const VFX_TEX_URLS = {json.dumps(vfx_tex_b64)};

const WEAPON_META = {{
  sword:  {{ desc: "Sword: 3-Hit Slash Combo ('/' → '\\\\' → Wide Finisher ✦)", gripY: 5.0, scale1p: 0.66, scale3p: 0.85, pitch3p: -65, rotY3p: Math.PI/2 }},
  spear:  {{ desc: "Spear: Planar Thrust Flurry (Beveled Lances + Sonic Collars + Glints ✦)", gripY: 6.0, scale1p: 0.62, scale3p: 0.86, pitch3p: -102, rotY3p: Math.PI/2 }},
  bow:    {{ desc: "Bow: Sonic Release (Charge Glint → Twin Mach Crescents + Boot Dust ✦)", gripY: 8.0, scale1p: 0.66, scale3p: 0.85, pitch3p: -78, rotY3p: Math.PI/2 }},
  staff:  {{ desc: "Staff: 3-Hit Forest-Wisp Rune Cast (Rune Ring → Nova Burst ✦)", gripY: 7.0, scale1p: 0.62, scale3p: 0.85, pitch3p: -55, rotY3p: Math.PI/2 }},
  dagger: {{ desc: "Dagger: Ultra-Fast Assassin Flurry ('/' → '\\\\' → Dual Cross-X ✕✦)", gripY: 5.2, scale1p: 0.68, scale3p: 0.80, pitch3p: -60, rotY3p: Math.PI/2 }},
}};

const canvas = document.getElementById('canvas');
const renderer = new THREE.WebGLRenderer({{ canvas, antialias: false }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x101914);
scene.fog = new THREE.Fog(0x101914, 7, 26);

const camera = new THREE.PerspectiveCamera(72, window.innerWidth / window.innerHeight, 0.05, 100);
scene.add(new THREE.AmbientLight(0xbcccd8, 0.88));
const dl = new THREE.DirectionalLight(0xfff5e4, 0.92);
dl.position.set(4, 10, 6);
scene.add(dl);

// Blocky forest grass floor
const fc = document.createElement('canvas');
fc.width = 64; fc.height = 64;
const fctx = fc.getContext('2d');
for (let y = 0; y < 64; y += 4) for (let x = 0; x < 64; x += 4) {{
  const v = ((x * 7 + y * 13) % 19) - 9;
  fctx.fillStyle = `rgb(${{34+v}}, ${{62+v}}, ${{34+v}})`;
  fctx.fillRect(x, y, 4, 4);
}}
const fTex = new THREE.CanvasTexture(fc);
fTex.magFilter = fTex.minFilter = THREE.NearestFilter;
fTex.wrapS = fTex.wrapT = THREE.RepeatWrapping;
fTex.repeat.set(24, 24);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(48, 48), new THREE.MeshLambertMaterial({{ map: fTex }}));
floor.rotation.x = -Math.PI / 2;
scene.add(floor);
const gh = new THREE.GridHelper(32, 32, 0x2a4030, 0x1b2b20);
gh.position.y = 0.005;
scene.add(gh);

// Zombie Target Dummy
const dummyGroup = new THREE.Group();
dummyGroup.position.set(0, 0, -1.85);
const dummyMats = [];
function addDummyPart(w, h, d, x, y, z, col) {{
  const m = new THREE.MeshLambertMaterial({{ color: col }});
  dummyMats.push({{ mat: m, base: new THREE.Color(col) }});
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  mesh.position.set(x, y, z);
  dummyGroup.add(mesh);
}}
addDummyPart(0.25, 0.75, 0.25, -0.13, 0.375, 0, 0x2e3b6e);
addDummyPart(0.25, 0.75, 0.25,  0.13, 0.375, 0, 0x2e3b6e);
addDummyPart(0.50, 0.75, 0.25,  0.00, 1.125, 0, 0x2d7b74);
addDummyPart(0.50, 0.50, 0.50,  0.00, 1.75,  0, 0x4b7843);
addDummyPart(0.25, 0.25, 0.65, -0.38, 1.35, 0.25, 0x4b7843);
addDummyPart(0.25, 0.25, 0.65,  0.38, 1.35, 0.25, 0x4b7843);
scene.add(dummyGroup);

// 3rd-Person Steve
const playerGroup = new THREE.Group();
function addP(w, h, d, x, y, z, col) {{
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshLambertMaterial({{ color: col }}));
  mesh.position.set(x, y, z);
  playerGroup.add(mesh);
}}
addP(0.25, 0.75, 0.25, -0.13, 0.375, 0, 0x3b486e);
addP(0.25, 0.75, 0.25,  0.13, 0.375, 0, 0x3b486e);
addP(0.50, 0.75, 0.25,  0.00, 1.125, 0, 0x4b6a88);
addP(0.50, 0.50, 0.50,  0.00, 1.75,  0, 0xd9b391);
addP(0.10, 0.06, 0.02, -0.11, 1.77, -0.255, 0x262038);
addP(0.10, 0.06, 0.02,  0.11, 1.77, -0.255, 0x262038);
addP(0.24, 0.72, 0.24, -0.37, 1.12,  0, 0xd9b391);
const rightArmPivot = new THREE.Group();
rightArmPivot.position.set(0.37, 1.42, 0);
const armMesh = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.72, 0.24), new THREE.MeshLambertMaterial({{ color: 0xd9b391 }}));
armMesh.position.set(0, -0.30, 0);
rightArmPivot.add(armMesh);
playerGroup.add(rightArmPivot);
playerGroup.visible = false;
scene.add(playerGroup);

// Load pixel-art textures
const loader = new THREE.TextureLoader();
function loadPixTex(url) {{
  const t = loader.load(url);
  t.magFilter = t.minFilter = THREE.NearestFilter;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}}
const weaponTex = loadPixTex(WEAPON_TEX_URL);
const vfxTexs = {{}};
for (const k of Object.keys(VFX_TEX_URLS)) vfxTexs[k] = loadPixTex(VFX_TEX_URLS[k]);

// Build java_block weapon mesh
function buildWeaponMesh(data, gripY) {{
  const group = new THREE.Group();
  const faceOrder = ['east', 'west', 'up', 'down', 'south', 'north'];
  for (const el of data.elements) {{
    const w = (el.to[0] - el.from[0]) / 16;
    const h = (el.to[1] - el.from[1]) / 16;
    const d = (el.to[2] - el.from[2]) / 16;
    const geo = new THREE.BoxGeometry(w, h, d);
    const uvAttr = geo.attributes.uv;
    for (let fi = 0; fi < 6; fi++) {{
      const fiData = el.faces[faceOrder[fi]];
      if (!fiData) continue;
      const [u0, v0, u1, v1] = fiData.uv.map(v => v / 16);
      const b = fi * 4;
      uvAttr.setXY(b+0, u0, 1-v0); uvAttr.setXY(b+1, u1, 1-v0);
      uvAttr.setXY(b+2, u0, 1-v1); uvAttr.setXY(b+3, u1, 1-v1);
    }}
    uvAttr.needsUpdate = true;
    const mat = (el.shade === false)
      ? new THREE.MeshBasicMaterial({{ map: weaponTex, alphaTest: 0.5 }})
      : new THREE.MeshLambertMaterial({{ map: weaponTex, alphaTest: 0.5 }});
    const mesh = new THREE.Mesh(geo, mat);
    const cx = ((el.from[0] + el.to[0]) / 2 - 8) / 16;
    const cy = ((el.from[1] + el.to[1]) / 2 - gripY) / 16;
    const cz = ((el.from[2] + el.to[2]) / 2 - 8) / 16;
    if (el.rotation) {{
      const ox = (el.rotation.origin[0] - 8) / 16;
      const oy = (el.rotation.origin[1] - gripY) / 16;
      const oz = (el.rotation.origin[2] - 8) / 16;
      const piv = new THREE.Group();
      piv.position.set(ox, oy, oz);
      mesh.position.set(cx - ox, cy - oy, cz - oz);
      piv.rotation[el.rotation.axis] = THREE.MathUtils.degToRad(el.rotation.angle);
      piv.add(mesh);
      group.add(piv);
    }} else {{
      mesh.position.set(cx, cy, cz);
      group.add(mesh);
    }}
  }}
  return group;
}}

// Build textured Minecraft Player-Skin Arm (supports live 64x64 Minecraft skins OR crisp default Steve arm!)
function makeDefaultArmCanvas() {{
  const c = document.createElement('canvas'); c.width = 64; c.height = 64;
  const x = c.getContext('2d');
  // Standard 64x64 MC Skin Right Arm region (40..56, 16..32) + Left Arm (32..48, 48..64)
  const paintArm = (ox, oy) => {{
    x.fillStyle = '#367c92'; x.fillRect(ox, oy, 16, 4);
    x.fillStyle = '#4898ae'; x.fillRect(ox + 4, oy, 4, 4);
    x.fillStyle = '#5caecc'; x.fillRect(ox, oy + 4, 16, 1);
    x.fillStyle = '#cea27e'; x.fillRect(ox, oy + 5, 16, 11);
    x.fillStyle = '#e0b692'; x.fillRect(ox + 4, oy + 5, 4, 11);
    x.fillStyle = '#b68866'; x.fillRect(ox + 12, oy + 5, 4, 11);
  }};
  paintArm(40, 16); paintArm(32, 48);
  return c;
}}
const fpvSkinTex = new THREE.CanvasTexture(makeDefaultArmCanvas());
fpvSkinTex.magFilter = fpvSkinTex.minFilter = THREE.NearestFilter;
fpvSkinTex.colorSpace = THREE.SRGBColorSpace;
const fpvArmMat = new THREE.MeshLambertMaterial({{ map: fpvSkinTex }});

function makeSkinArmGeo(isLeft, isSlim) {{
  const aw = isSlim ? 3 : 4;
  const geo = new THREE.BoxGeometry(isSlim ? 0.145 : 0.19, 0.56, 0.19);
  const uv = geo.attributes.uv;
  // Exact Minecraft 64x64 Classic (4px) & Slim/Alex (3px) arm UV layout!
  const ox = isLeft ? 32 : 40, oy = isLeft ? 48 : 16;
  const setFace = (fi, u0, v0, u1, v1) => {{
    const b = fi * 4;
    uv.setXY(b+0, u0/64, 1-v0/64); uv.setXY(b+1, u1/64, 1-v0/64);
    uv.setXY(b+2, u0/64, 1-v1/64); uv.setXY(b+3, u1/64, 1-v1/64);
  }};
  // Three.js BoxGeometry faces: east(+X), west(-X), up(+Y), down(-Y), south(+Z), north(-Z)
  setFace(0, ox+0,      oy+4, ox+4,        oy+16);
  setFace(1, ox+4+aw,   oy+4, ox+8+aw,     oy+16);
  setFace(2, ox+4,      oy+0, ox+4+aw,     oy+4);
  setFace(3, ox+4+aw,   oy+0, ox+4+aw*2,   oy+4);
  setFace(4, ox+8+aw,   oy+4, ox+8+aw*2,   oy+16);
  setFace(5, ox+4,      oy+4, ox+4+aw,     oy+16);
  uv.needsUpdate = true;
  return geo;
}}

function makeSkinArmMesh(isLeft) {{
  const mesh = new THREE.Mesh(makeSkinArmGeo(isLeft, false), fpvArmMat);
  mesh.rotation.x = Math.PI / 2 - 0.18;
  mesh.position.set(0, -0.09, 0.25);
  return mesh;
}}

let isSlimSkin = false;
function applySlimMode(slim) {{
  isSlimSkin = !!slim;
  document.getElementById('btnSlim').textContent = isSlimSkin ? 'Slim' : 'Classic';
  document.getElementById('btnSlim').classList.toggle('active', isSlimSkin);
  fpvRightArmMesh.geometry.dispose();
  fpvLeftArmMesh.geometry.dispose();
  fpvRightArmMesh.geometry = makeSkinArmGeo(false, isSlimSkin);
  fpvLeftArmMesh.geometry  = makeSkinArmGeo(true,  isSlimSkin);
}}
function toggleSlimSkin() {{ applySlimMode(!isSlimSkin); }}

let showFpvArms = true;
function toggleFpvArms() {{
  showFpvArms = !showFpvArms;
  document.getElementById('btnFpvArms').classList.toggle('active', showFpvArms);
  fpvRightArmMesh.visible = showFpvArms;
  fpvLeftArmMesh.visible = showFpvArms;
}}

function loadPlayerSkin(ignOverride) {{
  const ign = (ignOverride || document.getElementById('skinInput').value || '').trim();
  if (!ign) return;
  const img = new Image();
  img.crossOrigin = 'anonymous';
  img.onload = () => {{
    const c = document.createElement('canvas'); c.width = 64; c.height = 64;
    const ctx = c.getContext('2d');
    ctx.drawImage(img, 0, 0, 64, 64);
    if (img.height === 32) {{ ctx.drawImage(img, 40, 16, 16, 16, 32, 48, 16, 16); }}
    // Auto-detect Minecraft Slim (Alex 3px) skin: pixel (54, 20) is transparent on Slim skins!
    const px = ctx.getImageData(54, 20, 1, 1).data;
    const detectedSlim = (img.height === 64 && px[3] === 0);
    applySlimMode(detectedSlim);
    fpvSkinTex.image = c; fpvSkinTex.needsUpdate = true;
    document.getElementById('stMove').textContent = 'SKIN: ' + ign + (detectedSlim ? ' (Slim)' : ' (Classic)');
  }};
  img.onerror = () => {{
    if (!img.dataset.fb) {{ img.dataset.fb = '1'; img.src = 'https://mc-heads.net/skin/' + encodeURIComponent(ign); }}
  }};
  img.src = 'https://minotar.net/skin/' + encodeURIComponent(ign);
}}

const hand1P = new THREE.Group();
const fpvRightArmMesh = makeSkinArmMesh(false);
hand1P.add(fpvRightArmMesh);
const offHand1P = new THREE.Group();
const fpvLeftArmMesh = makeSkinArmMesh(true);
offHand1P.add(fpvLeftArmMesh);
camera.add(hand1P);
camera.add(offHand1P);
scene.add(camera);
loadPlayerSkin('TewTus');

// Build ALL 4 Bow stages (standby + pulling_0/1/2 with flexing limbs, V-string & 3D arrow!) in RIGHT HAND just like Minecraft!
const bowStageMeshes1P = [], bowStageMeshes3P = [];
const meshes1P = {{}}, meshes3P = {{}};
for (const k of Object.keys(WEAPONS_JSON)) {{
  const meta = WEAPON_META[k];
  if (k === 'bow') {{
    const g1 = new THREE.Group(), g3 = new THREE.Group();
    for (let s = 0; s < 4; s++) {{
      const bm1 = buildWeaponMesh(BOW_STAGES_JSON[s], meta.gripY);
      bm1.rotation.y = Math.PI / 2;
      bm1.scale.setScalar(meta.scale1p);
      bm1.visible = (s === 0);
      g1.add(bm1); bowStageMeshes1P.push(bm1);

      const bm3 = buildWeaponMesh(BOW_STAGES_JSON[s], meta.gripY);
      bm3.scale.setScalar(meta.scale3p);
      bm3.position.set(0, -0.60, -0.10);
      bm3.rotation.order = 'XYZ';
      bm3.rotation.set(THREE.MathUtils.degToRad(meta.pitch3p), meta.rotY3p, 0);
      bm3.visible = (s === 0);
      g3.add(bm3); bowStageMeshes3P.push(bm3);
    }}
    g1.visible = false; g3.visible = false;
    hand1P.add(g1); rightArmPivot.add(g3);
    meshes1P.bow = g1; meshes3P.bow = g3;
  }} else {{
    const m1 = buildWeaponMesh(WEAPONS_JSON[k], meta.gripY);
    m1.rotation.y = Math.PI / 2;
    m1.scale.setScalar(meta.scale1p);
    m1.visible = (k === 'sword');
    hand1P.add(m1);
    meshes1P[k] = m1;

    const m3 = buildWeaponMesh(WEAPONS_JSON[k], meta.gripY);
    m3.scale.setScalar(meta.scale3p);
    m3.position.set(0, -0.60, -0.10);
    m3.rotation.order = 'XYZ';
    m3.rotation.set(THREE.MathUtils.degToRad(meta.pitch3p), meta.rotY3p, 0);
    m3.visible = (k === 'sword');
    rightArmPivot.add(m3);
    meshes3P[k] = m3;
  }}
}}
function setBowPullStage(stageIdx) {{
  for (let s = 0; s < 4; s++) {{
    bowStageMeshes1P[s].visible = (s === stageIdx);
    bowStageMeshes3P[s].visible = (s === stageIdx);
  }}
}}
// Real 3D flying Wooden Arrow mesh fired on Bow release!
const flyingArrow3D = buildWeaponMesh(ARROW_JSON, 8.0);
flyingArrow3D.rotation.y = Math.PI / 2;
flyingArrow3D.scale.setScalar(0.85);
flyingArrow3D.visible = false;
scene.add(flyingArrow3D);

// Helper to build textured VFX quads
const allVfxMats = [];
function makeQuad(w, h, tex, u0, vTop, u1, vBot, horiz=false, northHalf=false) {{
  const geo = new THREE.PlaneGeometry(w, h);
  if (horiz) {{
    geo.rotateX(-Math.PI / 2);
    if (northHalf) geo.translate(0, 0, -h / 2);
  }}
  const uv = geo.attributes.uv;
  uv.setXY(0, u0, vTop); uv.setXY(1, u1, vTop);
  uv.setXY(2, u0, vBot); uv.setXY(3, u1, vBot);
  uv.needsUpdate = true;
  const mat = new THREE.MeshBasicMaterial({{ map: tex, transparent: true, side: THREE.DoubleSide, depthWrite: false, opacity: 1.0 }});
  allVfxMats.push(mat);
  return new THREE.Mesh(geo, mat);
}}

// --- VFX RIG A: SWORD & DAGGER (4-Frame Wipe + Echo + Starburst + Sparks) ---
function createSlashRig(tex, size, isDagger) {{
  const piv = new THREE.Group();
  piv.position.set(0.05, 1.28, -0.10);
  const f = [
    makeQuad(size, size, tex, 0.0, 1.0, 0.5, 0.5, true),
    makeQuad(size, size, tex, 0.5, 1.0, 1.0, 0.5, true),
    makeQuad(size, size, tex, 0.0, 0.5, 0.5, 0.0, true),
    makeQuad(size, size/2, tex, 0.5, 0.5, 1.0, 0.25, true, true),
  ];
  f.forEach(m => {{ m.visible = false; piv.add(m); }});
  const echo = makeQuad(size * (isDagger ? 0.95 : 0.78), size * (isDagger ? 0.95 : 0.78), tex, 0.5, 1.0, 1.0, 0.5, true);
  echo.position.y = 0.05; echo.visible = false; piv.add(echo);

  const star = new THREE.Group();
  star.position.set(0, 0, -size * 0.48);
  const ss = isDagger ? 0.62 : 0.75;
  const s1 = makeQuad(ss, ss, tex, 0.50, 0.25, 0.75, 0.00);
  const s2 = makeQuad(ss, ss, tex, 0.50, 0.25, 0.75, 0.00); s2.rotation.y = Math.PI / 2;
  star.add(s1, s2); star.visible = false; piv.add(star);

  const sparks = new THREE.Group();
  [[-0.85, 0.18, -0.82, 0xfff5c0], [0.80, -0.12, -0.92, 0xd8f0ff], [0.10, 0.28, -1.2, 0xffe49e]].forEach(([x,y,z,c]) => {{
    const sp = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 0.08), new THREE.MeshBasicMaterial({{ color: c }}));
    sp.position.set(x * (size/2.625), y, z * (size/2.625));
    sparks.add(sp);
  }});
  sparks.visible = false; piv.add(sparks);
  scene.add(piv);
  return {{ piv, f, echo, star, sparks, isDagger }};
}}

// Crossed '+' Z-axis beam pair (vertical Y-Z plane + horizontal X-Z plane) with uTip strictly at -Z (Forward) and uTail at +Z (Rear)!
function makeZBeamPair(len, h, tex, uTip, vTop, uTail, vBot) {{
  const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({{ map: tex, transparent: true, side: THREE.DoubleSide, depthWrite: false, opacity: 1.0 }});
  allVfxMats.push(mat);

  // Plane 1 (Vertical Y-Z): rotateY(-PI/2) maps local x (-len/2..+len/2) -> z (-len/2..+len/2), y -> y
  const geo1 = new THREE.PlaneGeometry(len, h);
  geo1.rotateY(-Math.PI / 2);
  geo1.translate(0, 0, -len / 2);
  const uv1 = geo1.attributes.uv;
  uv1.setXY(0, uTip, vTop); uv1.setXY(1, uTail, vTop);
  uv1.setXY(2, uTip, vBot); uv1.setXY(3, uTail, vBot);
  uv1.needsUpdate = true;

  // Plane 2 (Horizontal X-Z): rotateX(-PI/2) then rotateY(-PI/2) maps (x, y, 0) -> (+y, 0, +x) -> FLAT horizontal along Z!
  const geo2 = new THREE.PlaneGeometry(len, h);
  geo2.rotateX(-Math.PI / 2);
  geo2.rotateY(-Math.PI / 2);
  geo2.translate(0, 0, -len / 2);
  const uv2 = geo2.attributes.uv;
  uv2.setXY(0, uTip, vTop); uv2.setXY(1, uTail, vTop);
  uv2.setXY(2, uTip, vBot); uv2.setXY(3, uTail, vBot);
  uv2.needsUpdate = true;

  g.add(new THREE.Mesh(geo1, mat), new THREE.Mesh(geo2, mat));
  return g;
}}

// --- VFX RIG B: SPEAR — PLANAR THRUST FLURRY (4 Asymmetric Beveled Lances + Twin Sonic Collars + Glints!) ---
function createSpearRig(tex) {{
  const piv = new THREE.Group();
  piv.position.set(0.05, 1.26, -0.10);
  function mkLance(x, y, z, len, h, vTop, vBot) {{
    const g = makeZBeamPair(len, h, tex, 0.0, vTop, 0.5, vBot);
    g.position.set(x, y, z);
    g.visible = false; piv.add(g);
    return g;
  }}
  const lances = [
    mkLance( 0.00,  0.00, -0.15, 2.35, 0.58, 1.00, 1.0 - 20/128),
    mkLance(-0.26,  0.28, -0.20, 2.05, 0.40, 1.0 - 22/128, 1.0 - 36/128),
    mkLance( 0.28, -0.22, -0.25, 2.15, 0.44, 1.0 - 22/128, 1.0 - 36/128),
    mkLance(-0.10,  0.14, -0.20, 2.55, 0.64, 1.00, 1.0 - 20/128),
  ];
  const col1 = makeQuad(1.38, 1.62, tex, 0.5, 1.0, 0.5 + 48/128, 1.0 - 48/128);
  col1.position.set(0, 0, -0.85); col1.rotation.x = 0.20; col1.visible = false; piv.add(col1);
  const col2 = makeQuad(1.15, 1.38, tex, 0.5, 1.0, 0.5 + 48/128, 1.0 - 48/128);
  col2.position.set(0.12, -0.10, -1.35); col2.rotation.x = -0.18; col2.visible = false; piv.add(col2);

  const glints = [0, 1].map(i => {{
    const sg = new THREE.Group();
    sg.position.set(i === 0 ? 0 : 0.26, i === 0 ? 0 : -0.20, i === 0 ? -1.85 : -1.95);
    const a = makeQuad(0.82, 0.82, tex, 0.0, 1.0 - 40/128, 0.25, 1.0 - 72/128);
    const b = makeQuad(0.82, 0.82, tex, 0.0, 1.0 - 40/128, 0.25, 1.0 - 72/128); b.rotation.y = Math.PI/2;
    sg.add(a, b); sg.visible = false; piv.add(sg);
    return sg;
  }});
  scene.add(piv);
  return {{ piv, lances, col1, col2, glints }};
}}

// --- VFX RIG C: BOW — CHARGE & SONIC RELEASE (Twin Mach Crescents + Boot Dust Ring + Razor Mint Arrow Streak!) ---
function createBowRig(tex) {{
  const piv = new THREE.Group();
  piv.position.set(0.05, 1.38, -0.25);
  const m1 = makeQuad(1.50, 1.75, tex, 0.0, 1.0, 48/128, 1.0 - 48/128);
  m1.position.z = -0.65; m1.visible = false; piv.add(m1);
  const m2 = makeQuad(1.18, 1.40, tex, 0.0, 1.0, 48/128, 1.0 - 48/128);
  m2.position.z = -1.25; m2.visible = false; piv.add(m2);

  const dust = makeQuad(1.75, 1.75, tex, 48/128, 1.0, 96/128, 1.0 - 48/128, true);
  dust.position.set(0, -1.33, 0.25); dust.visible = false; piv.add(dust);

  const arrow = makeZBeamPair(2.6, 0.56, tex, 0.0, 1.0 - 52/128, 0.5, 1.0 - 72/128);
  arrow.visible = false; piv.add(arrow);

  const star = new THREE.Group();
  star.position.z = -0.45;
  const s1 = makeQuad(0.95, 0.95, tex, 0.5, 1.0 - 52/128, 0.75, 1.0 - 84/128);
  const s2 = makeQuad(0.95, 0.95, tex, 0.5, 1.0 - 52/128, 0.75, 1.0 - 84/128); s2.rotation.y = Math.PI/2;
  star.add(s1, s2); star.visible = false; piv.add(star);

  const motes = new THREE.Group();
  motes.position.z = -0.55;
  [[-0.45, 0.28, 0, 0x7cf2dc], [0.45, -0.25, -0.1, 0xf26468], [0, 0.48, -0.2, 0xc8fff2]].forEach(([x,y,z,c]) => {{
    const sp = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.075, 0.075), new THREE.MeshBasicMaterial({{ color: c }}));
    sp.position.set(x, y, z); motes.add(sp);
  }});
  motes.visible = false; piv.add(motes);
  scene.add(piv);
  return {{ piv, m1, m2, dust, arrow, star, motes }};
}}

// --- VFX RIG D: STAFF (Spinning Forest-Mint Rune Circle + Wisp Bolt + Nova Starburst) ---
function createStaffRig(tex) {{
  const piv = new THREE.Group();
  piv.position.set(0.05, 1.42, -0.45);
  const r1 = makeQuad(1.65, 1.65, tex, 0.0, 1.0, 0.5, 0.5);
  r1.position.z = -0.45; r1.visible = false; piv.add(r1);
  const r2 = makeQuad(2.15, 2.15, tex, 0.0, 1.0, 0.5, 0.5);
  r2.position.z = -0.85; r2.visible = false; piv.add(r2);

  const bolt = makeZBeamPair(1.9, 0.65, tex, 0.5, 1.0, 1.0, 0.75);
  bolt.visible = false; piv.add(bolt);

  const star = new THREE.Group();
  star.position.z = -1.35;
  const s1 = makeQuad(1.05, 1.05, tex, 0.50, 0.50, 0.75, 0.25);
  const s2 = makeQuad(1.05, 1.05, tex, 0.50, 0.50, 0.75, 0.25); s2.rotation.y = Math.PI / 2;
  star.add(s1, s2); star.visible = false; piv.add(star);
  scene.add(piv);
  return {{ piv, r1, r2, bolt, star }};
}}

const rigs = {{
  sword:  createSlashRig(vfxTexs.sword, 2.625, false),
  dagger: createSlashRig(vfxTexs.dagger, 1.75, true),
  spear:  createSpearRig(vfxTexs.spear),
  bow:    createBowRig(vfxTexs.bow),
  staff:  createStaffRig(vfxTexs.staff),
}};

function hideAllVfx() {{
  for (const k of ['sword', 'dagger']) {{
    rigs[k].f.forEach(m => m.visible = false);
    rigs[k].echo.visible = rigs[k].star.visible = rigs[k].sparks.visible = false;
  }}
  rigs.spear.lances.forEach(m => m.visible = false);
  rigs.spear.col1.visible = rigs.spear.col2.visible = false;
  rigs.spear.glints.forEach(m => m.visible = false);
  rigs.bow.m1.visible = rigs.bow.m2.visible = rigs.bow.dust.visible = rigs.bow.arrow.visible = rigs.bow.star.visible = rigs.bow.motes.visible = false;
  flyingArrow3D.visible = false;
  setBowPullStage(0);
  rigs.staff.r1.visible = rigs.staff.r2.visible = rigs.staff.bolt.visible = rigs.staff.star.visible = false;
}}

// Synthesized Web Audio FX tailored per weapon!
let audioCtx = null;
function playWeaponSFX(w, hitIdx) {{
  try {{
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    const now = audioCtx.currentTime;
    if (w === 'staff') {{
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = 'triangle';
      const baseF = hitIdx === 2 ? 520 : (hitIdx === 1 ? 740 : 620);
      osc.frequency.setValueAtTime(baseF, now);
      osc.frequency.exponentialRampToValueAtTime(baseF * 1.45, now + 0.16);
      g.gain.setValueAtTime(0.18, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.22);
      osc.connect(g); g.connect(audioCtx.destination);
      osc.start(now); osc.stop(now + 0.22);
      return;
    }}
    const dur = w === 'dagger' ? 0.09 : 0.14;
    const buf = audioCtx.createBuffer(1, audioCtx.sampleRate * dur, audioCtx.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) {{
      const t = i / d.length;
      d[i] = (Math.random() * 2 - 1) * Math.sin(t * Math.PI) * (1 - t) * 0.35;
    }}
    const src = audioCtx.createBufferSource(); src.buffer = buf;
    const flt = audioCtx.createBiquadFilter(); flt.type = 'bandpass';
    const mult = w === 'dagger' ? 1.55 : (w === 'bow' ? 1.35 : (hitIdx === 2 ? 0.85 : (hitIdx === 1 ? 1.25 : 1.05)));
    flt.frequency.setValueAtTime(1150 * mult, now);
    flt.frequency.exponentialRampToValueAtTime(360 * mult, now + dur);
    flt.Q.value = 1.9;
    src.connect(flt); flt.connect(audioCtx.destination);
    src.start(now);
  }} catch (e) {{}}
}}

let currentWeapon = 'sword';
let camMode = '1p';
let speedMult = 1.0, scaleMult = 1.0, alphaMult = 1.0;
let combo = 0, activeHit = 0, comboReset = 0, animTime = -1, dummyFlash = 0;
let orbitYaw = 0.65, orbitPitch = 0.30, orbitDist = 3.6, isDragging = false, lastX = 0, lastY = 0;

function selectWeapon(w) {{
  currentWeapon = w;
  combo = 0; animTime = -1;
  hideAllVfx();
  document.getElementById('wDesc').textContent = WEAPON_META[w].desc;
  for (const k of Object.keys(WEAPONS_JSON)) {{
    meshes1P[k].visible = (k === w);
    meshes3P[k].visible = (k === w);
    document.getElementById('wb-' + k).classList.toggle('active', k === w);
  }}
  document.getElementById('stMove').textContent = w.toUpperCase() + ' Ready';
  document.getElementById('stCombo').textContent = 'Hit: -';
}}

function setCam(m) {{
  camMode = m;
  document.getElementById('btn1p').classList.toggle('active', m === '1p');
  document.getElementById('btn3p').classList.toggle('active', m === '3p');
  document.getElementById('crosshair').style.display = m === '1p' ? 'block' : 'none';
  hand1P.visible = (m === '1p');
  offHand1P.visible = (m === '1p');
  playerGroup.visible = (m === '3p');
}}

function updateSliders() {{
  speedMult = parseFloat(document.getElementById('slSpeed').value);
  scaleMult = parseFloat(document.getElementById('slScale').value);
  alphaMult = parseFloat(document.getElementById('slAlpha').value);
  document.getElementById('lblSpeed').textContent = speedMult.toFixed(2) + 'x';
  document.getElementById('lblScale').textContent = scaleMult.toFixed(2) + 'x';
  document.getElementById('lblAlpha').textContent = Math.round(alphaMult * 100) + '%';
  allVfxMats.forEach(m => m.opacity = alphaMult);
}}

function triggerAttack() {{
  hideAllVfx();
  const maxC = (currentWeapon === 'bow') ? 2 : 3;
  activeHit = combo;
  combo = (combo + 1) % maxC;
  comboReset = 1.6;
  animTime = 0.0;
  dummyFlash = (activeHit === maxC - 1) ? 0.28 : 0.18;
  playWeaponSFX(currentWeapon, activeHit);
  const label = (currentWeapon === 'bow')
    ? (activeHit === 1 ? 'CHARGED SHOT ✦' : 'QUICK SHOT')
    : (activeHit === 2 ? 'HIT 3 FINISHER ✦' : `HIT ${{activeHit + 1}}`);
  document.getElementById('stMove').textContent = currentWeapon.toUpperCase();
  document.getElementById('stCombo').textContent = label;
}}

canvas.addEventListener('mousedown', (e) => {{
  if (e.button === 0) {{
    if (camMode === '3p') {{ isDragging = true; lastX = e.clientX; lastY = e.clientY; }}
    triggerAttack();
  }}
}});
window.addEventListener('mousemove', (e) => {{
  if (!isDragging || camMode !== '3p') return;
  orbitYaw -= (e.clientX - lastX) * 0.008;
  orbitPitch = Math.max(0.05, Math.min(1.2, orbitPitch + (e.clientY - lastY) * 0.008));
  lastX = e.clientX; lastY = e.clientY;
}});
window.addEventListener('mouseup', () => isDragging = false);
window.addEventListener('keydown', (e) => {{
  if (e.code === 'Space') {{ e.preventDefault(); triggerAttack(); }}
  if (e.key === '1') selectWeapon('sword');
  if (e.key === '2') selectWeapon('spear');
  if (e.key === '3') selectWeapon('bow');
  if (e.key === '4') selectWeapon('staff');
  if (e.key === '5') selectWeapon('dagger');
}});
window.addEventListener('resize', () => {{
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}});

let prev = performance.now();
function animate(now) {{
  requestAnimationFrame(animate);
  const dt = Math.min(0.05, (now - prev) / 1000);
  prev = now;

  if (comboReset > 0) {{ comboReset -= dt; if (comboReset <= 0) combo = 0; }}

  if (camMode === '1p') {{
    camera.position.set(0, 1.62, 0.25);
    camera.lookAt(0, 1.38, -2.0);
  }} else {{
    camera.position.set(
      Math.sin(orbitYaw) * Math.cos(orbitPitch) * orbitDist,
      1.2 + Math.sin(orbitPitch) * orbitDist,
      -0.65 + Math.cos(orbitYaw) * Math.cos(orbitPitch) * orbitDist
    );
    camera.lookAt(0, 1.25, -0.75);
  }}

  const bob = Math.sin(now * 0.0025) * 0.010;
  // Authentic Minecraft Right-Hand Bow hold (`hand1P` on right side, `offHand1P` on left ready to draw string!)
  let hx = (currentWeapon === 'bow') ? 0.44 : 0.54, hy = (currentWeapon === 'bow') ? -0.34 + bob : -0.42 + bob, hz = (currentWeapon === 'bow') ? -0.80 : -0.74;
  let rx = (currentWeapon === 'bow') ? -0.02 : -0.22, ry = (currentWeapon === 'bow') ? 0.06 : 0.16, rz = (currentWeapon === 'bow') ? -0.04 : 0.08;
  let lx = (currentWeapon === 'bow') ? -0.46 : ((currentWeapon === 'spear') ? -0.26 : -0.52);
  let ly = (currentWeapon === 'bow') ? -0.48 + bob * 0.8 : -0.52 + bob * 0.8;
  let lz = (currentWeapon === 'bow') ? -0.72 : ((currentWeapon === 'spear') ? -0.88 : -0.68);
  let lrx = -0.18, lry = -0.22, lrz = -0.10;
  let armX = (currentWeapon === 'bow') ? 1.38 : ((currentWeapon === 'spear') ? 0.52 : 0.32), armY = -0.08, armZ = 0.05, armPushZ = 0.0;

  if (animTime >= 0) {{
    animTime += dt * speedMult;
    const easeOut = t => 1 - Math.pow(1 - t, 3);

    if (currentWeapon === 'sword' || currentWeapon === 'dagger') {{
      const isDg = (currentWeapon === 'dagger');
      const rig = rigs[currentWeapon];
      const isFin = (activeHit === 2);
      const isRev = (activeHit === 1);
      const dur = isDg ? (isFin ? 0.46 : 0.30) : (isFin ? 0.56 : 0.40);
      const flipX = isRev ? 1.0 : -1.0;
      const sc = isFin ? (isDg ? 1.24 : 1.34) : (isRev ? 1.06 : 1.0);
      const tilt = isDg ? (isRev ? -38 : 36) : (isFin ? 14 : (isRev ? -28 : 30));

      const vt = animTime - 0.02;
      const t1 = dur * 0.15, t2 = dur * 0.58, t3 = dur * 0.82;
      let af = (vt >= 0 && vt < t1) ? 0 : (vt >= t1 && vt < t2) ? 1 : (vt >= t2 && vt < t3) ? 2 : (vt >= t3 && vt < dur) ? 3 : -1;
      rig.f.forEach((m, i) => m.visible = (i === af));
      if (af >= 0) {{
        const p = Math.min(1, vt / dur);
        rig.piv.rotation.order = 'ZYX';
        rig.piv.rotation.set(THREE.MathUtils.degToRad(5), THREE.MathUtils.degToRad((-10 + 28 * p) * (-flipX)), THREE.MathUtils.degToRad(tilt));
        rig.piv.scale.set(flipX * sc * scaleMult, sc * scaleMult, sc * scaleMult);
        rig.echo.visible = isFin && (vt >= t1 && vt < t3);
        if (rig.echo.visible) {{
          rig.echo.rotation.z = isDg ? THREE.MathUtils.degToRad(-72) : 0;
          rig.echo.rotation.y = THREE.MathUtils.degToRad(-14 + 36 * ((vt - t1)/(t3 - t1)));
        }}
        rig.star.visible = isFin ? (vt >= t1 && vt < t3) : (vt >= t1 && vt < t2);
        if (rig.star.visible) {{
          const sp = (vt - t1) / ((isFin ? t3 : t2) - t1);
          rig.star.scale.setScalar(isFin ? (1.35 - 0.55 * sp) : (0.55 * (1 - 0.5 * sp)));
          rig.star.rotation.z = sp * 0.8;
        }}
        rig.sparks.visible = true;
        rig.sparks.scale.setScalar(Math.max(0, 1 - p) * (isFin ? 1.15 : 0.75));
        rig.sparks.rotation.y = THREE.MathUtils.degToRad(35 * p * (-flipX));
      }} else {{
        rig.echo.visible = rig.star.visible = rig.sparks.visible = false;
      }}

      const swDur = isDg ? 0.48 : (isFin ? 0.60 : 0.44);
      if (animTime < swDur) {{
        const handDur = isDg ? 0.22 : (isFin ? 0.36 : 0.28);
        const u = animTime < handDur ? Math.sin((animTime / handDur) * Math.PI) : 0;
        const dir = isRev ? -1 : 1;
        hx -= 0.72 * u * dir; hy -= 0.24 * u; hz -= 0.22 * u;
        rx -= 1.05 * u; ry += 1.05 * u * dir; rz += 1.15 * u * dir;
        if (isDg && isFin) {{ lx += 0.68 * u; ly -= 0.16 * u; lz -= 0.28 * u; lrx -= 0.95 * u; lry -= 0.95 * u; lrz -= 1.05 * u; }}
        else if (isFin) {{ lx += 0.30 * u; ly += 0.10 * u; lz -= 0.18 * u; lrx -= 0.55 * u; }}
        else {{ lx -= 0.12 * u; lz += 0.08 * u; }}
        armX = 0.32 + 1.15 * u; armY = -0.08 + 1.15 * u * dir;
      }} else {{ animTime = -1; hideAllVfx(); }}

    }} else if (currentWeapon === 'spear') {{
      const rig = rigs.spear;
      const isFlurry = (activeHit === 2);
      const isDouble = (activeHit === 1);
      const dur = isFlurry ? 0.72 : (isDouble ? 0.50 : 0.40);
      if (animTime < dur) {{
        rig.piv.scale.setScalar(scaleMult);
        const schedule = isFlurry
          ? [[0, 0.00, 0.34, 1.05], [1, 0.10, 0.34, 1.02], [2, 0.20, 0.36, 1.15], [3, 0.32, 0.38, 1.32]]
          : (isDouble ? [[1, 0.00, 0.32, 1.02], [2, 0.14, 0.34, 1.08]] : [[0, 0.00, 0.38, 0.98]]);
        rig.lances.forEach(m => m.visible = false);
        let activeThrust = 0;
        for (const [idx, t0, ld, zs] of schedule) {{
          const lt = animTime - t0;
          if (lt >= 0 && lt < ld) {{
            const lp = lt / ld;
            const m = rig.lances[idx];
            m.visible = true;
            const thick = lp < 0.18 ? (0.7 + 2.1 * lp) : Math.max(0.35, 1.08 - (lp - 0.18) * 0.85);
            m.scale.set(thick, thick, zs * Math.min(1.12, lp * 5.2));
            activeThrust = Math.max(activeThrust, Math.sin(Math.min(1, lp * 1.4) * Math.PI));
          }}
        }}
        // Sonic shock collars
        const c1t = animTime - 0.02;
        rig.col1.visible = (c1t >= 0 && c1t < 0.34);
        if (rig.col1.visible) rig.col1.scale.setScalar(0.35 + (isFlurry ? 0.95 : 0.72) * (c1t / 0.34));
        const c2t = animTime - (isFlurry ? 0.26 : 0.16);
        rig.col2.visible = (isFlurry || isDouble) && (c2t >= 0 && c2t < 0.40);
        if (rig.col2.visible) rig.col2.scale.setScalar(0.35 + (isFlurry ? 1.12 : 0.78) * (c2t / 0.40));

        // Pierce glints
        const g1t = animTime - 0.05;
        rig.glints[0].visible = (g1t >= 0 && g1t < 0.26);
        if (rig.glints[0].visible) rig.glints[0].scale.setScalar(0.95 * Math.sin((g1t / 0.26) * Math.PI));
        const g2t = animTime - (isFlurry ? 0.36 : 0.18);
        rig.glints[1].visible = (isFlurry || isDouble) && (g2t >= 0 && g2t < 0.30);
        if (rig.glints[1].visible) rig.glints[1].scale.setScalar((isFlurry ? 1.45 : 1.0) * Math.sin((g2t / 0.30) * Math.PI));

        // Rapid forward jabbing spear lunge (both hands drive forward)!
        hz -= (isFlurry ? 0.44 : 0.36) * activeThrust;
        lz -= (isFlurry ? 0.28 : 0.22) * activeThrust;
        rx -= 0.45 * activeThrust;
        armPushZ = -(isFlurry ? 0.36 : 0.28) * activeThrust;
        armX = 0.52 + 0.16 * activeThrust;
      }} else {{ animTime = -1; hideAllVfx(); }}

    }} else if (currentWeapon === 'bow') {{
      const rig = rigs.bow;
      // Authentic Minecraft Bow Draw Stages: Hit 0 = Quick Draw (0.28s) -> Release; Hit 1 = Full Charge Draw (0.68s -> pulling_0/1/2 + quiver) -> Sonic Release!
      const isCharged = (activeHit === 1);
      const chargeDur = isCharged ? 0.68 : 0.28;
      const relDur = 0.60;
      const total = chargeDur + relDur;
      if (animTime < total) {{
        rig.piv.scale.setScalar(scaleMult);
        if (animTime < chargeDur) {{
          // Phase 1: Right hand centers Bow steady; Left hand reaches across & draws bowstring + 3D Arrow through pulling_0 -> 1 -> 2!
          const cp = animTime / chargeDur;
          const stage = isCharged ? (cp < 0.34 ? 1 : (cp < 0.72 ? 2 : 3)) : (cp < 0.5 ? 1 : 2);
          setBowPullStage(stage);
          const quiver = (stage === 3) ? Math.sin(now * 0.075) * 0.008 : 0.0;
          // Right hand brings bow smoothly slightly toward center-right (just like Minecraft!)
          hx -= 0.14 * Math.min(1, cp * 2.2); hy += 0.06 * Math.min(1, cp * 2.2) + quiver; hz -= 0.06 * cp;
          ry += 0.14 * Math.min(1, cp * 2.0);
          // Left hand reaches across to grip bowstring & pulls back smoothly!
          lx += 0.56 * Math.min(1, cp * 2.0); ly += 0.14 * Math.min(1, cp * 2.0) + quiver; lz += (-0.10 + 0.34 * cp);
          lry -= 0.42 * Math.min(1, cp * 2.0); lrz += 0.18 * cp;
          if (isCharged) {{
            rig.motes.visible = true;
            rig.motes.position.z = -0.55;
            rig.motes.scale.setScalar(1.65 - 1.35 * cp);
            rig.motes.rotation.z = cp * 4.5;
            rig.star.visible = (cp > 0.65);
            if (rig.star.visible) rig.star.scale.setScalar(1.40 * ((cp - 0.65) / 0.35));
          }}
          armX = 1.42; armPushZ = 0.06 * cp;
        }} else {{
          // Phase 2: Bow snaps straight back to standby; 3D Wooden Arrow + Sonic Mach Boom launch straight at Zombie!
          setBowPullStage(0);
          const rt = animTime - chargeDur;
          const p = rt / relDur;
          rig.star.visible = (rt < 0.20);
          if (rig.star.visible) rig.star.scale.setScalar(1.45 * (1 - rt / 0.20));

          rig.m1.visible = (rt < 0.54);
          if (rig.m1.visible) {{ rig.m1.scale.setScalar(0.30 + 1.18 * (rt / 0.54)); rig.m1.rotation.z = p * 0.78; }}
          rig.m2.visible = (rt > 0.08 && rt < 0.58);
          if (rig.m2.visible) rig.m2.scale.setScalar(0.35 + 1.05 * ((rt - 0.08) / 0.50));

          rig.dust.visible = (rt < 0.56);
          if (rig.dust.visible) rig.dust.scale.setScalar(0.35 + 1.25 * (rt / 0.56));

          rig.arrow.visible = (rt < 0.46);
          if (rig.arrow.visible) {{
            const ap = rt / 0.46;
            rig.arrow.position.z = -0.25 - 2.6 * ap;
            rig.arrow.scale.set(1 - 0.30 * ap, 1 - 0.30 * ap, 0.5 + 0.9 * Math.sin(ap * Math.PI));
          }}
          // Flying 3D Wooden Arrow zips cleanly from bow grip straight into the Zombie!
          flyingArrow3D.visible = (rt < 0.38);
          if (flyingArrow3D.visible) {{
            const fp = Math.min(1, rt / 0.16);
            flyingArrow3D.position.set(0.06, 1.38, -0.55 - 1.55 * fp);
          }}

          rig.motes.visible = true;
          rig.motes.position.z = -0.55 - 1.6 * p;
          rig.motes.scale.setScalar(Math.max(0, 1 - p));
          const rec = Math.sin(Math.min(1, p * 1.8) * Math.PI);
          hz += 0.14 * rec; rx += 0.18 * rec;
          lx += 0.15 * (1 - p); lz += 0.24 * rec;
          armX = 1.38 + 0.14 * rec; armPushZ = 0.10 * rec;
        }}
      }} else {{ animTime = -1; hideAllVfx(); }}

    }} else if (currentWeapon === 'staff') {{
      const rig = rigs.staff;
      const isNova = (activeHit === 2);
      const dur = isNova ? 0.64 : 0.48;
      const spinDir = (activeHit === 1) ? -1 : 1;
      const p = animTime / dur;
      if (p < 1.0) {{
        rig.piv.scale.setScalar(scaleMult);
        rig.r1.visible = p < 0.88;
        if (rig.r1.visible) {{
          rig.r1.scale.setScalar(0.25 + (isNova ? 1.15 : 0.92) * easeOut(p));
          rig.r1.rotation.z = p * 2.2 * spinDir;
        }}
        rig.r2.visible = isNova && p > 0.18 && p < 0.92;
        if (rig.r2.visible) {{
          rig.r2.scale.setScalar(0.4 + 1.15 * easeOut((p - 0.18) / 0.74));
          rig.r2.rotation.z = -p * 2.6;
        }}
        rig.bolt.visible = true;
        rig.bolt.position.z = -(isNova ? 1.5 : 1.1) * p;
        rig.bolt.scale.setScalar(0.4 + 0.85 * Math.sin(p * Math.PI));
        rig.star.visible = p > 0.16 && p < 0.80;
        if (rig.star.visible) {{
          const sp = (p - 0.16) / 0.64;
          rig.star.scale.setScalar((isNova ? 1.4 : 0.75) * Math.sin(sp * Math.PI));
          rig.star.rotation.z = sp * 1.1;
        }}
        // Arcane staff raise & off-hand rune channel!
        const cast = Math.sin(p * Math.PI);
        hy += 0.18 * cast; hz -= 0.14 * cast; rx -= 0.45 * cast;
        lx += 0.22 * cast; ly += 0.24 * cast; lz -= 0.22 * cast; lrx -= 0.48 * cast;
        armX = 0.32 + 1.25 * cast;
      }} else {{ animTime = -1; hideAllVfx(); }}
    }}
  }}

  rightArmPivot.position.set(0.37, 1.42, armPushZ);
  rightArmPivot.rotation.order = 'YXZ';
  rightArmPivot.rotation.set(armX, armY, armZ);
  hand1P.position.set(hx, hy, hz);
  hand1P.rotation.set(rx, ry, rz);
  offHand1P.position.set(lx, ly, lz);
  offHand1P.rotation.set(lrx, lry, lrz);

  if (dummyFlash > 0) {{
    dummyFlash = Math.max(0, dummyFlash - dt);
    const k = dummyFlash / 0.25;
    dummyGroup.position.z = -1.85 - k * 0.18;
    dummyGroup.rotation.x = -k * 0.14;
    dummyMats.forEach(o => o.mat.color.copy(o.base).lerp(new THREE.Color(0xd93025), Math.min(1, k * 0.78)));
  }} else {{
    dummyGroup.position.z = -1.85;
    dummyGroup.rotation.x = 0;
  }}

  renderer.render(scene, camera);
}}
animate(performance.now());
</script>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Built Unified 5-Weapon 3D Tester: {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB)")
