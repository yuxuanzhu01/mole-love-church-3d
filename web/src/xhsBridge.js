/**
 * Xiaohongshu Mini-Tool JS API Bridge (strictly following container doc §3.1-§3.20).
 *
 * Key rules enforced:
 * - Client version check ignores last 3 build digits: floor(buildVersion / 1000).
 * - Inside XHS container (window.xhs exists), NEVER fall back to localStorage on
 *   unknown version, missing SDK/method, permission denial, or storage error (§3.7).
 * - Outside XHS container (standalone web preview), safely persist to localStorage.
 */

var STORAGE_MIN_CLIENT_VERSION = 9460; // 9.46.0
var SAVE_IMAGE_MIN_CLIENT_VERSION = 9420; // 9.42.0
var WINDOW_INFO_MIN_CLIENT_VERSION = 9490; // 9.49.0
var HAPTIC_MIN_CLIENT_VERSION = 9500; // 9.50.0
var SHARE_MIN_CLIENT_VERSION = 9530; // 9.53.0
var KEEP_SCREEN_ON_MIN_CLIENT_VERSION = 9550; // 9.55.0

var memoryFallbackStore = {};
var cachedBuildVersion = undefined;

export function isInsideXhs() {
  return typeof window !== "undefined" && typeof window.xhs !== "undefined" && window.xhs !== null;
}

function readBuildVersion(launchOptions) {
  var miniToolEnv = launchOptions && launchOptions.miniToolEnv;
  var value = miniToolEnv && miniToolEnv.buildVersion;
  if (typeof value !== "number" && typeof value !== "string") return null;
  if (!/^[1-9]\d{6,}$/.test(String(value))) return null;
  var version = Number(value);
  return isFinite(version) && Math.floor(version) === version ? version : null;
}

export async function getBuildVersion() {
  if (cachedBuildVersion !== undefined) return cachedBuildVersion;
  var xhs = window.xhs;
  var syncBuild = readBuildVersion(xhs && xhs.launchOptions);
  if (syncBuild !== null) {
    cachedBuildVersion = syncBuild;
    return syncBuild;
  }
  var miniTool = xhs && xhs.miniTool;
  if (!miniTool || typeof miniTool.getLaunchOptions !== "function") {
    cachedBuildVersion = null;
    return null;
  }
  try {
    var launchOptions = await miniTool.getLaunchOptions();
    cachedBuildVersion = readBuildVersion(launchOptions);
    return cachedBuildVersion;
  } catch (err) {
    console.warn("getLaunchOptions failed; client version remains unknown");
    cachedBuildVersion = null;
    return null;
  }
}

export function getClientVersion(buildVersion) {
  return typeof buildVersion === "number" && isFinite(buildVersion) && buildVersion > 0
    ? Math.floor(buildVersion / 1000)
    : null;
}

export function isClientVersionAtLeast(buildVersion, minimumClientVersion) {
  var cv = getClientVersion(buildVersion);
  return cv !== null && cv >= minimumClientVersion;
}

export async function initWindowLayout() {
  if (!isInsideXhs()) return;
  var buildVersion = await getBuildVersion();
  if (!isClientVersionAtLeast(buildVersion, WINDOW_INFO_MIN_CLIENT_VERSION)) return;
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.getWindowInfo !== "function") return;
  try {
    var info = await miniTool.getWindowInfo();
    var root = document.documentElement;
    if (info && info.safeArea && typeof info.safeArea.top === "number") {
      root.style.setProperty("--safe-top", Math.max(0, info.safeArea.top) + "px");
    }
    if (info && info.safeArea && typeof info.screenHeight === "number" && typeof info.safeArea.bottom === "number") {
      root.style.setProperty("--safe-bottom", Math.max(0, info.screenHeight - info.safeArea.bottom) + "px");
    }
    if (info && info.menuButtonBoundingClientRect && typeof info.menuButtonBoundingClientRect.bottom === "number") {
      root.style.setProperty("--capsule-offset", Math.max(44, info.menuButtonBoundingClientRect.bottom + 8) + "px");
    }
  } catch (err) {
    console.warn("getWindowInfo failed", err && err.errMsg);
  }
}

export async function enableKeepScreenOn() {
  if (!isInsideXhs()) return;
  var buildVersion = await getBuildVersion();
  if (!isClientVersionAtLeast(buildVersion, KEEP_SCREEN_ON_MIN_CLIENT_VERSION)) return;
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.setKeepScreenOn !== "function") return;
  try {
    await miniTool.setKeepScreenOn({ keepScreenOn: true });
  } catch (err) {
    // Non-fatal
  }
}

export async function haptic(type) {
  if (!isInsideXhs()) return;
  var buildVersion = await getBuildVersion();
  if (!isClientVersionAtLeast(buildVersion, HAPTIC_MIN_CLIENT_VERSION)) return;
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.vibrateShort !== "function") return;
  try {
    await miniTool.vibrateShort({ type: type || "light" });
  } catch (err) {
    // Ignore on unsupported devices
  }
}

