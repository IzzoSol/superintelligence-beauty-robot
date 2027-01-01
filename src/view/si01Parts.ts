// @ts-nocheck
// Procedural SI-01 part geometry and PBR materials, ported from the owner's own teardown viewer
// (rounded boxes, lathe/capsule/cylinder shapes, polished chrome, navy shell with gold trim, porcelain face and cap).
// The ported code builds one THREE.Group per part; rig.ts attaches each group to the joint hierarchy.
import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

export const FACE: Record<string, THREE.Mesh> = {}
const FACE_REFS = FACE
const EXPRESSIONS: Record<string, [number, number, number, number]> = {
  // mouth open, lip spread, corner tilt (rad), lower-lip drop
  neutral: [0.05, 1.0, 0, 0], singing: [0.75, 0.9, 0, 0.006], smirk: [0.05, 1.05, 0.14, 0], shout: [1.3, 1.15, 0, 0.011],
}
export function setExpression(name: string) {
  const e = EXPRESSIONS[name]
  if (!e || !FACE.mouth) return false
  FACE.mouth.scale.set(1.0 * e[1], Math.max(0.05, e[0] * 0.9), 0.5)
  FACE.lipU.scale.x = 1.0 * e[1]; FACE.lipL.scale.x = 0.92 * e[1]
  FACE.lipU.rotation.z = e[2]; FACE.lipL.rotation.z = e[2]; FACE.mouth.rotation.z = e[2]
  FACE.lipL.position.y = -0.0565 - e[3]
  return true
}
export const EXPRESSION_NAMES = Object.keys(EXPRESSIONS)

