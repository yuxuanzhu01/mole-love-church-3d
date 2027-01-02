/**
 * Three.js v4 Seamless Open-World 3D Engine for 摩尔庄园 3D 爱心教堂:
 * - Unified plaza.glb containing all 4 hollow furnished interiors (Police, Press, Guide, Church),
 *   walkable east wooden arch bridge, transparent see-through windows, auto-swinging hinged doors,
 *   and smart interior roof cutaways.
 * - Physical lighting via PMREM RoomEnvironment + 2048 soft shadows + 4 warm interior PointLights.
 * - 4 smooth Times of Day (morning / day / sunset / night) with gradient sky dome, sun/moon arc,
 *   twinkling stars, fireflies, and glowing streetlamps.
 * - 2 Weather modes (sunny / rainy) with 3D rain streaks culled indoors, puddle splash rings,
 *   and physical wet-cobble specularity.
 * - Instanced wind-swaying & character-reactive plaza grass (~1100 tufts).
 * - Custom GLSL animated flowing river & wishing pool water shaders with rain ripples.
 * - Raycast clickable props (20 interactive props with bounce/glow/particle FX).
 * - Light sky-blue protagonist Mole (7 casual outfits, zero black outlines) + world-space spring Lamu.
 */
import * as THREE from "three";
import { SCENE_LAYOUT, getGroundHeight, getActiveZone, BOTTLE_COLORS } from "./gameData.js";
import { loadModelGltf } from "./modelLoader.js";

var OUTFIT_IDS = [
  "outfit_overalls",
  "outfit_student",
  "outfit_molele",
  "outfit_summer",
  "outfit_raincoat",
  "outfit_hoodie",
  "outfit_sailor",
];

var TOD_PRESETS = {
  morning: {
    skyTop: 0x58acef,
    skyBot: 0xffd0b2,
    bg: 0xc5daf0,
    fog: 0xf0d5be,
    fogDensity: 0.0052,
    sunPos: [28, 14, 10],
    sunColor: 0xffcf94,
    sunInt: 1.08,
    hemiSky: 0xffe0c8,
    hemiGround: 0x5e8a3c,
    hemiInt: 0.58,
    rimColor: 0xffd9b0,
    rimInt: 0.22,
    envInt: 0.12,
    exposure: 0.84,
    lampGlow: 0.18,
    indoorInt: 0.45,
    starAlpha: 0.0,
    moonAlpha: 0.0,
    fireflyAlpha: 0.0,
    sunbeamScale: 1.05,
    grassBase: 0x3b7d26,
    grassTip: 0x8fd648,
    wheatBase: 0x3d822a,
    wheatTip: 0x8cd048,
  },
  day: {
    skyTop: 0x3a98ec,
    skyBot: 0xc4eafc,
    bg: 0x7cc4f2,
    fog: 0xaddcf7,
    fogDensity: 0.0046,
    sunPos: [16, 28, 18],
    sunColor: 0xffedd0,
    sunInt: 1.16,
    hemiSky: 0xcde9fc,
    hemiGround: 0x5e8c3a,
    hemiInt: 0.64,
    rimColor: 0xffe8ba,
    rimInt: 0.22,
    envInt: 0.14,
    exposure: 0.85,
    lampGlow: 0.0,
    indoorInt: 0.28,
    starAlpha: 0.0,
    moonAlpha: 0.0,
    fireflyAlpha: 0.0,
    sunbeamScale: 1.0,
    grassBase: 0x347c2a,
    grassTip: 0x7ad442,
    wheatBase: 0x429430,
    wheatTip: 0x8be24c,
  },
  sunset: {
    skyTop: 0x423572,
    skyBot: 0xfc844c,
    bg: 0xcc7258,
    fog: 0xde8e68,
    fogDensity: 0.0058,
    sunPos: [-28, 9, 14],
    sunColor: 0xff823e,
    sunInt: 1.22,
    hemiSky: 0xffad88,
    hemiGround: 0x58442e,
    hemiInt: 0.52,
    rimColor: 0xff9e62,
    rimInt: 0.30,
    envInt: 0.10,
    exposure: 0.85,
    lampGlow: 0.92,
    indoorInt: 1.15,
    starAlpha: 0.35,
    moonAlpha: 0.24,
    fireflyAlpha: 0.50,
    sunbeamScale: 1.15,
    grassBase: 0x466820,
    grassTip: 0xb0ad38,
    wheatBase: 0x436a22,
    wheatTip: 0x9ea838,
  },
  night: {
    skyTop: 0x0b1434,
    skyBot: 0x1d3262,
    bg: 0x132044,
    fog: 0x182850,
    fogDensity: 0.0068,
    sunPos: [-18, 22, -12],
    sunColor: 0x9ec2ff,
    sunInt: 0.78,
    hemiSky: 0x4666aa,
    hemiGround: 0x203048,
    hemiInt: 0.52,
    rimColor: 0x7ca8f0,
    rimInt: 0.32,
    envInt: 0.05,
    exposure: 0.92,
    lampGlow: 1.48,
    indoorInt: 1.65,
    starAlpha: 1.0,
    moonAlpha: 1.0,
    fireflyAlpha: 1.0,
    sunbeamScale: 0.45,
    grassBase: 0x1a462e,
    grassTip: 0x3b8052,
    wheatBase: 0x1a442d,
    wheatTip: 0x37764d,
  },
};

var PROP_META = {
  interact_church_bell: {
    label: "教堂大钟",
    sfx: "bell",
    toast: "当——！爱心教堂大钟敲响，清脆钟声回荡广场！",
    colors: [0xffd84d, 0xfff4b0, 0xff9d42],
  },
  interact_mailbox: {
    label: "广场邮筒",
    sfx: "mailbox",
    toast: "叮咚！邮筒里弹出了一封来自摩尔城堡的问候明信片～",
    colors: [0x4fc3ff, 0xfffdf0, 0xffd152],
  },
  interact_pumpkin: {
    label: "巨型大南瓜",
    sfx: "pumpkin",
    toast: "大南瓜开心地弹了一下！南瓜赛跑随时准备开赛～",
    colors: [0xff8818, 0xffd152, 0x62d95c],
  },
  interact_fountain: {
    label: "许愿池喷泉",
    sfx: "splash",
    toast: "许愿池喷泉水柱冲天，溅起闪亮清凉的水花！",
    colors: [0x6ce0ff, 0xcff6ff, 0xffffff],
  },
  interact_bridge_water: {
    label: "小桥溪水",
    sfx: "splash",
    toast: "清澈溪水在小桥下潺潺流淌，泛起晶莹涟漪～",
    colors: [0x58d4ff, 0xb8f2ff, 0xffffff],
  },
  interact_clinic_lamu: {
    label: "救治室小拉姆",
    sfx: "lamu",
    toast: "救治室的小拉姆晃了晃头顶小叶：啾啾，好开心！",
    colors: [0xff7eb6, 0xffd84d, 0x7ee868],
  },
  interact_bench: {
    label: "广场木长椅",
    sfx: "bench",
    toast: "轻拍木长椅，微风吹过广场花草，好惬意～",
    colors: [0xa8e86c, 0xffe484, 0xffffff],
  },
  interact_streetlamp: {
    label: "复古庄园路灯",
    sfx: "lamp",
    toast: "啪嗒！复古庄园路灯切换了温暖星光照明！",
    colors: [0xffe066, 0xffaa33, 0xffffff],
  },
  interact_church_chandelier: {
    label: "圣堂水晶吊灯",
    sfx: "chandelier",
    toast: "教堂水晶吊灯轻轻晃动，洒下星辉般的光芒！",
    colors: [0xffe680, 0xffffff, 0xffb3d9],
  },
  interact_church_chest: {
    label: "圣坛祈福宝箱",
    sfx: "lamu",
    toast: "祈福宝箱微微一震，溢出一束温暖的星愿金粉！",
    colors: [0xffd152, 0xff98c4, 0x7ae2ff],
  },
  interact_police_lamp: {
    label: "警署台灯",
    sfx: "lamp",
    toast: "啪嗒！警署复古绿罩台灯亮起，巡逻卷宗一目了然！",
    colors: [0x78e8ff, 0xffe47a, 0xffffff],
  },
  interact_police_trophy: {
    label: "SMC 荣誉奖杯",
    sfx: "trophy",
    toast: "SMC 模范警署金杯闪耀出正义的光辉！",
    colors: [0xffd84d, 0xffffff, 0x4fc3ff],
  },
  interact_press_typewriter: {
    label: "复古打字机",
    sfx: "typewriter",
    toast: "哒哒哒——叮！打字机敲出了今日《摩尔时报》头版！",
    colors: [0xfff4d0, 0xffa852, 0x62c4ff],
  },
  interact_press_stack: {
    label: "摩尔时报稿纸堆",
    sfx: "typewriter",
    toast: "一叠崭新的《摩尔时报》飘起纸香，记录着庄园趣事！",
    colors: [0xfffaf0, 0xffd152, 0xff82b8],
  },
  interact_guide_plush: {
    label: "拉姆毛绒公仔",
    sfx: "lamu",
    toast: "软萌拉姆公仔弹了弹小叶子，心情瞬间变好！",
    colors: [0xff96c8, 0xffd84d, 0x76e878],
  },
  interact_guide_stroller: {
    label: "小拉姆摇篮车",
    sfx: "lullaby",
    toast: "拉姆摇篮车轻轻摇摆，响起温柔治愈的八音盒声～",
    colors: [0xb4e4ff, 0xffb8dc, 0xffe484],
  },
};

function getPropMeta(propId) {
  if (PROP_META[propId]) return PROP_META[propId];
  if (propId.indexOf("interact_streetlamp_") === 0) return PROP_META.interact_streetlamp;
  if (propId.indexOf("interact_bench_") === 0) return PROP_META.interact_bench;
  return {
    label: "庄园小物件",
    sfx: "interact",
    toast: "发现了一处有趣的庄园小彩蛋！",
    colors: [0xffd152, 0x4fc3ff, 0xff7eb6],
  };
}

