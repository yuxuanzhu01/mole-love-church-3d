/**
 * Classic 2D Mole's World (摩尔庄园) HUD, floating 3D-projected labels, and parchment modals:
 * Wishing Pool modal, Wish Journal, NPC Dialogue with golden nameplate & speech-bubble choices,
 * 3-Outfit Wardrobe, 6-Stamp Passport & Quick Map Teleport, Bulletin Boards, and Postcard Studio.
 */
import { OUTFITS, STAMPS, WISH_PRESETS, BOTTLE_COLORS, BOARDS, SCENE_LAYOUT } from "./gameData.js";
import { composePostcard } from "./postcard.js";
import { savePhotoToAlbum, postXhsNote, shareMiniTool, haptic } from "./xhsBridge.js";

var SVG_SMC_SHIELD =
  "<svg class='quest-shield-svg' viewBox='0 0 28 28' width='20' height='20' aria-hidden='true'>" +
  "<path d='M14 2.5 L24 6 L22.6 16.5 C21.8 21.2 18 24.5 14 26 C10 24.5 6.2 21.2 5.4 16.5 L4 6 Z' fill='#231D1A' stroke='#F5B623' stroke-width='2.2' stroke-linejoin='round'/>" +
  "<path d='M14 6.5 L15.9 10.6 L20.4 11.1 L17 14.1 L17.9 18.6 L14 16.3 L10.1 18.6 L11 14.1 L7.6 11.1 L12.1 10.6 Z' fill='#FFD84D'/>" +
  "</svg>";

var SVG_SPEECH_BUBBLE =
  "<svg class='choice-bubble-svg' viewBox='0 0 24 24' width='18' height='18' aria-hidden='true'>" +
  "<path d='M12 3.5 C6.8 3.5 3 6.8 3 11 C3 13.4 4.3 15.5 6.4 16.8 L5.3 20.8 L9.6 18.4 C10.4 18.5 11.2 18.6 12 18.6 C17.2 18.6 21 15.3 21 11 C21 6.8 17.2 3.5 12 3.5 Z' fill='#FFD84D' stroke='#7A3E0A' stroke-width='2' stroke-linejoin='round'/>" +
  "<circle cx='8.6' cy='11' r='1.3' fill='#7A3E0A'/>" +
  "<circle cx='12' cy='11' r='1.3' fill='#7A3E0A'/>" +
  "<circle cx='15.4' cy='11' r='1.3' fill='#7A3E0A'/>" +
  "</svg>";

function getNpcPortraitSvg(speaker, avatarColor) {
  var bg = avatarColor || "#E03B42";
  var hatSvg = "";
  if (speaker.indexOf("艾尔") >= 0) {
    hatSvg =
      "<path d='M11 15 Q24 9 37 15 L35 20 L13 20 Z' fill='#263F74' stroke='#4A250C' stroke-width='2'/>" +
      "<circle cx='24' cy='15' r='2.5' fill='#FFD84D'/>";
  } else if (speaker.indexOf("克劳") >= 0) {
    hatSvg =
      "<path d='M12 17 Q24 8 36 17 Z' fill='#D9363E' stroke='#4A250C' stroke-width='2'/>" +
      "<path d='M24 11 L24 17 M21 14 L27 14' stroke='#FFE252' stroke-width='2' stroke-linecap='round'/>";
  } else if (speaker.indexOf("艾米") >= 0) {
    hatSvg =
      "<ellipse cx='24' cy='14' rx='13' ry='5.5' fill='#F28426' stroke='#4A250C' stroke-width='2'/>" +
      "<circle cx='24' cy='9.5' r='2.2' fill='#FFE252' stroke='#4A250C' stroke-width='1.5'/>";
  } else if (speaker.indexOf("兔兔") >= 0) {
    hatSvg =
      "<ellipse cx='17' cy='10' rx='3.8' ry='7.5' transform='rotate(-12 17 10)' fill='#FFF5F9' stroke='#4A250C' stroke-width='2'/>" +
      "<ellipse cx='31' cy='10' rx='3.8' ry='7.5' transform='rotate(12 31 10)' fill='#FFF5F9' stroke='#4A250C' stroke-width='2'/>";
  } else {
    hatSvg =
      "<path d='M10 17 C12 8 36 8 38 17 Z' fill='#2C89D6' stroke='#4A250C' stroke-width='2'/>" +
      "<circle cx='24' cy='13' r='2.4' fill='#FFD84D'/>";
  }

  return (
    "<svg viewBox='0 0 48 48' width='52' height='52' aria-hidden='true'>" +
    "<circle cx='24' cy='25' r='21' fill='" + bg + "' stroke='#6B3B16' stroke-width='2.6'/>" +
    "<circle cx='24' cy='28' r='13.5' fill='#F7A8C8' stroke='#6B3B16' stroke-width='2.1'/>" +
    hatSvg +
    "<ellipse cx='19.5' cy='26' rx='2.8' ry='3.5' fill='#FFFFFF' stroke='#4A250C' stroke-width='1.3'/>" +
    "<ellipse cx='28.5' cy='26' rx='2.8' ry='3.5' fill='#FFFFFF' stroke='#4A250C' stroke-width='1.3'/>" +
    "<circle cx='20' cy='26.3' r='1.5' fill='#2A160A'/>" +
    "<circle cx='28' cy='26.3' r='1.5' fill='#2A160A'/>" +
    "<ellipse cx='24' cy='30.5' rx='4.2' ry='3.2' fill='#E61E1E' stroke='#6B160E' stroke-width='1.4'/>" +
    "<ellipse cx='22.8' cy='29.3' rx='1.3' ry='0.8' fill='#FF9999'/>" +
    "<path d='M20.5 34.8 Q24 37.5 27.5 34.8' fill='none' stroke='#6B3B16' stroke-width='1.8' stroke-linecap='round'/>" +
    "</svg>"
  );
}

