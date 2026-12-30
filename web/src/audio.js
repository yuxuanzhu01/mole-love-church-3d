/**
 * Authentic 2D Mole's World (摩尔庄园) BGM & v4 Spatial Nature Ambience / Foley SFX Engine.
 *
 * BGM: Plays ONLY the REAL classic 2D Mole's World scene MP3 recordings sourced from
 * museum.61player.com (zero composed/original synthetic BGM!):
 *   - plaza  (爱心教堂广场, map 2):   BGM_001g.mp3 + soft ambient FX_002.mp3
 *   - church (爱心教堂内部, map 18):  BGM_009.mp3
 *   - police (摩尔庄园警署, map 44):  BGM_002.mp3
 *   - press  (摩尔报社, map 45):      BGM_002.mp3
 *   - guide  (爱心向导社, map 46):    BGM_002.mp3
 *
 * Spatial Ambience & Foley SFX (procedural Web Audio API):
 *   - Proximity-reactive flowing stream & wishing fountain water loop
 *   - Weather-reactive rain loop (muffled lowpass when inside buildings)
 *   - Morning/Daytime sunny plaza birdsong & Nighttime crickets
 *   - Surface-aware footsteps (stone / wood / grass + rainy splash)
 *   - Hinged door creak + latch & 11 clickable prop sound effects
 */

var sfxCtx = null;
var enabled = true;
var unlocked = false;
var currentSceneId = "plaza";
var currentMainKey = "";
var currentAmbKey = "";

var TRACK_META = {
  plaza: {
    sceneId: "plaza",
    mainKey: "BGM_001g",
    ambientKey: "FX_002",
    mainVol: 0.54,
    ambientVol: 0.18,
    title: "2D 原版 · 爱心广场 (BGM_001g)",
    shortTitle: "原版·爱心广场",
  },
  church: {
    sceneId: "church",
    mainKey: "BGM_009",
    ambientKey: "",
    mainVol: 0.56,
    ambientVol: 0.0,
    title: "2D 原版 · 爱心教堂 (BGM_009)",
    shortTitle: "原版·爱心教堂",
  },
  police: {
    sceneId: "police",
    mainKey: "BGM_002",
    ambientKey: "",
    mainVol: 0.52,
    ambientVol: 0.0,
    title: "2D 原版 · 摩尔警署 (BGM_002)",
    shortTitle: "原版·室内主题",
  },
  press: {
    sceneId: "press",
    mainKey: "BGM_002",
    ambientKey: "",
    mainVol: 0.52,
    ambientVol: 0.0,
    title: "2D 原版 · 摩尔报社 (BGM_002)",
    shortTitle: "原版·室内主题",
  },
  guide: {
    sceneId: "guide",
    mainKey: "BGM_002",
    ambientKey: "",
    mainVol: 0.52,
    ambientVol: 0.0,
    title: "2D 原版 · 爱心向导社 (BGM_002)",
    shortTitle: "原版·室内主题",
  },
};

var audioPool = {};
var fadeTimers = {};

// Procedural ambience audio graph state
var noiseBuffer = null;
var ambGraph = {
  ready: false,
  waterGain: null,
  waterFilter: null,
  rainGain: null,
  rainFilter: null,
};
var birdTimer = 2.4;
var cricketTimer = 3.0;
var ambPhase = 0;

function resolveMp3Src(key) {
  if (window.__INLINE_AUDIO_MP3__ && window.__INLINE_AUDIO_MP3__[key]) {
    return window.__INLINE_AUDIO_MP3__[key];
  }
  return "./assets/audio/" + key + ".mp3";
}

function getAudioEl(key) {
  if (!key) return null;
  if (!audioPool[key]) {
    try {
      var el = new Audio();
      el.loop = true;
      el.preload = "auto";
      el.volume = 0;
      el.src = resolveMp3Src(key);
      audioPool[key] = el;
    } catch (e) {
      return null;
    }
  }
  return audioPool[key];
}