export function buildSi01Parts() {
function std(o){
  if (THREE.MeshPhysicalMaterial){
    // Neutral base: no coloured sheen by default. Coloured sheen is set per
    // material below — the old blue sheen (0x8fa8d8) made the black hair read
    // blue-gray under the key/rim lights.
    var phys = { clearcoat:0.25, clearcoatRoughness:0.35, sheen:0.15, sheenRoughness:0.6,
                 sheenColor:new THREE.Color(0xffffff) };
    for (var k in o) phys[k] = o[k];
    return new THREE.MeshPhysicalMaterial(phys);
  }
  return new THREE.MeshStandardMaterial(o);
}
var MAT = {
  // Reference uniform is near-black navy matte wool, not blue glossy shell:
  // no metalness/clearcoat (std() defaults clearcoat 0.25 + white sheen = plastic).
  navy:      std({ color:0x0e1729, roughness:0.85, metalness:0.0, envMapIntensity:0.25, clearcoat:0, sheen:0.3, sheenColor:new THREE.Color(0x22345a) }),
  navyLight: std({ color:0x14203a, roughness:0.82, metalness:0.0, envMapIntensity:0.25, clearcoat:0, sheen:0.3, sheenColor:new THREE.Color(0x22345a) }),
  navyDark:  std({ color:0x080f1e, roughness:0.88, metalness:0.0, envMapIntensity:0.2, clearcoat:0, sheen:0.2, sheenColor:new THREE.Color(0x182842) }),
  gold:      std({ color:0xd9b545, roughness:0.22, metalness:1.0, envMapIntensity:1.2, clearcoat:0.4, sheen:0 }),
  goldDark:  std({ color:0xa8842a, roughness:0.42, metalness:1.0,  envMapIntensity:0.9 }),
  chrome:    std({ color:0xc9d2dc, roughness:0.15, metalness:1.0,  envMapIntensity:1.15, clearcoat:0.15, clearcoatRoughness:0.12, sheen:0 }),
  chromeDark:std({ color:0x5f6874, roughness:0.34, metalness:0.95, envMapIntensity:1.0, clearcoat:0, sheen:0 }),
  // Legs/boots/hands are bright mirror chrome in the manual standard (pinned SI-01 character renders).
  chromeLeg: std({ color:0xd7dde6, roughness:0.12, metalness:1.0, envMapIntensity:1.25, clearcoat:0.12, clearcoatRoughness:0.2, sheen:0 }),
  blackGloss:std({ color:0x07090d, roughness:0.1, metalness:0.4,  envMapIntensity:0.95 }),
  // Glossy black hair: near-black #0b0b0f with a clearcoat highlight, no blue sheen.
  hair:      std({ color:0x0b0b0f, roughness:0.56, metalness:0.0, envMapIntensity:0.22, clearcoat:0.22, clearcoatRoughness:0.4, sheen:0, sheenColor:new THREE.Color(0x000000) }),
  // Real porcelain: clearcoat glaze, light subsurface-style sheen (warm), env reflections.
  porcelain: std({ color:0xe9c9ac, roughness:0.62, metalness:0.0, envMapIntensity:0.2, clearcoat:0.06, clearcoatRoughness:0.6, sheen:0.12, sheenColor:new THREE.Color(0xe8c4a4) }),
  eyeBrown:  std({ color:0x5a3418, roughness:0.14, metalness:0.1,  envMapIntensity:0.8 }),
  eyeWhite:  std({ color:0xded2c4, roughness:0.5, metalness:0.0,  envMapIntensity:0.18 }),
  rose:      std({ color:0xb45a64, roughness:0.5,  metalness:0.05, envMapIntensity:0.5 }),
  redTrim:   std({ color:0x8f1220, roughness:0.7, metalness:0.0, envMapIntensity:0.25, clearcoat:0, sheen:0.2, sheenColor:new THREE.Color(0x5a0d16) }),
  beltBlack: std({ color:0x0a0d14, roughness:0.45, metalness:0.25, envMapIntensity:0.6 }),
  whiteCloth: std({ color:0xf5f2ea, roughness:0.85, metalness:0.0, envMapIntensity:0.3 }),
  handChrome:std({ color:0xd7dde6, roughness:0.12, metalness:1.0, envMapIntensity:1.25, clearcoat:0, sheen:0 }),
  kneeDark:  std({ color:0x8a939e, roughness:0.3, metalness:0.9, envMapIntensity:0.9, clearcoat:0, sheen:0 }),
  bootChrome:std({ color:0xd7dde6, roughness:0.14, metalness:1.0, envMapIntensity:1.2, clearcoat:0.05, sheen:0 }),
  visorBlack:std({ color:0x05070a, roughness:0.38, metalness:0.0, envMapIntensity:0.22, clearcoat:0.35, clearcoatRoughness:0.25, sheen:0 })
};

function flagTexture(){
  var c = document.createElement('canvas'); c.width = 190; c.height = 114;
  var g = c.getContext('2d');
  var stripeH = c.height / 13;
  for (var i = 0; i < 13; i++){
    g.fillStyle = i % 2 === 0 ? '#b22234' : '#f2f0ea';
    g.fillRect(0, i * stripeH, c.width, stripeH + 1);
  }
  g.fillStyle = '#3c3b6e';
  g.fillRect(0, 0, c.width * 0.42, stripeH * 7);
  g.fillStyle = '#ffffff';
  for (var r = 0; r < 5; r++) for (var col = 0; col < 6; col++){
    g.beginPath();
    g.arc(9 + col * 12.4, 8 + r * 12.2, 2.6, 0, Math.PI * 2);
    g.fill();
  }
  var t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
/* subtle porcelain mottling: warm/cool blotches + roughness variation, applied to the face only.
   The map is layered: base porcelain, then the projected face shading (blush, eye crease,
   lip-line tint, nose shadow — drawn in head-UV space), then the mottling blotches on top.
   Head-UV map for three.js SphereGeometry: u=0.25 is +z (the face front), v=0 top, v=1 bottom.
   On the 256px canvas: eyes ≈ (45/83, 123) · cheeks ≈ (41/87, 146) · mouth (64, 174) · nose (64, 128–148). */
function skinMaps(){
  var _seed = 0x5101; function rnd(){ _seed = (_seed * 1103515245 + 12345) & 0x7fffffff; return _seed / 0x7fffffff; }
  var c = document.createElement('canvas'); c.width = 256; c.height = 256;
  var g = c.getContext('2d');
  g.fillStyle = '#e9c9ac'; g.fillRect(0, 0, 256, 256);
  // soft elliptical wash: radial gradient faded to transparent porcelain at the edge
  function blob(cx, cy, rx, ry, color){
    g.save();
    g.translate(cx, cy); g.scale(rx, ry);
    var grad = g.createRadialGradient(0, 0, 0, 0, 0, 1);
    grad.addColorStop(0, color);
    grad.addColorStop(1, 'rgba(217,174,138,0)');
    g.fillStyle = grad;
    g.beginPath(); g.arc(0, 0, 1, 0, Math.PI * 2); g.fill();
    g.restore();
  }
  // cheek blush — soft rose washes just below the cheek apples (the cheek
  // geometry sits at canvas y≈146 and covers anything drawn there, so the
  // wash is centred a little lower, peeking out under the cheekbones)
  blob(36, 162, 17, 11, 'rgba(196,96,84,0.16)');
  blob(92, 162, 17, 11, 'rgba(196,96,84,0.16)');
  blob(30, 150, 13, 22, 'rgba(150,100,72,0.15)');
  blob(98, 150, 13, 22, 'rgba(150,100,72,0.15)');
  blob(64, 196, 20, 12, 'rgba(150,100,72,0.14)');
  // eye crease — soft shadow above each eye + a faint crease arc
  blob(45, 111, 17, 7, 'rgba(150,95,78,0.2)');
  blob(83, 111, 17, 7, 'rgba(150,95,78,0.2)');
  g.strokeStyle = 'rgba(120,70,50,0.2)'; g.lineWidth = 1.6; g.lineCap = 'round';
  [45, 83].forEach(function(ex){
    g.beginPath(); g.arc(ex, 129, 15, Math.PI * 1.18, Math.PI * 1.82); g.stroke();
  });
  // lip-line tint — soft rose wash around the mouth, slightly larger than the lip geometry
  blob(64, 174, 16, 7, 'rgba(160,90,80,0.12)');
  // nose shading — faint shadow down each side of the nose bridge, soft tip shadow
  blob(56, 138, 4, 14, 'rgba(170,120,95,0.22)');
  blob(72, 138, 4, 14, 'rgba(170,120,95,0.22)');
  blob(64, 152, 7, 5, 'rgba(170,120,95,0.18)');
  var tones = ['#e2bc97', '#eac9a6', '#d9ae8a', '#cfa27c'];
  for (var i = 0; i < 90; i++){
    g.fillStyle = tones[i % tones.length];
    g.globalAlpha = 0.05 + rnd() * 0.06;
    g.beginPath(); g.arc(rnd() * 256, rnd() * 256, 8 + rnd() * 26, 0, Math.PI * 2); g.fill();
  }
  g.globalAlpha = 1;
  var ct = new THREE.CanvasTexture(c);
  ct.colorSpace = THREE.SRGBColorSpace;
  var rc = document.createElement('canvas'); rc.width = 128; rc.height = 128;
  var rg = rc.getContext('2d');
  rg.fillStyle = '#6e6e6e'; rg.fillRect(0, 0, 128, 128);
  for (var j = 0; j < 60; j++){
    rg.fillStyle = j % 2 ? '#5a5a5a' : '#828282';
    rg.globalAlpha = 0.08 + rnd() * 0.08;
    rg.beginPath(); rg.arc(rnd() * 128, rnd() * 128, 4 + rnd() * 14, 0, Math.PI * 2); rg.fill();
  }
  rg.globalAlpha = 1;
  return { map: ct, roughnessMap: new THREE.CanvasTexture(rc) };
}
var _skin = skinMaps();
var faceMat = MAT.porcelain.clone();
faceMat.map = _skin.map; faceMat.roughnessMap = _skin.roughnessMap; faceMat.color.set(0xffffff); // map carries the warm base; slight tint keeps skull/jaw matched, not washed

var FACE = FACE_REFS;
var flagMat = std({ map:flagTexture(), roughness:0.75, metalness:0.0, envMapIntensity:0.35 });

/* perforated grille texture (cap/vent detail; no microphone in this model) */
function M(geo, mat, x, y, z, opts){
  var m = opts ? mat.clone() : mat;
  if (opts){
    if (opts.side) m.side = opts.side;
    if (opts.emissive !== undefined){ m.emissive = new THREE.Color(opts.emissive); m.emissiveIntensity = opts.emissiveIntensity || 1; }
  }
  var mesh = new THREE.Mesh(geo, m);
  mesh.position.set(x || 0, y || 0, z || 0);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}
function sph(r, mat, x, y, z, opts){ return M(new THREE.SphereGeometry(r, 30, 22), mat, x, y, z, opts); }
function cyl(rt, rb, h, mat, x, y, z, opts){
  var seg = (opts && opts.seg) || 36;
  return M(new THREE.CylinderGeometry(rt, rb, h, seg, 1, !!(opts && opts.open),
    (opts && opts.thetaStart) || 0, (opts && opts.thetaLength) || Math.PI * 2), mat, x, y, z, opts);
}
function box(w, h, d, mat, x, y, z, opts){
  var geo;
  if (RoundedBoxGeometry) geo = new RoundedBoxGeometry(w, h, d, 3, Math.min(w,h,d) * 0.28);
  else geo = new THREE.BoxGeometry(w, h, d);
  return M(geo, mat, x, y, z, opts);
}
function torus(r, tube, mat, x, y, z, arc, opts){
  return M(new THREE.TorusGeometry(r, tube, 14, 56, arc || Math.PI * 2), mat, x, y, z, opts);
}
function cone(r, h, mat, x, y, z, opts){ return M(new THREE.ConeGeometry(r, h, 28), mat, x, y, z, opts); }
function grp(){ return new THREE.Group(); }
function add(parent){
  for (var i = 1; i < arguments.length; i++) parent.add(arguments[i]);
  return parent;
}

/* stylised spread-wing eagle, built from primitives, facing +z */

var PARTS = [];
function addPart(asmId, name, material, dims, desc, group, base, partOffset, opts){
  var p = { asm: asmId, name: name, group: group, base: base.clone(), optional: !!(opts && opts.optional) };
  PARTS.push(p); return p;
}
function eagle(scale){
  // Compact spread-wing eagle badge: wings swept down and out in layered
  // feather rows (no tall upturned tips), a small tail, head with beak.
  var g = grp();
  var body = cone(0.011, 0.032, MAT.gold, 0, -0.002, 0);
  body.rotation.x = Math.PI; body.scale.z = 0.55;
  var chest = sph(0.009, MAT.gold, 0, 0.004, 0.002); chest.scale.set(0.85, 1.25, 0.55);
  var head = sph(0.0058, MAT.gold, 0.003, 0.017, 0.003); head.scale.z = 0.75;
  var beak = cone(0.004, 0.01, MAT.goldDark, 0.012, 0.019, 0.003);
  beak.rotation.z = -Math.PI / 2.3;
  add(g, body, chest, head, beak);
  [-1, 1].forEach(function(s){
    var wing = box(0.03, 0.006, 0.016, MAT.gold, s * 0.02, 0.006, -0.002);
    wing.rotation.z = s * 0.14;
    var wing2 = box(0.024, 0.005, 0.013, MAT.gold, s * 0.026, -0.004, -0.003);
    wing2.rotation.z = s * 0.05;
    var f1 = box(0.012, 0.004, 0.01, MAT.gold, s * 0.037, -0.002, -0.004);
    f1.rotation.z = s * 0.55;
    var f2 = box(0.01, 0.004, 0.009, MAT.gold, s * 0.036, -0.009, -0.004);
    f2.rotation.z = s * 0.25;
    var f3 = box(0.008, 0.004, 0.008, MAT.gold, s * 0.033, -0.015, -0.004);
    f3.rotation.z = s * 0.05;
    add(g, wing, wing2, f1, f2, f3);
  });
  var tail = box(0.016, 0.018, 0.005, MAT.gold, 0, -0.024, -0.003);
  g.add(tail);
  g.scale.setScalar(scale || 1);
  return g;
}
function starBadge(r){
  // Five-point star in a circle, used above the cap eagle.
  var g = grp();
  var ring = torus(r, r * 0.14, MAT.gold, 0, 0, 0);
  g.add(ring);
  var shape = new THREE.Shape();
  var R = r * 0.62, r2 = r * 0.26;
  for (var i = 0; i < 10; i++){
    var a = -Math.PI / 2 + i * Math.PI / 5;
    var rr = i % 2 === 0 ? R : r2;
    var x = Math.cos(a) * rr, y = Math.sin(a) * rr;
    if (i === 0) shape.moveTo(x, y); else shape.lineTo(x, y);
  }
  shape.closePath();
  var star = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: r * 0.14, bevelEnabled: false }), MAT.gold);
  star.position.z = -r * 0.07;
  star.castShadow = true;
  g.add(star);
  return g;
}
function laurel(w){
  // Two small laurel sprigs curving up below the cap eagle.
  var g = grp();
  for (var s = -1; s <= 1; s += 2){
    for (var i = 0; i < 3; i++){
      var leaf = sph(0.0042, MAT.gold, s * (w * 0.30 + i * 0.010), -0.012 + i * 0.008, 0.002);
      leaf.scale.set(1.5, 0.7, 0.5);
      leaf.rotation.z = s * (0.5 - i * 0.25);
      g.add(leaf);
    }
  }
  return g;
}
function V(x,y,z){ return new THREE.Vector3(x,y,z); }
var haloMesh = null;
(function buildHead(){
  /* smooth sphere helper for the face */
  function sphS(r, mat, x, y, z, opts){ return M(new THREE.SphereGeometry(r, 64, 48), mat, x, y, z, opts); }
  var lipMat = std({ color:0x5a262b, /* deep muted red, never pink pills */ roughness:0.8, metalness:0.0, clearcoat:0.05, sheen:0 });
  var browMat = std({ color:0x120d0a, roughness:0.8, metalness:0.0 });
  var irisMat = std({ color:0x2a1607, /* dark warm brown, matte: no glossy doll eye */ roughness:0.32, metalness:0.0, envMapIntensity:0.3, clearcoat:0.35, clearcoatRoughness:0.3 });

  /* cap crown — lower profile so the cap never crops the frame */
  var crown = grp();
  var crownBody = cyl(0.107, 0.101, 0.056, MAT.navy, 0, 0.0, 0);
  var crownTop = sph(0.105, MAT.navy, 0, 0.022, 0); crownTop.scale.set(1, 0.24, 1);
  var crownBand = cyl(0.102, 0.103, 0.014, MAT.navyDark, 0, -0.031, 0);
  var crownBtn = sph(0.009, MAT.goldDark, 0, 0.044, 0); crownBtn.scale.y = 0.55;
  add(crown, crownBody, crownTop, crownBand, crownBtn);
  addPart('head','Cap crown','Navy composite shell','Ø 20 cm · H 9 cm',
    'Navy peaked-cap crown with a soft domed top and a gold crown button.',
    crown, V(0, 1.660, -0.004), V(0, 0.44, -0.08));

  /* cap visor — extruded semicircle, gloss black */
  var visor = grp();
  var shape = new THREE.Shape();
  shape.absarc(0, 0, 0.089, 0, Math.PI, false);
  shape.lineTo(-0.089, 0);
  var visorGeo = new THREE.ExtrudeGeometry(shape, { depth:0.006, bevelEnabled:true, bevelThickness:0.002, bevelSize:0.003, bevelSegments:2, curveSegments:48 });
  var visorMesh = M(visorGeo, MAT.visorBlack, 0, 0, 0);
  visorMesh.rotation.x = Math.PI / 2 + 0.15;
  visorMesh.scale.set(0.94, 1.0, 1);
  visor.add(visorMesh);
  addPart('head','Cap visor','Gloss black lacquer','W 18 cm · D 7 cm',
    'High-gloss black peak shading the eyes, tilted down at a gentle angle.',
    visor, V(0, 1.624, 0.046), V(0, -0.04, 0.5));

  /* gold eagle badge, centred on the front of the braid band:
     compact spread-wing eagle (~1/4 cap width), star-in-circle above, laurel below */
  var badge = grp();
  badge.add(eagle(0.78));
  badge.rotation.x = -0.12;
  addPart('head','Gold eagle badge','Gold-tone alloy','W 6.5 cm · H 6 cm',
    'Compact spread-wing gold eagle with a star-in-circle above and laurel below, centred over the gold braid band on the cap front.',
    badge, V(0, 1.664, 0.104), V(0, 0.34, 0.46));

  /* gold cap braid band (twisted look: two cords plus a flat band) */
  var braid = grp();
  var bandFlat = cyl(0.1025, 0.1035, 0.008, MAT.goldDark, 0, 0.002, 0, { open:true, side:THREE.DoubleSide });
  var braidRing = torus(0.1035, 0.0024, MAT.goldDark, 0, 0.007, 0);
  braidRing.rotation.x = Math.PI / 2;
  var braidRing2 = torus(0.1035, 0.0024, MAT.goldDark, 0, -0.003, 0);
  braidRing2.rotation.x = Math.PI / 2;
  add(braid, bandFlat, braidRing, braidRing2);
  [-1, 1].forEach(function(s){
    var knot = sph(0.006, MAT.goldDark, s * 0.102, 0.002, 0.018);
    braid.add(knot);
  });
  addPart('head','Gold cap braid','Braided gold-tone cord','Cord Ø 0.8 cm · ring Ø 21 cm',
    'Gold braid band ringing the cap above the visor, knotted at both sides.',
    braid, V(0, 1.636, -0.004), V(0, 0.13, 0.36));

  /* glossy black blunt bob with full straight bangs, curving under at the jaw — slimmer shell so it reads as hair, not a helmet */
  var hair = grp();
  var hairMain = sphS(0.098, MAT.hair, 0, 0.018, -0.03);
  hairMain.scale.set(0.90, 1.04, 0.88);
  var sides = M(new THREE.CylinderGeometry(0.090, 0.084, 0.15, 64, 1, true, 1.22, Math.PI * 2 - 2.44), MAT.hair, 0, -0.025, -0.012, { side:THREE.DoubleSide });
  var bangs = M(new THREE.CylinderGeometry(0.086, 0.088, 0.048, 64, 1, true, -1.12, 2.24), MAT.hair, 0, 0.046, -0.004, { side:THREE.DoubleSide }); // bottom y=1.570: low straight bangs just above eyes, brows under bangs as in 4-view ref
  var bangsTop = sphS(0.086, MAT.hair, 0, 0.072, -0.006); bangsTop.scale.set(1.0, 0.4, 1.0);
  var hemWrap = grp();
  var hem = torus(0.082, 0.009, MAT.hair, 0, 0, 0, Math.PI * 2 - 2.44);
  hem.rotation.x = Math.PI / 2;
  hemWrap.add(hem);
  hemWrap.rotation.y = -(Math.PI / 2 + 1.22);
  hemWrap.position.set(0, -0.104, -0.012); // hem y=1.444, at chin, curving under
  add(hair, hairMain, sides, bangs, bangsTop, hemWrap);
  addPart('head','Bob hair shell','Glossy black fibre shell','H 18 cm · W 20.8 cm',
    'Glossy black blunt bob, chin length, with full straight bangs just above the eyes; the ends curve under at the jaw.',
    hair, V(0, 1.548, 0), V(0, 0.18, -0.48));

  /* head: narrower oval porcelain face, soft cheekbones, small straight nose, rose-nude lips, dark brows */
  var head = grp();
  var skull = sphS(0.09, faceMat, 0, 0, 0);
  skull.scale.set(0.78, 1.12, 0.86);
  var jaw = sphS(0.054, MAT.porcelain, 0, -0.056, 0.004);
  jaw.scale.set(0.58, 0.98, 0.70);
  var chin = sphS(0.011, MAT.porcelain, 0, -0.096, 0.020); // embedded taper, never a dot
  chin.scale.set(0.85, 0.75, 0.75);
  add(head, skull, jaw, chin);
  [-1, 1].forEach(function(s){
    var brow = box(0.023, 0.0016, 0.003, browMat, s * 0.028, 0.021, 0.072);
    brow.rotation.z = s * -0.09;
    brow.rotation.y = s * 0.2;
    var ear = cyl(0.013, 0.013, 0.009, MAT.chromeDark, s * 0.078, -0.012, 0);
    ear.rotation.z = Math.PI / 2;
    var earDot = sph(0.004, MAT.goldDark, s * 0.083, -0.012, 0);
    add(head, brow, ear, earDot);
  });
  var noseBridge = sphS(0.0055, MAT.porcelain, 0, -0.010, 0.074);
  noseBridge.scale.set(0.42, 2.0, 0.7);
  var noseTip = sphS(0.005, MAT.porcelain, 0, -0.031, 0.078);
  noseTip.scale.set(1.05, 0.68, 0.85);
  var mouth = sphS(0.010, MAT.blackGloss, 0, -0.0535, 0.071);
  mouth.scale.set(1.0, 0.05, 0.45);
  var lipU = sphS(0.010, lipMat, 0, -0.050, 0.072);
  lipU.scale.set(1.0, 0.25, 0.42); // 20mm wide, embedded
  var lipL = sphS(0.0095, lipMat, 0, -0.0565, 0.071);
  lipL.scale.set(0.92, 0.33, 0.45);
  var neck = cyl(0.027, 0.031, 0.11, MAT.chrome, 0, -0.145, -0.004);
  var neckRing = torus(0.031, 0.0035, MAT.goldDark, 0, -0.112, -0.004);
  neckRing.rotation.x = Math.PI / 2;
  add(head, noseBridge, noseTip, mouth, lipU, lipL, neck, neckRing);
  FACE.mouth = mouth; FACE.lipU = lipU; FACE.lipL = lipL;
  addPart('head','Head shell','Porcelain composite over chrome neck','H 21 cm · W 15 cm',
    'Oval porcelain face: soft cheekbones, small straight nose, rose-nude lips, natural dark brows; chrome ear discs and a gold-ringed chrome neck post.',
    head, V(0, 1.545, 0), V(0, 0, 0));

  /* faint thin white halo ring behind the head */
  var halo = grp();
  var haloMat = new THREE.MeshStandardMaterial({ color:0xffe9bb, emissive:0xffe2a8, emissiveIntensity:0.55, transparent:true, opacity:0.34, roughness:0.4, metalness:0.0, depthWrite:false });
  haloMesh = new THREE.Mesh(new THREE.TorusGeometry(0.155, 0.0012, 10, 120), haloMat);
  haloMesh.rotation.x = 1.22; // near-horizontal: reads as thin ellipse behind head/shoulders, as in ref
  halo.add(haloMesh);
  addPart('head','Halo ring','Thin white light ring','Ø 31 cm · tube 0.4 cm · behind the head',
    'Faint thin white halo ring floating behind the head, no visible mount.',
    halo, V(0, 1.550, -0.12), V(0, 0.66, 0));

  /* eyes L/R — warm brown, almond, large irises, defined upper lashes (OPTIONAL per spec sheet v2) */
  [1, -1].forEach(function(s){
    var eye = grp();
    var white = sphS(0.0135, MAT.eyeWhite, 0, 0, 0);
    white.scale.set(1.38, 0.50, 0.45); // almond slit, not round doll eye
    var iris = sphS(0.0070, irisMat, 0, -0.0004, 0.0048);
    iris.scale.set(1, 1, 0.45);
    var pupil = sphS(0.0030, MAT.blackGloss, 0, -0.0004, 0.0076);
    pupil.scale.z = 0.4;
    var spark = sph(0.0011, MAT.eyeWhite, s * -0.0022, 0.0024, 0.0088, { emissive:0xffffff, emissiveIntensity:0.55 });
    var lid = M(new THREE.TorusGeometry(0.0145, 0.0034, 8, 32, Math.PI), MAT.hair, 0, -0.0005, 0.0025);
    lid.scale.set(1.30, 0.58, 1); // heavy upper lash line clips iris top
    var wing = box(0.006, 0.0016, 0.0025, MAT.hair, s * 0.017, 0.002, 0.001);
    wing.rotation.z = s * 0.45;
    add(eye, white, iris, pupil, spark, lid, wing);
    eye.rotation.y = s * 0.16;
    addPart('head', (s > 0 ? 'Left' : 'Right') + ' eye','Warm-brown optical resin — OPTIONAL',
      '45.1 × 21.2 × 6 mm bounding box',
      'Warm natural brown eye with a large iris and defined upper lashes — OPTIONAL assembly on spec sheet v2, never glowing.',
      eye, V(s * 0.028, 1.543, 0.072), V(s * 0.18, 0.02, 0.56), // eyes set lower per spec
      { source:'spec', optional:true });
  });
})();

