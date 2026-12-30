/**
 * Offscreen 2D Canvas postcard & 《摩尔时报》号外 composer.
 * Takes live 3D WebGL snapshot and frames it as a shareable Xiaohongshu-ready card!
 */

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

export function composePostcard(snapshotDataUrl, opts) {
  var style = opts.style || "postcard"; // "postcard" | "newspaper"
  var sceneTitle = opts.sceneTitle || "爱心教堂广场";
  var latestWish = opts.latestWish || "愿庄园永远充满欢笑与阳光";
  var stampCount = opts.stampCount || 0;
  var outfitName = opts.outfitName || "星愿红斗篷套装";

  return new Promise(function (resolve, reject) {
    var img = new Image();
    img.onload = function () {
      var W = 900;
      var H = 1120;
      var canvas = document.createElement("canvas");
      canvas.width = W;
      canvas.height = H;
      var ctx = canvas.getContext("2d");

      var now = new Date();
      var dateStr = now.getFullYear() + "." + String(now.getMonth() + 1).padStart(2, "0") + "." + String(now.getDate()).padStart(2, "0");

      if (style === "newspaper") {
        // Vintage warm parchment 《摩尔时报》号外
        ctx.fillStyle = "#f7ecd2";
        ctx.fillRect(0, 0, W, H);
        ctx.strokeStyle = "#8a5a32";
        ctx.lineWidth = 10;
        ctx.strokeRect(24, 24, W - 48, H - 48);
        ctx.lineWidth = 2;
        ctx.strokeRect(38, 38, W - 76, H - 76);

        ctx.fillStyle = "#b82d2d";
        roundRect(ctx, 64, 62, W - 128, 126, 12);
        ctx.fill();

        ctx.fillStyle = "#fff8e8";
        ctx.font = "bold 56px 'PingFang SC', 'Microsoft YaHei', sans-serif";
        ctx.textAlign = "center";
        ctx.fillText("《摩尔时报》号外", W / 2, 134);

        ctx.font = "bold 22px 'PingFang SC', 'Microsoft YaHei', sans-serif";
        ctx.fillStyle = "#ffe382";
        ctx.fillText("特刊 · " + dateStr + " · 爱心广场独家直击", W / 2, 170);

        ctx.fillStyle = "#3c2614";
        ctx.font = "bold 36px 'PingFang SC', 'Microsoft YaHei', sans-serif";
        ctx.fillText("今日头条：小摩尔打卡「" + sceneTitle + "」", W / 2, 242);
      } else {
        // Bright sunny Love Church Postcard
        var grad = ctx.createLinearGradient(0, 0, 0, H);
        grad.addColorStop(0, "#fff8eb");
        grad.addColorStop(1, "#ffe8ef");
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, W, H);

        ctx.strokeStyle = "#e8788e";
        ctx.lineWidth = 8;
        roundRect(ctx, 26, 26, W - 52, H - 52, 28);
        ctx.stroke();

        ctx.fillStyle = "#d93d4e";
        ctx.font = "bold 46px 'PingFang SC', 'Microsoft YaHei', sans-serif";
        ctx.textAlign = "left";
        ctx.fillText("摩尔庄园 · 3D 爱心教堂", 64, 114);

        ctx.fillStyle = "#6e4e3a";
        ctx.font = "24px 'PingFang SC', 'Microsoft YaHei', sans-serif";
        ctx.fillText("此刻位置：" + sceneTitle + "   |   " + dateStr, 64, 158);

        // Cute stamp corner
        ctx.fillStyle = "#f25c6b";
        roundRect(ctx, W - 186, 66, 120, 108, 12);
        ctx.fill();
        ctx.strokeStyle = "#fff8eb";
        ctx.lineWidth = 3;
        roundRect(ctx, W - 178, 74, 104, 92, 8);
        ctx.stroke();
        ctx.fillStyle = "#fff8eb";
        ctx.textAlign = "center";
        ctx.font = "bold 34px sans-serif";
        ctx.fillText("★ " + stampCount + "/6", W - 126, 120);
        ctx.font = "bold 18px 'PingFang SC', sans-serif";
        ctx.fillText("集章通行", W - 126, 150);
      }

      // Draw center-cropped 3D snapshot inside crisp frame
      var fx = 56;
      var fy = style === "newspaper" ? 270 : 196;
      var fw = W - 112;
      var fh = 580;
      ctx.save();
      roundRect(ctx, fx, fy, fw, fh, 18);
      ctx.clip();
      var srcRatio = img.width / Math.max(1, img.height);
      var dstRatio = fw / fh;
      var sx = 0, sy = 0, sw = img.width, sh = img.height;
      if (srcRatio > dstRatio) {
        sw = img.height * dstRatio;
        sx = (img.width - sw) / 2;
      } else {
        sh = img.width / dstRatio;
        sy = (img.height - sh) / 2;
      }
      ctx.drawImage(img, sx, sy, sw, sh, fx, fy, fw, fh);
      ctx.restore();

      ctx.strokeStyle = style === "newspaper" ? "#7a5230" : "#ffffff";
      ctx.lineWidth = 8;
      roundRect(ctx, fx, fy, fw, fh, 18);
      ctx.stroke();

      // Wish quote card
      var wy = fy + fh + 38;
      ctx.fillStyle = style === "newspaper" ? "#efe0be" : "#ffffff";
      roundRect(ctx, 56, wy, W - 112, 134, 16);
      ctx.fill();
      ctx.fillStyle = style === "newspaper" ? "#7b4319" : "#d93d4e";
      ctx.textAlign = "left";
      ctx.font = "bold 24px 'PingFang SC', 'Microsoft YaHei', sans-serif";
      ctx.fillText("✦ 我的星愿漂流瓶：", 86, wy + 46);
      ctx.fillStyle = "#3f2e24";
      ctx.font = "bold 28px 'PingFang SC', 'Microsoft YaHei', sans-serif";
      ctx.fillText("“" + latestWish.slice(0, 26) + "”", 86, wy + 96);

      // Footer
      ctx.fillStyle = "#7a5e48";
      ctx.font = "22px 'PingFang SC', 'Microsoft YaHei', sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(
        "今日穿搭：" + outfitName + "   ·   通行印章：" + stampCount + " / 6   ·   小红书 3D 小工具",
        W / 2,
        H - 58
      );

      resolve(canvas.toDataURL("image/png"));
    };
    img.onerror = function () {
      reject(new Error("截图合成失败"));
    };
    img.src = snapshotDataUrl;
  });
}