function fadeAudio(key, targetVol, durationMs, pauseAtZero) {
  var el = audioPool[key];
  if (!el) return;
  if (fadeTimers[key]) {
    clearInterval(fadeTimers[key]);
    fadeTimers[key] = null;
  }
  var startVol = typeof el.volume === "number" ? el.volume : 0;
  var steps = Math.max(1, Math.round((durationMs || 420) / 30));
  var step = 0;

  if (targetVol > 0.001 && el.paused && enabled) {
    try {
      var p = el.play();
      if (p && typeof p.catch === "function") {
        p.catch(function () {});
      }
    } catch (e) {
      // Ignore autoplay block until gesture
    }
  }

  fadeTimers[key] = setInterval(function () {
    step++;
    var t = Math.min(1, step / steps);
    var v = startVol + (targetVol - startVol) * t;
    try {
      el.volume = Math.max(0, Math.min(1, v));
    } catch (e) {
      // Ignore iOS volume restrictions
    }
    if (t >= 1) {
      clearInterval(fadeTimers[key]);
      fadeTimers[key] = null;
      if (pauseAtZero && targetVol <= 0.001) {
        try {
          el.pause();
        } catch (e) {
          // Ignore
        }
      }
    }
  }, 30);
}

function syncAudioState(fadeMs) {
  var meta = TRACK_META[currentSceneId] || TRACK_META.plaza;
  var dur = typeof fadeMs === "number" ? fadeMs : 450;

  if (!enabled) {
    var allKeys = Object.keys(audioPool);
    for (var i = 0; i < allKeys.length; i++) {
      fadeAudio(allKeys[i], 0, 220, true);
    }
    if (ambGraph.ready && sfxCtx) {
      try {
        ambGraph.waterGain.gain.setTargetAtTime(0.0, sfxCtx.currentTime, 0.08);
        ambGraph.rainGain.gain.setTargetAtTime(0.0, sfxCtx.currentTime, 0.08);
      } catch (e) {}
    }
    return;
  }

  if (!unlocked) return;

  if (currentMainKey && currentMainKey !== meta.mainKey) {
    fadeAudio(currentMainKey, 0, dur, true);
  }
  currentMainKey = meta.mainKey;
  var mainEl = getAudioEl(meta.mainKey);
  if (mainEl) {
    fadeAudio(meta.mainKey, meta.mainVol, dur, false);
  }

  if (currentAmbKey && currentAmbKey !== meta.ambientKey) {
    fadeAudio(currentAmbKey, 0, dur, true);
  }
  currentAmbKey = meta.ambientKey || "";
  if (currentAmbKey) {
    var ambEl = getAudioEl(currentAmbKey);
    if (ambEl) {
      fadeAudio(currentAmbKey, meta.ambientVol, dur, false);
    }
  }
}

export function setBgmScene(sceneId) {
  var target = TRACK_META[sceneId] ? sceneId : "plaza";
  currentSceneId = target;
  var meta = TRACK_META[target];
  getAudioEl(meta.mainKey);
  if (meta.ambientKey) getAudioEl(meta.ambientKey);
  syncAudioState(450);
  return getBgmTrack();
}

export function getBgmTrack() {
  var meta = TRACK_META[currentSceneId] || TRACK_META.plaza;
  var el = audioPool[meta.mainKey];
  var running = Boolean(enabled && unlocked && el && !el.paused);
  return {
    sceneId: meta.sceneId,
    trackId: meta.mainKey,
    title: meta.title,
    shortTitle: meta.shortTitle,
    enabled: enabled,
    running: running,
  };
}

// ---------------------------------------------------------------------------
// Web Audio Context + Noise Buffer + Ambience Loops
// ---------------------------------------------------------------------------
function ensureSfxCtx() {
  if (!enabled) return null;
  if (!sfxCtx) {
    var AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;
    try {
      sfxCtx = new AudioCtx();
    } catch (e) {
      return null;
    }
  }
  if (sfxCtx.state === "suspended") {
    try {
      sfxCtx.resume();
    } catch (e) {
      // Ignore until gesture
    }
  }
  return sfxCtx;
}