export async function saveGameState(key, data) {
  var serialized;
  try {
    serialized = JSON.stringify(data);
  } catch (e) {
    return false;
  }
  if (typeof serialized !== "string") return false;
  memoryFallbackStore[key] = serialized;

  if (!isInsideXhs()) {
    // Standalone browser preview mode only
    try {
      window.localStorage.setItem(key, serialized);
      return true;
    } catch (e) {
      return false;
    }
  }

  // Strictly obey §3.7: NO localStorage fallback inside XHS container!
  var buildVersion = await getBuildVersion();
  if (buildVersion === null || !isClientVersionAtLeast(buildVersion, STORAGE_MIN_CLIENT_VERSION)) {
    console.warn("XHS Storage unavailable: client version unknown or < 9.46.0");
    return false;
  }
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.setStorage !== "function") {
    console.warn("XHS Storage unavailable: SDK or method missing");
    return false;
  }
  try {
    var res = await miniTool.setStorage({ key: key, data: serialized });
    return Boolean(res && res.errMsg === "setStorage:ok");
  } catch (err) {
    console.warn("XHS setStorage failed", err && err.errMsg);
    return false;
  }
}

export async function loadGameState(key) {
  if (!isInsideXhs()) {
    try {
      var rawLocal = window.localStorage.getItem(key);
      if (rawLocal) return JSON.parse(rawLocal);
    } catch (e) {
      // Ignore
    }
    return memoryFallbackStore[key] ? JSON.parse(memoryFallbackStore[key]) : null;
  }

  // Strictly obey §3.7: NO localStorage fallback inside XHS container!
  var buildVersion = await getBuildVersion();
  if (buildVersion === null || !isClientVersionAtLeast(buildVersion, STORAGE_MIN_CLIENT_VERSION)) {
    return memoryFallbackStore[key] ? JSON.parse(memoryFallbackStore[key]) : null;
  }
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.getStorage !== "function") {
    return null;
  }
  try {
    var res = await miniTool.getStorage({ key: key });
    if (res && res.errMsg === "getStorage:ok" && res.data) {
      return typeof res.data === "string" ? JSON.parse(res.data) : res.data;
    }
    return null;
  } catch (err) {
    return null;
  }
}

async function dataUrlToTempPath(dataUrl) {
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.writeTempFile !== "function") return null;
  try {
    var res = await miniTool.writeTempFile({ data: dataUrl });
    return res && res.filePath ? res.filePath : null;
  } catch (err) {
    console.warn("writeTempFile failed", err && err.errMsg);
    return null;
  }
}

export async function savePhotoToAlbum(dataUrl) {
  if (!isInsideXhs()) {
    try {
      var a = document.createElement("a");
      a.href = dataUrl;
      a.download = "mole_love_church_postcard.png";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      return { ok: true, mode: "download", message: "明信片已保存到下载目录" };
    } catch (e) {
      return { ok: false, mode: "preview", message: "请长按图片保存" };
    }
  }
  var buildVersion = await getBuildVersion();
  if (!isClientVersionAtLeast(buildVersion, SAVE_IMAGE_MIN_CLIENT_VERSION)) {
    return { ok: false, message: "需要更新小红书客户端至 9.42+ 才能保存相册" };
  }
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.saveImageToPhotosAlbum !== "function") {
    return { ok: false, message: "当前容器不支持保存相册" };
  }
  var filePath = (await dataUrlToTempPath(dataUrl)) || dataUrl;
  try {
    await miniTool.saveImageToPhotosAlbum({ filePath: filePath });
    return { ok: true, mode: "xhs", message: "明信片已保存到系统相册！" };
  } catch (err) {
    return { ok: false, message: "保存未完成，请确认已开启相册权限" };
  }
}

export async function postXhsNote(title, content, dataUrl) {
  if (!isInsideXhs()) {
    return { ok: false, mode: "preview", message: "在小红书 App 内打开即可一键带图发布笔记" };
  }
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.postNote !== "function") {
    return { ok: false, message: "当前容器暂不支持唤起发布页" };
  }
  var filePath = (await dataUrlToTempPath(dataUrl)) || dataUrl;
  try {
    await miniTool.postNote({
      title: String(title || "3D爱心教堂打卡").slice(0, 20),
      content: String(content || "").slice(0, 1000),
      pageType: "photo_publish",
      mediaInfo: { image_resources: [{ url: filePath }] },
    });
    return { ok: true, mode: "xhs", message: "已唤起笔记发布页" };
  } catch (err) {
    return { ok: false, message: "发布页已取消或暂不可用" };
  }
}

export async function shareMiniTool(dataUrl) {
  if (!isInsideXhs()) {
    return { ok: false, message: "在小红书 App 内打开即可分享小工具卡片" };
  }
  var buildVersion = await getBuildVersion();
  if (!isClientVersionAtLeast(buildVersion, SHARE_MIN_CLIENT_VERSION)) {
    return { ok: false, message: "需要小红书 9.53+ 才能使用分享面板" };
  }
  var miniTool = window.xhs && window.xhs.miniTool;
  if (!miniTool || typeof miniTool.share !== "function") {
    return { ok: false, message: "当前容器暂不支持分享" };
  }
  try {
    var payload = { title: "3D 爱心教堂 · 摩尔庄园还原" };
    if (dataUrl) {
      var fp = await dataUrlToTempPath(dataUrl);
      if (fp) payload.imageUrl = fp;
    }
    await miniTool.share(payload);
    return { ok: true, message: "已打开分享面板" };
  } catch (err) {
    return { ok: false, message: "分享已取消" };
  }
}