/* ================= TORSO (10) ================= */
(function buildTorso(){
  /* jacket shell — lathe profile, elliptical */
  var jacket = grp();
  // Fitted waist like the reference (was 0.150 waist vs 0.178 chest = boxy tube).
  var pts = [
    new THREE.Vector2(0.14, 0), new THREE.Vector2(0.13, 0.07),
    new THREE.Vector2(0.136, 0.18), new THREE.Vector2(0.176, 0.29),
    new THREE.Vector2(0.172, 0.37), new THREE.Vector2(0.144, 0.435),
    new THREE.Vector2(0.09, 0.475), new THREE.Vector2(0.056, 0.49)
  ];
  var shell = M(new THREE.LatheGeometry(pts, 44), MAT.navy, 0, 0, 0);
  shell.scale.z = 0.74;
  jacket.add(shell);
  [-1, 1].forEach(function(s){
    var shoulderCap = sph(0.068, MAT.navy, s * 0.158, 0.42, 0);
    shoulderCap.scale.set(1, 0.8, 0.9);
    jacket.add(shoulderCap);
    var pocket = box(0.075, 0.028, 0.014, MAT.navyDark, s * 0.088, 0.1, 0.104);
    pocket.rotation.x = -0.1; pocket.rotation.y = s * -0.28;
    var pocketTrim = box(0.055, 0.0035, 0.016, MAT.goldDark, s * 0.088, 0.116, 0.104);
    pocketTrim.rotation.x = -0.1; pocketTrim.rotation.y = s * -0.28;
    add(jacket, pocket, pocketTrim);
  });
  var placket = box(0.012, 0.34, 0.01, MAT.navyDark, 0, 0.22, 0.124);
  placket.rotation.x = 0.045;
  jacket.add(placket);
  // Gold piping down both front edges, collar to hem (reference front/3-4 views),
  // white shirt V inside the lapels, small gold eagle badge on her left chest.
  [-1, 1].forEach(function(s){
    // diagonal lapel edge collar->waist, then near-vertical below (ref front/3-4)
    var pipe = box(0.0035, 0.3, 0.004, MAT.goldDark, s * 0.04, 0.315, 0.12);
    pipe.rotation.z = s * 0.16;
    pipe.rotation.x = 0.05;
    var pipeLo = box(0.0035, 0.12, 0.004, MAT.goldDark, s * 0.058, 0.125, 0.118);
    pipeLo.rotation.z = s * 0.03;
    pipeLo.rotation.x = 0.05;
    jacket.add(pipe); jacket.add(pipeLo);
  });
  var shirtV = cone(0.052, 0.17, MAT.whiteCloth, 0, 0.385, 0.104);
  shirtV.rotation.x = Math.PI;
  shirtV.scale.set(1, 1, 0.32);
  jacket.add(shirtV);
  var chestEagle = eagle(0.42);
  chestEagle.position.set(0.088, 0.345, 0.118);
  chestEagle.rotation.y = 0.35;
  jacket.add(chestEagle);
  addPart('torso','Jacket shell, double-breasted','Near-black navy wool','Chest W 35 cm · waist W 28 cm · H 49 cm',
    'Double-breasted near-black navy dress jacket, fitted waist, gold piping down both front edges, white shirt V, gold chest eagle, pocket flaps.',
    jacket, V(0, 0.94, 0), V(0, 0, 0));

  /* brass buttons — 6 individual parts, two columns of three (spec: 21.2 × 21.2 × 6 mm) */
  var buttonRows = [ { y:0.115, z:0.004, r:1 }, { y:0, z:0.01, r:2 }, { y:-0.115, z:0.002, r:3 } ];
  buttonRows.forEach(function(r){
    [-1, 1].forEach(function(s){
      var btn = grp();
      var b = sph(0.0105, MAT.gold, 0, 0, 0);
      b.scale.z = 0.55;
      var rimB = torus(0.0095, 0.0022, MAT.goldDark, 0, 0, -0.001);
      add(btn, b, rimB);
      addPart('torso', 'Brass button ' + (s > 0 ? 'L' : 'R') + r.r, 'Brass / gold-tone alloy',
        '21.2 × 21.2 × 6 mm bounding box',
        'Brass double-breasted jacket button, row ' + r.r + ' of 3 on the ' + (s > 0 ? 'left' : 'right') + ' column.',
        btn, V(s * 0.056, 1.175 + r.y, 0.122 + r.z), V(s * 0.22, 0.02 + r.y * 0.6, 0.55),
        { source:'spec' });
    });
  });

  /* epaulettes + flag panels (both sides) */
  [1, -1].forEach(function(s){
    var sideName = s > 0 ? 'Left' : 'Right';

    var ep = grp();
    // Flag shoulder cape (reference): flag cloth on top, red piping border below,
    // navy underside. No gold board, no fringe, no eagle on the shoulder.
    var boardMats = [MAT.navyDark, MAT.navyDark, flagMat, MAT.navyDark, MAT.navyDark, MAT.navyDark];
    var board = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.012, 0.1),
      boardMats.map(function(m){ return m.clone(); }));
    board.castShadow = true; board.receiveShadow = true;
    var redTrim = box(0.136, 0.006, 0.106, MAT.redTrim, 0, -0.008, 0);
    var boardTrim = box(0.132, 0.005, 0.102, MAT.navyDark, 0, -0.013, 0);
    add(ep, board, redTrim, boardTrim);
    ep.rotation.z = s * -0.34; ep.rotation.x = 0.3;
    addPart('torso', sideName + ' epaulette','Flag cloth shoulder cape, red piping','W 12.5 cm · D 9 cm',
      'Stars-and-stripes shoulder cape with red piping border, sloping over the upper arm.',
      ep, V(s * 0.185, 1.415, 0), V(s * 0.46, 0.3, 0));

    var flag = grp();
    var panelMats = [MAT.navyDark, MAT.navyDark, MAT.navyDark, MAT.navyDark, flagMat, MAT.navyDark];
    var panelMesh = new THREE.Mesh(new THREE.BoxGeometry(0.105, 0.072, 0.011),
      panelMats.map(function(m){
        var c = m.clone();
        c.userData.baseEmissive = c.emissive.getHex();
        c.userData.baseEmissiveIntensity = c.emissiveIntensity;
        return c;
      }));
    panelMesh.castShadow = true; panelMesh.receiveShadow = true;
    panelMesh.rotation.y = s * 1.12;
    flag.add(panelMesh);
    var flagFrame = box(0.012, 0.08, 0.112, MAT.redTrim, -s * 0.004, 0, 0);
    flag.add(flagFrame);
    flag.rotation.z = s * 0.3;
    addPart('torso', sideName + ' flag shoulder panel','Embroidered flag textile on navy backing','W 8.5 cm · H 6 cm',
      'Stars-and-stripes shoulder cape panel over the deltoid, sloping with the shoulder.',
      flag, V(s * 0.228, 1.372, 0.005), V(s * 0.56, 0.06, 0.14));
  });

  /* gold collar trim, white inner collar, gold collar insignia */
  var collar = grp();
  var collarRing = torus(0.077, 0.0065, MAT.goldDark, 0, 0, 0);
  collarRing.rotation.x = Math.PI / 2 - 0.12;
  collarRing.scale.set(1, 0.82, 1);
  var collarBand = cyl(0.082, 0.088, 0.045, MAT.navy, 0, -0.012, 0, { open:true, side:THREE.DoubleSide });
  collarBand.scale.z = 0.82;
  var innerCollar = cyl(0.068, 0.076, 0.04, MAT.whiteCloth, 0, 0.008, 0, { open:true, side:THREE.DoubleSide });
  innerCollar.scale.z = 0.82;
  add(collar, collarRing, collarBand, innerCollar);
  [-1, 1].forEach(function(s){
    var vTrim = box(0.007, 0.17, 0.006, MAT.goldDark, s * 0.042, -0.1, 0.1);
    vTrim.rotation.z = s * 0.42;
    vTrim.rotation.x = 0.14;
    collar.add(vTrim);
    var insignia = eagle(0.3);
    insignia.position.set(s * 0.048, -0.008, 0.066);
    insignia.rotation.x = -0.2;
    collar.add(insignia);
  });
  addPart('torso','Gold collar trim','Gold-tone alloy trim on navy collar','Collar Ø 16 cm · trim W 1.2 cm',
    'Stand collar with a gold ring, white inner collar, gold wing insignia on each side, and gold V-trim running down the chest.',
    collar, V(0, 1.428, 0.004), V(0, 0.38, 0.2));

  /* waist belt */
  var belt = grp();
  var beltBand = cyl(0.136, 0.138, 0.04, MAT.beltBlack, 0, 0, 0);
  beltBand.scale.z = 0.76;
  var buckle = box(0.056, 0.038, 0.014, MAT.gold, 0, 0, 0.102);
  var buckleIn = box(0.04, 0.024, 0.016, MAT.beltBlack, 0, 0, 0.102);
  var buckleBar = box(0.007, 0.024, 0.018, MAT.gold, 0, 0, 0.103);
  add(belt, beltBand, buckle, buckleIn, buckleBar);
  addPart('torso','Waist belt with gold buckle','Black belt composite, gold buckle','W 30 cm · H 4 cm · buckle 5.5 × 4 cm',
    'Black waist belt cinching the jacket, closed with a rectangular gold buckle.',
    belt, V(0, 1.005, 0), V(0, -0.24, 0.3));

  /* jacket skirt — fitted pencil skirt to just above the knee (was a flared tunic);
     wide enough at the top to clear the chrome thighs */
  var flare = grp();
  var flareShell = cyl(0.158, 0.174, 0.19, MAT.navy, 0, 0.025, 0,
    { open:true, side:THREE.DoubleSide, seg:44 });
  flareShell.scale.z = 0.74;
  var flareHem = torus(0.174, 0.0035, MAT.redTrim, 0, -0.07, 0);
  flareHem.rotation.x = Math.PI / 2;
  flareHem.scale.set(1, 0.74, 1);
  add(flare, flareShell, flareHem);
  // Two vertical red piping seams down the skirt front (reference front view).
  [-1, 1].forEach(function(s){
    var seam = box(0.0035, 0.15, 0.004, MAT.redTrim, s * 0.08, 0.015, 0.117);
    seam.rotation.y = s * -0.42;
    seam.rotation.x = 0.045;
    flare.add(seam);
  });
  addPart('torso','Jacket skirt flare','Near-black navy wool, red piping','Hem W 36 cm · H 24 cm',
    'Straight mini skirt over the hips, hem above mid-thigh, red piping hem and two red front seams.',
    flare, V(0, 0.82, 0), V(0, -0.34, 0.14));

  /* back vent panel */
  var vent = grp();
  var ventPanel = box(0.16, 0.31, 0.014, MAT.navy, 0, 0, 0);
  add(vent, ventPanel);
  // Red piping V from both shoulders to mid-back (reference back view).
  [-1, 1].forEach(function(s){
    var vPipe = box(0.004, 0.34, 0.004, MAT.redTrim, s * 0.062, 0.01, -0.009);
    vPipe.rotation.z = s * 0.38;
    vent.add(vPipe);
  });
  vent.rotation.x = 0.05;
  addPart('torso','Back vent panel','Near-black navy wool, red piping V','W 16 cm · H 31 cm',
    'Rear jacket panel with red piping forming a V from the shoulders to mid-back.',
    vent, V(0, 1.13, -0.118), V(0, 0.06, -0.56));
})();