function getNoiseBuffer(ac) {
  if (noiseBuffer) return noiseBuffer;
  var len = Math.floor(ac.sampleRate * 2.5);
  var buf = ac.createBuffer(1, len, ac.sampleRate);
  var ch = buf.getChannelData(0);
  // Soft pink-tinted noise for natural water & rain texture
  var b0 = 0;
  var b1 = 0;
  var b2 = 0;
  for (var i = 0; i < len; i++) {
    var w = Math.random() * 2 - 1;
    b0 = 0.997 * b0 + w * 0.029;
    b1 = 0.985 * b1 + w * 0.032;
    b2 = 0.950 * b2 + w * 0.048;
    ch[i] = Math.max(-1, Math.min(1, (b0 + b1 + b2 + w * 0.18) * 1.4));
  }
  noiseBuffer = buf;
  return buf;
}

function ensureAmbienceGraph(ac) {
  if (ambGraph.ready || !ac) return;
  try {
    var buf = getNoiseBuffer(ac);

    // 1. Flowing water loop (stream + fountain)
    var wSrc = ac.createBufferSource();
    wSrc.buffer = buf;
    wSrc.loop = true;
    var wBp = ac.createBiquadFilter();
    wBp.type = "bandpass";
    wBp.frequency.value = 920;
    wBp.Q.value = 0.85;
    var wGain = ac.createGain();
    wGain.gain.value = 0.0;
    wSrc.connect(wBp);
    wBp.connect(wGain);
    wGain.connect(ac.destination);
    wSrc.start();

    // 2. Rain ambience loop
    var rSrc = ac.createBufferSource();
    rSrc.buffer = buf;
    rSrc.loop = true;
    var rHp = ac.createBiquadFilter();
    rHp.type = "highpass";
    rHp.frequency.value = 340;
    var rLp = ac.createBiquadFilter();
    rLp.type = "lowpass";
    rLp.frequency.value = 2600;
    var rGain = ac.createGain();
    rGain.gain.value = 0.0;
    rSrc.connect(rHp);
    rHp.connect(rLp);
    rLp.connect(rGain);
    rGain.connect(ac.destination);
    rSrc.start();

    ambGraph.waterGain = wGain;
    ambGraph.waterFilter = wBp;
    ambGraph.rainGain = rGain;
    ambGraph.rainFilter = rLp;
    ambGraph.ready = true;
  } catch (e) {
    // Ignore on restricted environments
  }
}

function playTone(freq, duration, type, volume, delay, endFreq) {
  var ac = ensureSfxCtx();
  if (!ac) return;
  var now = ac.currentTime + (delay || 0);
  var osc = ac.createOscillator();
  var gain = ac.createGain();
  osc.type = type || "sine";
  osc.frequency.setValueAtTime(freq, now);
  if (endFreq) {
    osc.frequency.exponentialRampToValueAtTime(Math.max(40, endFreq), now + duration);
  }
  gain.gain.setValueAtTime(0.0001, now);
  gain.gain.linearRampToValueAtTime(volume || 0.08, now + 0.018);
  gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
  osc.connect(gain);
  gain.connect(ac.destination);
  osc.start(now);
  osc.stop(now + duration + 0.03);
}

function playNoiseBurst(duration, filterType, freq, q, volume, delay) {
  var ac = ensureSfxCtx();
  if (!ac) return;
  var now = ac.currentTime + (delay || 0);
  var src = ac.createBufferSource();
  src.buffer = getNoiseBuffer(ac);
  var flt = ac.createBiquadFilter();
  flt.type = filterType || "bandpass";
  flt.frequency.setValueAtTime(freq || 1200, now);
  flt.Q.setValueAtTime(q || 1.2, now);
  var gain = ac.createGain();
  gain.gain.setValueAtTime(0.0001, now);
  gain.gain.linearRampToValueAtTime(volume || 0.04, now + 0.012);
  gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
  src.connect(flt);
  flt.connect(gain);
  gain.connect(ac.destination);
  var offset = Math.random() * 1.4;
  src.start(now, offset, duration + 0.04);
}

function playBirdChirp() {
  var base = 2250 + Math.random() * 750;
  var vol = 0.016 + Math.random() * 0.01;
  playTone(base, 0.085, "sine", vol, 0, base * 1.38);
  playTone(base * 1.28, 0.11, "sine", vol * 0.85, 0.11, base * 0.96);
  if (Math.random() < 0.45) {
    playTone(base * 1.05, 0.09, "sine", vol * 0.72, 0.25, base * 1.45);
  }
}

