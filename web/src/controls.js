/**
 * Controls & GTA-style dynamic angle-responsive third-person follow camera (v4 seamless open-world):
 * - Desktop: WASD / Arrow keys relative to camera yaw, Space jump, E/Enter interact,
 *   mouse drag to orbit camera, wheel zoom, short click/tap (<6px, <350ms) triggers onTap(x, y) for prop FX!
 * - Mobile: Left floating virtual joystick (multi-touch safe) + drag right side to orbit + tap props.
 * - Smooth outdoor -> indoor cozy zoom transition without hard box clamping (open cutaway roofs!).
 */
import * as THREE from "three";
import { SCENE_LAYOUT, getGroundHeight } from "./gameData.js";

var PITCH_MIN = 0.12;
var PITCH_MAX = 1.02;
var DIST_MIN = 5.0;
var DIST_MAX = 22.0;
var MANUAL_ORBIT_COOLDOWN = 1.9;

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function wrapAngle(a) {
  while (a > Math.PI) a -= Math.PI * 2;
  while (a < -Math.PI) a += Math.PI * 2;
  return a;
}

export function createControls(canvasEl, joystickArea, joystickKnob, callbacks) {
  var keys = {};
  var moveOverride = null;
  var joy = { active: false, pointerId: null, originX: 0, originY: 0, dx: 0, dy: 0 };
  var orbit = {
    active: false,
    pointerId: null,
    downX: 0,
    downY: 0,
    downTime: 0,
    movedDist: 0,
    lastX: 0,
    lastY: 0,
  };

  var camState = {
    yaw: 0.0,
    pitch: 0.30,
    dist: 10.5,
    targetYaw: 0.0,
    targetPitch: 0.30,
    targetDist: 10.5,
    effectiveDist: 10.5,
    indoorBlend: 0.0,
    manualOrbitTimer: 0.0,
    autoFollow: true,
    fovOffset: 0.0,
    currentFov: 45.0,
    needsSnap: true,
    lookAhead: new THREE.Vector3(0, 0, 0),
    currentPos: new THREE.Vector3(0, 5.2, 14.5),
    currentLook: new THREE.Vector3(0, 1.8, 4.5),
  };

  var tmpDesiredLook = new THREE.Vector3();
  var tmpDesiredPos = new THREE.Vector3();

  function getPreset(sceneId) {
    if (sceneId === "plaza") {
      return { yaw: 0.0, pitch: 0.30, dist: 10.5 };
    }
    return { yaw: 0.0, pitch: 0.40, dist: 8.6 };
  }

  function setScenePreset(sceneId) {
    var p = getPreset(sceneId);
    camState.targetYaw = p.yaw;
    camState.targetPitch = p.pitch;
    camState.targetDist = p.dist;
    camState.yaw = p.yaw;
    camState.pitch = p.pitch;
    camState.dist = p.dist;
    camState.indoorBlend = sceneId === "plaza" ? 0.0 : 1.0;
    camState.manualOrbitTimer = 0.0;
    camState.fovOffset = 0.0;
    camState.lookAhead.set(0, 0, 0);
    camState.needsSnap = true;
  }

  function resetCamera(sceneId, playerState) {
    var p = getPreset(sceneId);
    if (playerState && typeof playerState.yaw === "number") {
      var behindYaw = playerState.yaw + Math.PI;
      var diff = wrapAngle(behindYaw - camState.yaw);
      camState.targetYaw = camState.yaw + diff;
    } else {
      camState.targetYaw = p.yaw;
    }
    camState.targetPitch = p.pitch;
    camState.targetDist = p.dist;
    camState.manualOrbitTimer = 0.0;
  }

  function setCameraOrbit(yaw, pitch, dist, cooldown) {
    if (typeof yaw === "number" && isFinite(yaw)) {
      camState.targetYaw = yaw;
      camState.yaw = yaw;
    }
    if (typeof pitch === "number" && isFinite(pitch)) {
      var cp = clamp(pitch, PITCH_MIN, PITCH_MAX);
      camState.targetPitch = cp;
      camState.pitch = cp;
    }
    if (typeof dist === "number" && isFinite(dist)) {
      var cd = clamp(dist, DIST_MIN, DIST_MAX);
      camState.targetDist = cd;
      camState.dist = cd;
    }
    camState.manualOrbitTimer = typeof cooldown === "number" && isFinite(cooldown) ? Math.max(0, cooldown) : 2.5;
    camState.needsSnap = true;
  }

  function setMoveOverride(x, y) {
    if (x == null && y == null) {
      moveOverride = null;
      return;
    }
    var ox = Number(x) || 0;
    var oy = Number(y) || 0;
    if (Math.abs(ox) < 0.001 && Math.abs(oy) < 0.001) {
      moveOverride = null;
    } else {
      moveOverride = { x: ox, y: oy };
    }
  }

  function toggleFollowMode() {
    camState.autoFollow = !camState.autoFollow;
    return camState.autoFollow;
  }

  function getCameraState() {
    return {
      yaw: Number(camState.yaw.toFixed(3)),
      pitch: Number(camState.pitch.toFixed(3)),
      dist: Number(camState.effectiveDist.toFixed(2)),
      fov: Number(camState.currentFov.toFixed(2)),
      manualCooldown: Number(camState.manualOrbitTimer.toFixed(2)),
      autoFollow: camState.autoFollow,
    };
  }

  // Keyboard handlers
  function onKeyDown(e) {
    if (callbacks.isModalOpen && callbacks.isModalOpen()) return;
    if (callbacks.onUserGesture) callbacks.onUserGesture();
    var code = e.code || "";
    keys[code] = true;
    if (code === "Space") {
      e.preventDefault();
      if (callbacks.onJump) callbacks.onJump();
    } else if (code === "KeyE" || code === "Enter") {
      if (callbacks.onInteract) callbacks.onInteract();
    }
  }

  function onKeyUp(e) {
    keys[e.code || ""] = false;
  }

  window.addEventListener("keydown", onKeyDown);
  window.addEventListener("keyup", onKeyUp);

  // Camera drag orbit + short tap/click detection for interactive props
  function onCanvasPointerDown(e) {
    if (callbacks.onUserGesture) callbacks.onUserGesture();
    if (orbit.active) return;
    orbit.active = true;
    orbit.pointerId = e.pointerId;
    orbit.downX = e.clientX;
    orbit.downY = e.clientY;
    orbit.downTime = Date.now();
    orbit.movedDist = 0;
    orbit.lastX = e.clientX;
    orbit.lastY = e.clientY;
    if (canvasEl.setPointerCapture) {
      try {
        canvasEl.setPointerCapture(e.pointerId);
      } catch (err) {
        // Ignore
      }
    }
  }

  function onCanvasPointerMove(e) {
    if (!orbit.active || e.pointerId !== orbit.pointerId) return;
    var dx = e.clientX - orbit.lastX;
    var dy = e.clientY - orbit.lastY;
    orbit.lastX = e.clientX;
    orbit.lastY = e.clientY;
    orbit.movedDist = Math.max(orbit.movedDist, Math.hypot(e.clientX - orbit.downX, e.clientY - orbit.downY));
    if (orbit.movedDist >= 4) {
      camState.targetYaw -= dx * 0.0065;
      camState.targetPitch = clamp(camState.targetPitch + dy * 0.0055, PITCH_MIN, PITCH_MAX);
      camState.manualOrbitTimer = MANUAL_ORBIT_COOLDOWN;
    }
  }

  function onCanvasPointerUp(e) {
    if (e.pointerId !== orbit.pointerId) return;
    var wasTap = orbit.movedDist < 6 && Date.now() - orbit.downTime < 350;
    var cx = e.clientX;
    var cy = e.clientY;
    orbit.active = false;
    orbit.pointerId = null;
    if (wasTap && callbacks.onTap && !(callbacks.isModalOpen && callbacks.isModalOpen())) {
      callbacks.onTap(cx, cy);
    }
  }

  function onWheel(e) {
    camState.targetDist = clamp(camState.targetDist + (e.deltaY > 0 ? 1.0 : -1.0), DIST_MIN, DIST_MAX);
  }

  canvasEl.addEventListener("pointerdown", onCanvasPointerDown);
  window.addEventListener("pointermove", onCanvasPointerMove);
  window.addEventListener("pointerup", onCanvasPointerUp);
  window.addEventListener("pointercancel", onCanvasPointerUp);
  canvasEl.addEventListener("wheel", onWheel, { passive: true });

  // Virtual Joystick (touch & mouse pointer safe)
  var maxRadius = 42;
  function updateKnob(dx, dy) {
    if (joystickKnob) {
      joystickKnob.style.transform = "translate(" + dx.toFixed(1) + "px, " + dy.toFixed(1) + "px)";
    }
  }

  function onJoyDown(e) {
    e.stopPropagation();
    e.preventDefault();
    if (callbacks.onUserGesture) callbacks.onUserGesture();
    if (joy.active) return;
    var rect = joystickArea.getBoundingClientRect();
    joy.active = true;
    joy.pointerId = e.pointerId;
    joy.originX = rect.left + rect.width * 0.5;
    joy.originY = rect.top + rect.height * 0.5;
    onJoyMove(e);
  }

  function onJoyMove(e) {
    if (!joy.active || e.pointerId !== joy.pointerId) return;
    var dx = e.clientX - joy.originX;
    var dy = e.clientY - joy.originY;
    var dist = Math.hypot(dx, dy);
    if (dist > maxRadius) {
      dx = (dx / dist) * maxRadius;
      dy = (dy / dist) * maxRadius;
    }
    joy.dx = dx / maxRadius;
    joy.dy = dy / maxRadius;
    updateKnob(dx, dy);
  }

  function onJoyUp(e) {
    if (e.pointerId !== joy.pointerId) return;
    joy.active = false;
    joy.pointerId = null;
    joy.dx = 0;
    joy.dy = 0;
    updateKnob(0, 0);
  }

  if (joystickArea) {
    joystickArea.addEventListener("pointerdown", onJoyDown);
    window.addEventListener("pointermove", onJoyMove);
    window.addEventListener("pointerup", onJoyUp);
    window.addEventListener("pointercancel", onJoyUp);
  }

  function getMoveInput() {
    var ix = joy.dx;
    var iy = joy.dy;
    if (keys.KeyA || keys.ArrowLeft) ix -= 1;
    if (keys.KeyD || keys.ArrowRight) ix += 1;
    if (keys.KeyW || keys.ArrowUp) iy -= 1;
    if (keys.KeyS || keys.ArrowDown) iy += 1;
    if (moveOverride) {
      ix += moveOverride.x;
      iy += moveOverride.y;
    }
    var mag = Math.hypot(ix, iy);
    if (mag > 1) {
      ix /= mag;
      iy /= mag;
    }
    return { x: ix, y: iy, mag: Math.min(1, mag) };
  }

  function updateCamera(camera, playerState, dt, zoneId, moveInput, _unusedBounds, playerGroundY) {
    var isPlaza = zoneId === "plaza";

    // Smooth outdoor <-> indoor blend
    var targetIndoor = isPlaza ? 0.0 : 1.0;
    camState.indoorBlend += (targetIndoor - camState.indoorBlend) * Math.min(1, dt * 4.5);

    // 1. Manual orbit cooldown countdown
    if (orbit.active && orbit.movedDist >= 4) {
      camState.manualOrbitTimer = MANUAL_ORBIT_COOLDOWN;
    } else if (camState.manualOrbitTimer > 0) {
      camState.manualOrbitTimer = Math.max(0, camState.manualOrbitTimer - dt);
    }

    // 2. GTA-style behind-character auto-align follow when moving
    if (camState.autoFollow && !orbit.active && camState.manualOrbitTimer <= 0 && playerState.moving) {
      var inp = moveInput || getMoveInput();
      var backingStraightUp = inp.y > 0.65 && Math.abs(inp.x) < 0.35;
      if (!backingStraightUp) {
        var behindYaw = playerState.yaw + Math.PI;
        var angleDiff = wrapAngle(behindYaw - camState.targetYaw);
        var lateralAmt = Math.abs(inp.x);
        var forwardAmt = inp.y < -0.1 ? 0.55 : 0.25;
        var responsiveness = Math.min(1.0, lateralAmt * 0.95 + forwardAmt);
        var followSpeed = (isPlaza ? 2.1 : 1.7) * responsiveness;
        camState.targetYaw += angleDiff * Math.min(1, dt * followSpeed);
      }
    }

    // Smoothly interpolate orbit parameters
    var k = Math.min(1, dt * 8.2);
    camState.yaw += (camState.targetYaw - camState.yaw) * k;
    camState.pitch += (camState.targetPitch - camState.pitch) * k;
    camState.dist += (camState.targetDist - camState.dist) * k;

    // 3. Pitch-coupled dynamic zoom + spacious indoor framing
    var pitchNorm = clamp((camState.pitch - PITCH_MIN) / (PITCH_MAX - PITCH_MIN), 0.0, 1.0);
    var outdoorDist = camState.dist * (0.72 + pitchNorm * 0.48);
    var indoorDist = clamp(outdoorDist * 0.68, 4.8, 7.6);
    var effectiveDist = outdoorDist + (indoorDist - outdoorDist) * camState.indoorBlend;
    camState.effectiveDist = effectiveDist;

    var lowPitchLift = (1.0 - pitchNorm) * (isPlaza ? 0.55 : 0.25);

    // 4. Movement look-ahead offset
    var aheadTargetX = 0;
    var aheadTargetZ = 0;
    if (playerState.moving) {
      var aheadDist = isPlaza ? 0.75 : 0.35;
      var moveMag = Math.hypot(playerState.vx || 0, playerState.vz || 0);
      if (moveMag > 0.05) {
        aheadTargetX = (playerState.vx / moveMag) * aheadDist;
        aheadTargetZ = (playerState.vz / moveMag) * aheadDist;
      } else {
        aheadTargetX = Math.sin(playerState.yaw) * aheadDist;
        aheadTargetZ = Math.cos(playerState.yaw) * aheadDist;
      }
    }
    var ak = Math.min(1, dt * 4.6);
    camState.lookAhead.x += (aheadTargetX - camState.lookAhead.x) * ak;
    camState.lookAhead.z += (aheadTargetZ - camState.lookAhead.z) * ak;

    var focusX = playerState.x + camState.lookAhead.x;
    var focusY = playerState.y + (1.48 - 0.14 * camState.indoorBlend) + lowPitchLift;
    var focusZ = playerState.z + camState.lookAhead.z;
    tmpDesiredLook.set(focusX, focusY, focusZ);

    // 5. Spherical camera ray + interior wall clipping (never clips behind exterior facade/signs!)
    var sinY = Math.sin(camState.yaw);
    var cosY = Math.cos(camState.yaw);
    var cosP = Math.cos(camState.pitch);
    var sinP = Math.sin(camState.pitch);

    var rayX = sinY * cosP * effectiveDist;
    var rayY = sinP * effectiveDist;
    var rayZ = cosY * cosP * effectiveDist;

    var tMax = 1.0;
    var activeZoneDef = null;
    if (!isPlaza && SCENE_LAYOUT.plaza && SCENE_LAYOUT.plaza.zones) {
      var zs = SCENE_LAYOUT.plaza.zones;
      for (var zi = 0; zi < zs.length; zi++) {
        if (zs[zi].id === zoneId) {
          activeZoneDef = zs[zi];
          break;
        }
      }
    }

    if (activeZoneDef) {
      var m = 0.42;
      var zMinX = activeZoneDef.minX + m;
      var zMaxX = activeZoneDef.maxX - m;
      var zMinZ = activeZoneDef.minZ + m;
      var zMaxZ = activeZoneDef.maxZ - m;
      var zMaxY = activeZoneDef.maxY - 0.35;

      if (rayX < -0.001 && focusX + rayX < zMinX) tMax = Math.min(tMax, (zMinX - focusX) / rayX);
      else if (rayX > 0.001 && focusX + rayX > zMaxX) tMax = Math.min(tMax, (zMaxX - focusX) / rayX);

      if (rayZ < -0.001 && focusZ + rayZ < zMinZ) tMax = Math.min(tMax, (zMinZ - focusZ) / rayZ);
      else if (rayZ > 0.001 && focusZ + rayZ > zMaxZ) tMax = Math.min(tMax, (zMaxZ - focusZ) / rayZ);

      if (rayY > 0.001 && focusY + rayY > zMaxY) tMax = Math.min(tMax, (zMaxY - focusY) / rayY);

      tMax = clamp(tMax, 0.28, 1.0);
    }

    var camX = focusX + rayX * tMax;
    var camY = focusY + rayY * tMax;
    var camZ = focusZ + rayZ * tMax;

    if (activeZoneDef) {
      camX = clamp(camX, activeZoneDef.minX + 0.42, activeZoneDef.maxX - 0.42);
      camZ = clamp(camZ, activeZoneDef.minZ + 0.42, activeZoneDef.maxZ - 0.42);
      camY = Math.min(activeZoneDef.maxY - 0.35, camY);
    }

    var camGroundY = getGroundHeight("plaza", camX, camZ);
    if (typeof playerGroundY === "number" && isFinite(playerGroundY)) {
      camGroundY = Math.max(camGroundY, playerGroundY - 0.35);
    }
    var minCamY = camGroundY + 0.85;
    if (camY < minCamY) {
      camY = minCamY;
    }

    tmpDesiredPos.set(camX, camY, camZ);

    // 6. Smooth camera damping
    if (camState.needsSnap) {
      camState.currentPos.copy(tmpDesiredPos);
      camState.currentLook.copy(tmpDesiredLook);
      camState.needsSnap = false;
    } else {
      var posRate = activeZoneDef ? 13.0 : 7.8;
      camState.currentPos.lerp(tmpDesiredPos, Math.min(1, dt * posRate));
      camState.currentLook.lerp(tmpDesiredLook, Math.min(1, dt * 8.6));
    }

    camera.position.copy(camState.currentPos);
    camera.lookAt(camState.currentLook);

    // 7. Speed-reactive running FOV breath
    var baseFov = camera.aspect < 0.78 ? 58.0 : 45.0;
    var targetFovBoost = 0.0;
    if (playerState.moving) {
      var speedRatio = typeof playerState.speedRatio === "number" ? clamp(playerState.speedRatio, 0, 1) : 1.0;
      targetFovBoost = (isPlaza ? 3.0 : 1.2) * speedRatio;
    }
    camState.fovOffset += (targetFovBoost - camState.fovOffset) * Math.min(1, dt * 4.2);
    var nextFov = baseFov + camState.fovOffset;
    camState.currentFov = nextFov;
    if (Math.abs(camera.fov - nextFov) > 0.02) {
      camera.fov = nextFov;
      camera.updateProjectionMatrix();
    }
  }

  return {
    getMoveInput: getMoveInput,
    getCameraYaw: function () { return camState.yaw; },
    setScenePreset: setScenePreset,
    resetCamera: resetCamera,
    updateCamera: updateCamera,
    getCameraState: getCameraState,
    setCameraOrbit: setCameraOrbit,
    setMoveOverride: setMoveOverride,
    toggleFollowMode: toggleFollowMode,
    clearKeys: function () { keys = {}; moveOverride = null; },
  };
}