/* ================= PELVIS (3) ================= */
(function buildPelvis(){
  var hip = grp();
  var hipShell = sph(0.1, MAT.navy, 0, 0, 0);
  hipShell.scale.set(1.52, 1.08, 1.16);
  var waistBand = cyl(0.152, 0.16, 0.05, MAT.navyDark, 0, 0.085, 0);
  waistBand.scale.z = 0.78;
  add(hip, hipShell, waistBand);
  addPart('pelvis','Hip shell','Navy composite shell','W 36 cm · H 22 cm',
    'Hip shell carrying the leg mounts, worn under the jacket skirt.',
    hip, V(0, 0.895, 0), V(0, 0, 0));

  [['Skirt panel front', -0.95, 0.46, 'Front skirt panel hanging from the hip shell over the thighs.'],
   ['Skirt panel back', Math.PI - 0.95, -0.46, 'Back skirt panel balancing the front panel over the seat.']
  ].forEach(function(cfg){
    var panel = grp();
    var shell = cyl(0.15, 0.162, 0.17, MAT.navyDark, 0, 0.025, 0,
      { open:true, side:THREE.DoubleSide, seg:36, thetaStart:cfg[1], thetaLength:1.9 });
    shell.scale.z = 0.76;
    var hem = torus(0.162, 0.003, MAT.redTrim, 0, -0.06, 0, 1.9);
    hem.rotation.x = Math.PI / 2;
    hem.rotation.z = cfg[2] > 0 ? (Math.PI / 2 - 0.95) : (Math.PI / 2 - 0.95 + Math.PI);
    hem.scale.set(1, 0.76, 1);
    add(panel, shell, hem);
    addPart('pelvis', cfg[0], 'Near-black navy wool, red piping hem', 'Arc W 30 cm · H 22 cm',
      cfg[3], panel, V(0, 0.81, 0), V(0, -0.18, cfg[2]));
  });
})();

