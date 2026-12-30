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
    wheatBase: 0x996518,
    wheatTip: 0xf5c84c,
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
    wheatBase: 0x9e6a16,
    wheatTip: 0xf7cc46,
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
    wheatBase: 0x874512,
    wheatTip: 0xffa638,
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
    wheatBase: 0x2f344c,
    wheatTip: 0x6f7c9e,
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
  dirLight.shadow.bias = -0.0004;
  dirLight.shadow.normalBias = 0.025;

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
      // 4. East meadow lush lawn across the wooden arch bridge (x: 30.65..38.15, z: -7.7..10.3)
      { x0: 30.8, x1: 37.8, z0: -7.4, z1: 10.0, yFixed: 0.26, n: 340, skipBridgeLanding: true },
      // 5. South green lawn verge right outside the plaza cobble border before the wheat fields
      { x0: -26.0, x1: 24.4, z0: 14.3, z1: 16.0, yFixed: 0.0, n: 260 },
    ];

    // Add a lush south green grass verge plane right outside the plaza edge so grass sits on green turf
    var vergeMat = new THREE.MeshStandardMaterial({ color: 0x4b9432, roughness: 0.9, envMapIntensity: TOD_PRESETS.day.envInt });
    allPbrMats.push(vergeMat);
    var vergeMesh = new THREE.Mesh(new THREE.PlaneGeometry(56.0, 2.4), vergeMat);
    vergeMesh.rotation.x = -Math.PI / 2;
    vergeMesh.position.set(-0.9, -0.01, 15.2);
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

  // --- Endless Layered Golden Wheat Sea with Rolling Wind Waves (风吹麦浪) ---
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

  function wheatTerrainHeight(wx, wz) {
    // Smooth layered terraced rolling hills rising progressively away from the plaza
    var southDist = Math.max(0, wz - 15.8);
    var eastDist = Math.max(0, wx - 37.6);
    var d = Math.max(southDist, eastDist);
    // Progressive terraced steps + soft countryside rolling hills
    var tier = d * 0.085 + Math.sin(d * 0.14) * 0.42;
    var roll = Math.sin(wx * 0.055 + 0.6) * Math.cos(wz * 0.048) * Math.min(2.6, d * 0.055);
    var terraceRipple = Math.floor(d / 11.5) * 0.45 + Math.min(1.0, (d % 11.5) / 2.6) * 0.45;
    return -0.04 + tier + roll + terraceRipple * 0.45;
  }

  function buildWheatSea() {
    if (wheatBuilt) return;
    wheatBuilt = true;
    var wr = seededRand(7788);

    // 1. Progressive layered rolling golden wheat terrain stretching south & east to the horizon
    function makeWheatHillPatch(cx, cz, width, depth, segX, segZ) {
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
          "  float wave1 = sin(uTime * 1.75 * uWind - vWorldPos.x * 0.13 - vWorldPos.z * 0.17);" +
          "  float wave2 = sin(uTime * 2.5 * uWind + vWorldPos.x * 0.08 - vWorldPos.z * 0.24) * 0.45;" +
          "  float crest = clamp((wave1 + wave2) * 0.36 + 0.52, 0.0, 1.0);" +
          "  float furrow = 0.90 + 0.10 * sin(vWorldPos.z * 0.75 + sin(vWorldPos.x * 0.12) * 1.4);" +
          "  float slopeLit = 0.72 + 0.28 * clamp(dot(vNormalW, normalize(vec3(0.4, 0.85, 0.35))), 0.0, 1.0);" +
          "  vec3 col = mix(uBaseColor * 1.08, uTipColor * 0.96, crest * 0.72 + 0.18) * furrow * slopeLit * uBrightness;" +
          "  col += uSunColor * pow(crest, 3.0) * 0.14 * uBrightness;" +
          "  float fogF = 1.0 - exp(-uFogDensity * uFogDensity * vFogDepth * vFogDepth);" +
          "  col = mix(col, uFogColor, clamp(fogF, 0.0, 0.92));" +
          "  gl_FragColor = vec4(col, 1.0);" +
          "}",
      });
      var m = new THREE.Mesh(geo, mat);
      m.position.set(cx, 0, cz);
      grassRoot.add(m);
    }

    // Endless south wheat sea (opposite the plaza buildings, z = 15.6 -> 118, x = -95 -> 105)
    makeWheatHillPatch(4.0, 66.8, 200.0, 102.4, 52, 40);
    // East outer wheat hills beyond the riverbank meadow (x = 37.8 -> 115, z = -28 -> 45)
    makeWheatHillPatch(76.4, 8.5, 77.2, 73.0, 26, 24);

    // 2. ~4,500 Instanced Swaying Golden Wheat Stalks with Plump Ear Heads (风吹麦浪!)
    var wPos = [];
    var wUv = [];
    var stalkAngles = [0.0, 1.15, 2.25];
    for (var sb = 0; sb < stalkAngles.length; sb++) {
      var ang = stalkAngles[sb];
      var ox = (sb - 1) * 0.08;
      var oz = ((sb % 2) * 2 - 1) * 0.06;
      var ca = Math.cos(ang);
      var sa = Math.sin(ang);
      var sw = 0.036;
      var sh = 0.78 + (sb % 3) * 0.14;
      var headW = 0.062; // plump golden wheat ear top!
      var lean = 0.14;
      // Stem quad (0 -> 0.62) + plump golden wheat ear (0.62 -> 1.0)
      var x0L = ox - ca * sw, z0L = oz - sa * sw;
      var x0R = ox + ca * sw, z0R = oz + sa * sw;
      var x1L = ox - ca * sw * 0.8 + sa * lean * 0.4, z1L = oz - sa * sw * 0.8 - ca * lean * 0.4;
      var x1R = ox + ca * sw * 0.8 + sa * lean * 0.4, z1R = oz + sa * sw * 0.8 - ca * lean * 0.4;
      var x2L = ox - ca * headW + sa * lean * 0.8, z2L = oz - sa * headW - ca * lean * 0.8;
      var x2R = ox + ca * headW + sa * lean * 0.8, z2R = oz + sa * headW - ca * lean * 0.8;
      var xt = ox + sa * lean * 1.25, zt = oz - ca * lean * 1.25;

      wPos.push(
        x0L, 0, z0L, x0R, 0, z0R, x1R, sh * 0.56, z1R,
        x0L, 0, z0L, x1R, sh * 0.56, z1R, x1L, sh * 0.56, z1L,
        x1L, sh * 0.56, z1L, x1R, sh * 0.56, z1R, x2R, sh * 0.82, z2R,
        x1L, sh * 0.56, z1L, x2R, sh * 0.82, z2R, x2L, sh * 0.82, z2L,
        x2L, sh * 0.82, z2L, x2R, sh * 0.82, z2R, xt, sh, zt
      );
      wUv.push(
        0, 0, 1, 0, 1, 0.56,
        0, 0, 1, 0.56, 0, 0.56,
        0, 0.56, 1, 0.56, 1, 0.82,
        0, 0.56, 1, 0.82, 0, 0.82,
        0, 0.82, 1, 0.82, 0.5, 1.0
      );
    }
    var wheatGeo = new THREE.BufferGeometry();
    wheatGeo.setAttribute("position", new THREE.Float32BufferAttribute(wPos, 3));
    wheatGeo.setAttribute("uv", new THREE.Float32BufferAttribute(wUv, 2));
    wheatGeo.computeVertexNormals();

    var wheatMat = new THREE.ShaderMaterial({
      uniforms: wheatUniforms,
      side: THREE.DoubleSide,
      vertexShader:
        "uniform float uTime; uniform float uWind;" +
        "varying float vH; varying float vCrest; varying float vVar; varying float vFogDepth;" +
        "void main(){" +
        "  vH = uv.y;" +
        "  vec4 wb = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);" +
        "  float wave1 = sin(uTime * 1.75 * uWind - wb.x * 0.13 - wb.z * 0.17);" +
        "  float wave2 = sin(uTime * 2.5 * uWind + wb.x * 0.08 - wb.z * 0.24) * 0.45;" +
        "  float gust = (wave1 + wave2) * 0.55 + 0.35;" +
        "  float bend = vH * vH;" +
        "  vec4 wp = instanceMatrix * vec4(position, 1.0);" +
        "  wp.x += gust * 0.34 * uWind * bend;" +
        "  wp.z += (gust * 0.22 + cos(uTime * 1.4 + wb.x * 0.2) * 0.06) * uWind * bend;" +
        "  wp.y -= abs(gust) * 0.08 * bend;" +
        "  vCrest = clamp((wave1 + wave2) * 0.38 + 0.5, 0.0, 1.0);" +
        "  vVar = fract(sin(dot(wb.xz, vec2(17.13, 91.7))) * 43758.5453);" +
        "  vec4 mv = viewMatrix * wp;" +
        "  vFogDepth = -mv.z;" +
        "  gl_Position = projectionMatrix * mv;" +
        "}",
      fragmentShader:
        "uniform vec3 uBaseColor; uniform vec3 uTipColor; uniform vec3 uSunColor; uniform vec3 uFogColor; uniform float uFogDensity; uniform float uBrightness;" +
        "varying float vH; varying float vCrest; varying float vVar; varying float vFogDepth;" +
        "void main(){" +
        "  vec3 col = mix(uBaseColor, uTipColor, pow(vH, 0.72));" +
        "  col *= (0.86 + vVar * 0.24) * uBrightness;" +
        "  col += uSunColor * pow(vCrest, 2.2) * vH * 0.26 * uBrightness;" +
        "  float fogF = 1.0 - exp(-uFogDensity * uFogDensity * vFogDepth * vFogDepth);" +
        "  col = mix(col, uFogColor, clamp(fogF, 0.0, 0.90));" +
        "  gl_FragColor = vec4(col, 1.0);" +
        "}",
    });

    var wSpots = [];
    // Progressive density tiers: lush dense foreground -> layered mid-ground -> sweeping wide far rows!
    var wTiers = [
      { x0: -32, x1: 36, z0: 16.0, z1: 27.5, n: 1700, sMin: 0.95, sMax: 1.35 },
      { x0: -50, x1: 54, z0: 27.5, z1: 44.0, n: 1500, sMin: 1.20, sMax: 1.65 },
      { x0: -70, x1: 74, z0: 44.0, z1: 68.0, n: 900, sMin: 1.55, sMax: 2.15 },
      // East sweeping wheat hills beyond east riverbank lawn
      { x0: 38.4, x1: 68.0, z0: -16.0, z1: 24.0, n: 650, sMin: 1.05, sMax: 1.55 },
    ];
    for (var wt = 0; wt < wTiers.length; wt++) {
      var tr = wTiers[wt];
      for (var wi = 0; wi < tr.n; wi++) {
        var wx = tr.x0 + wr() * (tr.x1 - tr.x0);
        var wz = tr.z0 + wr() * (tr.z1 - tr.z0);
        var wy = wheatTerrainHeight(wx, wz);
        wSpots.push({
          x: wx,
          y: wy,
          z: wz,
          rotY: wr() * Math.PI * 2,
          scale: tr.sMin + wr() * (tr.sMax - tr.sMin),
        });
      }
    }

    var wheatMesh = new THREE.InstancedMesh(wheatGeo, wheatMat, wSpots.length);
    var wDummy = new THREE.Object3D();
    for (var j = 0; j < wSpots.length; j++) {
      var ws = wSpots[j];
      wDummy.position.set(ws.x, ws.y, ws.z);
      wDummy.rotation.set(0, ws.rotY, 0);
      wDummy.scale.set(ws.scale, ws.scale, ws.scale);
      wDummy.updateMatrix();
      wheatMesh.setMatrixAt(j, wDummy.matrix);
    }
    wheatMesh.instanceMatrix.needsUpdate = true;
    wheatMesh.frustumCulled = false;
    grassRoot.add(wheatMesh);

    // 3. Rustic wooden split-rail fence along south plaza border overlooking the wheat sea
    var fenceWoodMat = new THREE.MeshStandardMaterial({ color: 0x8d5b32, roughness: 0.85, envMapIntensity: 0.14 });
    var hayMat = new THREE.MeshStandardMaterial({ color: 0xe6b43c, roughness: 0.9, envMapIntensity: 0.14 });
    var bandMat = new THREE.MeshStandardMaterial({ color: 0x7a481c, roughness: 0.85, envMapIntensity: 0.14 });
    allPbrMats.push(fenceWoodMat, hayMat, bandMat);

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

    // 4. Cozy rolled golden hay bales nestled in the near wheat terrace
    var baleCoords = [
      [-14.5, 20.5, 0.4],
      [14.8, 22.0, -0.5],
      [41.5, 6.5, 0.9],
    ];
    var baleGeo = new THREE.CylinderGeometry(0.85, 0.85, 1.35, 14);
    baleGeo.rotateZ(Math.PI / 2);
    var baleRingGeo = new THREE.TorusGeometry(0.86, 0.035, 6, 16);
    baleRingGeo.rotateY(Math.PI / 2);
    for (var bi = 0; bi < baleCoords.length; bi++) {
      var bc = baleCoords[bi];
      var bGrp = new THREE.Group();
      var by = wheatTerrainHeight(bc[0], bc[1]) + 0.75;
      bGrp.position.set(bc[0], by, bc[1]);
      bGrp.rotation.y = bc[2];
      var bm = new THREE.Mesh(baleGeo, hayMat);
      var br1 = new THREE.Mesh(baleRingGeo, bandMat);
      br1.position.x = -0.35;
      var br2 = new THREE.Mesh(baleRingGeo, bandMat);
      br2.position.x = 0.35;
      bGrp.add(bm, br1, br2);
      grassRoot.add(bGrp);
    }

    // 5. Distant spinning farm windmill perched on the golden wheat ridge!
    var wmGrp = new THREE.Group();
    var wmX = 11.5;
    var wmZ = 46.0;
    var wmY = wheatTerrainHeight(wmX, wmZ);
    wmGrp.position.set(wmX, wmY - 0.3, wmZ);
    wmGrp.rotation.y = -0.25;
    var wmWallMat = new THREE.MeshStandardMaterial({ color: 0xf0e1c4, roughness: 0.82, envMapIntensity: 0.14 });
    var wmRoofMat = new THREE.MeshStandardMaterial({ color: 0xc94238, roughness: 0.65, envMapIntensity: 0.14 });
    var wmSailMat = new THREE.MeshStandardMaterial({ color: 0xfff6e4, roughness: 0.78, side: THREE.DoubleSide, envMapIntensity: 0.14 });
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
      // Foreground & framing cartoon trees (x, y, z, rx, ry, rz, warm, count)
      { x: -25.4, y: 4.5, z: 1.8, rx: 2.3, ry: 1.8, rz: 2.3, warm: 0, count: 75 },
      { x: -24.4, y: 4.0, z: 7.8, rx: 2.0, ry: 1.6, rz: 2.0, warm: 1, count: 65 },
      { x: 30.2, y: 3.7, z: 10.6, rx: 1.8, ry: 1.5, rz: 1.8, warm: 0, count: 55 },
      { x: -27.4, y: 4.6, z: -11.5, rx: 1.9, ry: 1.6, rz: 1.9, warm: 1, count: 55 },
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

    // Endless rolling golden wheat sea uniforms & spinning windmill
    envState.wheatBase.lerp(tmpCol.setHex(tgt.wheatBase || 0x9e6a16), lk);
    envState.wheatTip.lerp(tmpCol.setHex(tgt.wheatTip || 0xf7cc46), lk);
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

    // Wind-swaying tree canopies, instanced leaf clusters & gently drifting leaves
    treeLeafUniforms.uTime.value = elapsed;
    treeLeafUniforms.uWind.value = 1.0 + rainFactor * 1.1;
    treeLeafUniforms.uBrightness.value = 0.68 + envState.hemiInt * 0.42;
    var windSwayAmp = 0.032 * (1.0 + rainFactor * 0.9);
    for (var tc = 0; tc < treeCanopies.length; tc++) {
      var can = treeCanopies[tc];
      can.obj.rotation.z = can.baseRotZ + Math.sin(elapsed * 1.55 + can.phase) * windSwayAmp;
      can.obj.rotation.x = can.baseRotX + Math.cos(elapsed * 1.2 + can.phase * 1.3) * windSwayAmp * 0.65;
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