function playCricketChirp() {
  var base = 4200 + Math.random() * 350;
  for (var i = 0; i < 3; i++) {
    playTone(base, 0.038, "sine", 0.007, i * 0.055, base + 120);
  }
}

/**
 * Per-frame spatial ambience updater:
 *   env = { zoneId, timeOfDay, weather, waterProximity }
 */
export function updateAmbience(dt, env) {
  if (!enabled || !unlocked) return;
  var ac = ensureSfxCtx();
  if (!ac || ac.state !== "running") return;
  ensureAmbienceGraph(ac);
  if (!ambGraph.ready) return;

  var zoneId = (env && env.zoneId) || "plaza";
  var timeOfDay = (env && env.timeOfDay) || "day";
  var weather = (env && env.weather) || "sunny";
  var waterProx = env && typeof env.waterProximity === "number" ? Math.max(0, Math.min(1, env.waterProximity)) : 0;
  var indoors = zoneId !== "plaza";

  ambPhase += dt;
  var now = ac.currentTime;

  // Flowing water (stream + wishing pool)
  var waterLfo = 0.88 + Math.sin(ambPhase * 1.9) * 0.12;
  var targetWater = waterProx * (indoors ? 0.018 : 0.11) * waterLfo;
  ambGraph.waterGain.gain.setTargetAtTime(targetWater, now, 0.16);
  ambGraph.waterFilter.frequency.setTargetAtTime(indoors ? 460 : 780 + waterProx * 460 + Math.sin(ambPhase * 1.3) * 90, now, 0.2);

  // Rain loop (muffled lowpass when inside buildings!)
  var targetRain = weather === "rainy" ? (indoors ? 0.038 : 0.115) : 0.0;
  ambGraph.rainGain.gain.setTargetAtTime(targetRain, now, 0.22);
  ambGraph.rainFilter.frequency.setTargetAtTime(indoors ? 600 : 2750, now, 0.22);

  // Periodic outdoor birds (morning/day sunny) or crickets (night sunny)
  if (!indoors && weather === "sunny") {
    if (timeOfDay === "morning" || timeOfDay === "day") {
      birdTimer -= dt;
      if (birdTimer <= 0) {
        playBirdChirp();
        birdTimer = (timeOfDay === "morning" ? 2.6 : 3.4) + Math.random() * 3.1;
      }
    } else if (timeOfDay === "night") {
      cricketTimer -= dt;
      if (cricketTimer <= 0) {
        playCricketChirp();
        cricketTimer = 3.2 + Math.random() * 3.0;
      }
    }
  }
}

export function unlockAudio() {
  unlocked = true;
  var ac = ensureSfxCtx();
  if (ac) ensureAmbienceGraph(ac);
  syncAudioState(350);
}

export function setSoundEnabled(on) {
  enabled = Boolean(on);
  if (enabled) {
    unlocked = true;
    var ac = ensureSfxCtx();
    if (ac) ensureAmbienceGraph(ac);
    syncAudioState(280);
  } else {
    syncAudioState(180);
  }
}

export function isSoundEnabled() {
  return enabled;
}

export function playStep(surface, isRainy) {
  var sf = surface || "stone";
  if (sf === "wood") {
    playTone(142 + Math.random() * 28, 0.075, "triangle", 0.034, 0, 78);
    playNoiseBurst(0.035, "bandpass", 650, 2.2, 0.016, 0);
  } else if (sf === "grass") {
    playNoiseBurst(0.08, "bandpass", 1350 + Math.random() * 320, 1.1, 0.026, 0);
    playTone(130 + Math.random() * 20, 0.045, "sine", 0.012, 0, 95);
  } else {
    // stone / cobble
    playTone(210 + Math.random() * 48, 0.055, "triangle", 0.026, 0, 118);
    playNoiseBurst(0.028, "highpass", 1600, 1.0, 0.012, 0);
  }
  if (isRainy && sf !== "wood") {
    playNoiseBurst(0.07, "bandpass", 2200 + Math.random() * 500, 1.4, 0.024, 0.01);
  }
}