function seededRand(seed) {
  var s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return function () {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

export function createWorld(container, callbacksOrLabelFn) {
  var callbacks =
    typeof callbacksOrLabelFn === "function"
      ? { onLabelUpdate: callbacksOrLabelFn }
      : callbacksOrLabelFn || {};

  var renderer;
  var webglMode = "webgl2";
  try {
    renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: false,
      preserveDrawingBuffer: true,
      powerPreference: "high-performance",
    });
  } catch (e) {
    webglMode = "webgl1";
    renderer = new THREE.WebGL1Renderer({
      antialias: true,
      alpha: false,
      preserveDrawingBuffer: true,
    });
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(container.clientWidth || window.innerWidth, container.clientHeight || window.innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x88ccf6);
  scene.fog = new THREE.FogExp2(0xb6e2fb, 0.0066);

  var isSoftwareGpu = false;
  try {
    var glCtx = renderer.getContext();
    var dbgExt = glCtx && glCtx.getExtension ? glCtx.getExtension("WEBGL_debug_renderer_info") : null;
    var rStr = dbgExt
      ? String(glCtx.getParameter(dbgExt.UNMASKED_RENDERER_WEBGL) || "")
      : String(glCtx && glCtx.getParameter ? glCtx.getParameter(glCtx.RENDERER) : "");
    if (/swiftshader|llvmpipe|software/i.test(rStr)) isSoftwareGpu = true;
  } catch (e) {}

  if (isSoftwareGpu) {
    renderer.setPixelRatio(1);
  }

  // Physical Image-Based Lighting: smooth outdoor sky-to-meadow PMREM (no studio softbox glare!)
  try {
    var pmrem = new THREE.PMREMGenerator(renderer);
    var envScene = new THREE.Scene();
    var envDome = new THREE.Mesh(
      new THREE.SphereGeometry(12, 20, 12),
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        vertexShader:
          "varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
        fragmentShader:
          "varying vec3 vDir;" +
          "void main(){" +
          "  vec3 d = normalize(vDir);" +
          "  vec3 skyCol = mix(vec3(0.76, 0.88, 0.96), vec3(0.32, 0.66, 0.94), clamp(d.y, 0.0, 1.0));" +
          "  vec3 gndCol = vec3(0.42, 0.56, 0.30);" +
          "  vec3 col = d.y >= 0.0 ? skyCol : mix(vec3(0.72, 0.80, 0.72), gndCol, clamp(-d.y * 1.4, 0.0, 1.0));" +
          "  float sun = pow(max(0.0, dot(d, normalize(vec3(0.48, 0.76, 0.45)))), 10.0);" +
          "  col += vec3(1.0, 0.94, 0.80) * sun * 0.45;" +
          "  gl_FragColor = vec4(col, 1.0);" +
          "}",
      })
    );
    envScene.add(envDome);
    var envRT = pmrem.fromScene(envScene, 0.04);
    scene.environment = envRT.texture;
    envDome.geometry.dispose();
    envDome.material.dispose();
    pmrem.dispose();
  } catch (e) {
    // Fallback cleanly without PMREM on restricted WebGL drivers
  }

  var initW = container.clientWidth || window.innerWidth;
  var initH = Math.max(1, container.clientHeight || window.innerHeight);
  var initAspect = initW / initH;
  var camera = new THREE.PerspectiveCamera(initAspect < 0.78 ? 58 : 45, initAspect, 0.2, 280);
  renderer.toneMappingExposure = TOD_PRESETS.day.exposure;

  // Physical Lighting Rig
  var hemiLight = new THREE.HemisphereLight(0xcde9fc, 0x5e8c3a, TOD_PRESETS.day.hemiInt);
  var dirLight = new THREE.DirectionalLight(0xffedd0, TOD_PRESETS.day.sunInt);
  dirLight.position.set(16, 28, 18);
  dirLight.castShadow = true;
  var shadowRes = isSoftwareGpu ? 512 : 2048;
  dirLight.shadow.mapSize.set(shadowRes, shadowRes);
  dirLight.shadow.camera.near = 2;
  dirLight.shadow.camera.far = 92;
  dirLight.shadow.camera.left = -28;
  dirLight.shadow.camera.right = 30;
  dirLight.shadow.camera.top = 24;
  dirLight.shadow.camera.bottom = -22;
  dirLight.shadow.bias = -0.0016;
  dirLight.shadow.normalBias = 0.065;

  var rimLight = new THREE.DirectionalLight(0xffe8ba, TOD_PRESETS.day.rimInt);
  rimLight.position.set(-14, 14, -18);
  scene.add(hemiLight, dirLight, rimLight);

  // Single smart warm PointLight that tracks active interior zone (or central church lantern at dusk/night)
  // Keeping NUM_POINT_LIGHTS=1 gives dramatic PBR shader speedup on both mobile WebViews and desktops!
  var plazaZones = (SCENE_LAYOUT.plaza && SCENE_LAYOUT.plaza.zones) || [];
  var zoneLightPosMap = {};
  for (var zi = 0; zi < plazaZones.length; zi++) {
    var zn = plazaZones[zi];
    if (zn.lightPos) {
      zoneLightPosMap[zn.id] = new THREE.Vector3(zn.lightPos[0], zn.lightPos[1], zn.lightPos[2]);
    }
  }
  var outdoorLanternPos = new THREE.Vector3(8.5, 4.4, -2.5);
  var indoorPointLight = new THREE.PointLight(0xffe6b2, 0.3, 18.0, 1.35);
  indoorPointLight.position.copy(outdoorLanternPos);
  scene.add(indoorPointLight);

  // Dynamic Sky Gradient Dome + Sun/Moon Glow
  var skyUniforms = {
    topColor: { value: new THREE.Color(TOD_PRESETS.day.skyTop) },
    bottomColor: { value: new THREE.Color(TOD_PRESETS.day.skyBot) },
    sunDir: { value: new THREE.Vector3(16, 28, 18).normalize() },
    sunColor: { value: new THREE.Color(0xffedd0) },
    rainDim: { value: 0.0 },
  };
  var skyDome = new THREE.Mesh(
    new THREE.SphereGeometry(165, 28, 16),
    new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      uniforms: skyUniforms,
      vertexShader:
        "varying vec3 vWorldPos; void main(){ vec4 wp = modelMatrix * vec4(position,1.0); vWorldPos = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }",
      fragmentShader:
        "uniform vec3 topColor; uniform vec3 bottomColor; uniform vec3 sunDir; uniform vec3 sunColor; uniform float rainDim;" +
        "varying vec3 vWorldPos;" +
        "void main(){" +
        "  vec3 dir = normalize(vWorldPos);" +
        "  float h = clamp(normalize(vWorldPos + vec3(0.0, 14.0, 0.0)).y, 0.0, 1.0);" +
        "  vec3 col = mix(bottomColor, topColor, pow(h, 0.72));" +
        "  float sd = max(0.0, dot(dir, normalize(sunDir)));" +
        "  col += sunColor * (pow(sd, 36.0) * 0.42 + pow(sd, 7.0) * 0.14) * (1.0 - rainDim * 0.85);" +
        "  vec3 rainSky = vec3(0.36, 0.44, 0.54);" +
        "  col = mix(col, rainSky, rainDim * 0.46);" +
        "  gl_FragColor = vec4(col, 1.0);" +
        "}",
    })
  );
  scene.add(skyDome);

  // Procedural soft radial bokeh circle texture for stars & fireflies (no square pixels!)
  var glowTex = null;
  try {
    var gCanvas = document.createElement("canvas");
    gCanvas.width = 64;
    gCanvas.height = 64;
    var gCtx = gCanvas.getContext("2d");
    var rad = gCtx.createRadialGradient(32, 32, 2, 32, 32, 30);
    rad.addColorStop(0.0, "rgba(255,255,245,1.0)");
    rad.addColorStop(0.35, "rgba(255,245,190,0.85)");
    rad.addColorStop(1.0, "rgba(255,230,120,0.0)");
    gCtx.fillStyle = rad;
    gCtx.fillRect(0, 0, 64, 64);
    glowTex = new THREE.CanvasTexture(gCanvas);
  } catch (e) {}

  // Night Starfield
  var starCount = 260;
  var starPositions = new Float32Array(starCount * 3);
  var starRand = seededRand(1337);
  for (var si0 = 0; si0 < starCount; si0++) {
    var theta = starRand() * Math.PI * 2;
    var phi = 0.18 + starRand() * 1.15;
    var sr = 86 + starRand() * 8;
    starPositions[si0 * 3] = Math.cos(theta) * Math.cos(phi) * sr;
    starPositions[si0 * 3 + 1] = Math.sin(phi) * sr + 8;
    starPositions[si0 * 3 + 2] = Math.sin(theta) * Math.cos(phi) * sr;
  }
  var starGeo = new THREE.BufferGeometry();
  starGeo.setAttribute("position", new THREE.BufferAttribute(starPositions, 3));
  var starMat = new THREE.PointsMaterial({
    color: 0xfff8dc,
    map: glowTex,
    size: 2.2,
    sizeAttenuation: true,
    transparent: true,
    opacity: 0.0,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });
  var starField = new THREE.Points(starGeo, starMat);
  scene.add(starField);

  // Glowing Moon
  var moonMat = new THREE.MeshBasicMaterial({
    color: 0xfff5cc,
    transparent: true,
    opacity: 0.0,
    fog: false,
  });
  var moonMesh = new THREE.Mesh(new THREE.SphereGeometry(2.8, 18, 14), moonMat);
  moonMesh.position.set(-46, 54, -36);
  scene.add(moonMesh);

  // Evening / Night Fireflies over plaza grass & river
  var fireflyCount = 46;
  var fireflyBase = [];
  var fireflyPos = new Float32Array(fireflyCount * 3);
  var ffRand = seededRand(9021);
  for (var fi = 0; fi < fireflyCount; fi++) {
    var fx = -16 + ffRand() * 42;
    var fz = -4 + ffRand() * 16;
    var fy = getGroundHeight("plaza", fx, fz) + 0.7 + ffRand() * 2.1;
    fireflyBase.push({ x: fx, y: fy, z: fz, ph: ffRand() * Math.PI * 2, spd: 0.8 + ffRand() * 0.9 });
    fireflyPos[fi * 3] = fx;
    fireflyPos[fi * 3 + 1] = fy;
    fireflyPos[fi * 3 + 2] = fz;
  }
  var fireflyGeo = new THREE.BufferGeometry();
  fireflyGeo.setAttribute("position", new THREE.BufferAttribute(fireflyPos, 3));
  var fireflyMat = new THREE.PointsMaterial({
    color: 0xffe970,
    map: glowTex,
    size: 0.42,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  var fireflies = new THREE.Points(fireflyGeo, fireflyMat);
  scene.add(fireflies);

  // Containers
  var envRoot = new THREE.Group();
  var npcRoot = new THREE.Group();
  var fxRoot = new THREE.Group();
  var grassRoot = new THREE.Group();
  var weatherRoot = new THREE.Group();
  scene.add(envRoot, npcRoot, fxRoot, grassRoot, weatherRoot);

  // Rain system (1-draw-call InstancedMesh of slanted crystal raindrops culled indoors + splash rings)
  var rainDropCount = 260;
  var rainDrops = [];
  var rainRand = seededRand(4242);
  for (var rdi = 0; rdi < rainDropCount; rdi++) {
    var rx = -14 + rainRand() * 28;
    var rz = -10 + rainRand() * 24;
    var ry = 0.4 + rainRand() * 12.0;
    rainDrops.push({ x: rx, y: ry, z: rz, vy: 13.5 + rainRand() * 4.5, scaleY: 0.75 + rainRand() * 0.55 });
  }
  var rainDropGeo = new THREE.CylinderGeometry(0.009, 0.018, 0.78, 4, 1, true);
  var rainDropMat = new THREE.MeshBasicMaterial({
    color: 0xdff5ff,
    transparent: true,
    opacity: 0.0,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  var rainMesh = new THREE.InstancedMesh(rainDropGeo, rainDropMat, rainDropCount);
  rainMesh.frustumCulled = false;
  rainMesh.visible = false;
  weatherRoot.add(rainMesh);
  var rainDummy = new THREE.Object3D();

  var rainSplashes = [];
  var splashRingGeo = new THREE.RingGeometry(0.08, 0.14, 14);
  splashRingGeo.rotateX(-Math.PI / 2);
  var splashRingMat = new THREE.MeshBasicMaterial({
    color: 0xdff4ff,
    transparent: true,
    opacity: 0.0,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  for (var rsi = 0; rsi < 44; rsi++) {
    var sx = -16 + rainRand() * 42;
    var sz = -6 + rainRand() * 19;
    var sy = getGroundHeight("plaza", sx, sz) + 0.04;
    var smesh = new THREE.Mesh(splashRingGeo, splashRingMat);
    smesh.position.set(sx, sy, sz);
    smesh.visible = false;
    weatherRoot.add(smesh);
    rainSplashes.push({ mesh: smesh, phase: rainRand(), x: sx, z: sz });
  }

  // Instanced Interactive Swaying Grass System
  var grassUniforms = {
    uTime: { value: 0 },
    uWind: { value: 1.0 },
    uPlayerPos: { value: new THREE.Vector3(0, 0, 4.5) },
    uLamuPos: { value: new THREE.Vector3(-0.65, 0, 3.35) },
    uBaseColor: { value: new THREE.Color(TOD_PRESETS.day.grassBase) },
    uTipColor: { value: new THREE.Color(TOD_PRESETS.day.grassTip) },
    uLightDir: { value: new THREE.Vector3(16, 28, 18).normalize() },
    uBrightness: { value: 1.0 },
  };
  var grassInstancedMesh = null;

  function buildGrassField() {
    if (grassInstancedMesh) return;
    // Build a 3-blade crossed grass tuft geometry
    var positions = [];
    var uvs = [];
    var bladeAngles = [0, 1.05, 2.15, 0.55];
    for (var b = 0; b < bladeAngles.length; b++) {
      var ang = bladeAngles[b];
      var ox = (b % 2 === 0 ? -1 : 1) * 0.035;
      var oz = (b < 2 ? -1 : 1) * 0.035;
      var ca = Math.cos(ang);
      var sa = Math.sin(ang);
      var bw = 0.036;
      var bh = 0.22 + (b % 3) * 0.055;
      var tilt = 0.075;
      // Two-segment tapered blade (3 triangles: bottom quad + top tip)
      var bxL = ox - ca * bw;
      var bzL = oz - sa * bw;
      var bxR = ox + ca * bw;
      var bzR = oz + sa * bw;
      var mxL = ox - ca * bw * 0.55 + sa * tilt * 0.45;
      var mzL = oz - sa * bw * 0.55 - ca * tilt * 0.45;
      var mxR = ox + ca * bw * 0.55 + sa * tilt * 0.45;
      var mzR = oz + sa * bw * 0.55 - ca * tilt * 0.45;
      var tx = ox + sa * tilt * 1.1;
      var tz = oz - ca * tilt * 1.1;

      positions.push(
        bxL, 0, bzL, bxR, 0, bzR, mxR, bh * 0.52, mzR,
        bxL, 0, bzL, mxR, bh * 0.52, mzR, mxL, bh * 0.52, mzL,
        mxL, bh * 0.52, mzL, mxR, bh * 0.52, mzR, tx, bh, tz
      );
      uvs.push(
        0, 0, 1, 0, 1, 0.52,
        0, 0, 1, 0.52, 0, 0.52,
        0, 0.52, 1, 0.52, 0.5, 1.0
      );
    }

    var gGeo = new THREE.BufferGeometry();
    gGeo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    gGeo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
    gGeo.computeVertexNormals();

    var gMat = new THREE.ShaderMaterial({
      uniforms: grassUniforms,
      side: THREE.DoubleSide,
      vertexShader:
        "uniform float uTime; uniform float uWind; uniform vec3 uPlayerPos; uniform vec3 uLamuPos;" +
        "varying float vH; varying float vShade; varying float vFlower;" +
        "void main(){" +
        "  vH = uv.y;" +
        "  vec4 worldBase = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);" +
        "  vec4 localPos = vec4(position, 1.0);" +
        "  float bend = vH * vH;" +
        "  float phase = worldBase.x * 0.45 + worldBase.z * 0.38;" +
        "  float swayX = (sin(uTime * 2.1 * uWind + phase) * 0.14 + sin(uTime * 4.3 * uWind + phase * 1.9) * 0.05) * uWind * bend;" +
        "  float swayZ = cos(uTime * 1.7 * uWind + phase * 1.3) * 0.09 * uWind * bend;" +
        "  vec4 wp = instanceMatrix * localPos;" +
        "  wp.x += swayX; wp.z += swayZ;" +
        "  vec2 dP = wp.xz - uPlayerPos.xz; float distP = length(dP);" +
        "  if(distP < 1.15 && abs(worldBase.y - uPlayerPos.y) < 1.1){" +
        "    float pushP = (1.0 - distP / 1.15) * 0.52 * bend;" +
        "    vec2 dirP = distP > 0.01 ? dP / distP : vec2(1.0, 0.0);" +
        "    wp.xz += dirP * pushP; wp.y -= pushP * 0.35;" +
        "  }" +
        "  vec2 dL = wp.xz - uLamuPos.xz; float distL = length(dL);" +
        "  if(distL < 0.78 && abs(worldBase.y - uLamuPos.y) < 1.0){" +
        "    float pushL = (1.0 - distL / 0.78) * 0.34 * bend;" +
        "    vec2 dirL = distL > 0.01 ? dL / distL : vec2(0.0, 1.0);" +
        "    wp.xz += dirL * pushL; wp.y -= pushL * 0.25;" +
        "  }" +
        "  vShade = 0.85 + 0.15 * sin(phase * 2.3);" +
        "  vFlower = fract(sin(dot(worldBase.xz, vec2(12.9898, 78.233))) * 43758.5453);" +
        "  gl_Position = projectionMatrix * viewMatrix * wp;" +
        "}",
      fragmentShader:
        "uniform vec3 uBaseColor; uniform vec3 uTipColor; uniform float uBrightness;" +
        "varying float vH; varying float vShade; varying float vFlower;" +
        "void main(){" +
        "  vec3 col = mix(uBaseColor, uTipColor, pow(vH, 0.85)) * vShade;" +
        "  if(vFlower > 0.90 && vH > 0.76){ col = mix(col, vec3(1.0, 0.92, 0.55), (vH - 0.76) * 3.6); }" +
        "  else if(vFlower < 0.06 && vH > 0.78){ col = mix(col, vec3(1.0, 0.72, 0.86), (vH - 0.78) * 3.6); }" +
        "  gl_FragColor = vec4(col * uBrightness, 1.0);" +
        "}",
    });

    var spots = [];
    var gr = seededRand(2026);
    // Strict lawn-only regions matching exact GrassBright patches in plaza.glb (ZERO cobble overlap!)
    var regions = [
      // 1. Terrace left green lawn (x: -25.6..-21.0, z: -5.4..-1.6)
      { x0: -25.3, x1: -21.3, z0: -5.1, z1: -1.8, yFixed: 0.92, n: 160 },
      // 2. Terrace mid green lawn (x: -18.0..-11.4, z: -3.8..-1.4)
      { x0: -17.7, x1: -11.7, z0: -3.5, z1: -1.55, yFixed: 0.92, n: 150 },
      // 3. Terrace front step green strip (x: -24.8..-17.8, z: -0.95..0.05)
      { x0: -24.6, x1: -18.0, z0: -0.88, z1: -0.02, yFixed: 0.50, n: 100 },
      // 4. East meadow lush lawn across the wooden arch bridge (x: 32.2..39.5, z: -7.7..10.3)
      { x0: 32.3, x1: 39.2, z0: -7.4, z1: 10.0, yFixed: 0.26, n: 340, skipBridgeLanding: false },
      // 5. South green lawn verge right outside the plaza cobble border flowing into green hills
      { x0: -26.0, x1: 24.4, z0: 14.3, z1: 16.4, yFixed: 0.0, n: 320 },
    ];

    // Add a lush south green grass verge plane right outside the plaza edge so grass blends seamlessly into the hills
    var vergeMat = new THREE.MeshStandardMaterial({ color: 0x2b6e1c, roughness: 0.95, envMapIntensity: 0.05 });
    allPbrMats.push(vergeMat);
    var vergeMesh = new THREE.Mesh(new THREE.PlaneGeometry(76.0, 3.6), vergeMat);
    vergeMesh.rotation.x = -Math.PI / 2;
    vergeMesh.position.set(1.0, -0.02, 15.8);
    vergeMesh.receiveShadow = true;
    grassRoot.add(vergeMesh);

    for (var r = 0; r < regions.length; r++) {
      var rg = regions[r];
      for (var k = 0; k < rg.n; k++) {
        var gx = rg.x0 + gr() * (rg.x1 - rg.x0);
        var gz = rg.z0 + gr() * (rg.z1 - rg.z0);
        if (rg.skipBridgeLanding && gx >= 29.5 && gx <= 32.3 && gz >= -1.1 && gz <= 3.7) continue;
        if (gx >= -21.6 && gx <= -19.2 && gz >= -5.6 && gz <= -1.2) continue; // police front doorway path
        var gy = typeof rg.yFixed === "number" ? rg.yFixed : getGroundHeight("plaza", gx, gz);
        spots.push({
          x: gx,
          y: gy,
          z: gz,
          rotY: gr() * Math.PI * 2,
          scale: 0.72 + gr() * 0.56,
        });
      }
    }

    grassInstancedMesh = new THREE.InstancedMesh(gGeo, gMat, spots.length);
    var dummy = new THREE.Object3D();
    for (var i = 0; i < spots.length; i++) {
      var s = spots[i];
      dummy.position.set(s.x, s.y, s.z);
      dummy.rotation.set(0, s.rotY, 0);
      dummy.scale.set(s.scale, s.scale, s.scale);
      dummy.updateMatrix();
      grassInstancedMesh.setMatrixAt(i, dummy.matrix);
    }
    grassInstancedMesh.instanceMatrix.needsUpdate = true;
    grassInstancedMesh.frustumCulled = false;
    grassRoot.add(grassInstancedMesh);

    // Dainty colorful meadow wildflowers scattered ONLY on those green grass lawns
    var flowerPalette = [0xffe04a, 0xff8ec4, 0xfff8e6, 0xb8a2ff, 0xffa652];
    var fGeo = new THREE.CylinderGeometry(0.065, 0.015, 0.05, 5);
    var fMat = new THREE.MeshStandardMaterial({ roughness: 0.55, envMapIntensity: 0.14 });
    allPbrMats.push(fMat);
    var flowerCount = Math.min(280, Math.floor(spots.length * 0.28));
    var flowerMesh = new THREE.InstancedMesh(fGeo, fMat, flowerCount);
    var fCol = new THREE.Color();
    for (var fi = 0; fi < flowerCount; fi++) {
      var sp = spots[(fi * 3 + 1) % spots.length];
      dummy.position.set(sp.x + (gr() - 0.5) * 0.15, sp.y + 0.18 * sp.scale, sp.z + (gr() - 0.5) * 0.15);
      dummy.rotation.set((gr() - 0.5) * 0.35, gr() * Math.PI * 2, (gr() - 0.5) * 0.35);
      var fs = 0.75 + gr() * 0.65;
      dummy.scale.set(fs, fs, fs);
      dummy.updateMatrix();
      flowerMesh.setMatrixAt(fi, dummy.matrix);
      fCol.setHex(flowerPalette[fi % flowerPalette.length]);
      flowerMesh.setColorAt(fi, fCol);
    }
    flowerMesh.instanceMatrix.needsUpdate = true;
    if (flowerMesh.instanceColor) flowerMesh.instanceColor.needsUpdate = true;
    flowerMesh.frustumCulled = false;
    grassRoot.add(flowerMesh);
  }

  // --- Seamless Rolling Green Meadow Hillsides with Flowers, Trees, Clouds, Cows & Bunnies ---
  var wheatUniforms = {
    uTime: { value: 0 },
    uWind: { value: 1.0 },
    uBaseColor: { value: new THREE.Color(TOD_PRESETS.day.wheatBase) },
    uTipColor: { value: new THREE.Color(TOD_PRESETS.day.wheatTip) },
    uSunColor: { value: new THREE.Color(TOD_PRESETS.day.sunColor) },
    uFogColor: { value: new THREE.Color(TOD_PRESETS.day.fog) },
    uFogDensity: { value: TOD_PRESETS.day.fogDensity },
    uBrightness: { value: 1.0 },
  };
  var wheatBuilt = false;
  var windmillBlades = null;
  var hillTrees = [];
  var skyCloudGroups = [];
  var skyCloudMats = [];
  var meadowCows = [];
  var meadowRabbits = [];

  function wheatTerrainHeight(wx, wz) {
    // Gentle seamless rolling green hills rising softly south & east of the plaza into a lush horizon
    var southDist = Math.max(0, wz - 15.8);
    var eastDist = Math.max(0, wx - 38.0);
    var d = Math.max(southDist, eastDist);
    var blend = Math.min(1.0, d / 9.0);
    var smoothRamp = d * 0.088 * blend + Math.sin(d * 0.065) * 0.45 * blend;
    var roll = Math.sin(wx * 0.052 + 0.5) * Math.cos(wz * 0.042 - 0.3) * Math.min(2.4, d * 0.06);
    return -0.04 + smoothRamp + roll;
  }

  function buildWheatSea() {
    if (wheatBuilt) return;
    wheatBuilt = true;
    var wr = seededRand(7788);
    hillTrees = [];

    // 1. Lush rolling green hillside terrain stretching south & east to the horizon
    function makeGreenHillPatch(cx, cz, width, depth, segX, segZ) {
      var geo = new THREE.PlaneGeometry(width, depth, segX, segZ);
      geo.rotateX(-Math.PI / 2);
      var pos = geo.attributes.position;
      for (var i = 0; i < pos.count; i++) {
        var wx = pos.getX(i) + cx;
        var wz = pos.getZ(i) + cz;
        pos.setY(i, wheatTerrainHeight(wx, wz));
      }
      geo.computeVertexNormals();
      var mat = new THREE.ShaderMaterial({
        uniforms: wheatUniforms,
        vertexShader:
          "varying vec3 vWorldPos; varying vec3 vNormalW; varying float vFogDepth;" +
          "void main(){" +
          "  vec4 wp = modelMatrix * vec4(position, 1.0);" +
          "  vWorldPos = wp.xyz;" +
          "  vNormalW = normalize(mat3(modelMatrix) * normal);" +
          "  vec4 mv = viewMatrix * wp;" +
          "  vFogDepth = -mv.z;" +
          "  gl_Position = projectionMatrix * mv;" +
          "}",
        fragmentShader:
          "uniform float uTime; uniform float uWind; uniform vec3 uBaseColor; uniform vec3 uTipColor; uniform vec3 uSunColor;" +
          "uniform vec3 uFogColor; uniform float uFogDensity; uniform float uBrightness;" +
          "varying vec3 vWorldPos; varying vec3 vNormalW; varying float vFogDepth;" +
          "void main(){" +
          "  float breeze1 = sin(uTime * 1.15 * uWind - vWorldPos.x * 0.09 - vWorldPos.z * 0.11);" +
          "  float breeze2 = sin(uTime * 1.65 * uWind + vWorldPos.x * 0.06 - vWorldPos.z * 0.15) * 0.45;" +
          "  float crest = clamp((breeze1 + breeze2) * 0.28 + 0.5, 0.0, 1.0);" +
          "  float meadowPatch = 0.5 + 0.5 * sin(vWorldPos.x * 0.13 + sin(vWorldPos.z * 0.10) * 1.2) * cos(vWorldPos.z * 0.12);" +
          "  float slopeLit = 0.78 + 0.22 * clamp(dot(vNormalW, normalize(vec3(0.35, 0.88, 0.35))), 0.0, 1.0);" +
          "  vec3 col = mix(uBaseColor, uTipColor, clamp(crest * 0.36 + meadowPatch * 0.32, 0.0, 1.0)) * slopeLit * uBrightness;" +
          "  col += uSunColor * pow(max(crest, 0.001), 3.0) * 0.045 * uBrightness;" +
          "  float fogF = 1.0 - exp(-uFogDensity * uFogDensity * vFogDepth * vFogDepth);" +
          "  col = mix(col, uFogColor, clamp(fogF, 0.0, 0.88));" +
          "  gl_FragColor = vec4(col, 1.0);" +
          "}",
      });
      var m = new THREE.Mesh(geo, mat);
      m.position.set(cx, 0, cz);
      grassRoot.add(m);
    }

    // Endless south green hillside (z = 15.2 -> 125, x = -98 -> 108) seamlessly tucked under the green verge
    makeGreenHillPatch(5.0, 70.1, 206.0, 109.8, 56, 44);
    // East green rolling hills beyond the riverbank meadow (x = 38.2 -> 118, z = -30 -> 45)
    makeGreenHillPatch(78.1, 7.5, 79.8, 75.0, 28, 26);

    // 2. Soft swaying green meadow grass tufts across the near & mid green hillsides
    var gPos = [];
    var gUv = [];
    var bladeAngles = [0.0, 1.05, 2.1];
    for (var b = 0; b < bladeAngles.length; b++) {
      var bang = bladeAngles[b];
      var ox = (b - 1) * 0.06;
      var oz = ((b % 2) * 2 - 1) * 0.05;
      var ca = Math.cos(bang);
      var sa = Math.sin(bang);
      var hw = 0.044;
      var bh = 0.32 + (b % 3) * 0.09;
      gPos.push(
        ox - ca * hw, 0, oz - sa * hw,
        ox + ca * hw, 0, oz + sa * hw,
        ox + sa * 0.08, bh, oz - ca * 0.08
      );
      gUv.push(0, 0, 1, 0, 0.5, 1);
    }
    var hillGrassGeo = new THREE.BufferGeometry();
    hillGrassGeo.setAttribute("position", new THREE.Float32BufferAttribute(gPos, 3));
    hillGrassGeo.setAttribute("uv", new THREE.Float32BufferAttribute(gUv, 2));
    hillGrassGeo.computeVertexNormals();

    var hillGrassMat = new THREE.ShaderMaterial({
      uniforms: grassUniforms,
      side: THREE.DoubleSide,
      vertexShader:
        "uniform float uTime; uniform float uWind;" +
        "varying float vH; varying float vVar;" +
        "void main(){" +
        "  vH = uv.y;" +
        "  vec4 wb = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);" +
        "  float sway = sin(uTime * 1.9 * uWind + wb.x * 0.35 + wb.z * 0.28) * 0.14 * uWind;" +
        "  vec4 wp = instanceMatrix * vec4(position, 1.0);" +
        "  wp.x += sway * vH * vH;" +
        "  wp.z += sway * 0.55 * vH * vH;" +
        "  vVar = fract(sin(dot(wb.xz, vec2(12.9898, 78.233))) * 43758.5453);" +
        "  gl_Position = projectionMatrix * viewMatrix * wp;" +
        "}",
      fragmentShader:
        "uniform vec3 uBaseColor; uniform vec3 uTipColor; uniform float uBrightness;" +
        "varying float vH; varying float vVar;" +
        "void main(){" +
        "  vec3 col = mix(uBaseColor, uTipColor, pow(vH, 0.78));" +
        "  col *= (0.88 + vVar * 0.22) * uBrightness;" +
        "  gl_FragColor = vec4(col, 1.0);" +
        "}",
    });

    var gSpots = [];
    var gTiers = [
      { x0: -30, x1: 34, z0: 15.8, z1: 30.0, n: 1200, sMin: 0.85, sMax: 1.35 },
      { x0: -48, x1: 52, z0: 30.0, z1: 48.0, n: 750, sMin: 1.05, sMax: 1.55 },
      { x0: 39.0, x1: 60.0, z0: -12.0, z1: 22.0, n: 350, sMin: 0.90, sMax: 1.40 },
    ];
    for (var gt = 0; gt < gTiers.length; gt++) {
      var tr = gTiers[gt];
      for (var gi = 0; gi < tr.n; gi++) {
        var gx = tr.x0 + wr() * (tr.x1 - tr.x0);
        var gz = tr.z0 + wr() * (tr.z1 - tr.z0);
        gSpots.push({ x: gx, y: wheatTerrainHeight(gx, gz), z: gz, ry: wr() * Math.PI * 2, s: tr.sMin + wr() * (tr.sMax - tr.sMin) });
      }
    }
    var hillGrassMesh = new THREE.InstancedMesh(hillGrassGeo, hillGrassMat, gSpots.length);
    var wDummy = new THREE.Object3D();
    for (var j = 0; j < gSpots.length; j++) {
      var gs = gSpots[j];
      wDummy.position.set(gs.x, gs.y, gs.z);
      wDummy.rotation.set(0, gs.ry, 0);
      wDummy.scale.set(gs.s, gs.s, gs.s);
      wDummy.updateMatrix();
      hillGrassMesh.setMatrixAt(j, wDummy.matrix);
    }
    hillGrassMesh.instanceMatrix.needsUpdate = true;
    hillGrassMesh.frustumCulled = false;
    grassRoot.add(hillGrassMesh);

    // 3. Abundant colorful meadow wildflowers (小花: white daisies, buttercups, pink cosmos, lavender, poppies!)
    var flPalette = [0xfffdf2, 0xffdf3e, 0xff82b8, 0xc3a6ff, 0xff7b63, 0x8de0ff];
    var flGeo = new THREE.CylinderGeometry(0.115, 0.045, 0.048, 6);
    var ctrGeo = new THREE.SphereGeometry(0.044, 6, 5);
    ctrGeo.scale(1.0, 0.65, 1.0);
    var flMat = new THREE.MeshStandardMaterial({ roughness: 0.60, envMapIntensity: 0.14 });
    var ctrMat = new THREE.MeshStandardMaterial({ color: 0xffd236, roughness: 0.55, envMapIntensity: 0.14 });
    var stemGeo = new THREE.CylinderGeometry(0.014, 0.018, 0.18, 5);
    var stemMat = new THREE.MeshStandardMaterial({ color: 0x3b8c2a, roughness: 0.85, envMapIntensity: 0.14 });
    allPbrMats.push(flMat, ctrMat, stemMat);

    var flAnchors = [];
    // Natural cheerful flower drifts across the green hillside & east meadow
    var flClusters = 52;
    for (var fc = 0; fc < flClusters; fc++) {
      var isEast = fc >= 42;
      var cxF = isEast ? 39.5 + wr() * 22.0 : -28.0 + wr() * 62.0;
      var czF = isEast ? -10.0 + wr() * 28.0 : 16.5 + wr() * 34.0;
      var colHex = flPalette[fc % flPalette.length];
      var cnt = 12 + Math.floor(wr() * 10);
      for (var fk = 0; fk < cnt; fk++) {
        var angF = wr() * Math.PI * 2;
        var radF = wr() * 2.6;
        var fx = cxF + Math.cos(angF) * radF;
        var fz = czF + Math.sin(angF) * radF;
        flAnchors.push({ x: fx, y: wheatTerrainHeight(fx, fz), z: fz, s: 0.85 + wr() * 0.78, hex: fk % 4 === 0 ? 0xfffdf2 : colHex });
      }
    }
    var flMesh = new THREE.InstancedMesh(flGeo, flMat, flAnchors.length);
    var ctrMesh = new THREE.InstancedMesh(ctrGeo, ctrMat, flAnchors.length);
    var stMesh = new THREE.InstancedMesh(stemGeo, stemMat, flAnchors.length);
    var fCol = new THREE.Color();
    for (var fi = 0; fi < flAnchors.length; fi++) {
      var fa = flAnchors[fi];
      var fTiltX = (wr() - 0.5) * 0.28;
      var fTiltZ = (wr() - 0.5) * 0.28;
      wDummy.position.set(fa.x, fa.y + 0.08 * fa.s, fa.z);
      wDummy.rotation.set(fTiltX * 0.5, wr() * Math.PI * 2, fTiltZ * 0.5);
      wDummy.scale.set(fa.s, fa.s, fa.s);
      wDummy.updateMatrix();
      stMesh.setMatrixAt(fi, wDummy.matrix);

      wDummy.position.set(fa.x, fa.y + 0.175 * fa.s, fa.z);
      wDummy.rotation.set(fTiltX, wr() * Math.PI * 2, fTiltZ);
      wDummy.scale.set(fa.s, fa.s, fa.s);
      wDummy.updateMatrix();
      flMesh.setMatrixAt(fi, wDummy.matrix);
      fCol.setHex(fa.hex);
      flMesh.setColorAt(fi, fCol);

      wDummy.position.set(fa.x, fa.y + 0.195 * fa.s, fa.z);
      wDummy.scale.set(fa.s, fa.s, fa.s);
      wDummy.updateMatrix();
      ctrMesh.setMatrixAt(fi, wDummy.matrix);
    }
    stMesh.instanceMatrix.needsUpdate = true;
    flMesh.instanceMatrix.needsUpdate = true;
    ctrMesh.instanceMatrix.needsUpdate = true;
    if (flMesh.instanceColor) flMesh.instanceColor.needsUpdate = true;
    stMesh.frustumCulled = false;
    flMesh.frustumCulled = false;
    ctrMesh.frustumCulled = false;
    grassRoot.add(stMesh, flMesh, ctrMesh);

    // 4. Stylized rolling hillside deciduous & pine trees (树木) with gentle breeze sway!
    var trunkMat = new THREE.MeshStandardMaterial({ color: 0x7a4b26, roughness: 0.88, envMapIntensity: 0.14 });
    var leafMatA = new THREE.MeshStandardMaterial({ color: 0x43a835, roughness: 0.72, envMapIntensity: 0.14 });
    var leafMatB = new THREE.MeshStandardMaterial({ color: 0x64c442, roughness: 0.72, envMapIntensity: 0.14 });
    var pineMatA = new THREE.MeshStandardMaterial({ color: 0x2d7e3e, roughness: 0.80, envMapIntensity: 0.14 });
    var blossomPink = new THREE.MeshStandardMaterial({ color: 0xff9ec2, roughness: 0.65, envMapIntensity: 0.14 });
    allPbrMats.push(trunkMat, leafMatA, leafMatB, pineMatA, blossomPink);

    function addHillTree(tx, tz, sc, kind, phase) {
      var g = new THREE.Group();
      var ty = wheatTerrainHeight(tx, tz);
      g.position.set(tx, ty - 0.12, tz);
      var crown = new THREE.Group();
      if (kind === "pine") {
        var pt = new THREE.Mesh(new THREE.CylinderGeometry(0.24 * sc, 0.36 * sc, 1.8 * sc, 7), trunkMat);
        pt.position.y = 0.9 * sc;
        var c1 = new THREE.Mesh(new THREE.ConeGeometry(1.55 * sc, 2.5 * sc, 8), pineMatA);
        c1.position.y = 2.4 * sc;
        var c2 = new THREE.Mesh(new THREE.ConeGeometry(1.20 * sc, 2.1 * sc, 8), leafMatA);
        c2.position.y = 3.8 * sc;
        var c3 = new THREE.Mesh(new THREE.ConeGeometry(0.80 * sc, 1.6 * sc, 8), pineMatA);
        c3.position.y = 5.0 * sc;
        crown.add(c1, c2, c3);
        g.add(pt, crown);
      } else {
        var trk = new THREE.Mesh(new THREE.CylinderGeometry(0.26 * sc, 0.44 * sc, 2.4 * sc, 8), trunkMat);
        trk.position.y = 1.2 * sc;
        var lm = kind === "warm" ? leafMatB : leafMatA;
        var lm2 = kind === "warm" ? leafMatA : leafMatB;
        var b0 = new THREE.Mesh(new THREE.SphereGeometry(1.45 * sc, 10, 8), lm);
        b0.position.set(0, 3.25 * sc, 0);
        b0.scale.set(1.12, 0.88, 1.08);
        var b1 = new THREE.Mesh(new THREE.SphereGeometry(1.05 * sc, 9, 7), lm2);
        b1.position.set(-0.98 * sc, 2.85 * sc, 0.42 * sc);
        var b2 = new THREE.Mesh(new THREE.SphereGeometry(1.02 * sc, 9, 7), lm2);
        b2.position.set(0.95 * sc, 2.9 * sc, -0.35 * sc);
        var b3 = new THREE.Mesh(new THREE.SphereGeometry(0.85 * sc, 8, 6), lm);
        b3.position.set(0.2 * sc, 4.05 * sc, 0.25 * sc);
        crown.add(b0, b1, b2, b3);
        if (kind === "blossom") {
          for (var bp = 0; bp < 4; bp++) {
            var ba = bp * 1.57 + 0.4;
            var bl = new THREE.Mesh(new THREE.SphereGeometry(0.24 * sc, 6, 5), blossomPink);
            bl.position.set(Math.cos(ba) * 1.1 * sc, (2.9 + (bp % 2) * 0.85) * sc, Math.sin(ba) * 1.1 * sc);
            crown.add(bl);
          }
        }
        g.add(trk, crown);
      }
      grassRoot.add(g);
      hillTrees.push({ obj: crown, phase: phase });
    }

    // Curated scenic tree placements framing the windmill & leaving wide open pasture for cows & bunnies!
    var treeLayout = [
      // Near & mid south hills (leaving x in [-10, 14] & windmill sightline open!)
      [-24.5, 22.0, 1.12, "blossom"], [-19.2, 26.5, 1.25, "warm"], [-13.5, 34.0, 1.18, "round"],
      [-28.5, 35.0, 1.38, "pine"], [-22.0, 42.0, 1.42, "round"], [-15.0, 46.5, 1.30, "pine"],
      [-6.5, 44.0, 1.22, "blossom"], [2.5, 48.0, 1.35, "warm"], [22.0, 26.0, 1.16, "blossom"],
      [27.5, 22.5, 1.22, "round"], [25.5, 34.0, 1.32, "pine"], [19.8, 41.5, 1.28, "warm"],
      [30.0, 43.0, 1.40, "round"], [35.5, 34.0, 1.30, "pine"], [-35.0, 28.0, 1.35, "pine"],
      [-31.5, 48.0, 1.50, "pine"], [-2.0, 56.0, 1.55, "round"], [10.0, 59.0, 1.45, "pine"],
      [24.0, 56.0, 1.52, "warm"], [38.0, 48.0, 1.48, "pine"],
      // East rolling meadow ridge trees
      [43.5, -2.5, 1.25, "blossom"], [46.5, 5.5, 1.20, "warm"], [42.0, 14.5, 1.18, "round"],
      [52.0, 1.0, 1.35, "pine"], [54.0, 11.0, 1.38, "round"], [48.5, -11.0, 1.32, "pine"],
    ];
    for (var ti = 0; ti < treeLayout.length; ti++) {
      var tl = treeLayout[ti];
      addHillTree(tl[0], tl[1], tl[2], tl[3], ti * 0.7 + 0.3);
    }

    // 5. Rustic wooden split-rail fence along south plaza border overlooking the lush green pasture
    var fenceWoodMat = new THREE.MeshStandardMaterial({ color: 0x8d5b32, roughness: 0.85, envMapIntensity: 0.14 });
    allPbrMats.push(fenceWoodMat);

    var postGeo = new THREE.BoxGeometry(0.14, 0.92, 0.14);
    var railGeo = new THREE.BoxGeometry(2.65, 0.09, 0.07);
    for (var fx = -25.0; fx <= 23.8; fx += 2.6) {
      var post = new THREE.Mesh(postGeo, fenceWoodMat);
      post.position.set(fx, 0.44, 14.15);
      post.castShadow = true;
      post.receiveShadow = true;
      grassRoot.add(post);
      if (fx + 2.6 <= 23.9) {
        var rTop = new THREE.Mesh(railGeo, fenceWoodMat);
        rTop.position.set(fx + 1.3, 0.72, 14.15);
        var rBot = new THREE.Mesh(railGeo, fenceWoodMat);
        rBot.position.set(fx + 1.3, 0.36, 14.15);
        grassRoot.add(rTop, rBot);
      }
    }

    // 6. Smooth mossy meadow boulders & low flowering bushes nestled on the pasture slope
    var rockMat = new THREE.MeshStandardMaterial({ color: 0x9aa39c, roughness: 0.84, envMapIntensity: 0.14 });
    allPbrMats.push(rockMat);
    var rockCoords = [[-17.2, 20.8, 0.75], [15.8, 21.5, 0.82], [41.2, 7.2, 0.70]];
    for (var rk = 0; rk < rockCoords.length; rk++) {
      var rc = rockCoords[rk];
      var rMesh = new THREE.Mesh(new THREE.SphereGeometry(rc[2], 9, 7), rockMat);
      rMesh.scale.set(1.35, 0.58, 1.05);
      rMesh.position.set(rc[0], wheatTerrainHeight(rc[0], rc[1]) + rc[2] * 0.25, rc[1]);
      grassRoot.add(rMesh);
    }

    // 7. Classic spinning white-and-red-roofed farm windmill perched on the green hillside ridge!
    var wmGrp = new THREE.Group();
    var wmX = 11.5;
    var wmZ = 46.0;
    var wmY = wheatTerrainHeight(wmX, wmZ);
    wmGrp.position.set(wmX, wmY - 0.3, wmZ);
    wmGrp.rotation.y = -0.25;
    var wmWallMat = new THREE.MeshStandardMaterial({ color: 0xf7efe0, roughness: 0.80, envMapIntensity: 0.14 });
    var wmRoofMat = new THREE.MeshStandardMaterial({ color: 0xc94238, roughness: 0.65, envMapIntensity: 0.14 });
    var wmSailMat = new THREE.MeshStandardMaterial({ color: 0xfffaf0, roughness: 0.76, side: THREE.DoubleSide, envMapIntensity: 0.14 });
    allPbrMats.push(wmWallMat, wmRoofMat, wmSailMat);

    var tower = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 2.35, 8.2, 10), wmWallMat);
    tower.position.y = 4.1;
    var cap = new THREE.Mesh(new THREE.ConeGeometry(1.85, 2.6, 10), wmRoofMat);
    cap.position.y = 9.4;
    wmGrp.add(tower, cap);

    var hub = new THREE.Group();
    hub.position.set(0, 7.6, -1.65);
    var hubCap = new THREE.Mesh(new THREE.SphereGeometry(0.38, 10, 8), fenceWoodMat);
    hub.add(hubCap);
    for (var sIdx = 0; sIdx < 4; sIdx++) {
      var arm = new THREE.Group();
      arm.rotation.z = (sIdx * Math.PI) / 2;
      var spar = new THREE.Mesh(new THREE.BoxGeometry(0.16, 4.4, 0.12), fenceWoodMat);
      spar.position.y = 2.2;
      var sail = new THREE.Mesh(new THREE.PlaneGeometry(1.05, 3.4), wmSailMat);
      sail.position.set(0.42, 2.55, -0.05);
      arm.add(spar, sail);
      hub.add(arm);
    }
    wmGrp.add(hub);
    grassRoot.add(wmGrp);
    windmillBlades = hub;

    // 8. Build 360° bright white fluffy sky clouds (including south sky!) & cute cows + bunnies!
    buildSkyClouds();
    buildMeadowAnimals();
  }

  function buildSkyClouds() {
    if (skyCloudGroups.length > 0) return;
    var cr = seededRand(9921);
    var puffGeo = new THREE.SphereGeometry(1.0, 11, 8);
    // Bright fluffy white cumulus ring visible from EVERY angle (south meadow, east, west, north!)
    var specs = [
      // South sky right above the green hills & windmill (prominently visible over fence!)
      { x: -30, y: 15.5, z: 60, s: 2.2 },
      { x: -11, y: 18.0, z: 64, s: 2.6 },
      { x: 10, y: 16.5, z: 68, s: 2.3 },
      { x: 31, y: 15.0, z: 58, s: 2.1 },
      { x: -22, y: 23.0, z: 80, s: 2.9 },
      { x: 2, y: 24.5, z: 86, s: 3.1 },
      { x: 28, y: 21.5, z: 78, s: 2.7 },
      // East & West horizon clouds
      { x: 60, y: 19, z: 22, s: 2.6 },
      { x: 64, y: 22, z: -12, s: 2.7 },
      { x: -56, y: 20, z: 18, s: 2.6 },
      { x: -58, y: 22, z: -16, s: 2.8 },
      // Extra crisp high white north clouds complementing Plaza GLB clouds
      { x: -8, y: 24, z: -56, s: 2.9 },
      { x: 24, y: 22, z: -54, s: 2.6 },
    ];
    for (var i = 0; i < specs.length; i++) {
      var sp = specs[i];
      var cg = new THREE.Group();
      cg.position.set(sp.x, sp.y, sp.z);
      var cMat = new THREE.MeshBasicMaterial({
        color: 0xffffff,
        transparent: true,
        opacity: 0.94,
        fog: true,
      });
      skyCloudMats.push(cMat);
      var puffs = [
        [0, 0, 0, 1.8, 0.85, 1.1],
        [-1.5, -0.25, 0.15, 1.35, 0.72, 0.95],
        [1.55, -0.2, -0.1, 1.4, 0.74, 0.95],
        [-0.7, 0.55, -0.1, 1.15, 0.72, 0.85],
        [0.8, 0.5, 0.15, 1.05, 0.68, 0.82],
      ];
      for (var p = 0; p < puffs.length; p++) {
        var pf = puffs[p];
        var pm = new THREE.Mesh(puffGeo, cMat);
        pm.position.set(pf[0] * sp.s, pf[1] * sp.s, pf[2] * sp.s);
        pm.scale.set(pf[3] * sp.s, pf[4] * sp.s, pf[5] * sp.s);
        cg.add(pm);
      }
      scene.add(cg);
      skyCloudGroups.push({
        grp: cg,
        baseX: sp.x,
        baseY: sp.y,
        driftAmp: 3.5 + cr() * 4.0,
        speed: 0.08 + cr() * 0.07,
        phase: cr() * Math.PI * 2,
      });
    }
  }

  function buildMeadowAnimals() {
    if (meadowCows.length > 0 || meadowRabbits.length > 0) return;
    var ar = seededRand(4321);

    // --- Shared stylized animal materials ---
    var cowWhiteMat = new THREE.MeshStandardMaterial({ color: 0xfffdf8, roughness: 0.72, envMapIntensity: 0.14 });
    var cowSpotBlack = new THREE.MeshStandardMaterial({ color: 0x2a272a, roughness: 0.80, envMapIntensity: 0.14 });
    var cowSpotBrown = new THREE.MeshStandardMaterial({ color: 0x8b5632, roughness: 0.80, envMapIntensity: 0.14 });
    var pinkMuzzleMat = new THREE.MeshStandardMaterial({ color: 0xf7b2be, roughness: 0.68, envMapIntensity: 0.14 });
    var hornMat = new THREE.MeshStandardMaterial({ color: 0xe8d9b5, roughness: 0.62, envMapIntensity: 0.14 });
    var eyeDarkMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.25, envMapIntensity: 0.14 });
    allPbrMats.push(cowWhiteMat, cowSpotBlack, cowSpotBrown, pinkMuzzleMat, hornMat, eyeDarkMat);

    function createCow(spotMat, x, z, minX, maxX, minZ, maxZ, phase) {
      var root = new THREE.Group();
      // Smooth plump rounded dairy cow torso (matches Mole's World rounded toy-like charm!)
      var body = new THREE.Mesh(new THREE.SphereGeometry(0.62, 14, 10), cowWhiteMat);
      body.scale.set(0.92, 0.80, 1.48);
      body.position.y = 1.04;
      body.castShadow = true;
      root.add(body);

      // Smooth rounded dairy patches placed cleanly OUTSIDE the flanks (zero Z-fighting!)
      var sp1 = new THREE.Mesh(new THREE.SphereGeometry(0.32, 10, 8), spotMat);
      sp1.scale.set(0.32, 0.85, 1.15);
      sp1.position.set(0.49, 1.12, 0.18);
      var sp2 = new THREE.Mesh(new THREE.SphereGeometry(0.28, 10, 8), spotMat);
      sp2.scale.set(0.32, 0.78, 0.95);
      sp2.position.set(-0.48, 1.00, -0.34);
      var sp3 = new THREE.Mesh(new THREE.SphereGeometry(0.26, 9, 7), spotMat);
      sp3.scale.set(0.95, 0.34, 0.90);
      sp3.position.set(-0.14, 1.42, 0.30);
      root.add(sp1, sp2, sp3);

      // Pink udder underneath
      var udder = new THREE.Mesh(new THREE.SphereGeometry(0.24, 9, 7), pinkMuzzleMat);
      udder.position.set(0, 0.62, -0.32);
      root.add(udder);

      // Articulated neck + smooth rounded head pivot (bows gently down to graze!)
      var neckPivot = new THREE.Group();
      neckPivot.position.set(0, 1.24, 0.78);
      var neck = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.32, 0.42, 10), cowWhiteMat);
      neck.rotation.x = 0.65;
      neck.position.set(0, 0.04, 0.14);
      var head = new THREE.Mesh(new THREE.SphereGeometry(0.38, 12, 10), cowWhiteMat);
      head.scale.set(0.96, 0.86, 1.06);
      head.position.set(0, 0.16, 0.38);
      var headSpot = new THREE.Mesh(new THREE.SphereGeometry(0.22, 9, 7), spotMat);
      headSpot.scale.set(0.75, 0.75, 0.85);
      headSpot.position.set(0.20, 0.28, 0.36);
      var muzzle = new THREE.Mesh(new THREE.SphereGeometry(0.24, 10, 8), pinkMuzzleMat);
      muzzle.scale.set(1.16, 0.72, 0.78);
      muzzle.position.set(0, 0.03, 0.69);
      var nL = new THREE.Mesh(new THREE.SphereGeometry(0.032, 6, 5), cowSpotBlack);
      nL.position.set(-0.10, 0.05, 0.85);
      var nR = new THREE.Mesh(new THREE.SphereGeometry(0.032, 6, 5), cowSpotBlack);
      nR.position.set(0.10, 0.05, 0.85);
      var eyeL = new THREE.Mesh(new THREE.SphereGeometry(0.052, 8, 6), eyeDarkMat);
      eyeL.position.set(-0.20, 0.24, 0.68);
      var eyeR = new THREE.Mesh(new THREE.SphereGeometry(0.052, 8, 6), eyeDarkMat);
      eyeR.position.set(0.20, 0.24, 0.68);
      var earL = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 6), spotMat);
      earL.scale.set(1.35, 0.45, 0.72);
      earL.position.set(-0.42, 0.26, 0.26);
      earL.rotation.z = 0.28;
      var earR = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 6), spotMat);
      earR.scale.set(1.35, 0.45, 0.72);
      earR.position.set(0.42, 0.26, 0.26);
      earR.rotation.z = -0.28;
      var hornL = new THREE.Mesh(new THREE.ConeGeometry(0.055, 0.22, 7), hornMat);
      hornL.position.set(-0.22, 0.48, 0.26);
      hornL.rotation.z = 0.34;
      var hornR = new THREE.Mesh(new THREE.ConeGeometry(0.055, 0.22, 7), hornMat);
      hornR.position.set(0.22, 0.48, 0.26);
      hornR.rotation.z = -0.34;
      neckPivot.add(neck, head, headSpot, muzzle, nL, nR, eyeL, eyeR, earL, earR, hornL, hornR);
      root.add(neckPivot);

      // Wagging tail
      var tailPivot = new THREE.Group();
      tailPivot.position.set(0, 1.24, -0.84);
      var tailRod = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.044, 0.56, 6), cowWhiteMat);
      tailRod.position.set(0, -0.26, -0.05);
      tailRod.rotation.x = 0.22;
      var tailTuft = new THREE.Mesh(new THREE.SphereGeometry(0.10, 7, 6), spotMat);
      tailTuft.position.set(0, -0.56, -0.10);
      tailPivot.add(tailRod, tailTuft);
      root.add(tailPivot);

      // 4 sturdy rounded legs with hoof tips
      var legs = [];
      var legCoords = [[-0.29, 0.48], [0.29, 0.48], [-0.29, -0.48], [0.29, -0.48]];
      for (var l = 0; l < 4; l++) {
        var lp = new THREE.Group();
        lp.position.set(legCoords[l][0], 0.68, legCoords[l][1]);
        var lMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.125, 0.11, 0.56, 9), cowWhiteMat);
        lMesh.position.y = -0.26;
        var hoof = new THREE.Mesh(new THREE.CylinderGeometry(0.118, 0.126, 0.14, 9), cowSpotBlack);
        hoof.position.y = -0.58;
        lp.add(lMesh, hoof);
        root.add(lp);
        legs.push(lp);
      }

      root.scale.set(1.06, 1.06, 1.06);
      root.position.set(x, wheatTerrainHeight(x, z), z);
      var yaw = ar() * Math.PI * 2;
      root.rotation.y = yaw;
      grassRoot.add(root);

      meadowCows.push({
        root: root,
        neck: neckPivot,
        tail: tailPivot,
        legs: legs,
        x: x,
        z: z,
        yaw: yaw,
        minX: minX,
        maxX: maxX,
        minZ: minZ,
        maxZ: maxZ,
        mode: phase % 2 === 0 ? "graze" : "walk",
        timer: 2.0 + ar() * 4.5,
        tx: x + (ar() - 0.5) * 8.0,
        tz: z + (ar() - 0.5) * 6.0,
        walkPhase: phase,
        headAngle: 0,
      });
    }

    // 4 Dairy cows prominently wandering & grazing in the green hills right behind the fence + 1 east meadow!
    createCow(cowSpotBlack, -6.5, 22.8, -14.0, 2.0, 18.0, 31.0, 0.2);
    createCow(cowSpotBrown, 5.2, 24.5, -2.0, 16.0, 18.5, 33.0, 1.5);
    createCow(cowSpotBlack, -13.5, 29.0, -21.0, -4.0, 23.0, 36.0, 2.8);
    createCow(cowSpotBrown, 13.0, 30.5, 4.0, 22.0, 24.0, 38.0, 4.1);
    createCow(cowSpotBlack, 40.5, 2.5, 36.0, 46.0, -5.0, 11.0, 5.4);

    // --- 7 Cute Hopping Meadow Rabbits (到处跑的小兔!) ---
    var bunnyPal = [
      { body: 0xfffaf4, earIn: 0xf9b4c4 },
      { body: 0xf5e3c6, earIn: 0xf2a8b8 },
      { body: 0xd0a27a, earIn: 0xebb0b8 },
      { body: 0xdadce2, earIn: 0xf5b2c2 },
    ];
    var bunnyMats = bunnyPal.map(function (bp) {
      var bm = new THREE.MeshStandardMaterial({ color: bp.body, roughness: 0.80, envMapIntensity: 0.14 });
      var em = new THREE.MeshStandardMaterial({ color: bp.earIn, roughness: 0.72, envMapIntensity: 0.14 });
      allPbrMats.push(bm, em);
      return { bm: bm, em: em };
    });

    function createBunny(palIdx, x, z, minX, maxX, minZ, maxZ, phase) {
      var mats = bunnyMats[palIdx % bunnyMats.length];
      var root = new THREE.Group();
      var model = new THREE.Group();
      root.add(model);

      var body = new THREE.Mesh(new THREE.SphereGeometry(0.28, 10, 8), mats.bm);
      body.scale.set(0.95, 0.88, 1.24);
      body.position.set(0, 0.25, 0);
      body.castShadow = true;
      var head = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), mats.bm);
      head.position.set(0, 0.44, 0.24);
      var nose = new THREE.Mesh(new THREE.SphereGeometry(0.036, 6, 5), pinkMuzzleMat);
      nose.position.set(0, 0.41, 0.45);
      var eL = new THREE.Mesh(new THREE.SphereGeometry(0.034, 6, 5), eyeDarkMat);
      eL.position.set(-0.09, 0.47, 0.41);
      var eR = new THREE.Mesh(new THREE.SphereGeometry(0.034, 6, 5), eyeDarkMat);
      eR.position.set(0.09, 0.47, 0.41);
      var tail = new THREE.Mesh(new THREE.SphereGeometry(0.11, 7, 6), cowWhiteMat);
      tail.position.set(0, 0.24, -0.34);

      var ears = [];
      for (var ei = -1; ei <= 1; ei += 2) {
        var ep = new THREE.Group();
        ep.position.set(ei * 0.095, 0.58, 0.20);
        ep.rotation.z = ei * -0.18;
        ep.rotation.x = -0.15;
        var ear = new THREE.Mesh(new THREE.SphereGeometry(0.075, 7, 6), mats.bm);
        ear.scale.set(0.75, 2.35, 0.42);
        ear.position.y = 0.16;
        var inner = new THREE.Mesh(new THREE.SphereGeometry(0.048, 6, 5), mats.em);
        inner.scale.set(0.62, 1.9, 0.25);
        inner.position.set(0, 0.16, 0.028);
        ep.add(ear, inner);
        model.add(ep);
        ears.push(ep);
      }
      model.add(body, head, nose, eL, eR, tail);
      root.scale.set(1.18, 1.18, 1.18);
      root.position.set(x, wheatTerrainHeight(x, z), z);
      grassRoot.add(root);

      meadowRabbits.push({
        root: root,
        model: model,
        ears: ears,
        x: x,
        z: z,
        yaw: ar() * Math.PI * 2,
        minX: minX,
        maxX: maxX,
        minZ: minZ,
        maxZ: maxZ,
        mode: "hop",
        timer: 1.5 + ar() * 2.5,
        tx: x + (ar() - 0.5) * 9.0,
        tz: z + (ar() - 0.5) * 7.0,
        hopPhase: phase,
        speed: 2.3 + ar() * 1.1,
      });
    }

    var rabbitStarts = [
      [0, -9.5, 19.2, -18, 2, 16.5, 29],
      [1, -2.0, 20.6, -12, 12, 16.5, 31],
      [2, 3.8, 19.8, -6, 18, 16.5, 30],
      [3, 9.6, 21.8, 0, 22, 17, 32],
      [0, -14.2, 24.5, -22, -4, 18, 34],
      [1, 15.5, 25.0, 6, 26, 18, 35],
      [2, 36.2, 3.5, 32.5, 42.5, -6, 11],
    ];
    for (var ri = 0; ri < rabbitStarts.length; ri++) {
      var rs = rabbitStarts[ri];
      createBunny(rs[0], rs[1], rs[2], rs[3], rs[4], rs[5], rs[6], ri * 1.1);
    }
  }

  // --- Wind-Swaying Tree Leaves & Drifting Leaf Petals ---
  var treeLeafUniforms = {
    uTime: { value: 0 },
    uWind: { value: 1.0 },
    uBrightness: { value: 1.0 },
  };
  var treeCanopies = [];
  var driftingLeaves = [];
  var treeLeavesBuilt = false;

  function buildTreeLeaves(envGrp) {
    if (treeLeavesBuilt || !envGrp) return;
    treeLeavesBuilt = true;
    treeCanopies = [];
    driftingLeaves = [];

    var lr = seededRand(5512);
    var leafAnchors = [];
    var cBox = new THREE.Box3();
    var cCenter = new THREE.Vector3();
    var cSize = new THREE.Vector3();

    // Explicit outdoor tree & pine canopy anchors matching widened plaza layout (never inside buildings or merged static_* bbox!)
    var canopyDefs = [
      // Foreground & framing cartoon trees (clear of Police Station west wall x=-24.8 & window z=-11.5!)
      { x: -28.6, y: 4.3, z: 2.2, rx: 2.2, ry: 1.7, rz: 2.2, warm: 0, count: 75 },
      { x: -27.0, y: 3.9, z: 8.6, rx: 2.0, ry: 1.6, rz: 2.0, warm: 1, count: 65 },
      { x: 30.2, y: 3.7, z: 10.6, rx: 1.8, ry: 1.5, rz: 1.8, warm: 0, count: 55 },
      { x: -30.8, y: 4.6, z: -15.6, rx: 1.9, ry: 1.6, rz: 1.9, warm: 1, count: 55 },
      { x: 32.0, y: 4.1, z: -2.8, rx: 1.9, ry: 1.6, rz: 1.9, warm: 0, count: 60 },
      { x: 32.8, y: 3.9, z: 5.8, rx: 1.8, ry: 1.5, rz: 1.8, warm: 1, count: 55 },
      // Background forest pines
      { x: -28.0, y: 4.2, z: -23.5, rx: 1.4, ry: 2.2, rz: 1.4, warm: 2, count: 28 },
      { x: -21.5, y: 4.2, z: -24.2, rx: 1.4, ry: 2.1, rz: 1.4, warm: 2, count: 28 },
      { x: -14.8, y: 4.2, z: -24.8, rx: 1.3, ry: 2.0, rz: 1.3, warm: 2, count: 26 },
      { x: -7.5, y: 4.4, z: -24.6, rx: 1.4, ry: 2.1, rz: 1.4, warm: 2, count: 28 },
      { x: -0.5, y: 4.3, z: -24.2, rx: 1.3, ry: 2.0, rz: 1.3, warm: 2, count: 26 },
      { x: 6.5, y: 4.3, z: -24.0, rx: 1.4, ry: 2.2, rz: 1.4, warm: 2, count: 28 },
      { x: 13.5, y: 4.1, z: -24.8, rx: 1.3, ry: 2.0, rz: 1.3, warm: 2, count: 26 },
      { x: 20.8, y: 4.2, z: -24.5, rx: 1.4, ry: 2.1, rz: 1.4, warm: 2, count: 28 },
      { x: 33.5, y: 4.2, z: -16.5, rx: 1.5, ry: 2.2, rz: 1.5, warm: 2, count: 28 },
      { x: 35.8, y: 3.9, z: -7.5, rx: 1.4, ry: 2.1, rz: 1.4, warm: 2, count: 28 },
    ];
    for (var ci = 0; ci < canopyDefs.length; ci++) {
      var cd = canopyDefs[ci];
      for (var k = 0; k < cd.count; k++) {
        var theta = lr() * Math.PI * 2;
        var phi = (lr() - 0.35) * Math.PI * 0.78;
        var rad = 0.85 + lr() * 0.28;
        leafAnchors.push({
          x: cd.x + Math.cos(theta) * Math.cos(phi) * cd.rx * rad,
          y: cd.y + Math.sin(phi) * cd.ry * rad,
          z: cd.z + Math.sin(theta) * Math.cos(phi) * cd.rz * rad,
          rotX: (lr() - 0.5) * 1.1,
          rotY: lr() * Math.PI * 2,
          rotZ: (lr() - 0.5) * 1.1,
          scale: 0.75 + lr() * 0.65,
          warm: cd.warm,
        });
      }
    }

    if (leafAnchors.length > 0) {
      // Crisp organic diamond-oval leaf blade geometry
      var lPos = new Float32Array([
        0, 0, 0,  -0.13, 0.14, 0.03,  0.13, 0.14, -0.03,
        -0.13, 0.14, 0.03,  0, 0.34, 0.05,  0.13, 0.14, -0.03,
      ]);
      var lUv = new Float32Array([0.5, 0, 0, 0.45, 1, 0.45, 0, 0.45, 0.5, 1, 1, 0.45]);
      var lGeo = new THREE.BufferGeometry();
      lGeo.setAttribute("position", new THREE.BufferAttribute(lPos, 3));
      lGeo.setAttribute("uv", new THREE.BufferAttribute(lUv, 2));
      lGeo.computeVertexNormals();

      var lMat = new THREE.ShaderMaterial({
        uniforms: treeLeafUniforms,
        side: THREE.DoubleSide,
        vertexShader:
          "uniform float uTime; uniform float uWind;" +
          "varying vec3 vColor; varying float vTip;" +
          "void main(){" +
          "  vTip = uv.y;" +
          "  vColor = instanceColor;" +
          "  vec4 wb = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);" +
          "  float ph = wb.x * 0.7 + wb.z * 0.5 + wb.y * 0.9;" +
          "  float flutter = sin(uTime * 3.8 * uWind + ph * 2.1) * 0.13 * vTip;" +
          "  float branchSway = sin(uTime * 1.65 * uWind - wb.x * 0.12 - wb.z * 0.14) * 0.18 * uWind;" +
          "  vec4 wp = instanceMatrix * vec4(position, 1.0);" +
          "  wp.x += branchSway + flutter;" +
          "  wp.y += cos(uTime * 3.1 * uWind + ph) * 0.06 * vTip;" +
          "  wp.z += branchSway * 0.55 - flutter * 0.6;" +
          "  gl_Position = projectionMatrix * viewMatrix * wp;" +
          "}",
        fragmentShader:
          "uniform float uBrightness; varying vec3 vColor; varying float vTip;" +
          "void main(){" +
          "  vec3 col = vColor * (0.82 + vTip * 0.34) * uBrightness;" +
          "  gl_FragColor = vec4(col, 1.0);" +
          "}",
      });

      var leafMesh = new THREE.InstancedMesh(lGeo, lMat, leafAnchors.length);
      var lDummy = new THREE.Object3D();
      var lCol = new THREE.Color();
      var brightPal = [0x46a636, 0x62c444, 0x82da50, 0x3b8f2d];
      var warmPal = [0x6ab838, 0x9ed446, 0xd4cc48, 0x56a432];
      var pinePal = [0x266c38, 0x348244, 0x459852];
      for (var li = 0; li < leafAnchors.length; li++) {
        var la = leafAnchors[li];
        lDummy.position.set(la.x, la.y, la.z);
        lDummy.rotation.set(la.rotX, la.rotY, la.rotZ);
        lDummy.scale.set(la.scale, la.scale, la.scale);
        lDummy.updateMatrix();
        leafMesh.setMatrixAt(li, lDummy.matrix);
        var pal = la.warm === 1 ? warmPal : la.warm === 2 ? pinePal : brightPal;
        lCol.setHex(pal[li % pal.length]);
        leafMesh.setColorAt(li, lCol);
      }
      leafMesh.instanceMatrix.needsUpdate = true;
      if (leafMesh.instanceColor) leafMesh.instanceColor.needsUpdate = true;
      leafMesh.frustumCulled = false;
      grassRoot.add(leafMesh);

      // 24 gently drifting falling leaves & sunlit petals riding the breeze!
      var driftGeo = new THREE.PlaneGeometry(0.16, 0.10);
      var driftCols = [0x78d44a, 0xa8e058, 0xffe066, 0xffa8cc];
      for (var di = 0; di < 24; di++) {
        var dMat = new THREE.MeshBasicMaterial({
          color: driftCols[di % driftCols.length],
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.85,
        });
        var dMesh = new THREE.Mesh(driftGeo, dMat);
        var anchor = leafAnchors[(di * 17) % leafAnchors.length];
        dMesh.position.set(anchor.x, anchor.y, anchor.z);
        grassRoot.add(dMesh);
        driftingLeaves.push({
          mesh: dMesh,
          sx: anchor.x,
          sy: anchor.y,
          sz: anchor.z,
          phase: lr() * Math.PI * 2,
          fallSpeed: 0.35 + lr() * 0.35,
        });
      }
    }
  }

  // Animated GLSL Water Shaders (River & Wishing Pool)
  var waterUniforms = {
    uTime: { value: 0 },
    uRain: { value: 0 },
    uSunColor: { value: new THREE.Color(0xfff5dc) },
    uSkyTint: { value: new THREE.Color(0x4fc8f5) },
    uDeepTint: { value: new THREE.Color(0x1b7eb8) },
  };

  function createRiverShaderMat() {
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      uniforms: waterUniforms,
      vertexShader:
        "uniform float uTime; varying vec3 vWorldPos; varying vec2 vUv;" +
        "void main(){" +
        "  vUv = uv;" +
        "  vec4 wp = modelMatrix * vec4(position, 1.0);" +
        "  wp.y += sin(wp.z * 1.4 - uTime * 2.6 + wp.x * 0.8) * 0.025;" +
        "  vWorldPos = wp.xyz;" +
        "  gl_Position = projectionMatrix * viewMatrix * wp;" +
        "}",
      fragmentShader:
        "uniform float uTime; uniform float uRain; uniform vec3 uSunColor; uniform vec3 uSkyTint; uniform vec3 uDeepTint;" +
        "varying vec3 vWorldPos; varying vec2 vUv;" +
        "void main(){" +
        "  float flow = vWorldPos.z * 0.65 - uTime * 1.45;" +
        "  float w1 = sin(flow * 3.2 + sin(vWorldPos.x * 1.9 + uTime * 0.8));" +
        "  float w2 = sin(flow * 5.8 - vWorldPos.x * 2.8 + uTime * 1.1);" +
        "  float wave = (w1 * 0.55 + w2 * 0.45) * 0.5 + 0.5;" +
        "  vec3 col = mix(uDeepTint, uSkyTint, 0.35 + wave * 0.45);" +
        "  float shore = smoothstep(1.9, 2.75, abs(vWorldPos.x - 27.1));" +
        "  float foam = smoothstep(0.76, 0.96, wave) * 0.38 + shore * (0.35 + 0.25 * sin(flow * 4.5));" +
        "  col = mix(col, vec3(0.94, 0.99, 1.0), clamp(foam, 0.0, 0.72));" +
        "  float glint = pow(smoothstep(0.65, 1.0, wave), 4.0) * 0.55;" +
        "  col += uSunColor * glint * (1.0 - uRain * 0.55);" +
        "  if(uRain > 0.01){" +
        "    vec2 cell = fract(vWorldPos.xz * 0.75) - 0.5;" +
        "    float rT = fract(uTime * 1.7 + sin(dot(floor(vWorldPos.xz * 0.75), vec2(12.3, 45.6))) * 4.0);" +
        "    float ring = smoothstep(0.05, 0.0, abs(length(cell) - rT * 0.42)) * (1.0 - rT);" +
        "    col += vec3(0.85, 0.95, 1.0) * ring * uRain * 0.55;" +
        "  }" +
        "  gl_FragColor = vec4(col, 0.84);" +
        "}",
    });
  }

  function createPoolShaderMat() {
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      uniforms: waterUniforms,
      vertexShader:
        "uniform float uTime; varying vec3 vWorldPos;" +
        "void main(){" +
        "  vec4 wp = modelMatrix * vec4(position, 1.0);" +
        "  float d = length(wp.xz - vec2(-10.1, 8.2));" +
        "  wp.y += sin(d * 3.8 - uTime * 3.2) * 0.014;" +
        "  vWorldPos = wp.xyz;" +
        "  gl_Position = projectionMatrix * viewMatrix * wp;" +
        "}",
      fragmentShader:
        "uniform float uTime; uniform float uRain; uniform vec3 uSunColor; uniform vec3 uSkyTint; uniform vec3 uDeepTint;" +
        "varying vec3 vWorldPos;" +
        "void main(){" +
        "  float d = length(vWorldPos.xz - vec2(-10.1, 8.2));" +
        "  float rip = sin(d * 4.8 - uTime * 3.4) * 0.5 + 0.5;" +
        "  float caust = sin(vWorldPos.x * 3.2 + uTime * 1.5) * cos(vWorldPos.z * 3.0 - uTime * 1.2) * 0.5 + 0.5;" +
        "  vec3 col = mix(uDeepTint, uSkyTint * 1.08, 0.45 + rip * 0.25 + caust * 0.2);" +
        "  col += uSunColor * pow(rip * caust, 3.0) * 0.48 * (1.0 - uRain * 0.5);" +
        "  if(uRain > 0.01){" +
        "    vec2 cell = fract(vWorldPos.xz * 0.9) - 0.5;" +
        "    float rT = fract(uTime * 1.9 + sin(dot(floor(vWorldPos.xz * 0.9), vec2(21.7, 63.1))) * 5.0);" +
        "    float ring = smoothstep(0.05, 0.0, abs(length(cell) - rT * 0.4)) * (1.0 - rT);" +
        "    col += vec3(0.88, 0.96, 1.0) * ring * uRain * 0.55;" +
        "  }" +
        "  gl_FragColor = vec4(col, 0.86);" +
        "}",
    });
  }

  // Characters & Companions
  var charTemplates = {};
  var playerRoot = null;
  var playerParts = {};
  var activeOutfitId = "outfit_overalls";

  var lamuRoot = null;
  var lamuParts = { model: null, leafL: null, leafR: null, leafLBaseZ: 0, leafRBaseZ: 0 };
  var lamuState = {
    x: -0.65,
    y: 0,
    z: 3.35,
    vx: 0,
    vz: 0,
    yaw: 0,
    hopPhase: 0,
    squash: 1.0,
    scaleXZ: 1.0,
    scaleY: 1.0,
    leafAng: 0,
    leafVel: 0,
    prevHopH: 0,
  };

  // Runtime seamless world state
  var plazaLoaded = false;
  var plazaGroup = null;
  var activeZone = "plaza";
  var timeOfDay = "day";
  var weather = "sunny";
  var rainFactor = 0.0;
  var envState = {
    skyTop: new THREE.Color(TOD_PRESETS.day.skyTop),
    skyBot: new THREE.Color(TOD_PRESETS.day.skyBot),
    bg: new THREE.Color(TOD_PRESETS.day.bg),
    fog: new THREE.Color(TOD_PRESETS.day.fog),
    fogDensity: TOD_PRESETS.day.fogDensity,
    sunPos: new THREE.Vector3(16, 28, 18),
    sunColor: new THREE.Color(TOD_PRESETS.day.sunColor),
    sunInt: TOD_PRESETS.day.sunInt,
    hemiSky: new THREE.Color(TOD_PRESETS.day.hemiSky),
    hemiGround: new THREE.Color(TOD_PRESETS.day.hemiGround),
    hemiInt: TOD_PRESETS.day.hemiInt,
    rimColor: new THREE.Color(TOD_PRESETS.day.rimColor),
    rimInt: TOD_PRESETS.day.rimInt,
    envInt: TOD_PRESETS.day.envInt,
    lastAppliedEnvInt: -1,
    exposure: TOD_PRESETS.day.exposure,
    lampGlow: TOD_PRESETS.day.lampGlow,
    indoorInt: TOD_PRESETS.day.indoorInt,
    starAlpha: 0.0,
    moonAlpha: 0.0,
    fireflyAlpha: 0.0,
    sunbeamScale: 1.0,
    grassBase: new THREE.Color(TOD_PRESETS.day.grassBase),
    grassTip: new THREE.Color(TOD_PRESETS.day.grassTip),
    wheatBase: new THREE.Color(TOD_PRESETS.day.wheatBase),
    wheatTip: new THREE.Color(TOD_PRESETS.day.wheatTip),
  };

  var activeNpcs = [];
  var doorStates = [];
  var zoneDoorOpenSoundState = {};
  var cutawayNodes = {};
  var lampBulbs = []; // { id, mesh, mat, manualOverride }
  var allPbrMats = [];
  var wetMaterials = [];
  var stainedGlassMats = [];
  var propNodes = {}; // propId -> { id, node, meshes, basePos, baseRot, baseScale, pulseTimer, kind }
  var interactiveMeshes = [];
  var raycaster = new THREE.Raycaster();
  var pointerNdc = new THREE.Vector2();

  var animNodes = {
    bell: null,
    bellImpulse: 0,
    bottles: [],
    clouds: [],
    portalRings: [],
    clueMesh: null,
    fountainJet: null,
    fountainJetBaseScale: null,
    fountainSurge: 0,
    ripples: [],
    sunbeams: [],
  };
  var particles = [];
  var tossedBottle = null;
  var mistTimer = 0;

  var playerState = {
    x: 0,
    y: 0,
    z: 4.5,
    vx: 0,
    vz: 0,
    vy: 0,
    yaw: 0,
    speedRatio: 0,
    onGround: true,
    wasOnGround: true,
    moving: false,
    walkPhase: 0,
    waveTimer: 0,
    squashX: 1.0,
    squashY: 1.0,
    squashZ: 1.0,
    runLean: 0.0,
    waddleRoll: 0.0,
    idleLookTimer: 2.0,
    idleTargetYaw: 0.0,
    idleTargetRoll: 0.0,
    idleLookYaw: 0.0,
    idleLookRoll: 0.0,
  };

  function configureMaterials(root, isPlaza) {
    root.traverse(function (obj) {
      if (!obj.isMesh) return;
      var onm = obj.name || "";
      var skipShadow = /^(anim_cloud|anim_ripple|anim_bottle|Cloud|Mountain|Hill|Grass)/i.test(onm);
      obj.castShadow = !skipShadow;
      obj.receiveShadow = !skipShadow;
      var mat = obj.material;
      if (!mat) return;
      var mats = Array.isArray(mat) ? mat : [mat];
      for (var i = 0; i < mats.length; i++) {
        var mt = mats[i];
        if (mt.map) {
          mt.map.colorSpace = THREE.SRGBColorSpace;
          mt.map.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
        }
        if (mt.isMeshStandardMaterial || mt.isMeshPhysicalMaterial) {
          mt.envMapIntensity = TOD_PRESETS.day.envInt;
          if (allPbrMats.indexOf(mt) < 0) allPbrMats.push(mt);
        }
        if (mt.name === "GrassBright" && mt.color) {
          mt.color.setHex(0x286a1c);
          mt.roughness = 0.96;
          mt.envMapIntensity = 0.04;
        }
        if (mt.name === "HillOlive" && mt.color) {
          mt.color.setHex(0x246019);
          mt.roughness = 0.96;
          mt.envMapIntensity = 0.04;
        }
        // Clear see-through glass windows (look in & look out!)
        if (mt.name === "GlassWindowClear") {
          mt.transparent = true;
          mt.opacity = 0.24;
          mt.depthWrite = false;
          mt.roughness = 0.08;
          mt.metalness = 0.08;
          mt.side = THREE.DoubleSide;
          obj.castShadow = false;
          obj.receiveShadow = false;
        }
        // Translucent Cathedral Stained Glass
        if (
          mt.name === "StainedGlassTranslucent" ||
          mt.name === "StainedGlassCenterTranslucent" ||
          mt.name === "TowerLancetTranslucent"
        ) {
          mt.transparent = true;
          mt.opacity = mt.name === "TowerLancetTranslucent" ? 0.52 : 0.64;
          mt.depthWrite = false;
          mt.side = THREE.DoubleSide;
          obj.castShadow = false;
          if (stainedGlassMats.indexOf(mt) < 0) stainedGlassMats.push(mt);
        }
        if (mt.name === "SunbeamGlow" || (mt.name && mt.name.indexOf("Sunbeam") === 0)) {
          mt.transparent = true;
          mt.depthWrite = false;
          mt.blending = THREE.AdditiveBlending;
          mt.side = THREE.DoubleSide;
          mt.opacity = 0.22;
          obj.castShadow = false;
          obj.receiveShadow = false;
        }
        if (obj.name && (obj.name.indexOf("anim_ripple_") === 0 || obj.name === "anim_fountain_jet")) {
          obj.castShadow = false;
          if (obj.name.indexOf("anim_ripple_") === 0) {
            mt.transparent = true;
            mt.depthWrite = false;
          }
        }
        if (mt.name === "SignPoliceCrest" || mt.name === "SignPolEmb" || mt.name === "MatNEW") {
          mt.transparent = true;
          mt.alphaTest = 0.25;
        }
        if (mt.name && (mt.name.indexOf("Sign") === 0 || mt.name.indexOf("Plate") === 0 || mt.name.indexOf("Stained") === 0)) {
          mt.side = THREE.DoubleSide;
        }
        if (
          mt.name === "PlazaCobble" ||
          mt.name === "TerraceCobble" ||
          mt.name === "PlazaMedallion" ||
          (mt.name && mt.name.indexOf("Floor") >= 0) ||
          mt.name === "ChurchTile" ||
          mt.name === "ChurchCarpet"
        ) {
          obj.castShadow = false;
          if (
            isPlaza &&
            (mt.name === "PlazaCobble" || mt.name === "TerraceCobble" || mt.name === "PlazaMedallion") &&
            wetMaterials.indexOf(mt) < 0
          ) {
            if (mt.color && (mt.name === "PlazaCobble" || mt.name === "TerraceCobble")) {
              mt.color.multiplyScalar(0.88);
            }
            mt.userData = mt.userData || {};
            mt.userData.dryRoughness = typeof mt.roughness === "number" ? mt.roughness : 0.82;
            wetMaterials.push(mt);
          }
        }
      }
    });
  }

  function applyOutfit(outfitId) {
    activeOutfitId = outfitId;
    if (!playerRoot) return;
    for (var i = 0; i < OUTFIT_IDS.length; i++) {
      var node = playerRoot.getObjectByName(OUTFIT_IDS[i]);
      if (node) node.visible = OUTFIT_IDS[i] === outfitId;
    }
  }

  function getLamuFollowTarget() {
    var sinY = Math.sin(playerState.yaw);
    var cosY = Math.cos(playerState.yaw);
    var tx = playerState.x - sinY * 1.15 - cosY * 0.65;
    var tz = playerState.z - cosY * 1.15 + sinY * 0.65;
    var b = SCENE_LAYOUT.plaza.bounds;
    tx = Math.max(b.minX + 0.45, Math.min(b.maxX - 0.45, tx));
    tz = Math.max(b.minZ + 0.45, Math.min(b.maxZ - 0.45, tz));
    return { x: tx, z: tz };
  }

  function resetLamuToPlayer() {
    var tgt = getLamuFollowTarget();
    var gy = getGroundHeight("plaza", tgt.x, tgt.z);
    lamuState.x = tgt.x;
    lamuState.y = gy;
    lamuState.z = tgt.z;
    lamuState.vx = 0;
    lamuState.vz = 0;
    lamuState.yaw = playerState.yaw;
    lamuState.hopPhase = 0;
    lamuState.squash = 1.0;
    lamuState.scaleXZ = 1.0;
    lamuState.scaleY = 1.0;
    lamuState.leafAng = 0;
    lamuState.leafVel = 0;
    lamuState.prevHopH = 0;
    if (lamuRoot) {
      lamuRoot.position.set(lamuState.x, lamuState.y, lamuState.z);
      lamuRoot.rotation.set(0, lamuState.yaw, 0);
      lamuRoot.scale.set(1, 1, 1);
    }
  }

  function initCharacters() {
    return loadModelGltf("characters").then(function (gltf) {
      var root = gltf.scene;
      configureMaterials(root, false);
      var names = ["player_mole", "npc_claw", "npc_aier", "npc_amy", "npc_tutu", "npc_jessie"];
      for (var i = 0; i < names.length; i++) {
        var nm = names[i];
        var found = root.getObjectByName(nm);
        if (found) charTemplates[nm] = found;
      }

      var lamuTpl = null;
      for (var ci = 0; ci < root.children.length; ci++) {
        if (root.children[ci].name === "lamu_pet") {
          lamuTpl = root.children[ci];
          break;
        }
      }
      if (!lamuTpl) lamuTpl = root.getObjectByName("lamu_pet");

      if (charTemplates.player_mole) {
        playerRoot = charTemplates.player_mole.clone(true);
        var embeddedLamu = playerRoot.getObjectByName("lamu_pet");
        if (embeddedLamu && embeddedLamu.parent) embeddedLamu.parent.remove(embeddedLamu);
        playerRoot.scale.set(0.88, 0.88, 0.88);
        playerRoot.rotation.order = "YXZ";
        playerRoot.position.set(playerState.x, playerState.y, playerState.z);
        var headNode = playerRoot.getObjectByName("head_group");
        playerParts = {
          head: headNode,
          headBaseY: headNode ? headNode.position.y : 1.24,
          armL: playerRoot.getObjectByName("limb_arm_L"),
          armR: playerRoot.getObjectByName("limb_arm_R"),
          legL: playerRoot.getObjectByName("limb_leg_L"),
          legR: playerRoot.getObjectByName("limb_leg_R"),
        };
        applyOutfit(activeOutfitId);
        scene.add(playerRoot);
      }

      if (lamuTpl) {
        var lamuModel = lamuTpl.clone(true);
        lamuModel.position.set(0, 0, 0);
        lamuModel.rotation.set(0, 0, 0);
        lamuModel.scale.set(0.88, 0.88, 0.88);
        lamuModel.updateMatrixWorld(true);
        var lamuBox = new THREE.Box3().setFromObject(lamuModel);
        if (isFinite(lamuBox.min.y) && lamuBox.min.y < -0.02) {
          lamuModel.position.y = -lamuBox.min.y;
        }

        lamuRoot = new THREE.Group();
        lamuRoot.name = "lamu_pet";
        lamuRoot.rotation.order = "YXZ";
        lamuRoot.add(lamuModel);

        var leafL = lamuModel.getObjectByName("lamu_leaf_L") || lamuModel.getObjectByName("lamu_pet_leaf_L");
        var leafR = lamuModel.getObjectByName("lamu_leaf_R") || lamuModel.getObjectByName("lamu_pet_leaf_R");
        lamuParts = {
          model: lamuModel,
          leafL: leafL,
          leafR: leafR,
          leafLBaseZ: leafL ? leafL.rotation.z : 0,
          leafRBaseZ: leafR ? leafR.rotation.z : 0,
        };
        scene.add(lamuRoot);
        resetLamuToPlayer();
      }
    });
  }

  function createPortalRing(x, y, z, colorHex, radius) {
    var grp = new THREE.Group();
    grp.position.set(x, y + 0.06, z);
    var ringGeo = new THREE.RingGeometry(radius * 0.42, radius * 0.54, 32);
    ringGeo.rotateX(-Math.PI / 2);
    var ringMat = new THREE.MeshBasicMaterial({
      color: colorHex || 0xffe066,
      transparent: true,
      opacity: 0.72,
      side: THREE.DoubleSide,
    });
    grp.add(new THREE.Mesh(ringGeo, ringMat));
    var innerGeo = new THREE.CircleGeometry(radius * 0.42, 24);
    innerGeo.rotateX(-Math.PI / 2);
    var innerMat = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.22,
      side: THREE.DoubleSide,
    });
    grp.add(new THREE.Mesh(innerGeo, innerMat));
    fxRoot.add(grp);
    return grp;
  }

  function clearFxGroup() {
    while (fxRoot.children.length > 0) fxRoot.remove(fxRoot.children[0]);
    particles = [];
    tossedBottle = null;
    animNodes.portalRings = [];
    animNodes.clueMesh = null;
  }

  function buildSceneMarkers(questStage) {
    var def = SCENE_LAYOUT.plaza;
    if (!def) return;
    for (var j = 0; j < def.interactables.length; j++) {
      var it = def.interactables[j];
      if (it.type === "wish") {
        animNodes.portalRings.push(createPortalRing(it.x, it.y, it.z, 0xff82b8, 1.35));
      } else if (it.type === "quest_clue") {
        var clueGrp = new THREE.Group();
        clueGrp.position.set(it.x, it.y + 0.65, it.z);
        var bGeo = new THREE.CylinderGeometry(0.16, 0.19, 0.52, 12);
        var bMat = new THREE.MeshStandardMaterial({
          color: 0xffd152,
          emissive: 0xffaa00,
          emissiveIntensity: 0.85,
          roughness: 0.2,
          transparent: true,
          opacity: 0.9,
        });
        var bMesh = new THREE.Mesh(bGeo, bMat);
        bMesh.rotation.z = 0.35;
        clueGrp.add(bMesh);
        var glowGeo = new THREE.SphereGeometry(0.45, 12, 10);
        var glowMat = new THREE.MeshBasicMaterial({ color: 0xffe066, transparent: true, opacity: 0.24 });
        clueGrp.add(new THREE.Mesh(glowGeo, glowMat));
        clueGrp.visible = questStage === 1;
        fxRoot.add(clueGrp);
        animNodes.clueMesh = clueGrp;
      }
    }
  }

  function placeAllNpcs() {
    while (npcRoot.children.length > 0) npcRoot.remove(npcRoot.children[0]);
    activeNpcs = [];
    var npcs = (SCENE_LAYOUT.plaza && SCENE_LAYOUT.plaza.npcs) || [];
    for (var i = 0; i < npcs.length; i++) {
      var nd = npcs[i];
      var tpl = charTemplates[nd.id];
      if (!tpl) continue;
      var inst = tpl.clone(true);
      inst.scale.set(0.92, 0.92, 0.92);
      inst.position.set(nd.x, nd.y, nd.z);
      inst.rotation.y = nd.yaw || 0;
      npcRoot.add(inst);
      activeNpcs.push({
        def: nd,
        obj: inst,
        baseYaw: nd.yaw || 0,
        baseY: nd.y,
        lamu: inst.getObjectByName("claw_lamu"),
      });
    }
  }

  function wirePlazaNodes(envGrp) {
    animNodes.bell = envGrp.getObjectByName("anim_church_bell") || null;
    animNodes.bottles = [];
    animNodes.clouds = [];
    animNodes.fountainJet = null;
    animNodes.fountainJetBaseScale = null;
    animNodes.ripples = [];
    animNodes.sunbeams = [];
    doorStates = [];
    cutawayNodes = {};
    lampBulbs = [];
    propNodes = {};
    interactiveMeshes = [];

    function collectMats(node) {
      var out = [];
      node.traverse(function (sub) {
        if (sub.isMesh && sub.material) {
          var ms = Array.isArray(sub.material) ? sub.material : [sub.material];
          for (var mi = 0; mi < ms.length; mi++) {
            if (out.indexOf(ms[mi]) < 0) out.push(ms[mi]);
          }
        }
      });
      return out;
    }

    // 1. Cutaway roofs
    for (var zi = 0; zi < plazaZones.length; zi++) {
      var zn = plazaZones[zi];
      if (zn.cutawayName) {
        var cNode = envGrp.getObjectByName(zn.cutawayName);
        if (cNode) cutawayNodes[zn.id] = cNode;
      }
    }

    // 2. Auto-swinging hinged doors
    var doorsCfg = (SCENE_LAYOUT.plaza && SCENE_LAYOUT.plaza.doors) || [];
    for (var di = 0; di < doorsCfg.length; di++) {
      var d = doorsCfg[di];
      var dNode = envGrp.getObjectByName(d.name);
      if (dNode) {
        doorStates.push({
          cfg: d,
          node: dNode,
          baseRotY: dNode.rotation.y,
          angle: 0,
          targetAngle: 0,
          isOpen: false,
        });
      }
    }

    // 3. Animated water, props, lamps, bells, clouds, sunbeams
    var riverMat = createRiverShaderMat();
    var poolMat = createPoolShaderMat();
    var propRootsFound = {};

    envGrp.traverse(function (o) {
      var nm = o.name || "";
      if (nm === "anim_river_water") {
        o.traverse(function (m) {
          if (m.isMesh) {
            m.material = riverMat;
            m.castShadow = false;
            m.receiveShadow = false;
          }
        });
      } else if (nm === "anim_pool_water") {
        o.traverse(function (m) {
          if (m.isMesh) {
            m.material = poolMat;
            m.castShadow = false;
            m.receiveShadow = false;
          }
        });
      } else if (nm.indexOf("anim_bottle_") === 0 && nm.indexOf("_body") < 0 && nm.indexOf("_neck") < 0) {
        animNodes.bottles.push({ obj: o, baseY: o.position.y, phase: animNodes.bottles.length * 1.9 });
      } else if (nm.indexOf("anim_cloud_") === 0) {
        animNodes.clouds.push({ obj: o, baseX: o.position.x, speed: 0.25 + (animNodes.clouds.length % 3) * 0.08 });
      } else if (nm === "anim_fountain_jet") {
        animNodes.fountainJet = o;
        animNodes.fountainJetBaseScale = o.scale.clone();
      } else if (nm.indexOf("anim_ripple_") === 0) {
        var rMats = collectMats(o);
        for (var rm = 0; rm < rMats.length; rm++) {
          rMats[rm].transparent = true;
          rMats[rm].depthWrite = false;
        }
        animNodes.ripples.push({
          obj: o,
          mats: rMats,
          phase: animNodes.ripples.length * 0.34,
          baseScaleX: o.scale.x || 1,
          baseScaleZ: o.scale.z || 1,
        });
      } else if (nm.indexOf("anim_sunbeam_") === 0) {
        var sMats = collectMats(o);
        for (var sm = 0; sm < sMats.length; sm++) {
          sMats[sm].transparent = true;
          sMats[sm].depthWrite = false;
          sMats[sm].blending = THREE.AdditiveBlending;
          sMats[sm].side = THREE.DoubleSide;
        }
        animNodes.sunbeams.push({
          obj: o,
          mats: sMats,
          phase: animNodes.sunbeams.length * 1.35,
          baseRotZ: o.rotation.z,
        });
      } else if (nm.indexOf("lamp_bulb_") === 0 && o.isMesh && o.material) {
        // Clone material per bulb so individual streetlamp toggles work independently!
        var clonedMat = o.material.clone();
        clonedMat.emissive = new THREE.Color(0xffd268);
        clonedMat.emissiveIntensity = 0.0;
        o.material = clonedMat;
        lampBulbs.push({ id: nm, mesh: o, mat: clonedMat, manualOverride: null });
      }

      // Register top-level interact_* nodes (avoid matching child sub-parts like interact_bench_0_seat_0.00)
      if (nm.indexOf("interact_") === 0) {
        var isKnownProp =
          Boolean(PROP_META[nm]) ||
          /^interact_streetlamp_\d+$/.test(nm) ||
          /^interact_bench_\d+$/.test(nm);
        if (isKnownProp && !propRootsFound[nm]) {
          propRootsFound[nm] = true;
          var meshes = [];
          o.traverse(function (sub) {
            if (sub.isMesh) {
              sub.userData = sub.userData || {};
              sub.userData.propId = nm;
              meshes.push(sub);
              interactiveMeshes.push(sub);
            }
          });
          propNodes[nm] = {
            id: nm,
            node: o,
            meshes: meshes,
            basePos: o.position.clone(),
            baseRot: o.rotation.clone(),
            baseScale: o.scale.clone(),
            pulseTimer: 0,
            toggled: false,
          };
        }
      }
    });
  }

  function preloadAllScenes() {
    if (plazaLoaded && plazaGroup) return Promise.resolve();
    return loadModelGltf("plaza").then(function (gltf) {
      plazaGroup = gltf.scene;
      configureMaterials(plazaGroup, true);
      wirePlazaNodes(plazaGroup);
      plazaLoaded = true;
    });
  }

  function loadScene(zoneOrSceneId, spawnOverride, questStage) {
    var ensurePlaza = plazaLoaded && plazaGroup ? Promise.resolve() : preloadAllScenes();
    return ensurePlaza.then(function () {
      if (envRoot.children.indexOf(plazaGroup) < 0) {
        while (envRoot.children.length > 0) envRoot.remove(envRoot.children[0]);
        envRoot.add(plazaGroup);
        buildGrassField();
        buildWheatSea();
        buildTreeLeaves(plazaGroup);
        clearFxGroup();
        buildSceneMarkers(questStage || 0);
        placeAllNpcs();
      }
      teleportToZone(zoneOrSceneId || "plaza", spawnOverride);
    });
  }

  function teleportToZone(zoneId, spawnOverride) {
    var sp = spawnOverride;
    if (!sp) {
      var def = SCENE_LAYOUT[zoneId];
      if (def && def.targetSpawn) sp = def.targetSpawn;
      else if (def && def.spawn) sp = def.spawn;
      else sp = SCENE_LAYOUT.plaza.spawn;
    }
    playerState.x = sp.x;
    playerState.z = sp.z;
    playerState.y = typeof sp.y === "number" ? sp.y : getGroundHeight("plaza", sp.x, sp.z);
    playerState.vx = 0;
    playerState.vz = 0;
    playerState.vy = 0;
    playerState.speedRatio = 0;
    playerState.yaw = typeof sp.yaw === "number" ? sp.yaw : 0;
    playerState.onGround = true;
    playerState.wasOnGround = true;
    playerState.squashX = 1;
    playerState.squashY = 1;
    playerState.squashZ = 1;
    playerState.runLean = 0;
    playerState.waddleRoll = 0;
    if (playerRoot) {
      playerRoot.position.set(playerState.x, playerState.y, playerState.z);
      playerRoot.rotation.set(0, playerState.yaw, 0);
      playerRoot.scale.set(0.88, 0.88, 0.88);
    }
    resetLamuToPlayer();

    var nextZone = getActiveZone(playerState.x, playerState.y + 0.25, playerState.z);
    if (nextZone !== activeZone) {
      var prev = activeZone;
      activeZone = nextZone;
      if (callbacks.onZoneChange) callbacks.onZoneChange(activeZone, prev);
    }
    stepDoorsAndCutaways(1.0);
  }

  function setTimeOfDay(mode, immediate) {
    if (TOD_PRESETS[mode]) {
      timeOfDay = mode;
      if (immediate) {
        stepEnvironmentLighting(10.0, 1.0);
      }
    }
    return timeOfDay;
  }

  function setWeather(mode, immediate) {
    if (mode === "sunny" || mode === "rainy") {
      weather = mode;
      if (immediate) {
        rainFactor = mode === "rainy" ? 1.0 : 0.0;
        stepEnvironmentLighting(10.0, 1.0);
      }
    }
    return weather;
  }

  function updateClueVisibility(questStage) {
    if (animNodes.clueMesh) {
      animNodes.clueMesh.visible = questStage === 1;
    }
  }

  // Unified seamless collision resolver (always against plaza bounds & carved-doorway colliders)
  function resolveCollisions(_sceneId, x, z) {
    var def = SCENE_LAYOUT.plaza;
    if (!def) return { x: x, z: z };
    var pr = 0.38;
    var b = def.bounds;
    x = Math.max(b.minX + pr, Math.min(b.maxX - pr, x));
    z = Math.max(b.minZ + pr, Math.min(b.maxZ - pr, z));

    var cols = def.colliders || [];
    for (var i = 0; i < cols.length; i++) {
      var c = cols[i];
      if (c.type === "aabb") {
        var cx = Math.max(c.minX, Math.min(c.maxX, x));
        var cz = Math.max(c.minZ, Math.min(c.maxZ, z));
        var dx = x - cx;
        var dz = z - cz;
        var distSq = dx * dx + dz * dz;
        if (distSq < pr * pr) {
          if (distSq > 0.0001) {
            var dist = Math.sqrt(distSq);
            x = cx + (dx / dist) * pr;
            z = cz + (dz / dist) * pr;
          } else {
            var dLeft = Math.abs(x - c.minX);
            var dRight = Math.abs(c.maxX - x);
            var dTop = Math.abs(z - c.minZ);
            var dBot = Math.abs(c.maxZ - z);
            var minD = Math.min(dLeft, dRight, dTop, dBot);
            if (minD === dLeft) x = c.minX - pr;
            else if (minD === dRight) x = c.maxX + pr;
            else if (minD === dTop) z = c.minZ - pr;
            else z = c.maxZ + pr;
          }
        }
      } else if (c.type === "circle") {
        var cdx = x - c.x;
        var cdz = z - c.z;
        var minR = c.r + pr;
        var d2 = cdx * cdx + cdz * cdz;
        if (d2 < minR * minR) {
          var d = Math.max(0.001, Math.sqrt(d2));
          x = c.x + (cdx / d) * minR;
          z = c.z + (cdz / d) * minR;
        }
      }
    }
    return { x: x, z: z };
  }

  // --- Particle & Wish Effects ---
  function spawnStarBurst(x, y, z, count, colors) {
    var cols = colors || [0xff4d6d, 0x4fc3ff, 0x5be37d, 0xffd152];
    var geo = new THREE.OctahedronGeometry(0.14, 0);
    for (var i = 0; i < (count || 24); i++) {
      var mat = new THREE.MeshBasicMaterial({ color: cols[i % cols.length] });
      var mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(x, y, z);
      var ang = Math.random() * Math.PI * 2;
      var spd = 1.4 + Math.random() * 3.1;
      fxRoot.add(mesh);
      particles.push({
        mesh: mesh,
        vx: Math.cos(ang) * spd,
        vy: 2.8 + Math.random() * 3.4,
        vz: Math.sin(ang) * spd,
        gravity: 6.5,
        life: 1.15 + Math.random() * 0.65,
        age: 0,
      });
    }
  }

  function spawnMistPuff(x, y, z) {
    var geo = new THREE.SphereGeometry(0.11, 6, 6);
    var mat = new THREE.MeshBasicMaterial({ color: 0xe6f8ff, transparent: true, opacity: 0.45 });
    var mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(x, y, z);
    fxRoot.add(mesh);
    particles.push({
      mesh: mesh,
      vx: (Math.random() - 0.5) * 0.55,
      vy: 0.75 + Math.random() * 0.55,
      vz: 0.35 + Math.random() * 0.45,
      gravity: 0.9,
      life: 0.85 + Math.random() * 0.45,
      age: 0,
    });
  }

  function playWishEffect(place, bottleColorId) {
    var colDef = BOTTLE_COLORS[0];
    for (var i = 0; i < BOTTLE_COLORS.length; i++) {
      if (BOTTLE_COLORS[i].id === bottleColorId) colDef = BOTTLE_COLORS[i];
    }
    playerState.waveTimer = 1.4;

    if (place === "church_altar" || activeZone === "church") {
      spawnStarBurst(17.2, 2.3, -16.2, 36, [0xffd152, 0xfff3b0, 0xff82b8, 0x7ae2ff]);
      spawnStarBurst(playerState.x, playerState.y + 1.5, playerState.z, 18);
      return;
    }

    var bGrp = new THREE.Group();
    var body = new THREE.Mesh(
      new THREE.CylinderGeometry(0.16, 0.20, 0.52, 12),
      new THREE.MeshStandardMaterial({
        color: colDef.color,
        emissive: colDef.color,
        emissiveIntensity: 0.75,
        transparent: true,
        opacity: 0.9,
      })
    );
    var cork = new THREE.Mesh(
      new THREE.CylinderGeometry(0.09, 0.09, 0.16, 8),
      new THREE.MeshStandardMaterial({ color: 0xd4a46a })
    );
    cork.position.y = 0.30;
    bGrp.add(body, cork);
    fxRoot.add(bGrp);
    tossedBottle = {
      mesh: bGrp,
      sx: playerState.x,
      sy: playerState.y + 1.3,
      sz: playerState.z,
      ex: -9.6 + (Math.random() - 0.5) * 2.0,
      ey: 0.35,
      ez: 8.2 + (Math.random() - 0.5) * 1.4,
      age: 0,
      dur: 0.92,
    };
  }

  function celebrateAtPlayer(colors) {
    playerState.waveTimer = 1.2;
    spawnStarBurst(playerState.x, playerState.y + 1.6, playerState.z, 22, colors);
  }

  // --- Clickable Prop Raycasting & FX ---
  function pickInteractiveProp(clientX, clientY) {
    if (interactiveMeshes.length === 0) return null;
    var rect = renderer.domElement.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return null;
    pointerNdc.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    pointerNdc.y = -((clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointerNdc, camera);
    var hits = raycaster.intersectObjects(interactiveMeshes, false);
    for (var i = 0; i < hits.length; i++) {
      if (hits[i].distance <= 36 && hits[i].object && hits[i].object.userData && hits[i].object.userData.propId) {
        return hits[i].object.userData.propId;
      }
    }
    return null;
  }

  // Subtle pointer hover cursor on desktop (throttled to 100ms for smooth responsiveness)
  var lastHoverCheck = 0;
  renderer.domElement.addEventListener("pointermove", function (e) {
    if (e.pointerType !== "mouse") return;
    var now = Date.now();
    if (now - lastHoverCheck < 100) return;
    lastHoverCheck = now;
    var hitId = pickInteractiveProp(e.clientX, e.clientY);
    renderer.domElement.style.cursor = hitId ? "pointer" : "default";
  });

  var tmpBox = new THREE.Box3();
  var tmpCenter = new THREE.Vector3();

  function triggerPropById(propId) {
    var rec = propNodes[propId];
    if (!rec) return null;
    var meta = getPropMeta(propId);
    rec.pulseTimer = 1.0;
    rec.toggled = !rec.toggled;

    tmpBox.setFromObject(rec.node);
    tmpBox.getCenter(tmpCenter);
    var burstY = isFinite(tmpBox.max.y) ? tmpBox.max.y + 0.18 : tmpCenter.y + 0.5;

    if (propId === "interact_church_bell") {
      animNodes.bellImpulse = 0.65;
    } else if (propId === "interact_fountain") {
      animNodes.fountainSurge = 1.0;
    } else if (propId.indexOf("interact_streetlamp_") === 0) {
      var idx = propId.replace("interact_streetlamp_", "");
      var targetBulbId = "lamp_bulb_" + idx;
      for (var li = 0; li < lampBulbs.length; li++) {
        if (lampBulbs[li].id === targetBulbId) {
          lampBulbs[li].manualOverride = rec.toggled ? 1.45 : 0.0;
        }
      }
    } else if (propId === "interact_police_lamp") {
      for (var mi = 0; mi < rec.meshes.length; mi++) {
        var m = rec.meshes[mi];
        if (m.material && m.material.emissive) {
          m.material.emissive.setHex(0x88eeff);
          m.material.emissiveIntensity = rec.toggled ? 0.95 : 0.18;
        }
      }
    }

    spawnStarBurst(tmpCenter.x, burstY, tmpCenter.z, 20, meta.colors);
    return {
      propId: propId,
      label: meta.label,
      sfx: meta.sfx,
      toast: meta.toast,
    };
  }

  function getInteractivePropIds() {
    return Object.keys(propNodes).sort();
  }

  function getDoorStates() {
    var out = {};
    for (var i = 0; i < doorStates.length; i++) {
      var ds = doorStates[i];
      out[ds.cfg.name] = {
        zoneId: ds.cfg.zoneId,
        angle: Number(ds.angle.toFixed(3)),
        isOpen: ds.isOpen,
      };
    }
    return out;
  }

  function getWaterProximity() {
    // Distance to east river (x ~ 27.1, z in [-20, 12]) & wishing pool (-10.1, 8.2)
    var riverDx = Math.max(0, Math.abs(playerState.x - 27.1) - 1.8);
    var poolD = Math.max(0, Math.hypot(playerState.x + 10.1, playerState.z - 8.2) - 3.2);
    var nearest = Math.min(riverDx, poolD);
    return Math.max(0, Math.min(1, 1.0 - nearest / 13.0));
  }

  function getNearestInteractable(questStage) {
    var def = SCENE_LAYOUT.plaza;
    if (!def) return null;
    var best = null;
    var bestDist = 999;

    // NPCs (with vertical check so 2F Press doesn't trigger from ground)
    for (var j = 0; j < activeNpcs.length; j++) {
      var n = activeNpcs[j].def;
      if (Math.abs(playerState.y - n.y) > 1.65) continue;
      var dn = Math.hypot(playerState.x - n.x, playerState.z - n.z);
      if (dn <= (n.interactRadius || 2.4) && dn < bestDist) {
        bestDist = dn;
        best = { kind: "npc", data: n, label: "与" + n.name + "对话", shortLabel: n.name };
      }
    }
    // Interactables (with vertical check)
    for (var k = 0; k < def.interactables.length; k++) {
      var it = def.interactables[k];
      if (it.type === "quest_clue" && questStage !== 1) continue;
      if (Math.abs(playerState.y - it.y) > 1.65) continue;
      var di = Math.hypot(playerState.x - it.x, playerState.z - it.z);
      if (di <= it.radius && di < bestDist) {
        bestDist = di;
        best = { kind: "interactable", data: it, label: it.label, shortLabel: it.shortLabel };
      }
    }
    return best;
  }

  // Projection scratch vector for crisp floating labels (outdoor vs indoor filtered)
  var projVec = new THREE.Vector3();
  var DOOR_LABELS = [
    { id: "d_police", text: "警察局", x: -20.4, y: 5.25, z: -6.2 },
    { id: "d_press", text: "摩尔报社", x: -12.2, y: 7.35, z: -8.4 },
    { id: "d_guide", text: "向导社", x: -4.0, y: 4.85, z: -7.0 },
    { id: "d_church", text: "爱心教堂", x: 17.2, y: 5.65, z: -4.4 },
  ];

  function projectLabels(questStage) {
    var def = SCENE_LAYOUT.plaza;
    if (!def || !callbacks.onLabelUpdate) return;
    var w = renderer.domElement.clientWidth;
    var h = renderer.domElement.clientHeight;
    var list = [];

    function pushPoint(id, text, x, y, z, kind) {
      projVec.set(x, y, z).project(camera);
      if (projVec.z > 1 || projVec.z < -1) return;
      var sx = (projVec.x * 0.5 + 0.5) * w;
      var sy = (-projVec.y * 0.5 + 0.5) * h;
      if (sx < -40 || sx > w + 40 || sy < -40 || sy > h + 40) return;
      list.push({ id: id, text: text, x: sx, y: sy, kind: kind });
    }

    if (activeZone === "plaza") {
      for (var d = 0; d < DOOR_LABELS.length; d++) {
        var dl = DOOR_LABELS[d];
        pushPoint(dl.id, dl.text, dl.x, dl.y, dl.z, "door");
      }
      for (var k = 0; k < def.interactables.length; k++) {
        var it = def.interactables[k];
        if (it.zoneId) continue;
        if (it.type === "quest_clue") {
          if (questStage === 1) pushPoint("i_" + it.id, "★ " + it.shortLabel, it.x, it.y + 1.85, it.z, "clue");
          continue;
        }
        if (it.type === "wish") {
          pushPoint("i_" + it.id, it.shortLabel, it.x, it.y + (it.markerY || 2.1), it.z, "wish");
        }
      }
    } else {
      // Indoors: show only current building's NPCs & interactables
      for (var j = 0; j < activeNpcs.length; j++) {
        var n = activeNpcs[j].def;
        if (n.zoneId === activeZone) {
          pushPoint("n_" + n.id, n.name, n.x, n.y + 2.55, n.z, "npc");
        }
      }
      for (var m = 0; m < def.interactables.length; m++) {
        var iit = def.interactables[m];
        if (iit.zoneId === activeZone && iit.type === "wish") {
          pushPoint("i_" + iit.id, iit.shortLabel, iit.x, iit.y + (iit.markerY || 2.2), iit.z, "wish");
        }
      }
    }
    callbacks.onLabelUpdate(list);
  }

  var tmpCol = new THREE.Color();
  var rainCloudCol = new THREE.Color(0x9ca9b8);
  var tmpVec = new THREE.Vector3();
  var rainBgCol = new THREE.Color(0x526478);
  var rainFogCol = new THREE.Color(0x63768a);
  var waterSkyNight = new THREE.Color(0x224c88);
  var waterSkySunset = new THREE.Color(0xd88874);
  var waterSkyDay = new THREE.Color(0x52cbf5);
  var waterDeepNight = new THREE.Color(0x0c2146);
  var waterDeepDay = new THREE.Color(0x1b7eb8);

  function stepEnvironmentLighting(dt, elapsed) {
    var tgt = TOD_PRESETS[timeOfDay] || TOD_PRESETS.day;
    var targetRain = weather === "rainy" ? 1.0 : 0.0;
    rainFactor += (targetRain - rainFactor) * Math.min(1, dt * 2.6);

    var lk = Math.min(1, dt * 3.2);
    envState.skyTop.lerp(tmpCol.setHex(tgt.skyTop), lk);
    envState.skyBot.lerp(tmpCol.setHex(tgt.skyBot), lk);
    envState.bg.lerp(tmpCol.setHex(tgt.bg), lk);
    envState.fog.lerp(tmpCol.setHex(tgt.fog), lk);
    envState.fogDensity += (tgt.fogDensity + rainFactor * 0.0042 - envState.fogDensity) * lk;
    envState.sunPos.lerp(tmpVec.set(tgt.sunPos[0], tgt.sunPos[1], tgt.sunPos[2]), lk);
    envState.sunColor.lerp(tmpCol.setHex(tgt.sunColor), lk);
    envState.sunInt += (tgt.sunInt * (1.0 - rainFactor * 0.36) - envState.sunInt) * lk;
    envState.hemiSky.lerp(tmpCol.setHex(tgt.hemiSky), lk);
    envState.hemiGround.lerp(tmpCol.setHex(tgt.hemiGround), lk);
    envState.hemiInt += (tgt.hemiInt * (1.0 - rainFactor * 0.14) - envState.hemiInt) * lk;
    envState.rimColor.lerp(tmpCol.setHex(tgt.rimColor), lk);
    envState.rimInt += (tgt.rimInt - envState.rimInt) * lk;
    envState.envInt += ((tgt.envInt || 0.24) * (1.0 - rainFactor * 0.25) - envState.envInt) * lk;
    envState.exposure += (tgt.exposure - rainFactor * 0.05 - envState.exposure) * lk;
    envState.lampGlow += (tgt.lampGlow + rainFactor * 0.25 - envState.lampGlow) * lk;
    envState.indoorInt += (tgt.indoorInt - envState.indoorInt) * lk;
    envState.starAlpha += (tgt.starAlpha * (1.0 - rainFactor * 0.85) - envState.starAlpha) * lk;
    envState.moonAlpha += (tgt.moonAlpha * (1.0 - rainFactor * 0.65) - envState.moonAlpha) * lk;
    envState.fireflyAlpha += (tgt.fireflyAlpha * (1.0 - rainFactor * 0.9) - envState.fireflyAlpha) * lk;
    envState.sunbeamScale += (tgt.sunbeamScale * (1.0 - rainFactor * 0.65) - envState.sunbeamScale) * lk;
    envState.grassBase.lerp(tmpCol.setHex(tgt.grassBase), lk);
    envState.grassTip.lerp(tmpCol.setHex(tgt.grassTip), lk);

    // Apply to Sky, Fog, Lights
    skyUniforms.topColor.value.copy(envState.skyTop);
    skyUniforms.bottomColor.value.copy(envState.skyBot);
    skyUniforms.sunDir.value.copy(envState.sunPos).normalize();
    skyUniforms.sunColor.value.copy(envState.sunColor);
    skyUniforms.rainDim.value = rainFactor;

    scene.background.copy(envState.bg);
    if (rainFactor > 0.01) scene.background.lerp(rainBgCol, rainFactor * 0.42);
    scene.fog.color.copy(envState.fog);
    if (rainFactor > 0.01) scene.fog.color.lerp(rainFogCol, rainFactor * 0.46);
    scene.fog.density = envState.fogDensity;

    dirLight.position.copy(envState.sunPos);
    dirLight.color.copy(envState.sunColor);
    dirLight.intensity = envState.sunInt;
    hemiLight.color.copy(envState.hemiSky);
    hemiLight.groundColor.copy(envState.hemiGround);
    hemiLight.intensity = envState.hemiInt;
    rimLight.color.copy(envState.rimColor);
    rimLight.intensity = envState.rimInt;
    renderer.toneMappingExposure = envState.exposure;

    // Smart tracking interior/evening PointLight
    var targetPtPos = zoneLightPosMap[activeZone] || outdoorLanternPos;
    indoorPointLight.position.lerp(targetPtPos, Math.min(1, dt * 6.0));
    indoorPointLight.intensity = activeZone !== "plaza" ? envState.indoorInt + 0.75 : envState.lampGlow * 1.1;

    // Street & bridge lamp bulbs
    for (var li = 0; li < lampBulbs.length; li++) {
      var lb = lampBulbs[li];
      var gVal = lb.manualOverride !== null ? lb.manualOverride : envState.lampGlow;
      lb.mat.emissiveIntensity = gVal;
    }

    // Stained glass warm inner glow at sunset/night
    for (var sg = 0; sg < stainedGlassMats.length; sg++) {
      var sgm = stainedGlassMats[sg];
      if (sgm.emissive) {
        sgm.emissive.setHex(0xffc872);
        sgm.emissiveIntensity = 0.08 + envState.lampGlow * 0.28;
      }
    }

    // Sync PBR IBL intensity dynamically with time of day (crisp daylight, deep dark night!)
    if (Math.abs(envState.envInt - envState.lastAppliedEnvInt) > 0.004) {
      envState.lastAppliedEnvInt = envState.envInt;
      for (var pm = 0; pm < allPbrMats.length; pm++) {
        allPbrMats[pm].envMapIntensity = envState.envInt;
      }
    }

    // Wet cobble physical specularity in rain
    for (var wm = 0; wm < wetMaterials.length; wm++) {
      var wmat = wetMaterials[wm];
      var dryR = wmat.userData && typeof wmat.userData.dryRoughness === "number" ? wmat.userData.dryRoughness : 0.82;
      wmat.roughness = dryR * (1.0 - rainFactor * 0.72) + 0.18 * rainFactor;
      if (typeof wmat.envMapIntensity === "number") {
        wmat.envMapIntensity = envState.envInt + rainFactor * 0.55;
      }
    }

    // Stars, Moon, Fireflies
    starMat.opacity = envState.starAlpha * (0.82 + Math.sin(elapsed * 2.4) * 0.18);
    starField.visible = starMat.opacity > 0.02;
    moonMat.opacity = envState.moonAlpha;
    moonMesh.visible = moonMat.opacity > 0.02;

    fireflyMat.opacity = envState.fireflyAlpha * (0.72 + Math.sin(elapsed * 3.8) * 0.28);
    fireflies.visible = fireflyMat.opacity > 0.02;
    if (fireflies.visible) {
      var fAttr = fireflyGeo.attributes.position;
      for (var fi = 0; fi < fireflyCount; fi++) {
        var fb = fireflyBase[fi];
        fAttr.setXYZ(
          fi,
          fb.x + Math.sin(elapsed * fb.spd + fb.ph) * 0.85,
          fb.y + Math.sin(elapsed * (fb.spd * 1.4) + fb.ph * 2.0) * 0.42,
          fb.z + Math.cos(elapsed * fb.spd + fb.ph) * 0.85
        );
      }
      fAttr.needsUpdate = true;
    }

    // Grass uniforms
    grassUniforms.uTime.value = elapsed;
    grassUniforms.uWind.value = 1.0 + rainFactor * 1.25;
    grassUniforms.uPlayerPos.value.set(playerState.x, playerState.y, playerState.z);
    grassUniforms.uLamuPos.value.set(lamuState.x, lamuState.y, lamuState.z);
    grassUniforms.uBaseColor.value.copy(envState.grassBase);
    grassUniforms.uTipColor.value.copy(envState.grassTip);
    grassUniforms.uLightDir.value.copy(envState.sunPos).normalize();
    grassUniforms.uBrightness.value = 0.72 + envState.hemiInt * 0.34;

    // Rolling green meadow hills uniforms & spinning windmill
    envState.wheatBase.lerp(tmpCol.setHex(tgt.wheatBase || 0x3b862c), lk);
    envState.wheatTip.lerp(tmpCol.setHex(tgt.wheatTip || 0x82d248), lk);
    wheatUniforms.uTime.value = elapsed;
    wheatUniforms.uWind.value = 1.0 + rainFactor * 1.15;
    wheatUniforms.uBaseColor.value.copy(envState.wheatBase);
    wheatUniforms.uTipColor.value.copy(envState.wheatTip);
    wheatUniforms.uSunColor.value.copy(envState.sunColor);
    wheatUniforms.uFogColor.value.copy(scene.fog.color);
    wheatUniforms.uFogDensity.value = envState.fogDensity;
    wheatUniforms.uBrightness.value = 0.78 + envState.hemiInt * 0.32;
    if (windmillBlades) {
      windmillBlades.rotation.z -= dt * (0.55 + rainFactor * 0.55);
    }

    // Wind-swaying tree canopies, hillside trees, instanced leaf clusters & gently drifting leaves
    treeLeafUniforms.uTime.value = elapsed;
    treeLeafUniforms.uWind.value = 1.0 + rainFactor * 1.1;
    treeLeafUniforms.uBrightness.value = 0.68 + envState.hemiInt * 0.42;
    var windSwayAmp = 0.032 * (1.0 + rainFactor * 0.9);
    for (var tc = 0; tc < treeCanopies.length; tc++) {
      var can = treeCanopies[tc];
      can.obj.rotation.z = can.baseRotZ + Math.sin(elapsed * 1.55 + can.phase) * windSwayAmp;
      can.obj.rotation.x = can.baseRotX + Math.cos(elapsed * 1.2 + can.phase * 1.3) * windSwayAmp * 0.65;
    }
    for (var ht = 0; ht < hillTrees.length; ht++) {
      var hTree = hillTrees[ht];
      hTree.obj.rotation.z = Math.sin(elapsed * 1.4 + hTree.phase) * windSwayAmp * 0.85;
      hTree.obj.rotation.x = Math.cos(elapsed * 1.1 + hTree.phase * 1.2) * windSwayAmp * 0.55;
    }
    // Fluffy white sky clouds slowly drifting & tinted by time-of-day / rain
    var cloudTargetHex =
      timeOfDay === "night"
        ? 0x627aa6
        : timeOfDay === "sunset"
        ? 0xffb894
        : timeOfDay === "morning"
        ? 0xffeae0
        : 0xffffff;
    var cloudTargetCol = tmpCol.setHex(cloudTargetHex);
    if (rainFactor > 0.01) {
      cloudTargetCol.lerp(rainCloudCol, rainFactor * 0.58);
    }
    var cloudOpacity = timeOfDay === "night" ? 0.62 : 0.92 + rainFactor * 0.06;
    for (var ci = 0; ci < skyCloudGroups.length; ci++) {
      var scg = skyCloudGroups[ci];
      scg.grp.position.x = scg.baseX + Math.sin(elapsed * scg.speed + scg.phase) * scg.driftAmp;
      scg.grp.position.y = scg.baseY + Math.cos(elapsed * scg.speed * 0.6 + scg.phase) * 0.45;
      var cMat = skyCloudMats[ci];
      if (cMat) {
        cMat.color.lerp(cloudTargetCol, lk);
        cMat.opacity = cMat.opacity + (cloudOpacity - cMat.opacity) * lk;
      }
    }
    for (var dl = 0; dl < driftingLeaves.length; dl++) {
      var lf = driftingLeaves[dl];
      var cycle = (elapsed * lf.fallSpeed * 0.24 + lf.phase) % 1.0;
      lf.mesh.position.set(
        lf.sx + Math.sin(elapsed * 1.7 + lf.phase) * 1.1 + cycle * 2.2,
        Math.max(0.15, lf.sy - cycle * (lf.sy - 0.15)),
        lf.sz + Math.cos(elapsed * 1.4 + lf.phase) * 0.9 + cycle * 1.4
      );
      lf.mesh.rotation.set(elapsed * 2.2 + lf.phase, elapsed * 1.5, Math.sin(elapsed * 3.1 + lf.phase) * 0.9);
    }

    // Water shader uniforms
    waterUniforms.uTime.value = elapsed;
    waterUniforms.uRain.value = rainFactor;
    waterUniforms.uSunColor.value.copy(envState.sunColor);
    waterUniforms.uSkyTint.value.copy(timeOfDay === "night" ? waterSkyNight : timeOfDay === "sunset" ? waterSkySunset : waterSkyDay);
    waterUniforms.uDeepTint.value.copy(timeOfDay === "night" ? waterDeepNight : waterDeepDay);

    // Rain streaks (culled inside all 4 buildings!) & splash rings
    if (rainFactor > 0.03) {
      var rainDt = Math.min(0.05, dt);
      rainMesh.visible = true;
      rainDropMat.opacity = rainFactor * 0.62;
      var windTiltX = -0.22;
      var windTiltZ = 0.12;
      for (var rdi = 0; rdi < rainDropCount; rdi++) {
        var rd = rainDrops[rdi];
        rd.y -= rd.vy * rainDt;
        rd.x += windTiltX * rd.vy * rainDt * 0.2;
        rd.z += windTiltZ * rd.vy * rainDt * 0.2;
        if (rd.y < 0.1) {
          rd.y = 9.5 + Math.random() * 4.5;
          rd.x = playerState.x + (Math.random() - 0.5) * 20.0;
          rd.z = playerState.z + (Math.random() - 0.5) * 18.0;
        }
        // Cull raindrop if inside any building zone AABB so rain never falls indoors
        var insideBldg = getActiveZone(rd.x, Math.max(1.0, rd.y), rd.z) !== "plaza";
        if (insideBldg) {
          rainDummy.position.set(0, -999, 0);
          rainDummy.scale.set(0.001, 0.001, 0.001);
        } else {
          rainDummy.position.set(rd.x, rd.y, rd.z);
          rainDummy.rotation.set(0.11, 0, -0.18);
          rainDummy.scale.set(1, rd.scaleY, 1);
        }
        rainDummy.updateMatrix();
        rainMesh.setMatrixAt(rdi, rainDummy.matrix);
      }
      rainMesh.instanceMatrix.needsUpdate = true;

      splashRingMat.opacity = rainFactor * 0.58;
      for (var rsi = 0; rsi < rainSplashes.length; rsi++) {
        var rs = rainSplashes[rsi];
        rs.phase = (rs.phase + rainDt * 2.1) % 1.0;
        var inB = getActiveZone(rs.x, rs.mesh.position.y + 0.3, rs.z) !== "plaza";
        rs.mesh.visible = !inB;
        if (!inB) {
          var sc = 0.5 + rs.phase * 2.3;
          rs.mesh.scale.set(sc, sc, sc);
        }
      }
    } else {
      rainMesh.visible = false;
      for (var rsh = 0; rsh < rainSplashes.length; rsh++) rainSplashes[rsh].mesh.visible = false;
    }
  }

  function stepDoorsAndCutaways(dt) {
    // Track which building zones have an open door right now
    var zoneNearDoor = {};
    for (var i = 0; i < doorStates.length; i++) {
      var ds = doorStates[i];
      var c = ds.cfg;
      var dist = Math.hypot(playerState.x - c.x, playerState.z - c.z);
      var dy = Math.abs(playerState.y - c.y);
      var shouldOpen = dist <= (c.radius || 2.6) && dy < 1.85;
      ds.targetAngle = shouldOpen ? (c.openDir || 1) * (c.maxAngle || 1.48) : 0;
      ds.angle += (ds.targetAngle - ds.angle) * Math.min(1, dt * 8.5);
      ds.node.rotation.y = ds.baseRotY + ds.angle;
      ds.isOpen = Math.abs(ds.angle) > 0.14;
      if (shouldOpen && dist < 2.2) {
        zoneNearDoor[c.zoneId] = true;
      }
    }

    // Fire debounced door swing sound per building zone
    for (var z = 0; z < plazaZones.length; z++) {
      var zid = plazaZones[z].id;
      var anyOpen = false;
      for (var j = 0; j < doorStates.length; j++) {
        if (doorStates[j].cfg.zoneId === zid && doorStates[j].isOpen) {
          anyOpen = true;
          break;
        }
      }
      var wasOpen = Boolean(zoneDoorOpenSoundState[zid]);
      if (anyOpen !== wasOpen) {
        zoneDoorOpenSoundState[zid] = anyOpen;
        if (callbacks.onDoorSwing) callbacks.onDoorSwing(anyOpen, zid);
      }
    }

    // Hide roof cutaway smoothly when inside zone OR right at open doorway
    var cutKeys = Object.keys(cutawayNodes);
    for (var ck = 0; ck < cutKeys.length; ck++) {
      var cz = cutKeys[ck];
      var hideRoof = activeZone === cz || Boolean(zoneNearDoor[cz]);
      cutawayNodes[cz].visible = !hideRoof;
    }
  }

  function stepAnimation(dt, elapsed, questStage) {
    // 1. Player vertical physics + squash/stretch
    var groundY = getGroundHeight("plaza", playerState.x, playerState.z);
    if (!playerState.onGround || playerState.y > groundY + 0.02) {
      playerState.vy -= 21.0 * dt;
      playerState.y += playerState.vy * dt;
      if (playerState.y <= groundY) {
        playerState.y = groundY;
        playerState.vy = 0;
        playerState.onGround = true;
      }
    } else {
      playerState.y += (groundY - playerState.y) * Math.min(1, dt * 14);
    }

    if (playerState.wasOnGround && !playerState.onGround && playerState.vy > 0.5) {
      playerState.squashX = 0.91;
      playerState.squashY = 1.13;
      playerState.squashZ = 0.91;
    } else if (!playerState.wasOnGround && playerState.onGround) {
      playerState.squashX = 1.12;
      playerState.squashY = 0.86;
      playerState.squashZ = 1.12;
    }
    playerState.wasOnGround = playerState.onGround;

    var sqK = Math.min(1, dt * 11.5);
    playerState.squashX += (1.0 - playerState.squashX) * sqK;
    playerState.squashY += (1.0 - playerState.squashY) * sqK;
    playerState.squashZ += (1.0 - playerState.squashZ) * sqK;

    // 1b. Seamless zone detection (outdoor plaza <-> Police / Press / Guide / Church)
    var nextZone = getActiveZone(playerState.x, playerState.y + 0.25, playerState.z);
    if (nextZone !== activeZone) {
      var prevZone = activeZone;
      activeZone = nextZone;
      if (callbacks.onZoneChange) callbacks.onZoneChange(activeZone, prevZone);
    }

    // 2. Authentic Mole Waddle Walk Cycle & Idle Personality
    if (playerRoot) {
      var walkBounce = 0;
      var damp = Math.exp(-dt * 11.0);
      var headBaseY = typeof playerParts.headBaseY === "number" ? playerParts.headBaseY : 1.24;

      if (playerState.waveTimer > 0) playerState.waveTimer = Math.max(0, playerState.waveTimer - dt);

      if (playerState.moving) {
        var spdFactor = 0.65 + 0.35 * (playerState.speedRatio || 1.0);
        playerState.walkPhase += dt * (12.8 * spdFactor);
        var sw = Math.sin(playerState.walkPhase);
        var absSw = Math.abs(sw);

        walkBounce = playerState.onGround ? absSw * 0.095 : 0;
        var targetRoll = playerState.onGround ? sw * 0.095 : sw * 0.035;
        var targetLean = playerState.onGround ? 0.085 * (playerState.speedRatio || 1.0) : 0.03;
        playerState.waddleRoll += (targetRoll - playerState.waddleRoll) * Math.min(1, dt * 15);
        playerState.runLean += (targetLean - playerState.runLean) * Math.min(1, dt * 10);

        if (playerState.onGround) {
          if (playerParts.legL) playerParts.legL.rotation.x = sw * 0.72;
          if (playerParts.legR) playerParts.legR.rotation.x = -sw * 0.72;
          if (playerParts.armL) {
            playerParts.armL.rotation.x = -sw * 0.62;
            playerParts.armL.rotation.z = -(0.22 + absSw * 0.14);
          }
          if (playerParts.armR) {
            if (playerState.waveTimer > 0) {
              playerParts.armR.rotation.x *= damp;
              playerParts.armR.rotation.z = 2.15 + Math.sin(elapsed * 14) * 0.35;
            } else {
              playerParts.armR.rotation.x = sw * 0.62;
              playerParts.armR.rotation.z = 0.22 + absSw * 0.14;
            }
          }
        } else {
          if (playerParts.legL) playerParts.legL.rotation.x += (0.36 - playerParts.legL.rotation.x) * Math.min(1, dt * 12);
          if (playerParts.legR) playerParts.legR.rotation.x += (-0.28 - playerParts.legR.rotation.x) * Math.min(1, dt * 12);
          if (playerParts.armL) {
            playerParts.armL.rotation.x *= damp;
            playerParts.armL.rotation.z += (-0.52 - playerParts.armL.rotation.z) * Math.min(1, dt * 12);
          }
          if (playerParts.armR && playerState.waveTimer <= 0) {
            playerParts.armR.rotation.x *= damp;
            playerParts.armR.rotation.z += (0.52 - playerParts.armR.rotation.z) * Math.min(1, dt * 12);
          }
        }

        if (playerParts.head) {
          playerParts.head.position.y = headBaseY + absSw * 0.048;
          playerParts.head.rotation.z += (-playerState.waddleRoll * 0.48 - playerParts.head.rotation.z) * Math.min(1, dt * 14);
          playerParts.head.rotation.y *= damp;
        }
        playerState.idleLookYaw = 0;
        playerState.idleLookRoll = 0;
      } else {
        playerState.waddleRoll *= damp;
        playerState.runLean *= damp;

        if (!playerState.onGround) {
          if (playerParts.legL) playerParts.legL.rotation.x += (0.34 - playerParts.legL.rotation.x) * Math.min(1, dt * 12);
          if (playerParts.legR) playerParts.legR.rotation.x += (-0.26 - playerParts.legR.rotation.x) * Math.min(1, dt * 12);
          if (playerParts.armL) playerParts.armL.rotation.z += (-0.48 - playerParts.armL.rotation.z) * Math.min(1, dt * 12);
          if (playerParts.armR && playerState.waveTimer <= 0) {
            playerParts.armR.rotation.z += (0.48 - playerParts.armR.rotation.z) * Math.min(1, dt * 12);
          }
        } else {
          var breath = Math.sin(elapsed * 2.8);
          if (playerParts.legL) playerParts.legL.rotation.x *= damp;
          if (playerParts.legR) playerParts.legR.rotation.x *= damp;
          if (playerParts.armL) {
            playerParts.armL.rotation.x *= damp;
            playerParts.armL.rotation.z += (-(0.06 + breath * 0.035) - playerParts.armL.rotation.z) * Math.min(1, dt * 8);
          }
          if (playerParts.armR) {
            if (playerState.waveTimer > 0) {
              playerParts.armR.rotation.x *= damp;
              playerParts.armR.rotation.z = 2.15 + Math.sin(elapsed * 14) * 0.35;
            } else {
              playerParts.armR.rotation.x *= damp;
              playerParts.armR.rotation.z += (0.06 + breath * 0.035 - playerParts.armR.rotation.z) * Math.min(1, dt * 8);
            }
          }
        }

        playerState.idleLookTimer -= dt;
        if (playerState.idleLookTimer <= 0) {
          if (Math.abs(playerState.idleTargetYaw) > 0.05 || Math.random() < 0.42) {
            playerState.idleTargetYaw = 0;
            playerState.idleTargetRoll = 0;
            playerState.idleLookTimer = 1.6 + Math.random() * 1.9;
          } else {
            var dirSign = Math.random() < 0.5 ? -1 : 1;
            playerState.idleTargetYaw = dirSign * (0.22 + Math.random() * 0.28);
            playerState.idleTargetRoll = dirSign * (0.06 + Math.random() * 0.09);
            playerState.idleLookTimer = 1.4 + Math.random() * 1.6;
          }
        }
        var hk = Math.min(1, dt * 4.5);
        playerState.idleLookYaw += (playerState.idleTargetYaw - playerState.idleLookYaw) * hk;
        playerState.idleLookRoll += (playerState.idleTargetRoll - playerState.idleLookRoll) * hk;

        if (playerParts.head) {
          playerParts.head.position.y = headBaseY + Math.sin(elapsed * 2.8) * 0.032;
          playerParts.head.rotation.y = playerState.idleLookYaw;
          playerParts.head.rotation.z = playerState.idleLookRoll;
        }
      }

      playerRoot.position.set(playerState.x, playerState.y + walkBounce, playerState.z);
      playerRoot.rotation.set(playerState.runLean, playerState.yaw, playerState.waddleRoll);
      playerRoot.scale.set(0.88 * playerState.squashX, 0.88 * playerState.squashY, 0.88 * playerState.squashZ);
    }

    // 3. Independent World-Space Spring-Hopping Lamu Follower
    if (lamuRoot) {
      var lTgt = getLamuFollowTarget();
      var ldx = lTgt.x - lamuState.x;
      var ldz = lTgt.z - lamuState.z;
      var lDist = Math.hypot(ldx, ldz);
      var hopHeight = 0;
      var targetScaleY = 1.0;
      var targetScaleXZ = 1.0;
      var targetPitch = 0.0;
      var targetRoll = 0.0;

      if (lDist > 8.0) {
        lamuState.x = lTgt.x;
        lamuState.z = lTgt.z;
        lamuState.vx = 0;
        lamuState.vz = 0;
        lamuState.yaw = playerState.yaw;
      } else if (lDist > 0.35) {
        var desSpeed = Math.min(7.8, 2.1 + lDist * 3.1);
        var desVx = (ldx / lDist) * desSpeed;
        var desVz = (ldz / lDist) * desSpeed;
        var steerK = Math.min(1, dt * 8.5);
        lamuState.vx += (desVx - lamuState.vx) * steerK;
        lamuState.vz += (desVz - lamuState.vz) * steerK;
        lamuState.x += lamuState.vx * dt;
        lamuState.z += lamuState.vz * dt;

        var hopRate = 7.6 + Math.min(3.6, lDist * 0.85);
        lamuState.hopPhase += dt * hopRate;
        var hSin = Math.sin(lamuState.hopPhase);
        var hCos = Math.cos(lamuState.hopPhase);
        hopHeight = Math.max(0, hSin) * 0.42;

        if (hSin <= 0) {
          targetScaleXZ = 1.14;
          targetScaleY = 0.82;
        } else if (hCos > 0) {
          targetScaleXZ = 0.90;
          targetScaleY = 1.15;
        } else {
          targetScaleXZ = 0.97;
          targetScaleY = 1.05;
        }

        var lSpeed = Math.hypot(lamuState.vx, lamuState.vz);
        if (lSpeed > 0.15) {
          var moveYaw = Math.atan2(lamuState.vx, lamuState.vz);
          var yDiff = moveYaw - lamuState.yaw;
          while (yDiff > Math.PI) yDiff -= Math.PI * 2;
          while (yDiff < -Math.PI) yDiff += Math.PI * 2;
          lamuState.yaw += yDiff * Math.min(1, dt * 11.0);
          targetPitch = Math.min(0.22, lSpeed * 0.036);
        }
        targetRoll = Math.sin(lamuState.hopPhase * 0.5) * 0.09;
      } else {
        var ldamp = Math.exp(-dt * 9.5);
        lamuState.vx *= ldamp;
        lamuState.vz *= ldamp;
        lamuState.x += ldx * Math.min(1, dt * 4.2);
        lamuState.z += ldz * Math.min(1, dt * 4.2);

        lamuState.hopPhase += dt * 4.2;
        var miniWave = Math.abs(Math.sin(lamuState.hopPhase));
        hopHeight = miniWave * 0.12;
        targetScaleY = 0.94 + miniWave * 0.10;
        targetScaleXZ = 1.03 - miniWave * 0.05;

        var idleDiff = playerState.yaw - lamuState.yaw;
        while (idleDiff > Math.PI) idleDiff -= Math.PI * 2;
        while (idleDiff < -Math.PI) idleDiff += Math.PI * 2;
        lamuState.yaw += idleDiff * Math.min(1, dt * 5.5);
        targetPitch = 0.0;
        targetRoll = Math.sin(elapsed * 2.8) * 0.07;
      }

      var lSqK = Math.min(1, dt * 14.0);
      lamuState.scaleXZ += (targetScaleXZ - lamuState.scaleXZ) * lSqK;
      lamuState.scaleY += (targetScaleY - lamuState.scaleY) * lSqK;
      lamuState.squash = lamuState.scaleY;

      var lamuGroundY = getGroundHeight("plaza", lamuState.x, lamuState.z);
      lamuState.y = lamuGroundY + hopHeight;
      lamuRoot.position.set(lamuState.x, lamuState.y, lamuState.z);
      lamuRoot.rotation.x += (targetPitch - lamuRoot.rotation.x) * Math.min(1, dt * 10.0);
      lamuRoot.rotation.y = lamuState.yaw;
      lamuRoot.rotation.z += (targetRoll - lamuRoot.rotation.z) * Math.min(1, dt * 10.0);
      lamuRoot.scale.set(lamuState.scaleXZ, lamuState.scaleY, lamuState.scaleXZ);

      var hopVelY = (hopHeight - lamuState.prevHopH) / Math.max(0.008, dt);
      lamuState.prevHopH = hopHeight;
      var leafTarget = -hopVelY * 0.085 + Math.sin(elapsed * 3.8) * 0.06;
      leafTarget = Math.max(-0.42, Math.min(0.42, leafTarget));
      var springAcc = (leafTarget - lamuState.leafAng) * 48.0 - lamuState.leafVel * 7.5;
      lamuState.leafVel += springAcc * dt;
      lamuState.leafAng += lamuState.leafVel * dt;
      lamuState.leafAng = Math.max(-0.5, Math.min(0.5, lamuState.leafAng));

      if (lamuParts.leafR) lamuParts.leafR.rotation.z = lamuParts.leafRBaseZ + lamuState.leafAng;
      if (lamuParts.leafL) lamuParts.leafL.rotation.z = lamuParts.leafLBaseZ - lamuState.leafAng;
    }

    // 4. Doors, Cutaways, Physical Lighting & Weather
    stepDoorsAndCutaways(dt);
    stepEnvironmentLighting(dt, elapsed);

    // 5. World ambient motion & Prop click animations
    if (animNodes.bell) {
      animNodes.bellImpulse = Math.max(0, animNodes.bellImpulse - dt * 0.45);
      var bellAmp = 0.14 + animNodes.bellImpulse;
      var bellFreq = 1.7 + animNodes.bellImpulse * 5.0;
      animNodes.bell.rotation.z = Math.sin(elapsed * bellFreq) * bellAmp;
    }
    if (animNodes.fountainJet) {
      animNodes.fountainSurge = Math.max(0, animNodes.fountainSurge - dt * 0.8);
      var jetPulse = 0.92 + Math.sin(elapsed * 5.8) * 0.11 + Math.sin(elapsed * 11.3) * 0.04 + animNodes.fountainSurge * 0.45;
      var bs = animNodes.fountainJetBaseScale;
      var bx = bs ? bs.x : 1;
      var by = bs ? bs.y : 1;
      var bz = bs ? bs.z : 1;
      var radComp = 1.0 + (1.0 - Math.min(1.1, jetPulse)) * 0.35;
      animNodes.fountainJet.scale.set(bx * radComp, by * jetPulse, bz * radComp);
      animNodes.fountainJet.rotation.y = elapsed * 1.5;
    }
    for (var ri = 0; ri < animNodes.ripples.length; ri++) {
      var rp = animNodes.ripples[ri];
      var rCycle = (elapsed * 0.62 + rp.phase) % 1.0;
      var rScale = 0.55 + rCycle * 0.95;
      rp.obj.scale.set(rp.baseScaleX * rScale, 1, rp.baseScaleZ * rScale);
      var rAlpha = Math.sin(rCycle * Math.PI) * 0.55;
      for (var rmi = 0; rmi < rp.mats.length; rmi++) rp.mats[rmi].opacity = rAlpha;
    }
    for (var si = 0; si < animNodes.sunbeams.length; si++) {
      var sb = animNodes.sunbeams[si];
      var sOpacity = (0.215 + Math.sin(elapsed * 0.85 + sb.phase) * 0.065) * envState.sunbeamScale;
      for (var smi = 0; smi < sb.mats.length; smi++) sb.mats[smi].opacity = sOpacity;
      sb.obj.rotation.z = sb.baseRotZ + Math.sin(elapsed * 0.45 + sb.phase) * 0.025;
    }
    for (var bi = 0; bi < animNodes.bottles.length; bi++) {
      var bt = animNodes.bottles[bi];
      bt.obj.position.y = bt.baseY + Math.sin(elapsed * 2.1 + bt.phase) * 0.08;
      bt.obj.rotation.z = Math.sin(elapsed * 1.4 + bt.phase) * 0.1;
    }
    for (var ci = 0; ci < animNodes.clouds.length; ci++) {
      var cl = animNodes.clouds[ci];
      cl.obj.position.x = cl.baseX + Math.sin(elapsed * 0.12 + ci) * 2.4;
    }
    for (var pi = 0; pi < animNodes.portalRings.length; pi++) {
      var pr = animNodes.portalRings[pi];
      var pscl = 0.94 + Math.sin(elapsed * 3.2 + pi) * 0.08;
      pr.scale.set(pscl, 1, pscl);
    }
    if (animNodes.clueMesh && animNodes.clueMesh.visible) {
      animNodes.clueMesh.rotation.y = elapsed * 1.8;
      animNodes.clueMesh.position.y = 0.9 + Math.sin(elapsed * 3.4) * 0.18;
    }

    // Gentle mist spray near stream & wishing fountain
    mistTimer -= dt;
    if (mistTimer <= 0 && particles.length < 70) {
      mistTimer = 0.34;
      if (Math.random() < 0.5) {
        spawnMistPuff(27.1 + (Math.random() - 0.5) * 2.6, 0.12, 1.3 + (Math.random() - 0.5) * 4.5);
      } else {
        spawnMistPuff(-10.1 + (Math.random() - 0.5) * 1.2, 0.85, 8.2 + (Math.random() - 0.5) * 1.2);
      }
    }

    // Active prop click animations
    var pKeys = Object.keys(propNodes);
    for (var pk = 0; pk < pKeys.length; pk++) {
      var pn = propNodes[pKeys[pk]];
      if (pn.pulseTimer > 0) {
        pn.pulseTimer = Math.max(0, pn.pulseTimer - dt * 1.5);
        var pPhase = (1.0 - pn.pulseTimer) * Math.PI * 3.0;
        var decay = pn.pulseTimer;
        if (pn.id === "interact_church_chandelier" || pn.id === "interact_guide_stroller") {
          pn.node.rotation.z = pn.baseRot.z + Math.sin(pPhase * 1.3) * 0.18 * decay;
        } else if (pn.id === "interact_press_typewriter" || pn.id === "interact_mailbox") {
          pn.node.rotation.y = pn.baseRot.y + Math.sin(pPhase * 2.2) * 0.14 * decay;
          pn.node.position.y = pn.basePos.y + Math.abs(Math.sin(pPhase)) * 0.10 * decay;
        } else {
          var sq = 1.0 + Math.sin(pPhase) * 0.18 * decay;
          var st = 1.0 - Math.sin(pPhase) * 0.12 * decay;
          pn.node.scale.set(pn.baseScale.x * st, pn.baseScale.y * sq, pn.baseScale.z * st);
        }
        if (pn.pulseTimer <= 0.001) {
          pn.node.position.copy(pn.basePos);
          pn.node.rotation.copy(pn.baseRot);
          pn.node.scale.copy(pn.baseScale);
        }
      }
    }

    // NPC gentle idle bob + turn toward nearby player
    for (var ni = 0; ni < activeNpcs.length; ni++) {
      var np = activeNpcs[ni];
      var dist = Math.hypot(playerState.x - np.def.x, playerState.z - np.def.z);
      var targetYaw = np.baseYaw;
      if (dist < 4.2 && Math.abs(playerState.y - np.def.y) < 1.6) {
        targetYaw = Math.atan2(playerState.x - np.def.x, playerState.z - np.def.z);
      }
      var diff = targetYaw - np.obj.rotation.y;
      while (diff > Math.PI) diff -= Math.PI * 2;
      while (diff < -Math.PI) diff += Math.PI * 2;
      np.obj.rotation.y += diff * Math.min(1, dt * 4.5);
      np.obj.position.y = np.baseY + Math.sin(elapsed * 2.2 + ni * 1.3) * 0.025;
      if (np.lamu) {
        var npcLamuHop = Math.abs(Math.sin(elapsed * 3.2 + ni));
        np.lamu.position.y = 1.48 + npcLamuHop * 0.14;
        np.lamu.rotation.z = Math.sin(elapsed * 2.6 + ni) * 0.1;
        var nsy = 0.95 + npcLamuHop * 0.1;
        var nsxz = 1.025 - npcLamuHop * 0.05;
        np.lamu.scale.set(nsxz, nsy, nsxz);
      }
    }

    // Grazing dairy cows slowly wandering & bowing heads to eat grass
    for (var mci = 0; mci < meadowCows.length; mci++) {
      var cw = meadowCows[mci];
      cw.timer -= dt;
      if (cw.mode === "walk") {
        var cdx = cw.tx - cw.x;
        var cdz = cw.tz - cw.z;
        var cdist = Math.hypot(cdx, cdz);
        if (cdist < 0.65 || cw.timer <= 0) {
          cw.mode = "graze";
          cw.timer = 3.2 + (mci * 1.37 % 3.5);
        } else {
          var cSpd = 0.52;
          cw.x = Math.max(cw.minX, Math.min(cw.maxX, cw.x + (cdx / cdist) * cSpd * dt));
          cw.z = Math.max(cw.minZ, Math.min(cw.maxZ, cw.z + (cdz / cdist) * cSpd * dt));
          var cTargetYaw = Math.atan2(cdx, cdz);
          var cDiff = cTargetYaw - cw.yaw;
          while (cDiff > Math.PI) cDiff -= Math.PI * 2;
          while (cDiff < -Math.PI) cDiff += Math.PI * 2;
          cw.yaw += cDiff * Math.min(1, dt * 1.8);
          cw.walkPhase += dt * 3.1;
        }
      } else {
        if (cw.timer <= 0) {
          cw.mode = "walk";
          cw.timer = 4.5 + ((elapsed + mci * 2.1) % 5.0);
          var ca = Math.sin(elapsed * 0.73 + mci * 2.41) * 3.14159;
          var cr = 3.0 + ((mci * 1.7 + elapsed * 0.2) % 4.5);
          cw.tx = Math.max(cw.minX, Math.min(cw.maxX, cw.x + Math.cos(ca) * cr));
          cw.tz = Math.max(cw.minZ, Math.min(cw.maxZ, cw.z + Math.sin(ca) * cr));
        }
      }
      var cwY = wheatTerrainHeight(cw.x, cw.z);
      cw.root.position.set(cw.x, cwY, cw.z);
      cw.root.rotation.y = cw.yaw;
      // Gentle slope pitch so cows sit naturally on green hills
      var slopeZ = wheatTerrainHeight(cw.x + Math.sin(cw.yaw) * 0.7, cw.z + Math.cos(cw.yaw) * 0.7) - cwY;
      cw.root.rotation.x = Math.max(-0.22, Math.min(0.22, -Math.atan2(slopeZ, 0.7) * 0.75));
      var swingAmp = cw.mode === "walk" ? 0.28 : 0.0;
      for (var cl = 0; cl < cw.legs.length; cl++) {
        var legSign = cl === 0 || cl === 3 ? 1 : -1;
        var tgtLeg = Math.sin(cw.walkPhase) * swingAmp * legSign;
        cw.legs[cl].rotation.x += (tgtLeg - cw.legs[cl].rotation.x) * Math.min(1, dt * 7.0);
      }
      var targetHead = cw.mode === "graze" ? 0.70 + Math.sin(elapsed * 4.2 + mci) * 0.06 : 0.06 + Math.sin(elapsed * 1.3 + mci) * 0.04;
      cw.headAngle += (targetHead - cw.headAngle) * Math.min(1, dt * 2.4);
      cw.neck.rotation.x = cw.headAngle;
      cw.tail.rotation.z = Math.sin(elapsed * 3.1 + mci * 1.7) * 0.26;
    }

    // Playful hopping meadow rabbits running around the green hills & east meadow
    for (var mri = 0; mri < meadowRabbits.length; mri++) {
      var rb = meadowRabbits[mri];
      rb.timer -= dt;
      var hopHeight = 0;
      var stretchY = 1.0;
      if (rb.mode === "hop") {
        var rdx = rb.tx - rb.x;
        var rdz = rb.tz - rb.z;
        var rdist = Math.hypot(rdx, rdz);
        if (rdist < 0.45 || rb.timer <= 0) {
          rb.mode = "pause";
          rb.timer = 0.8 + ((mri * 1.13 + elapsed * 0.3) % 1.8);
        } else {
          rb.x = Math.max(rb.minX, Math.min(rb.maxX, rb.x + (rdx / rdist) * rb.speed * dt));
          rb.z = Math.max(rb.minZ, Math.min(rb.maxZ, rb.z + (rdz / rdist) * rb.speed * dt));
          var rTargetYaw = Math.atan2(rdx, rdz);
          var rDiff = rTargetYaw - rb.yaw;
          while (rDiff > Math.PI) rDiff -= Math.PI * 2;
          while (rDiff < -Math.PI) rDiff += Math.PI * 2;
          rb.yaw += rDiff * Math.min(1, dt * 8.5);
          rb.hopPhase += dt * 10.5;
          var hs = Math.abs(Math.sin(rb.hopPhase));
          hopHeight = hs * 0.42;
          stretchY = 0.88 + hs * 0.28;
        }
      } else {
        if (rb.timer <= 0) {
          rb.mode = "hop";
          rb.timer = 1.8 + ((mri * 1.51 + elapsed * 0.4) % 2.8);
          var ra = Math.cos(elapsed * 1.37 + mri * 2.93) * 3.14159;
          var rr = 2.8 + ((mri * 2.3 + elapsed * 0.7) % 6.0);
          rb.tx = Math.max(rb.minX, Math.min(rb.maxX, rb.x + Math.cos(ra) * rr));
          rb.tz = Math.max(rb.minZ, Math.min(rb.maxZ, rb.z + Math.sin(ra) * rr));
        }
      }
      rb.root.position.set(rb.x, wheatTerrainHeight(rb.x, rb.z) + hopHeight, rb.z);
      rb.root.rotation.y = rb.yaw;
      var sXZ = 1.0 / Math.sqrt(stretchY);
      rb.model.scale.set(sXZ, stretchY, sXZ);
      rb.model.rotation.x = rb.mode === "hop" ? Math.cos(rb.hopPhase) * -0.18 : 0.0;
      for (var re = 0; re < rb.ears.length; re++) {
        var earDir = re === 0 ? -1 : 1;
        rb.ears[re].rotation.x = rb.mode === "hop" ? -0.35 - hopHeight * 0.65 : -0.12 + Math.sin(elapsed * 7.0 + mri * 1.9 + re) * 0.14;
        rb.ears[re].rotation.z = earDir * -0.18;
      }
    }

    // Tossed wishing bottle arc
    if (tossedBottle) {
      tossedBottle.age += dt;
      var t = Math.min(1, tossedBottle.age / tossedBottle.dur);
      var bx = tossedBottle.sx + (tossedBottle.ex - tossedBottle.sx) * t;
      var bz = tossedBottle.sz + (tossedBottle.ez - tossedBottle.sz) * t;
      var by = tossedBottle.sy + (tossedBottle.ey - tossedBottle.sy) * t + Math.sin(t * Math.PI) * 3.8;
      tossedBottle.mesh.position.set(bx, by, bz);
      tossedBottle.mesh.rotation.x += dt * 7;
      tossedBottle.mesh.rotation.z += dt * 4;
      if (t >= 1) {
        spawnStarBurst(tossedBottle.ex, 0.85, tossedBottle.ez, 34);
        fxRoot.remove(tossedBottle.mesh);
        tossedBottle = null;
      }
    }

    // Particles
    for (var k = particles.length - 1; k >= 0; k--) {
      var pt = particles[k];
      pt.age += dt;
      if (pt.age >= pt.life) {
        fxRoot.remove(pt.mesh);
        particles.splice(k, 1);
        continue;
      }
      pt.vy -= (pt.gravity || 6.5) * dt;
      pt.mesh.position.x += pt.vx * dt;
      pt.mesh.position.y += pt.vy * dt;
      pt.mesh.position.z += pt.vz * dt;
      pt.mesh.rotation.x += dt * 5;
      pt.mesh.rotation.y += dt * 4;
      var sc = Math.max(0.01, 1 - pt.age / pt.life);
      pt.mesh.scale.set(sc, sc, sc);
    }

    projectLabels(questStage);
  }

  function resize() {
    var w = container.clientWidth || window.innerWidth;
    var h = Math.max(1, container.clientHeight || window.innerHeight);
    var aspect = w / h;
    camera.fov = aspect < 0.78 ? 58 : 45;
    camera.aspect = aspect;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  }

  function renderFrame() {
    renderer.render(scene, camera);
  }

  function captureSnapshotDataUrl() {
    renderer.render(scene, camera);
    return renderer.domElement.toDataURL("image/png");
  }

  function getLamuPos() {
    var dist = Math.hypot(lamuState.x - playerState.x, lamuState.z - playerState.z);
    return {
      x: Number(lamuState.x.toFixed(2)),
      y: Number(lamuState.y.toFixed(2)),
      z: Number(lamuState.z.toFixed(2)),
      distToPlayer: Number(dist.toFixed(2)),
    };
  }

  function getPlayerRot() {
    if (!playerRoot) {
      return { x: 0, y: Number(playerState.yaw.toFixed(3)), z: 0 };
    }
    return {
      x: Number(playerRoot.rotation.x.toFixed(3)),
      y: Number(playerRoot.rotation.y.toFixed(3)),
      z: Number(playerRoot.rotation.z.toFixed(3)),
    };
  }

  return {
    renderer: renderer,
    scene: scene,
    camera: camera,
    webglMode: webglMode,
    playerState: playerState,
    initCharacters: initCharacters,
    preloadAllScenes: preloadAllScenes,
    loadScene: loadScene,
    teleportToZone: teleportToZone,
    getSceneId: function () { return activeZone; },
    getActiveZone: function () { return activeZone; },
    setTimeOfDay: setTimeOfDay,
    getTimeOfDay: function () { return timeOfDay; },
    setWeather: setWeather,
    getWeather: function () { return weather; },
    getWaterProximity: getWaterProximity,
    pickInteractiveProp: pickInteractiveProp,
    triggerPropById: triggerPropById,
    getInteractivePropIds: getInteractivePropIds,
    getDoorStates: getDoorStates,
    applyOutfit: applyOutfit,
    getOutfitId: function () { return activeOutfitId; },
    resolveCollisions: resolveCollisions,
    getNearestInteractable: getNearestInteractable,
    updateClueVisibility: updateClueVisibility,
    playWishEffect: playWishEffect,
    celebrateAtPlayer: celebrateAtPlayer,
    stepAnimation: stepAnimation,
    getLamuPos: getLamuPos,
    getPlayerRot: getPlayerRot,
    resetLamuToPlayer: resetLamuToPlayer,
    resize: resize,
    renderFrame: renderFrame,
    captureSnapshotDataUrl: captureSnapshotDataUrl,
  };
}