export function createUI(handlers) {
  var hudLoc = document.getElementById("hud-location");
  var hudStamp = document.getElementById("hud-stamp-count");
  var hudBeans = document.getElementById("hud-beans-count");
  var bgmPillEl = document.getElementById("hud-bgm-pill");
  var bgmTitleEl = document.getElementById("hud-bgm-title");
  var questBanner = document.getElementById("hud-quest-banner");
  var promptBtn = document.getElementById("action-prompt");
  var labelsLayer = document.getElementById("labels-layer");
  var modalBackdrop = document.getElementById("modal-backdrop");
  var modalBox = document.getElementById("modal-box");
  var toastEl = document.getElementById("toast");
  var fadeEl = document.getElementById("scene-fade");
  var loadingEl = document.getElementById("loading-screen");
  var loadingText = document.getElementById("loading-text");
  var retryBtn = document.getElementById("loading-retry");

  var modalOpen = false;
  var toastTimer = null;
  var labelPool = {};

  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.className = "toast visible";
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toastEl.className = "toast";
    }, 2600);
  }

  function setFade(on) {
    if (!fadeEl) return;
    fadeEl.className = on ? "scene-fade active" : "scene-fade";
  }

  function setLoading(visible, text, showRetry) {
    if (!loadingEl) return;
    loadingEl.className = visible ? "loading-screen" : "loading-screen hidden";
    if (loadingText && text) loadingText.textContent = text;
    if (retryBtn) retryBtn.style.display = showRetry ? "inline-flex" : "none";
  }

  function updateHud(sceneId, state) {
    var def = SCENE_LAYOUT[sceneId];
    if (hudLoc && def) hudLoc.textContent = def.title;
    if (hudStamp) hudStamp.textContent = state.stamps.length + " / " + STAMPS.length;
    if (hudBeans) hudBeans.textContent = String(state.beans || 0);
    if (questBanner) {
      var qText = "";
      if (state.questStage === 1) qText = "巡逻任务：去许愿池旁拾取闪光的漂流瓶";
      else if (state.questStage === 2) qText = "巡逻任务：进入摩尔报社将线索交给艾米记者";
      else if (state.questStage === 3) qText = "巡逻任务：回警察局向艾尔警官复命领奖";
      else if (state.questStage === 4) qText = "已完成 SMC 巡逻委托 · 欢迎自由打卡拍照！";
      if (qText) {
        questBanner.innerHTML = SVG_SMC_SHIELD + "<span class='quest-txt'></span>";
        var qSpan = questBanner.querySelector(".quest-txt");
        if (qSpan) qSpan.textContent = qText;
        questBanner.style.display = "flex";
      } else {
        questBanner.style.display = "none";
      }
    }
  }

  function updateBgmPill(track) {
    if (!bgmPillEl || !track) return;
    if (bgmTitleEl) {
      bgmTitleEl.textContent = track.shortTitle || "阳光华尔兹";
    }
    if (track.enabled) {
      bgmPillEl.className = "bgm-pill";
      bgmPillEl.setAttribute("aria-label", "当前背景音乐：" + track.title + "，点击静音");
      bgmPillEl.setAttribute("title", track.title + " · 点击静音");
    } else {
      bgmPillEl.className = "bgm-pill muted";
      bgmPillEl.setAttribute("aria-label", "背景音乐已静音，点击开启");
      bgmPillEl.setAttribute("title", "背景音乐已静音 · 点击开启");
    }
  }

  function updatePrompt(nearest) {
    if (!promptBtn) return;
    if (nearest && !modalOpen) {
      promptBtn.textContent = nearest.label;
      promptBtn.className = "action-prompt visible";
      promptBtn.setAttribute("data-kind", nearest.kind);
    } else {
      promptBtn.className = "action-prompt";
    }
  }

  function updateLabels(list) {
    if (!labelsLayer) return;
    var activeIds = {};
    for (var i = 0; i < list.length; i++) {
      var it = list[i];
      activeIds[it.id] = true;
      var el = labelPool[it.id];
      if (!el) {
        el = document.createElement("div");
        el.className = "world-label kind-" + it.kind;
        el.textContent = it.text;
        labelsLayer.appendChild(el);
        labelPool[it.id] = el;
      } else {
        el.textContent = it.text;
        el.className = "world-label kind-" + it.kind;
      }
      el.style.transform = "translate3d(" + it.x.toFixed(0) + "px, " + it.y.toFixed(0) + "px, 0) translate(-50%, -100%)";
      el.style.display = modalOpen ? "none" : "block";
    }
    var keys = Object.keys(labelPool);
    for (var j = 0; j < keys.length; j++) {
      if (!activeIds[keys[j]]) {
        labelPool[keys[j]].style.display = "none";
      }
    }
  }

  function clearLabels() {
    if (!labelsLayer) return;
    labelsLayer.innerHTML = "";
    labelPool = {};
  }

  function openModal(title, renderBody) {
    if (!modalBackdrop || !modalBox) return;
    modalOpen = true;
    modalBox.innerHTML = "";
    var head = document.createElement("div");
    head.className = "modal-head";
    var h2 = document.createElement("h2");
    h2.textContent = title;
    var closeBtn = document.createElement("button");
    closeBtn.className = "modal-close";
    closeBtn.type = "button";
    closeBtn.setAttribute("aria-label", "关闭");
    closeBtn.innerHTML =
      "<svg viewBox='0 0 24 24' width='16' height='16' aria-hidden='true'>" +
      "<path d='M6 6 L18 18 M18 6 L6 18' stroke='#FFFFFF' stroke-width='3.4' stroke-linecap='round'/>" +
      "</svg>";
    closeBtn.addEventListener("click", closeModal);
    head.appendChild(h2);
    head.appendChild(closeBtn);
    modalBox.appendChild(head);

    var body = document.createElement("div");
    body.className = "modal-body";
    renderBody(body);
    modalBox.appendChild(body);
    modalBackdrop.className = "modal-backdrop open";
    updatePrompt(null);
    haptic("light");
  }

  function closeModal() {
    modalOpen = false;
    if (modalBackdrop) modalBackdrop.className = "modal-backdrop";
  }

  if (modalBackdrop) {
    modalBackdrop.addEventListener("click", function (e) {
      if (e.target === modalBackdrop) closeModal();
    });
  }

  // --- 1. Wishing Modal ---
  function openWishModal(place) {
    var selectedBottle = "blue";
    openModal(place === "church_altar" ? "圣坛祈愿 · 献上星愿" : "许愿池 · 投瓶许愿", function (body) {
      var desc = document.createElement("p");
      desc.className = "modal-desc";
      desc.textContent =
        place === "church_altar"
          ? "在温暖的彩绘玻璃光束下，写下你的心愿吧。"
          : "挑选一只许愿瓶，写下心愿投进爱心广场许愿池！";
      body.appendChild(desc);

      var input = document.createElement("textarea");
      input.className = "wish-input";
      input.maxLength = 60;
      input.rows = 2;
      input.placeholder = "写下你的心愿（最多 60 字）……";
      input.value = WISH_PRESETS[0];
      body.appendChild(input);

      var presetWrap = document.createElement("div");
      presetWrap.className = "chip-row";
      for (var i = 0; i < WISH_PRESETS.length; i++) {
        (function (txt) {
          var chip = document.createElement("button");
          chip.type = "button";
          chip.className = "chip-btn";
          chip.textContent = txt.slice(0, 10) + "…";
          chip.addEventListener("click", function () {
            input.value = txt;
          });
          presetWrap.appendChild(chip);
        })(WISH_PRESETS[i]);
      }
      body.appendChild(presetWrap);

      var colorLabel = document.createElement("div");
      colorLabel.className = "field-label";
      colorLabel.textContent = "选择漂流瓶颜色";
      body.appendChild(colorLabel);

      var colorRow = document.createElement("div");
      colorRow.className = "bottle-row";
      var colorBtns = [];
      for (var j = 0; j < BOTTLE_COLORS.length; j++) {
        (function (bc) {
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "bottle-btn" + (bc.id === selectedBottle ? " active" : "");
          btn.innerHTML = "<span class='swatch-dot' style='background:" + bc.hex + "'></span>" + bc.name;
          btn.addEventListener("click", function () {
            selectedBottle = bc.id;
            for (var k = 0; k < colorBtns.length; k++) {
              colorBtns[k].className = "bottle-btn" + (colorBtns[k] === btn ? " active" : "");
            }
          });
          colorBtns.push(btn);
          colorRow.appendChild(btn);
        })(BOTTLE_COLORS[j]);
      }
      body.appendChild(colorRow);

      var submit = document.createElement("button");
      submit.type = "button";
      submit.className = "primary-btn";
      submit.textContent = place === "church_altar" ? "✦ 献上圣坛星愿" : "✦ 投入许愿池";
      submit.addEventListener("click", function () {
        var text = (input.value || "").trim() || WISH_PRESETS[0];
        closeModal();
        handlers.onSubmitWish(place, text, selectedBottle);
      });
      body.appendChild(submit);
    });
  }

  // --- 2. Wish Journal Modal ---
  function openWishJournal(wishes) {
    openModal("我的许愿漂流本", function (body) {
      if (!wishes || wishes.length === 0) {
        var empty = document.createElement("p");
        empty.className = "modal-desc";
        empty.textContent = "还没有投过许愿瓶哦，快去广场左下角的许愿池或教堂圣坛许个愿吧！";
        body.appendChild(empty);
        return;
      }
      var list = document.createElement("div");
      list.className = "journal-list";
      for (var i = wishes.length - 1; i >= 0; i--) {
        var w = wishes[i];
        var card = document.createElement("div");
        card.className = "journal-card";
        var top = document.createElement("div");
        top.className = "journal-meta";
        top.textContent = (w.place === "church_altar" ? "爱心教堂圣坛" : "广场许愿池") + " · " + w.date;
        var tx = document.createElement("div");
        tx.className = "journal-text";
        tx.textContent = "“" + w.text + "”";
        card.appendChild(top);
        card.appendChild(tx);
        list.appendChild(card);
      }
      body.appendChild(list);
    });
  }

  // --- 3. Classic Mole's World NPC Dialogue Modal ---
  function openDialogue(dlg) {
    openModal("庄园居民对话", function (body) {
      var wrap = document.createElement("div");
      wrap.className = "dialogue-wrap";

      var portraitCol = document.createElement("div");
      portraitCol.className = "npc-portrait-col";

      var badge = document.createElement("div");
      badge.className = "npc-avatar";
      badge.innerHTML = getNpcPortraitSvg(dlg.speaker, dlg.avatarColor);

      var nameplate = document.createElement("div");
      nameplate.className = "npc-nameplate";
      nameplate.textContent = dlg.speaker;

      portraitCol.appendChild(badge);
      portraitCol.appendChild(nameplate);

      var textBox = document.createElement("div");
      textBox.className = "dialogue-text";
      var roleTag = document.createElement("div");
      roleTag.className = "npc-role-tag";
      roleTag.textContent = dlg.role;
      textBox.appendChild(roleTag);

      for (var i = 0; i < dlg.lines.length; i++) {
        var p = document.createElement("p");
        p.textContent = dlg.lines[i];
        textBox.appendChild(p);
      }
      wrap.appendChild(portraitCol);
      wrap.appendChild(textBox);
      body.appendChild(wrap);

      var choicesBox = document.createElement("div");
      choicesBox.className = "dialogue-choices";
      for (var j = 0; j < dlg.choices.length; j++) {
        (function (ch) {
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "choice-btn";
          btn.innerHTML = SVG_SPEECH_BUBBLE + "<span class='choice-label'></span>";
          var lbl = btn.querySelector(".choice-label");
          if (lbl) lbl.textContent = ch.label;
          btn.addEventListener("click", function () {
            if (ch.close) {
              closeModal();
              return;
            }
            if (ch.closeAndDo) {
              closeModal();
              ch.closeAndDo();
              return;
            }
            if (ch.action) {
              var reply = ch.action();
              if (reply) {
                textBox.innerHTML = "";
                var rt = document.createElement("div");
                rt.className = "npc-role-tag";
                rt.textContent = dlg.role;
                textBox.appendChild(rt);
                var rp = document.createElement("p");
                rp.textContent = reply;
                textBox.appendChild(rp);
                choicesBox.innerHTML = "";
                var doneBtn = document.createElement("button");
                doneBtn.type = "button";
                doneBtn.className = "primary-btn";
                doneBtn.textContent = "好的，记下啦！";
                doneBtn.addEventListener("click", closeModal);
                choicesBox.appendChild(doneBtn);
              } else {
                closeModal();
              }
            }
          });
          choicesBox.appendChild(btn);
        })(dlg.choices[j]);
      }
      body.appendChild(choicesBox);
    });
  }

  // --- 4. Wardrobe Modal ---
  function openWardrobe(currentOutfitId) {
    openModal("小摩尔换装衣橱", function (body) {
      var list = document.createElement("div");
      list.className = "outfit-list";
      for (var i = 0; i < OUTFITS.length; i++) {
        (function (of) {
          var card = document.createElement("button");
          card.type = "button";
          card.className = "outfit-card" + (of.id === currentOutfitId ? " active" : "");
          var dot = document.createElement("span");
          dot.className = "outfit-swatch";
          dot.style.background = of.swatch;
          var info = document.createElement("span");
          info.className = "outfit-info";
          var title = document.createElement("strong");
          title.textContent = of.name + " ";
          var tag = document.createElement("em");
          tag.textContent = of.tag;
          title.appendChild(tag);
          var desc = document.createElement("small");
          desc.textContent = of.desc;
          info.appendChild(title);
          info.appendChild(desc);
          card.appendChild(dot);
          card.appendChild(info);
          card.addEventListener("click", function () {
            handlers.onSelectOutfit(of.id);
            closeModal();
            showToast("已换上「" + of.name + "」");
          });
          list.appendChild(card);
        })(OUTFITS[i]);
      }
      body.appendChild(list);
    });
  }

  // --- 5. Passport & Quick Map ---
  function openPassport(state) {
    openModal("庄园地图 · 集章通行证 (" + state.stamps.length + "/" + STAMPS.length + ")", function (body) {
      var grid = document.createElement("div");
      grid.className = "stamp-grid";
      for (var i = 0; i < STAMPS.length; i++) {
        var st = STAMPS[i];
        var got = state.stamps.indexOf(st.id) >= 0;
        var cell = document.createElement("div");
        cell.className = "stamp-cell" + (got ? " earned" : "");
        var ic = document.createElement("div");
        ic.className = "stamp-icon";
        ic.textContent = got ? st.icon : "○";
        var nm = document.createElement("div");
        nm.className = "stamp-name";
        nm.textContent = st.name;
        var wh = document.createElement("div");
        wh.className = "stamp-where";
        wh.textContent = got ? "已盖章" : st.where;
        cell.appendChild(ic);
        cell.appendChild(nm);
        cell.appendChild(wh);
        grid.appendChild(cell);
      }
      body.appendChild(grid);

      var mapLabel = document.createElement("div");
      mapLabel.className = "field-label";
      mapLabel.textContent = "庄园快捷传送 · 点击直达各场景";
      body.appendChild(mapLabel);
      var navRow = document.createElement("div");
      navRow.className = "chip-row";
      var order = ["plaza", "church", "police", "press", "guide"];
      for (var j = 0; j < order.length; j++) {
        (function (sid) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "chip-btn";
          b.textContent = SCENE_LAYOUT[sid].title;
          b.addEventListener("click", function () {
            closeModal();
            handlers.onTeleport(sid);
          });
          navRow.appendChild(b);
        })(order[j]);
      }
      body.appendChild(navRow);
    });
  }

  // --- 6. Board Modal ---
  function openBoard(boardId) {
    var bd = BOARDS[boardId];
    if (!bd) return;
    openModal(bd.title, function (body) {
      var ul = document.createElement("ul");
      ul.className = "board-list";
      for (var i = 0; i < bd.items.length; i++) {
        var li = document.createElement("li");
        li.textContent = bd.items[i];
        ul.appendChild(li);
      }
      body.appendChild(ul);
    });
  }

  // --- 7. Postcard / 《摩尔时报》号外 Studio ---
  function openPostcardStudio(snapshotDataUrl, initialStyle, opts) {
    var style = initialStyle || "postcard";
    var currentCardUrl = "";

    openModal("打卡明信片 · 分享小红书", function (body) {
      var tabRow = document.createElement("div");
      tabRow.className = "chip-row";
      var btnCard = document.createElement("button");
      btnCard.type = "button";
      btnCard.className = "chip-btn" + (style === "postcard" ? " active" : "");
      btnCard.textContent = "爱心教堂明信片";
      var btnNews = document.createElement("button");
      btnNews.type = "button";
      btnNews.className = "chip-btn" + (style === "newspaper" ? " active" : "");
      btnNews.textContent = "《摩尔时报》号外";
      tabRow.appendChild(btnCard);
      tabRow.appendChild(btnNews);
      body.appendChild(tabRow);

      var previewImg = document.createElement("img");
      previewImg.className = "postcard-preview";
      previewImg.alt = "3D 打卡明信片预览";
      body.appendChild(previewImg);

      var btnRow = document.createElement("div");
      btnRow.className = "postcard-actions";
      var saveBtn = document.createElement("button");
      saveBtn.type = "button";
      saveBtn.className = "secondary-btn";
      saveBtn.textContent = "保存相册";
      var postBtn = document.createElement("button");
      postBtn.type = "button";
      postBtn.className = "primary-btn";
      postBtn.textContent = "发布小红书笔记";
      var shareBtn = document.createElement("button");
      shareBtn.type = "button";
      shareBtn.className = "secondary-btn";
      shareBtn.textContent = "分享小工具";
      btnRow.appendChild(saveBtn);
      btnRow.appendChild(postBtn);
      btnRow.appendChild(shareBtn);
      body.appendChild(btnRow);

      function renderCard(nextStyle) {
        style = nextStyle;
        btnCard.className = "chip-btn" + (style === "postcard" ? " active" : "");
        btnNews.className = "chip-btn" + (style === "newspaper" ? " active" : "");
        composePostcard(snapshotDataUrl, {
          style: style,
          sceneTitle: opts.sceneTitle,
          latestWish: opts.latestWish,
          stampCount: opts.stampCount,
          outfitName: opts.outfitName,
        }).then(function (url) {
          currentCardUrl = url;
          previewImg.src = url;
        });
      }

      btnCard.addEventListener("click", function () { renderCard("postcard"); });
      btnNews.addEventListener("click", function () { renderCard("newspaper"); });
      saveBtn.addEventListener("click", function () {
        if (!currentCardUrl) return;
        savePhotoToAlbum(currentCardUrl).then(function (res) {
          showToast(res.message || "已完成");
        });
      });
      postBtn.addEventListener("click", function () {
        if (!currentCardUrl) return;
        postXhsNote(
          "3D爱心教堂打卡·" + opts.sceneTitle,
          "把童年经典爱心教堂从2D还原成了可逛3D场景！今天穿了" + opts.outfitName + "，许愿：“" + opts.latestWish + "” #摩尔庄园 #爱心教堂 #童年回忆",
          currentCardUrl
        ).then(function (res) {
          showToast(res.message || "已完成");
        });
      });
      shareBtn.addEventListener("click", function () {
        shareMiniTool(currentCardUrl).then(function (res) {
          showToast(res.message || "已完成");
        });
      });

      renderCard(style);
    });
  }

  return {
    showToast: showToast,
    setFade: setFade,
    setLoading: setLoading,
    updateHud: updateHud,
    updateBgmPill: updateBgmPill,
    updatePrompt: updatePrompt,
    updateLabels: updateLabels,
    clearLabels: clearLabels,
    isModalOpen: function () { return modalOpen; },
    closeModal: closeModal,
    openWishModal: openWishModal,
    openWishJournal: openWishJournal,
    openDialogue: openDialogue,
    openWardrobe: openWardrobe,
    openPassport: openPassport,
    openBoard: openBoard,
    openPostcardStudio: openPostcardStudio,
  };
}