/* ================= ARMS (7 + 7) ================= */
function buildArm(s){
  var asm = s > 0 ? 'leftArm' : 'rightArm';
  var sideName = s > 0 ? 'Left' : 'Right';

  var shoulder = grp();
  var ball = sph(0.053, MAT.navy, 0, 0, 0);
  var ring = torus(0.053, 0.004, MAT.goldDark, 0, 0, 0);
  ring.rotation.y = Math.PI / 2;
  var capDisc = cyl(0.03, 0.03, 0.014, MAT.chromeDark, s * 0.048, 0, 0);
  capDisc.rotation.z = Math.PI / 2;
  add(shoulder, ball, ring, capDisc);
  addPart(asm, sideName + ' shoulder joint','Polished chrome ball, gold race ring','Ø 10.5 cm ball',
    'Chrome ball shoulder joint with a gold race ring, seated under the epaulette.',
    shoulder, V(s * 0.208, 1.345, 0), V(s * 0.14, 0.2, 0));

  var sleeve = grp();
  var sleeveBody = cyl(0.048, 0.04, 0.26, MAT.navy, 0, 0, 0);
  var sleeveCuff = cyl(0.045, 0.046, 0.02, MAT.navyDark, 0, -0.122, 0);
  var sleeveStripe = box(0.0035, 0.2, 0.004, MAT.goldDark, s * 0.048, 0.01, 0);
  add(sleeve, sleeveBody, sleeveCuff, sleeveStripe);
  sleeve.rotation.z = s * 0.24;
  addPart(asm, sideName + ' upper arm sleeve','Navy composite sleeve, gold cuff','L 26 cm · Ø 10 → 9 cm',
    'Navy upper-arm sleeve with a gold cuff band and outer gold stripe.',
    sleeve, V(s * 0.242, 1.225, 0), V(s * 0.26, 0.1, 0));

  var elbow = grp();
  var elbowBall = sph(0.04, MAT.navy, 0, 0, 0);
  var hinge = cyl(0.041, 0.041, 0.03, MAT.navyDark, 0, 0, 0);
  hinge.rotation.x = Math.PI / 2;
  add(elbow, elbowBall, hinge);
  [-1, 1].forEach(function(zs){
    var pin = cyl(0.016, 0.016, 0.01, MAT.gold, 0, 0, zs * 0.02);
    pin.rotation.x = Math.PI / 2;
    elbow.add(pin);
  });
  addPart(asm, sideName + ' elbow joint','Chrome hinge, gold pivot pins','Ø 8.5 cm hinge',
    'Exposed chrome elbow hinge with gold pivot pins front and back.',
    elbow, V(s * 0.275, 1.095, 0.004), V(s * 0.38, 0, 0.1));

  var forearm = grp();
  var foreBody = cyl(0.039, 0.032, 0.23, MAT.navy, 0, 0, 0);
  // Cuff: thin gold trim line + two small gold cuff buttons (reference side view).
  var foreRing2 = torus(0.036, 0.0025, MAT.goldDark, 0, -0.1, 0);
  foreRing2.rotation.x = Math.PI / 2;
  add(forearm, foreBody, foreRing2);
  [0, 1].forEach(function(i){
    var cuffBtn = sph(0.006, MAT.gold, s * 0.036, -0.082 + i * 0.024, 0.012);
    cuffBtn.scale.x = 0.55;
    forearm.add(cuffBtn);
  });
  forearm.rotation.z = s * 0.1;
  forearm.rotation.x = -0.1;
  addPart(asm, sideName + ' forearm shell','Near-black navy wool sleeve','L 23 cm · Ø 8.5 → 7 cm',
    'Navy forearm sleeve to the wrist, gold cuff trim and two gold cuff buttons above the chrome hand.',
    forearm, V(s * 0.29, 0.98, 0.028), V(s * 0.48, -0.08, 0.12));

  var wrist = grp();
  var wristBall = sph(0.029, MAT.handChrome, 0, 0, 0);
  var wristRing = torus(0.031, 0.006, MAT.gold, 0, 0, 0);
  wristRing.rotation.x = Math.PI / 2 - 0.15;
  add(wrist, wristBall, wristRing);
  addPart(asm, sideName + ' wrist joint','Polished chrome, gold ring','Ø 6 cm',
    'Chrome wrist ball ringed in gold, carrying the hand.',
    wrist, V(s * 0.303, 0.862, 0.042), V(s * 0.56, -0.14, 0.16));

  var palm = grp();
  var palmBody = box(0.048, 0.086, 0.022, MAT.handChrome, 0, 0, 0);
  var palmPlate = box(0.036, 0.06, 0.007, MAT.kneeDark, 0, 0.002, 0.013);
  var palmBack = box(0.036, 0.058, 0.007, MAT.kneeDark, 0, 0.004, -0.014);
  var knuckleBar = cyl(0.011, 0.011, 0.05, MAT.kneeDark, 0, -0.043, 0.004, { seg:18 });
  knuckleBar.rotation.z = Math.PI / 2;
  add(palm, palmBody, palmPlate, palmBack, knuckleBar);
  [-0.014, 0, 0.014].forEach(function(gx){
    var groove = box(0.003, 0.05, 0.003, MAT.blackGloss, gx, -0.004, 0.017);
    palm.add(groove);
  });
  palm.rotation.z = s * 0.06;
  palm.rotation.x = -0.08;
  addPart(asm, sideName + ' palm','Polished chrome','W 5.5 cm · L 8.5 cm',
    'Chrome palm shell with a darker back plate and a gold palm stud.',
    palm, V(s * 0.306, 0.8, 0.05), V(s * 0.62, -0.2, 0.2));

  /* fingers: 14 segments per hand as separate parts (spec HAND DETAIL),
     plus knuckle pins and fingertip screws added in the detail pass */
  var fingerNames = s > 0 ? ['Index','Middle','Ring','Pinky'] : ['Pinky','Ring','Middle','Index'];
  var fingerX = [-0.021, -0.007, 0.007, 0.021];
  var fingerScale = s > 0 ? [0.88, 1.05, 1.0, 0.78] : [0.78, 1.0, 1.05, 0.88];
  var segNames = ['proximal','middle','distal'];
  var segDimsSpec = {
    'Middle': ['11 × 45.5 × 9.6 mm bounding box','10.1 × 28.1 × 8.8 mm bounding box','9.2 × 23.2 × 8.1 mm bounding box']
  };
  fingerX.forEach(function(fx, fi){
    var fname = fingerNames[fi];
    var segLens = [0.032, 0.026, 0.02];
    var fScale = fingerScale[fi];
    // knuckle chain: each segment pivots at its own knuckle (group origin = knuckle,
    // mesh offset -len/2 inside the group) and curls toward the palm (+z, the stud side).
    // The per-segment curl increments (0.16 + si*0.1) accumulate down the chain, and each
    // segment length is scaled by fingerScale so centres and meshes agree (no pinky
    // overlap / middle-finger gaps). The next knuckle sits at the previous tip.
    var kx = s * 0.306 + fx, ky = 0.758, kz = 0.052;
    var phi = 0;
    segLens.forEach(function(len, si){
      var sLen = len * fScale;
      phi -= (0.16 + si * 0.1);
      var seg = grp();
      var segMesh = cyl(0.0072 - si * 0.0009, 0.0066 - si * 0.0009, sLen, MAT.handChrome, 0, -sLen / 2, 0, { seg:14 });
      // Gold knuckle ring at every joint, not just the proximal one.
      var knuckle = sph(0.0075 - si * 0.0008, MAT.chromeDark, 0, 0, 0);
      add(seg, segMesh, knuckle);
      if (si === 2){
        // fingertip screw promised by the spec (detail pass): small gold pin at the distal tip
        var screw = cyl(0.0035, 0.0035, 0.004, MAT.chromeDark, 0, -sLen - 0.001, 0, { seg:12 });
        seg.add(screw);
      }
      seg.rotation.x = phi;
      var isSpec = !!segDimsSpec[fname];
      addPart(asm, sideName + ' ' + fname.toLowerCase() + ' finger ' + segNames[si] + ' segment',
        'Polished chrome',
        isSpec ? segDimsSpec[fname][si] : 'L ' + Math.round(sLen * 1000) + ' mm segment',
        fname + ' finger ' + segNames[si] + ' segment — one of 14 finger segments per hand on spec sheet v2 (MCP/PIP/DIP joints, MCP 0–90° +15° spread, 20° extension).',
        seg,
        V(kx, ky, kz),
        V(s * (0.6 + si * 0.09), -0.2 - si * 0.09 - fi * 0.02, 0.2 + fi * 0.05),
        { source: isSpec ? 'spec' : 'proposal',
          joint:'Finger MCP/PIP/DIP — MCP 0–90° (+15° spread, 20° ext), spec sheet v2' });
      // advance the chain to the next knuckle (tip of this segment, after its curl)
      ky -= sLen * Math.cos(phi);
      kz -= sLen * Math.sin(phi);
    });
  });
  /* thumb: 2 segments */
  var thumbDims = ['13.2 × 26.5 × 12.3 mm bounding box','12.3 × 21 × 11 mm bounding box'];
  [[0, 0, 0.034], [0.004, -0.046, 0.028]].forEach(function(cfg, si){
    var tseg = grp();
    var tm = cyl(0.0078 - si * 0.0012, 0.007 - si * 0.0012, cfg[2], MAT.handChrome, 0, 0, 0, { seg:14 });
    var tj = sph(0.0078 - si * 0.0008, MAT.chromeDark, 0, cfg[2] / 2, 0);
    add(tseg, tm, tj);
    if (si === 1){
      var ttip = sph(0.007, MAT.handChrome, 0.004, -cfg[2] / 2 - 0.004, 0.002);
      tseg.add(ttip);
    }
    tseg.rotation.z = s * 0.65;
    tseg.rotation.x = 0.3;
    addPart(asm, sideName + ' thumb ' + (si === 0 ? 'proximal' : 'distal') + ' segment',
      'Polished chrome', thumbDims[si],
      'Thumb ' + (si === 0 ? 'proximal' : 'distal') + ' segment — 14 finger segments per hand on spec sheet v2, thumb carries 2.',
      tseg,
      V(s * 0.306 - s * 0.03 + cfg[0] * s, 0.786 + cfg[1], 0.064),
      V(s * (0.58 + si * 0.1), -0.16 - si * 0.1, 0.34),
      { source:'spec', joint:'Finger MCP/PIP/DIP — MCP 0–90° (+15° spread, 20° ext), spec sheet v2' });
  });
}
buildArm(1);
buildArm(-1);