export function playDoorSwing(isOpening) {
  if (isOpening) {
    playTone(240, 0.19, "triangle", 0.024, 0, 325);
    playNoiseBurst(0.08, "bandpass", 720, 3.0, 0.016, 0.02);
    playTone(520, 0.05, "sine", 0.02, 0.0, 410);
  } else {
    playTone(300, 0.17, "triangle", 0.02, 0, 205);
    playTone(165, 0.06, "triangle", 0.026, 0.14, 92);
  }
}

export function playJump() {
  playTone(280, 0.14, "sine", 0.06, 0, 520);
}

export function playInteract() {
  playTone(587.33, 0.11, "sine", 0.06, 0);
  playTone(880, 0.16, "sine", 0.055, 0.06);
}

export function playWishHarp() {
  var notes = [523.25, 659.25, 783.99, 1046.5, 1318.51, 1567.98];
  for (var i = 0; i < notes.length; i++) {
    playTone(notes[i], 0.55, "sine", 0.065, i * 0.08);
  }
}

export function playChurchBell() {
  playTone(523.25, 1.5, "sine", 0.08, 0);
  playTone(1046.5, 0.95, "triangle", 0.032, 0);
  playTone(1568.0, 0.65, "sine", 0.02, 0.02);
}

export function playStampFanfare() {
  var chord = [523.25, 659.25, 783.99, 1046.5];
  for (var i = 0; i < chord.length; i++) {
    playTone(chord[i], 0.34, "triangle", 0.06, i * 0.09);
  }
}

export function playDoorChime() {
  playTone(440, 0.16, "sine", 0.05, 0);
  playTone(554.37, 0.18, "sine", 0.05, 0.09);
  playTone(659.25, 0.24, "sine", 0.055, 0.18);
}

export function playPropSfx(type) {
  if (type === "bell") {
    playChurchBell();
  } else if (type === "mailbox") {
    playTone(210, 0.07, "triangle", 0.04, 0, 140);
    playTone(660, 0.12, "sine", 0.05, 0.07);
    playTone(880, 0.16, "sine", 0.045, 0.14);
  } else if (type === "pumpkin") {
    playTone(195, 0.16, "sine", 0.065, 0, 440);
    playTone(430, 0.14, "sine", 0.05, 0.13, 250);
  } else if (type === "splash") {
    playNoiseBurst(0.22, "bandpass", 1550, 0.9, 0.055, 0);
    playTone(620, 0.1, "sine", 0.032, 0.04, 980);
    playTone(840, 0.12, "sine", 0.028, 0.11, 1280);
  } else if (type === "lamu") {
    playTone(640, 0.1, "sine", 0.055, 0, 980);
    playTone(820, 0.13, "sine", 0.055, 0.1, 1240);
  } else if (type === "lamp") {
    playNoiseBurst(0.03, "highpass", 2400, 1.5, 0.035, 0);
    playTone(540, 0.18, "sine", 0.036, 0.02, 720);
  } else if (type === "bench") {
    playTone(160, 0.11, "triangle", 0.032, 0, 125);
    playTone(523.25, 0.24, "sine", 0.035, 0.06);
    playTone(659.25, 0.26, "sine", 0.032, 0.13);
  } else if (type === "chandelier") {
    var chimes = [1046.5, 1318.5, 1568.0, 2093.0];
    for (var i = 0; i < chimes.length; i++) {
      playTone(chimes[i], 0.42, "sine", 0.034, i * 0.055);
    }
  } else if (type === "trophy") {
    playTone(880, 0.22, "triangle", 0.05, 0);
    playTone(1318.5, 0.36, "sine", 0.055, 0.08);
  } else if (type === "typewriter") {
    for (var t = 0; t < 4; t++) {
      playNoiseBurst(0.025, "highpass", 2100 + t * 180, 2.0, 0.038, t * 0.065);
    }
    playTone(1760, 0.38, "sine", 0.048, 0.28);
  } else if (type === "lullaby") {
    var box = [783.99, 987.77, 1174.66, 1567.98];
    for (var m = 0; m < box.length; m++) {
      playTone(box[m], 0.38, "sine", 0.04, m * 0.12);
    }
  } else {
    playInteract();
  }
}
