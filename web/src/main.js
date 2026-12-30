/**
 * Entry point for 摩尔庄园 3D 爱心教堂 v4 (Seamless Open-World, Xiaohongshu Mini-Tool & Web Preview).
 * Bootstrapped strictly via addEventListener with zero inline scripts.
 */
import * as THREE from "three";
import { createWorld } from "./world.js";
import { createControls } from "./controls.js";
import { createUI } from "./ui.js";
import {
  SCENE_LAYOUT,
  OUTFITS,
  STAMPS,
  buildNpcDialogue,
  getGroundHeight,
  getSurfaceType,
} from "./gameData.js";
import {
  initWindowLayout,
  enableKeepScreenOn,
  saveGameState,
  loadGameState,
  haptic,
} from "./xhsBridge.js";
import {
  unlockAudio,
  setSoundEnabled,
  isSoundEnabled,
  setBgmScene,
  getBgmTrack,
  updateAmbience,
  playStep,
  playDoorSwing,
  playPropSfx,
  playJump,
  playInteract,
  playWishHarp,
  playChurchBell,
  playStampFanfare,
  playDoorChime,
} from "./audio.js";

var STORAGE_KEY = "mole_love_church_v1_state";

var DEFAULT_STATE = {
  outfitId: "outfit_overalls",
  wishes: [],
  stamps: [],
  questStage: 0,
  beans: 500,
  bankClaimDate: "",
};

var TOD_LABELS = {
  morning: "清晨 · 晨光初照",
  day: "正午 · 晴空万里",
  sunset: "傍晚 · 暮色夕阳",
  night: "夜晚 · 繁星灯火",
};

function todayKey() {
  var d = new Date();
  return d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
}

function getOutfitName(outfitId) {
  for (var i = 0; i < OUTFITS.length; i++) {
    if (OUTFITS[i].id === outfitId) return OUTFITS[i].name;
  }
  return OUTFITS[0].name;
}