/* ================= LEGS (7 + 7) ================= */
function buildLeg(s){
  var asm = s > 0 ? 'leftLeg' : 'rightLeg';
  var sideName = s > 0 ? 'Left' : 'Right';
  var x = s * 0.098;

  var thigh = grp();
  var thighBody = cyl(0.077, 0.056, 0.34, MAT.chromeLeg, 0, 0, 0);
  thighBody.scale.z = 0.9;
  var thighRing = torus(0.068, 0.005, MAT.chromeDark, 0, 0.145, 0);
  thighRing.rotation.x = Math.PI / 2;
  thighRing.scale.set(1, 0.9, 1);
  // Panel seams following the taper (old stripe floated/sank up to 1 cm).
  var thighStripe = box(0.004, 0.27, 0.004, MAT.chromeDark, 0, -0.01, 0.059);
  thighStripe.rotation.x = 0.07;
  var thighSeam = box(0.004, 0.27, 0.004, MAT.chromeDark, s * 0.066, -0.01, 0);
  thighSeam.rotation.z = s * -0.062;
  add(thigh, thighBody, thighRing, thighStripe, thighSeam);
  [[0.085,0.071],[0.005,0.066],[-0.075,0.061],[-0.135,0.057]].forEach(function(r){
    var seg = torus(r[1], 0.0022, MAT.chromeDark, 0, r[0], 0);
    seg.rotation.x = Math.PI / 2; seg.scale.set(1, 0.9, 1); thigh.add(seg);
  });
  [-1, 1].forEach(function(rs){ // longitudinal panel ribs either side of centre seam
    var rib = box(0.003, 0.26, 0.003, MAT.chromeDark, rs * 0.034, -0.01, 0.050);
    rib.rotation.x = 0.07; rib.rotation.y = rs * -0.5; thigh.add(rib);
  });
  thigh.rotation.z = s * 0.02;
  addPart(asm, sideName + ' thigh shell','Gunmetal chrome shell','L 34 cm · Ø 15.5 → 11 cm',
    'Gunmetal chrome thigh shell with panel seams front and outer side, dark top ring.',
    thigh, V(x, 0.67, 0), V(s * 0.14, 0.1, 0));

  /* smooth mechanical knee: one clean chrome axle, rounded gold pivot caps,
     a smooth patella disc — no overlapping ball / hinge / cap lumps.
     Pivot position and kinematics unchanged. */
  var knee = grp();
  var kneeAxle = cyl(0.045, 0.045, 0.07, MAT.kneeDark, 0, 0, 0);
  kneeAxle.rotation.z = Math.PI / 2;
  var kneePatella = sph(0.036, MAT.chromeLeg, 0, 0.002, 0.028);
  kneePatella.scale.set(1, 1.12, 0.55);
  // Ornate knee (reference): ring around patella + central medallion + side discs.
  var kneeRing = torus(0.032, 0.004, MAT.kneeDark, 0, 0.002, 0.04);
  var medallion = cyl(0.011, 0.011, 0.009, MAT.chromeDark, 0, 0.002, 0.048);
  medallion.rotation.x = Math.PI / 2;
  var medallionDot = sph(0.004, MAT.goldDark, 0, 0.002, 0.054);
  add(knee, kneeAxle, kneePatella, kneeRing, medallion, medallionDot);
  [-1, 1].forEach(function(xs){
    var cap = cyl(0.019, 0.019, 0.008, MAT.kneeDark, xs * 0.038, 0, 0);
    cap.rotation.z = Math.PI / 2;
    var capDot = sph(0.004, MAT.goldDark, xs * 0.044, 0, 0);
    knee.add(cap); knee.add(capDot);
  });
  addPart(asm, sideName + ' knee joint','Ornate gunmetal chrome hinge','Ø 11 cm axle hinge',
    'Ornate chrome knee: ringed patella with central medallion and gold centre, side pivot discs.',
    knee, V(x + s * 0.002, 0.485, 0.002), V(s * 0.26, 0.02, 0.18));

  var shin = grp();
  var shinBody = cyl(0.054, 0.037, 0.28, MAT.chromeLeg, 0, 0, 0);
  shinBody.scale.z = 0.9;
  var calf = sph(0.05, MAT.chromeLeg, 0, 0.055, -0.026);
  calf.scale.set(0.85, 1.5, 0.8);
  var shinStripe = box(0.004, 0.22, 0.004, MAT.chromeDark, 0, -0.01, 0.041);
  shinStripe.rotation.x = 0.06;
  var shinRing = torus(0.039, 0.004, MAT.chromeDark, 0, -0.115, 0);
  shinRing.rotation.x = Math.PI / 2;
  shinRing.scale.set(1, 0.9, 1);
  add(shin, shinBody, calf, shinStripe, shinRing);
  [[0.075,0.050],[0.0,0.045],[-0.07,0.041]].forEach(function(r){
    var seg = torus(r[1], 0.002, MAT.chromeDark, 0, r[0], 0);
    seg.rotation.x = Math.PI / 2; seg.scale.set(1, 0.9, 1); shin.add(seg);
  });
  [-1, 1].forEach(function(rs){
    var rib = box(0.003, 0.21, 0.003, MAT.chromeDark, rs * 0.026, -0.01, 0.035);
    rib.rotation.x = 0.06; rib.rotation.y = rs * -0.5; shin.add(rib);
  });
  addPart(asm, sideName + ' shin shell','Gunmetal chrome shell','L 28 cm · Ø 11 → 7.5 cm',
    'Gunmetal chrome shin shell with sculpted calf and a fine front panel seam.',
    shin, V(x, 0.33, 0), V(s * 0.36, -0.04, -0.04));

  var ankle = grp();
  var ankleBall = sph(0.037, MAT.chromeLeg, 0, 0, 0);
  var ankleRing = torus(0.037, 0.005, MAT.chromeDark, 0, 0, 0);
  ankleRing.rotation.x = Math.PI / 2;
  add(ankle, ankleBall, ankleRing);
  [-1, 1].forEach(function(xs){
    var aDisc = cyl(0.018, 0.018, 0.01, MAT.chromeLeg, xs * 0.04, 0, 0);
    aDisc.rotation.z = Math.PI / 2;
    ankle.add(aDisc);
  });
  addPart(asm, sideName + ' ankle joint','Polished chrome, gold ring','Ø 7 cm',
    'Chrome ankle ball ringed in gold, above the boot shaft.',
    ankle, V(x, 0.178, 0.002), V(s * 0.44, -0.05, 0.12));

  /* sculpted boot: rounded heel/midfoot block, elongated pointed toe, split sole
     leaving an arch gap under the midfoot (was one flat box foot) */
  var boot = grp();
  var shaft = cyl(0.042, 0.05, 0.16, MAT.bootChrome, 0, 0.035, -0.004);
  shaft.scale.z = 0.92;
  var shaftTrim = torus(0.043, 0.003, MAT.chromeDark, 0, 0.112, -0.004);
  shaftTrim.rotation.x = Math.PI / 2;
  shaftTrim.scale.set(1, 0.92, 1);
  // True boot last: side profile (x=forward, y=up, floor at y=-0.082) extruded
  // across the width with bevel — instep curve, pointed toe, arched waist.
  var last = new THREE.Shape();
  last.moveTo(-0.052, 0.055);
  last.quadraticCurveTo(-0.06, -0.01, -0.052, -0.038);   // heel back curve
  last.quadraticCurveTo(-0.02, -0.052, 0.012, -0.068);   // arched waist (gap above floor)
  last.lineTo(0.088, -0.08);                              // forefoot sole
  last.quadraticCurveTo(0.126, -0.08, 0.132, -0.066);    // toe tip round
  last.quadraticCurveTo(0.116, -0.048, 0.076, -0.03);    // toe box top
  last.quadraticCurveTo(0.045, -0.008, 0.038, 0.03);     // instep up to shaft front
  last.lineTo(0.034, 0.055);
  last.lineTo(-0.052, 0.055);
  var lastGeo = new THREE.ExtrudeGeometry(last, { depth:0.044, bevelEnabled:true, bevelThickness:0.011, bevelSize:0.009, bevelSegments:4, curveSegments:24 });
  var footBody = M(lastGeo, MAT.bootChrome, 0.033, 0, 0);
  var ankleBlend = sph(0.046, MAT.bootChrome, 0, -0.005, -0.008);
  ankleBlend.scale.set(0.82, 1.05, 0.95);
  footBody.rotation.y = -Math.PI / 2; // shape x -> +z forward, depth -> x width
  var soleFore = box(0.056, 0.009, 0.105, MAT.beltBlack, 0, -0.079, 0.082);
  soleFore.rotation.x = 0.03;
  add(boot, shaft, shaftTrim, footBody, ankleBlend, soleFore);
  addPart(asm, sideName + ' heeled boot','Gunmetal chrome','L 24 cm · shaft H 12 cm',
    'Gunmetal chrome heeled boot, sculpted foot, pointed toe, arched split sole, shaft merging into the shin.',
    boot, V(x, 0.082, 0), V(s * 0.52, -0.03, 0.28));

  /* chunky block heel (was a stiletto) */
  var heel = grp();
  var heelBody = box(0.054, 0.084, 0.058, MAT.chromeDark, 0, -0.006, 0);
  var heelTip = box(0.052, 0.01, 0.05, MAT.blackGloss, 0, -0.048, 0);
  add(heel, heelBody, heelTip);
  heel.rotation.x = 0.06;
  addPart(asm, sideName + ' boot heel','Black block heel','H 8 cm',
    'Black chunky block heel under the chrome boot (reference side/back views).',
    heel, V(x, 0.052, -0.037), V(s * 0.56, -0.035, -0.2));

  var toe = grp();
  var toeCapMesh = sph(0.028, MAT.bootChrome, 0, 0, 0);
  toeCapMesh.scale.set(0.82, 0.62, 1.3);
  var toeStripe = box(0.044, 0.005, 0.007, MAT.chromeDark, 0, 0.008, 0.03);
  toeStripe.rotation.x = 0.5;
  add(toe, toeCapMesh, toeStripe);
  addPart(asm, sideName + ' toe cap','Gunmetal chrome','W 8.5 cm · L 7 cm',
    'Rounded gunmetal chrome toe cap with a dark seam slash across the front.',
    toe, V(x, 0.028, 0.106), V(s * 0.6, 0.0, 0.44));
}
buildLeg(1);
buildLeg(-1);

  // Screenshot / verification aid only (no UI or sim wiring): ?expression=<name>
  // on the page URL applies that expression blend state at build time so the
  // four states can be rendered. The Drive/sim wiring (other lanes) calls
  // setExpression() directly; this hook only fires when the param is present.
  try {
    var _expr = new URLSearchParams(location.search).get('expression');
    if (_expr) setExpression(_expr);
  } catch (e) { /* non-browser context */ }

  return PARTS
}
