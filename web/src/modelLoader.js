/**
 * Offline XHS-compliant GLB loader.
 * Fetches local ./assets/models/<name>.json via XMLHttpRequest (Chrome 61 safe),
 * decodes base64 GLB payload in pure JS, and hands ArrayBuffer to GLTFLoader.parse.
 */
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

var loader = new GLTFLoader();
var cache = {};

function base64ToUint8Array(base64) {
  var binary = window.atob(base64);
  var len = binary.length;
  var bytes = new Uint8Array(len);
  for (var i = 0; i < len; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

function base64ToArrayBuffer(base64) {
  return base64ToUint8Array(base64).buffer;
}

function decompressGzipBase64(base64) {
  if (typeof DecompressionStream !== "function") {
    return Promise.reject(new Error("当前浏览器不支持 gzip 流解压"));
  }
  var bytes = base64ToUint8Array(base64);
  var stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
  return new Response(stream).arrayBuffer();
}

function parseGlbBuffer(name, buffer) {
  return new Promise(function (resolve, reject) {
    loader.parse(
      buffer,
      "",
      function (gltf) {
        cache[name] = gltf;
        resolve(gltf);
      },
      function (err) {
        reject(new Error("GLTF 解析错误 (" + name + "): " + (err && err.message ? err.message : err)));
      }
    );
  });
}

function xhrGetJson(url) {
  return new Promise(function (resolve, reject) {
    var xhr = new XMLHttpRequest();
    xhr.open("GET", url, true);
    xhr.responseType = "text";
    xhr.onload = function () {
      if ((xhr.status >= 200 && xhr.status < 300) || xhr.status === 0) {
        try {
          resolve(JSON.parse(xhr.responseText));
        } catch (err) {
          reject(new Error("模型数据解析失败: " + url));
        }
      } else {
        reject(new Error("模型加载失败 (" + xhr.status + "): " + url));
      }
    };
    xhr.onerror = function () {
      reject(new Error("网络或本地包读取失败: " + url));
    };
    xhr.send();
  });
}

export function loadModelGltf(name) {
  if (cache[name]) {
    return Promise.resolve(cache[name]);
  }
  var inlineMap = typeof window !== "undefined" ? window.__INLINE_MODELS_GZ__ : null;
  if (inlineMap && inlineMap[name]) {
    return decompressGzipBase64(inlineMap[name]).then(function (buffer) {
      return parseGlbBuffer(name, buffer);
    });
  }
  var url = "./assets/models/" + name + ".json";
  return xhrGetJson(url).then(function (payload) {
    if (!payload || !payload.data) {
      throw new Error("无效的模型数据包: " + name);
    }
    return parseGlbBuffer(name, base64ToArrayBuffer(payload.data));
  });
}