function bootstrap() {
  var viewport = document.getElementById("canvas-wrap");
  var joyArea = document.getElementById("joystick-area");
  var joyKnob = document.getElementById("joystick-knob");
  var retryBtn = document.getElementById("loading-retry");

  var state = {
    outfitId: DEFAULT_STATE.outfitId,
    wishes: [],
    stamps: [],
    questStage: 0,
    beans: DEFAULT_STATE.beans,
    bankClaimDate: "",
  };

  var lastNearest = null;
  var stepCooldown = 0;

  var ui;
  var world;
  var controls;

  function persist() {
    saveGameState(STORAGE_KEY, state);
    if (world && ui) {
      ui.updateHud(world.getActiveZone(), state);
    }
  }

  function awardStamp(stampId, msg) {
    if (state.stamps.indexOf(stampId) >= 0) return false;
    state.stamps.push(stampId);
    playStampFanfare();
    haptic("medium");
    if (world) world.celebrateAtPlayer([0xffd152, 0xff7eb6, 0x4fc3ff, 0x5be37d]);
    persist();
    ui.showToast((msg || "获得纪念印章") + " (" + state.stamps.length + "/" + STAMPS.length + ")");
    return true;
  }

  function awardBeans(n) {
    state.beans = (state.beans || 0) + n;
    persist();
  }

  function syncAudioUi() {
    var track = getBgmTrack();
    if (ui) {
      ui.updateBgmPill(track);
    }
    var sBtn = document.getElementById("btn-sound");
    if (sBtn) {
      if (track.enabled) sBtn.classList.remove("muted");
      else sBtn.classList.add("muted");
      sBtn.setAttribute("aria-label", track.enabled ? "关闭音效" : "开启音效");
    }
  }

  function syncEnvUi() {
    if (!world) return;
    var curTod = world.getTimeOfDay();
    var curWeather = world.getWeather();
    var todBtns = document.querySelectorAll("#env-controls [data-tod]");
    for (var i = 0; i < todBtns.length; i++) {
      var b = todBtns[i];
      if (b.getAttribute("data-tod") === curTod) b.classList.add("active");
      else b.classList.remove("active");
    }
    var wBtn = document.getElementById("btn-weather");
    if (wBtn) {
      if (curWeather === "rainy") {
        wBtn.textContent = "🌧 雨";
        wBtn.classList.add("rainy");
        wBtn.setAttribute("title", "当前雨天 · 点击切换晴天");
      } else {
        wBtn.textContent = "☀ 晴";
        wBtn.classList.remove("rainy");
        wBtn.setAttribute("title", "当前晴天 · 点击切换雨天");
      }
    }
  }

  function handleUserAudioUnlock() {
    unlockAudio();
    syncAudioUi();
  }

  function handleZoneChange(newZone, prevZone) {
    setBgmScene(newZone);
    ui.updateHud(newZone, state);
    syncAudioUi();
    if (newZone === "church") {
      playChurchBell();
    }
    if (newZone !== "plaza" && prevZone === "plaza") {
      var def = SCENE_LAYOUT[newZone];
      ui.showToast("推门进入「" + (def ? def.title : newZone) + "」");
    } else if (newZone === "plaza" && prevZone && prevZone !== "plaza") {
      ui.showToast("走出建筑 · 回到爱心教堂广场");
    }
  }

  function handlePropTrigger(propId) {
    if (!world || !propId) return null;
    var res = world.triggerPropById(propId);
    if (!res) return null;
    playPropSfx(res.sfx);
    haptic("light");
    if (res.toast) ui.showToast(res.toast);
    return res;
  }

  function openPostcard(style) {
    var snap = world.captureSnapshotDataUrl();
    var latestWish =
      state.wishes.length > 0 ? state.wishes[state.wishes.length - 1].text : "愿庄园永远充满欢笑与阳光";
    var zDef = SCENE_LAYOUT[world.getActiveZone()] || SCENE_LAYOUT.plaza;
    ui.openPostcardStudio(snap, style || "postcard", {
      sceneTitle: zDef.title,
      latestWish: latestWish,
      stampCount: state.stamps.length,
      outfitName: getOutfitName(state.outfitId),
    });
  }

  function handleInteract() {
    if (!lastNearest || ui.isModalOpen()) return;
    handleUserAudioUnlock();
    playInteract();
    haptic("light");

    if (lastNearest.kind === "npc") {
      var npc = lastNearest.data;
      var dlg = buildNpcDialogue(npc.id, state, {
        awardStamp: awardStamp,
        awardBeans: awardBeans,
        setQuestStage: function (st) {
          state.questStage = st;
          world.updateClueVisibility(st);
          persist();
        },
        openWishModal: function (place) {
          ui.openWishModal(place);
        },
        openPostcard: openPostcard,
        openPassport: function () {
          ui.openPassport(state);
        },
        setOutfit: function (oid) {
          state.outfitId = oid;
          world.applyOutfit(oid);
          persist();
          ui.showToast("已换上「" + getOutfitName(oid) + "」");
        },
      });
      ui.openDialogue(dlg);
      return;
    }

    if (lastNearest.kind === "interactable") {
      var it = lastNearest.data;
      if (it.type === "wish") {
        ui.openWishModal(it.wishPlace || "wishing_pool");
      } else if (it.type === "bank") {
        var tk = todayKey();
        if (state.bankClaimDate === tk) {
          ui.showToast("今天已经领过摩尔豆啦，明天再来摩尔银行吧！");
        } else {
          state.bankClaimDate = tk;
          awardBeans(100);
          playStampFanfare();
          world.celebrateAtPlayer([0xffd152, 0xffaa00, 0xffffff]);
          ui.showToast("摩尔银行 ATM：领取今日零花钱 +100 摩尔豆！");
        }
      } else if (it.type === "clinic") {
        playWishHarp();
        world.celebrateAtPlayer([0xff7eb6, 0xff4d6d, 0xffffff]);
        ui.showToast("安迪为你和小拉姆送上爱心祈福：活力满满！");
      } else if (it.type === "pumpkin") {
        playJump();
        world.celebrateAtPlayer([0xff8818, 0xffd152, 0x62d95c]);
        ui.showToast("南瓜赛跑即将开赛！坐上小蘑菇凳加油吧～");
      } else if (it.type === "quest_clue") {
        state.questStage = 2;
        world.updateClueVisibility(2);
        playStampFanfare();
        world.celebrateAtPlayer([0xffd152, 0x4fc3ff, 0xffffff]);
        persist();
        ui.showToast("拾取「闪光许愿瓶」！快去摩尔报社交给艾米记者");
      } else if (it.type === "board") {
        ui.openBoard(it.boardId);
      }
    }
  }

  function handleJump() {
    if (ui.isModalOpen()) return;
    handleUserAudioUnlock();
    var ps = world.playerState;
    if (ps.onGround) {
      ps.vy = 8.4;
      ps.onGround = false;
      playJump();
      haptic("light");
    }
  }

  ui = createUI({
    onSubmitWish: function (place, text, bottleColorId) {
      var d = new Date();
      state.wishes.push({
        place: place,
        text: text,
        color: bottleColorId,
        date: d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate(),
      });
      playWishHarp();
      world.playWishEffect(place, bottleColorId);
      awardStamp("stamp_pool", "获得「许愿池星愿」");
      persist();
      ui.showToast("心愿已封入漂流瓶，愿它为你带来好运！");
    },
    onSelectOutfit: function (outfitId) {
      state.outfitId = outfitId;
      world.applyOutfit(outfitId);
      world.celebrateAtPlayer([0xffd152, 0xff7eb6, 0x7ae2ff]);
      persist();
    },
    onTeleport: function (zoneId) {
      handleUserAudioUnlock();
      playDoorChime();
      world.teleportToZone(zoneId);
      controls.setScenePreset(world.getActiveZone());
      setBgmScene(world.getActiveZone());
      ui.updateHud(world.getActiveZone(), state);
      syncAudioUi();
      var zDef = SCENE_LAYOUT[zoneId];
      if (zDef) ui.showToast("已传送至「" + zDef.title + "」");
    },
  });

  world = createWorld(viewport, {
    onLabelUpdate: function (labelList) {
      ui.updateLabels(labelList);
    },
    onZoneChange: handleZoneChange,
    onDoorSwing: function (isOpening) {
      playDoorSwing(isOpening);
    },
  });

  controls = createControls(world.renderer.domElement, joyArea, joyKnob, {
    isModalOpen: function () { return ui.isModalOpen(); },
    onJump: handleJump,
    onInteract: handleInteract,
    onUserGesture: handleUserAudioUnlock,
    onTap: function (clientX, clientY) {
      handleUserAudioUnlock();
      var propId = world.pickInteractiveProp(clientX, clientY);
      if (propId) {
        handlePropTrigger(propId);
      }
    },
  });

  function toggleSound() {
    var next = !isSoundEnabled();
    setSoundEnabled(next);
    syncAudioUi();
    var track = getBgmTrack();
    ui.showToast(next ? "音乐与音效已开启 · " + track.shortTitle : "音乐与音效已静音");
  }

  // Wire Time-of-Day & Weather pill bar strictly via addEventListener
  var todButtons = document.querySelectorAll("#env-controls [data-tod]");
  for (var ti = 0; ti < todButtons.length; ti++) {
    (function (btn) {
      btn.addEventListener("click", function () {
        handleUserAudioUnlock();
        var tod = btn.getAttribute("data-tod");
        world.setTimeOfDay(tod);
        syncEnvUi();
        playInteract();
        ui.showToast("时间切换：" + (TOD_LABELS[tod] || tod));
      });
    })(todButtons[ti]);
  }
  var weatherBtn = document.getElementById("btn-weather");
  if (weatherBtn) {
    weatherBtn.addEventListener("click", function () {
      handleUserAudioUnlock();
      var nextW = world.getWeather() === "sunny" ? "rainy" : "sunny";
      world.setWeather(nextW);
      syncEnvUi();
      playInteract();
      ui.showToast(
        nextW === "rainy"
          ? "下起淅沥小雨啦！快换上小黄鸭雨衣或推门进屋避雨～"
          : "雨过天晴，阳光与小鸟又回到爱心广场啦！"
      );
    });
  }

  // Wire HUD buttons via addEventListener (no inline handlers!)
  document.getElementById("action-prompt").addEventListener("click", handleInteract);
  document.getElementById("btn-jump").addEventListener("click", handleJump);
  document.getElementById("btn-interact").addEventListener("click", handleInteract);
  document.getElementById("btn-wardrobe").addEventListener("click", function () {
    handleUserAudioUnlock();
    ui.openWardrobe(state.outfitId);
  });
  document.getElementById("btn-wishes").addEventListener("click", function () {
    handleUserAudioUnlock();
    ui.openWishJournal(state.wishes);
  });
  document.getElementById("btn-passport").addEventListener("click", function () {
    handleUserAudioUnlock();
    ui.openPassport(state);
  });
  document.getElementById("btn-camera").addEventListener("click", function () {
    handleUserAudioUnlock();
    openPostcard("postcard");
  });
  document.getElementById("btn-reset-cam").addEventListener("click", function () {
    handleUserAudioUnlock();
    controls.resetCamera(world.getActiveZone(), world.playerState);
    ui.showToast("视角已回正");
  });
  var soundBtn = document.getElementById("btn-sound");
  if (soundBtn) soundBtn.addEventListener("click", toggleSound);
  var bgmPillBtn = document.getElementById("hud-bgm-pill");
  if (bgmPillBtn) bgmPillBtn.addEventListener("click", toggleSound);

  window.addEventListener("resize", function () {
    world.resize();
  });

  // Expose QA & automated playtest hooks
  window.__MOLE_DEBUG__ = {
    getSceneId: function () { return world.getActiveZone(); },
    getActiveZone: function () { return world.getActiveZone(); },
    getPlayerPos: function () {
      return {
        x: Number(world.playerState.x.toFixed(2)),
        y: Number(world.playerState.y.toFixed(2)),
        z: Number(world.playerState.z.toFixed(2)),
      };
    },
    getPlayerRot: function () { return world.getPlayerRot(); },
    getLamuPos: function () { return world.getLamuPos(); },
    getCameraState: function () { return controls.getCameraState(); },
    setCameraOrbit: function (yaw, pitch, dist, cooldown) {
      controls.setCameraOrbit(yaw, pitch, dist, cooldown);
    },
    setMoveOverride: function (x, y) { controls.setMoveOverride(x, y); },
    getBgmTrack: function () { return getBgmTrack(); },
    setTimeOfDay: function (mode, immediate) {
      var r = world.setTimeOfDay(mode, immediate);
      syncEnvUi();
      return r;
    },
    getTimeOfDay: function () { return world.getTimeOfDay(); },
    setWeather: function (mode, immediate) {
      var r = world.setWeather(mode, immediate);
      syncEnvUi();
      return r;
    },
    getWeather: function () { return world.getWeather(); },
    triggerProp: function (propId) { return handlePropTrigger(propId); },
    getInteractivePropIds: function () { return world.getInteractivePropIds(); },
    getDoorStates: function () { return world.getDoorStates(); },
    setOutfit: function (oid) {
      state.outfitId = oid;
      world.applyOutfit(oid);
      persist();
      return oid;
    },
    getState: function () {
      return {
        outfitId: state.outfitId,
        wishCount: state.wishes.length,
        stamps: state.stamps.slice(),
        questStage: state.questStage,
        beans: state.beans,
        zone: world.getActiveZone(),
        timeOfDay: world.getTimeOfDay(),
        weather: world.getWeather(),
      };
    },
    getNearestLabel: function () {
      return lastNearest ? lastNearest.label : null;
    },
    teleport: function (zoneId, pos) {
      world.teleportToZone(zoneId || "plaza", pos);
      controls.setScenePreset(world.getActiveZone());
      setBgmScene(world.getActiveZone());
      ui.updateHud(world.getActiveZone(), state);
      syncAudioUi();
    },
    triggerInteract: handleInteract,
    openWardrobe: function () { ui.openWardrobe(state.outfitId); },
    openPostcard: openPostcard,
    openPassport: function () { ui.openPassport(state); },
  };

  function startLoop() {
    var clock = new THREE.Clock();
    var elapsed = 0;

    function tick() {
      requestAnimationFrame(tick);
      var dt = Math.min(0.05, clock.getDelta());
      elapsed += dt;

      var activeZoneId = world.getActiveZone();
      var inp = controls.getMoveInput();

      if (!ui.isModalOpen()) {
        var ps = world.playerState;
        if (inp.mag > 0.08) {
          var maxSpeed = activeZoneId === "plaza" ? 6.2 : 4.8;
          var speed = maxSpeed * inp.mag;
          var yaw = controls.getCameraYaw();
          var sinY = Math.sin(yaw);
          var cosY = Math.cos(yaw);
          var wx = inp.x * cosY + inp.y * sinY;
          var wz = -inp.x * sinY + inp.y * cosY;
          var prevX = ps.x;
          var prevZ = ps.z;
          var nx = ps.x + wx * speed * dt;
          var nz = ps.z + wz * speed * dt;
          var resolved = world.resolveCollisions("plaza", nx, nz);
          ps.x = resolved.x;
          ps.z = resolved.z;
          ps.vx = dt > 0.0001 ? (ps.x - prevX) / dt : wx * speed;
          ps.vz = dt > 0.0001 ? (ps.z - prevZ) / dt : wz * speed;
          ps.speedRatio = Math.min(1, Math.hypot(ps.vx, ps.vz) / maxSpeed);
          var targetYaw = Math.atan2(wx, wz);
          var diff = targetYaw - ps.yaw;
          while (diff > Math.PI) diff -= Math.PI * 2;
          while (diff < -Math.PI) diff += Math.PI * 2;
          ps.yaw += diff * Math.min(1, dt * 12);
          ps.moving = true;
          stepCooldown -= dt;
          if (ps.onGround && stepCooldown <= 0) {
            var surface = getSurfaceType(ps.x, ps.y, ps.z, activeZoneId);
            playStep(surface, world.getWeather() === "rainy");
            stepCooldown = 0.28;
          }
        } else {
          ps.vx = 0;
          ps.vz = 0;
          ps.speedRatio = 0;
          ps.moving = false;
        }
      } else {
        world.playerState.vx = 0;
        world.playerState.vz = 0;
        world.playerState.speedRatio = 0;
        world.playerState.moving = false;
      }

      var groundY = getGroundHeight("plaza", world.playerState.x, world.playerState.z);
      controls.updateCamera(
        world.camera,
        world.playerState,
        dt,
        activeZoneId,
        inp,
        null,
        groundY
      );
      world.stepAnimation(dt, elapsed, state.questStage);

      updateAmbience(dt, {
        zoneId: world.getActiveZone(),
        timeOfDay: world.getTimeOfDay(),
        weather: world.getWeather(),
        waterProximity: world.getWaterProximity(),
      });

      lastNearest = world.getNearestInteractable(state.questStage);
      ui.updatePrompt(lastNearest);
      var ctxBtn = document.getElementById("btn-interact");
      if (ctxBtn) {
        ctxBtn.className = lastNearest ? "touch-btn action active" : "touch-btn action";
        ctxBtn.disabled = !lastNearest;
      }

      world.renderFrame();
    }
    tick();
  }

  function loadAll() {
    ui.setLoading(true, "正在搭建无缝开放 3D 爱心教堂与小摩尔……", false);
    Promise.all([initWindowLayout(), enableKeepScreenOn(), loadGameState(STORAGE_KEY)])
      .then(function (results) {
        var saved = results[2];
        if (saved && typeof saved === "object") {
          var validOutfit = false;
          for (var oi = 0; oi < OUTFITS.length; oi++) {
            if (OUTFITS[oi].id === saved.outfitId) validOutfit = true;
          }
          state.outfitId = validOutfit ? saved.outfitId : DEFAULT_STATE.outfitId;
          state.wishes = Array.isArray(saved.wishes) ? saved.wishes : [];
          state.stamps = Array.isArray(saved.stamps) ? saved.stamps : [];
          state.questStage = typeof saved.questStage === "number" ? saved.questStage : 0;
          state.beans = typeof saved.beans === "number" ? saved.beans : 500;
          state.bankClaimDate = saved.bankClaimDate || "";
        }
        return world.initCharacters();
      })
      .then(function () {
        world.applyOutfit(state.outfitId);
        return world.preloadAllScenes();
      })
      .then(function () {
        return world.loadScene("plaza", null, state.questStage);
      })
      .then(function () {
        controls.setScenePreset("plaza");
        setBgmScene("plaza");
        ui.updateHud("plaza", state);
        syncAudioUi();
        syncEnvUi();
        ui.setLoading(false);
        ui.showToast("欢迎回到开放庄园！推门可直进建筑，点击场景小物件触发彩蛋～");
        startLoop();
      })
      .catch(function (err) {
        console.error(err);
        ui.setLoading(true, "资源加载失败：" + (err && err.message ? err.message : "请重试"), true);
      });
  }

  if (retryBtn) {
    retryBtn.addEventListener("click", loadAll);
  }

  loadAll();
}

document.addEventListener("DOMContentLoaded", bootstrap);
