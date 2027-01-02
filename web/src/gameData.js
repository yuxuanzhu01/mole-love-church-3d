/**
 * Shared game configuration, unified v4 seamless open-world scene layout,
 * 7 casual Mole outfits, 6-Stamp Passport, curated wishes, boards, and rich NPC dialogues.
 */
import layoutJson from "../../shared/scene_layout.json";

export var SCENE_LAYOUT = layoutJson.scenes;

export var OUTFITS = [
  {
    id: "outfit_overalls",
    name: "经典摩尔背带裤装",
    tag: "庄园日常",
    desc: "纯白短袖T恤配经典丹宁蓝 M 徽章背带裤，清爽百搭的庄园日常人气穿搭！",
    swatch: "#2d6fd4",
  },
  {
    id: "outfit_student",
    name: "清爽学生套装",
    tag: "经典学院 · #183",
    desc: "摩尔博物馆经典 #183 日常套装：焦糖圆帽、金边白水手衫配天蓝领结与明黄短裤！",
    swatch: "#f5b824",
  },
  {
    id: "outfit_molele",
    name: "摩乐乐元气马甲装",
    tag: "经典日常",
    desc: "明黄纽扣休闲马甲叠穿白T，系上标志性大红探险领巾与皮带，元气满满！",
    swatch: "#e84a27",
  },
  {
    id: "outfit_summer",
    name: "夏日郊游套装",
    tag: "清新出游 · #334",
    desc: "摩尔博物馆经典 #334 日常套装：浅紫短发、奶白遮阳帽配蓝白波点百褶裙！",
    swatch: "#78c8fa",
  },
  {
    id: "outfit_raincoat",
    name: "小黄鸭雨衣套装",
    tag: "雨天萌趣",
    desc: "亮黄小黄鸭兜帽雨衣配小白云雨靴，下雨天在爱心广场踩水花也不怕湿哒哒！",
    swatch: "#ffd422",
  },
  {
    id: "outfit_hoodie",
    name: "奶白草莓卫衣休闲装",
    tag: "甜酷日常",
    desc: "奶白宽松连帽卫衣印着元气大草莓，搭浅蓝牛仔短裤，日常逛庄园轻松百搭！",
    swatch: "#ff829e",
  },
  {
    id: "outfit_sailor",
    name: "经典蓝白海魂衫水手装",
    tag: "经典水手",
    desc: "深蓝白条海魂水手领上衣配正红领结与贝雷帽，清风拂过小桥流水时最上镜！",
    swatch: "#1e4380",
  },
];

export var STAMPS = [
  { id: "stamp_pool", name: "许愿池星愿", icon: "★", where: "爱心广场" },
  { id: "stamp_claw", name: "克劳祈福印", icon: "✚", where: "爱心教堂" },
  { id: "stamp_aier", name: "警署巡逻章", icon: "🛡", where: "警察局" },
  { id: "stamp_amy", name: "时报头条章", icon: "✎", where: "摩尔报社" },
  { id: "stamp_tutu", name: "主编金羽章", icon: "♛", where: "摩尔报社" },
  { id: "stamp_jessie", name: "向导勋章", icon: "✦", where: "向导社" },
];

export var WISH_PRESETS = [
  "愿庄园永远充满欢笑与阳光",
  "愿我的小拉姆健康快乐长大",
  "希望今年所有的心愿都能闪闪发光",
  "愿和好朋友永远做彼此的邻居",
];

export var BOTTLE_COLORS = [
  { id: "blue", name: "星海蓝", color: 0x4fc3ff, hex: "#4fc3ff" },
  { id: "pink", name: "樱花粉", color: 0xff7eb6, hex: "#ff7eb6" },
  { id: "gold", name: "晨光金", color: 0xffd152, hex: "#ffd152" },
];

export var BOARDS = {
  police_board: {
    title: "警署公告栏 · 今日值班表",
    items: [
      "早班：艾尔警官 —— 爱心广场巡逻与警署接警",
      "午班：SMC 见习警官 —— 核查许愿池闪光漂流瓶",
      "公告：请小摩尔文明游览爱心教堂，不要踩踏花圃与南瓜地。",
      "提示：完成巡逻委托可获「SMC 见习警官」纪念印章！",
    ],
  },
  mushroom_board: {
    title: "热心蘑菇板 · 庄园指南",
    items: [
      "无缝漫游：靠近警署、报社、向导社与爱心教堂木门即可自动推门进入，透过窗户还能看到外面风景！",
      "集章打卡：拜访许愿池、克劳神父、艾尔警官、艾米、兔兔、杰西集齐 6 枚印章！",
      "趣味互动：试试点击大钟、邮筒、南瓜、路灯、打字机、溪水等小物件，以及切换早/午/晚/夜与晴雨天！",
      "隐藏彩蛋：摩尔银行 ATM 每天可领取纪念摩尔豆，救治室可为小拉姆祈福。",
    ],
  },
};

function clamp01(v) {
  return Math.max(0, Math.min(1, v));
}

/**
 * Unified v4 ground elevation across the seamless open-world plaza, wooden arch bridge,
 * terrace ramps, 2F Press staircase/balcony, Guide stage, and Church raised altar.
 */
export function getGroundHeight(sceneId, x, z) {
  // 1. Press 2F interior (z <= -8.2) & exterior balcony (z in (-8.2, -5.6])
  if (z >= -18.2 && z <= -8.2 && x >= -16.2 && x <= -8.15) {
    return 3.2;
  }
  if (z > -8.2 && z <= -5.6 && x >= -16.2 && x <= -7.7) {
    return 3.2;
  }

  // 2. Press wooden staircase ramp (x in [-10.3, -7.7], z in (-5.6, -2.0])
  if (x >= -10.3 && x <= -7.7 && z > -5.6 && z <= -2.0) {
    var tStair = (z - -5.6) / (-2.0 - -5.6);
    return 3.2 * (1.0 - clamp01(tStair)) + 0.9 * clamp01(tStair);
  }

  // 3. Guide interior raised stage & side step
  if (x >= -6.65 && x <= -3.0 && z >= -16.6 && z <= -14.05) {
    return 1.45;
  }
  if (x > -3.0 && x <= -2.35 && z >= -15.8 && z <= -14.05) {
    var tGuide = (-2.35 - x) / 0.65;
    return 0.9 + 0.55 * clamp01(tGuide);
  }

  // 4. Church interior raised altar dais (centered 17.2, -17.0, r=3.15) & front twin steps
  var adx = x - 17.2;
  var adz = z + 17.0;
  if (adx * adx + adz * adz <= 3.15 * 3.15) {
    return 0.9;
  }
  if (((x >= 13.7 && x <= 15.1) || (x >= 19.3 && x <= 20.7)) && z >= -14.55 && z <= -13.45) {
    var tAltar = (-13.45 - z) / 1.1;
    return 0.35 + 0.55 * clamp01(tAltar);
  }

  // 5. East-side wooden arch bridge over the stream (小桥流水)
  if (x >= 24.2 && x <= 30.0 && z >= -0.25 && z <= 2.85) {
    var u = clamp01((x - 24.2) / 5.8);
    return 0.35 * (1.0 - u) + 0.28 * u + 0.75 * Math.sin(Math.PI * u);
  }

  // 6. East riverbank bridge landing & meadow beyond bridge
  if (x > 30.0 && x <= 32.1 && z >= -0.9 && z <= 3.5) {
    return 0.28;
  }
  if (x > 30.0) {
    return x >= 32.15 && z >= -7.7 && z <= 10.3 ? 0.25 : 0.22;
  }

  // 7. Church courtyard & sanctuary base floor + front courtyard steps
  if (x >= 7.6 && x <= 24.6 && z >= -21.5 && z <= 2.6) {
    return 0.35;
  }
  if (x >= 7.6 && x <= 24.6 && z > 2.6 && z <= 3.8) {
    var tChurch = (3.8 - z) / 1.2;
    return 0.35 * clamp01(tChurch);
  }

  // 8. Upper terrace (west/center: Police, Guide, Bank) + south stone ramp
  if (x < 7.6) {
    if (z <= -1.2) return 0.9;
    if (z < 0.6) {
      var tTerrace = (0.6 - z) / 1.8;
      return 0.9 * clamp01(tTerrace);
    }
  }

  return 0.0;
}

/**
 * Determine which interior building zone (or outdoor "plaza") contains (x, y, z).
 */
export function getActiveZone(x, y, z) {
  var plaza = SCENE_LAYOUT.plaza;
  var zones = plaza && plaza.zones ? plaza.zones : [];
  for (var i = 0; i < zones.length; i++) {
    var zn = zones[i];
    if (
      x >= zn.minX &&
      x <= zn.maxX &&
      z >= zn.minZ &&
      z <= zn.maxZ &&
      y >= zn.minY &&
      y <= zn.maxY
    ) {
      return zn.id;
    }
  }
  return "plaza";
}

/**
 * Surface classification for realistic footsteps ("wood" | "grass" | "stone").
 */
export function getSurfaceType(x, y, z, zoneId) {
  if (zoneId === "police" || zoneId === "press" || zoneId === "guide") {
    return "wood";
  }
  if (zoneId === "church") {
    return "stone";
  }
  // Wooden arch bridge
  if (x >= 24.2 && x <= 30.0 && z >= -0.25 && z <= 2.85) {
    return "wood";
  }
  // Press wooden exterior staircase & 2F balcony
  if (x >= -16.2 && x <= -7.7 && z >= -8.4 && z <= -2.0 && y > 1.05) {
    return "wood";
  }
  // Grassy lawns: terrace left/mid lawns, east riverbank meadow, south park edge
  if (
    (x <= -21.0 && z >= -5.4 && z <= -1.6) ||
    (x >= -18.0 && x <= -11.4 && z >= -3.8 && z <= -1.4) ||
    x > 30.0 ||
    z > 13.8
  ) {
    return "grass";
  }
  return "stone";
}

export function buildNpcDialogue(npcId, state, actions) {
  var q = state.questStage; // 0: start, 1: find bottle at pool, 2: report to Amy, 3: return to Ai'er, 4: done

  if (npcId === "npc_claw") {
    return {
      speaker: "克劳神父",
      role: "爱心教堂神父",
      avatarColor: "#d9363e",
      lines: [
        "欢迎来到爱心教堂，小摩尔。阳光穿过彩绘玻璃的时候，连拉姆的叶子都会泛起金光呢。",
        "只要心怀善意，你在许愿池投下的每一只漂流瓶，圣堂都会为你铭记。",
      ],
      choices: [
        {
          label: "领取祈福印章",
          action: function () {
            var added = actions.awardStamp("stamp_claw", "获得「克劳祈福印」");
            return added
              ? "愿星光与爱心永远守护你和你的小拉姆！印章已经盖好啦。"
              : "你的通行证上已经盖满克劳神父的祝福印啦，常来坐坐！";
          },
        },
        {
          label: "在圣坛前许个愿",
          closeAndDo: function () {
            actions.openWishModal("church_altar");
          },
        },
        { label: "谢谢神父，我再逛逛", close: true },
      ],
    };
  }

  if (npcId === "npc_aier") {
    if (q === 0) {
      return {
        speaker: "艾尔警官",
        role: "摩尔庄园警署警长",
        avatarColor: "#243b6b",
        lines: [
          "敬礼！欢迎来到摩尔庄园警署，小摩尔。",
          "刚才有居民报告说，广场左下角的许愿池边多了一只奇怪的闪光漂流瓶。你能帮我跑一趟调查吗？",
        ],
        choices: [
          {
            label: "没问题！我这就去看看",
            action: function () {
              actions.setQuestStage(1);
              return "太棒了！去广场左下角许愿池边拾取闪光的漂流瓶，然后顺着楼梯推门进入摩尔报社交给艾米记者吧。";
            },
          },
          {
            label: "先盖个警署打卡章",
            action: function () {
              var added = actions.awardStamp("stamp_aier", "获得「警署巡逻章」");
              return added ? "警署印章盖好啦！记得随时关注公告栏的值班表。" : "已经盖过章啦，随时欢迎加入巡逻！";
            },
          },
          { label: "稍后再来", close: true },
        ],
      };
    }
    if (q === 3) {
      return {
        speaker: "艾尔警官",
        role: "摩尔庄园警署警长",
        avatarColor: "#243b6b",
        lines: [
          "艾米已经发来加急简报了——原来那是庄园建园纪念漂流瓶！",
          "干得漂亮，你真是一名出色的 SMC 见习警官！",
        ],
        choices: [
          {
            label: "领取巡逻勋章与奖励",
            action: function () {
              actions.setQuestStage(4);
              actions.awardBeans(200);
              actions.awardStamp("stamp_aier", "获得「警署巡逻章」");
              return "奖励 200 摩尔豆和「警署巡逻章」！还可以去衣橱换上「摩乐乐元气马甲装」拍张照哦！";
            },
          },
        ],
      };
    }
    return {
      speaker: "艾尔警官",
      role: "摩尔庄园警署警长",
      avatarColor: "#243b6b",
      lines: [
        q === 4
          ? "今天的爱心广场一派祥和，感谢你的帮忙，见习警官！"
          : q === 1
          ? "闪光漂流瓶就在广场左下角的许愿池旁，快去看看吧！"
          : "线索瓶拿到了吗？请顺着楼梯去摩尔报社交给艾米记者。",
      ],
      choices: [
        {
          label: "换上摩乐乐马甲去巡逻",
          closeAndDo: function () {
            actions.setOutfit("outfit_molele");
          },
        },
        {
          label: "盖个警署章",
          action: function () {
            var added = actions.awardStamp("stamp_aier", "获得「警署巡逻章」");
            return added ? "警署巡逻章已经盖好！" : "章已经盖过啦，辛苦巡逻了！";
          },
        },
        { label: "收到，去巡逻啦", close: true },
      ],
    };
  }

  if (npcId === "npc_amy") {
    if (q === 2) {
      return {
        speaker: "艾米记者",
        role: "摩尔报社首席记者",
        avatarColor: "#f27d24",
        lines: [
          "哇，你拿到了那只闪光漂流瓶！让我用复古相机拍一张……",
          "天哪，里面写着：“致未来再回到爱心教堂的每一位小摩尔，愿童年永不打烊！”这绝对是头版新闻！",
        ],
        choices: [
          {
            label: "交出线索并盖时报章",
            action: function () {
              actions.setQuestStage(3);
              actions.awardStamp("stamp_amy", "获得「时报头条章」");
              return "已盖上「时报头条章」！快回去向艾尔警官复命领奖励吧！";
            },
          },
        ],
      };
    }
    return {
      speaker: "艾米记者",
      role: "摩尔报社首席记者",
      avatarColor: "#f27d24",
      lines: [
        "咔嚓！你好呀小摩尔，透过报社窗户就能望见整个爱心广场，采风可方便啦。",
        "点击右上角的「拍照」，就能直接生成你的专属《摩尔时报》号外头版哦！",
      ],
      choices: [
        {
          label: "领取时报头条章",
          action: function () {
            var added = actions.awardStamp("stamp_amy", "获得「时报头条章」");
            return added ? "盖好啦！欢迎换上日常学院装一起采风。" : "已经盖过章啦，随时来看旧档案柜！";
          },
        },
        {
          label: "拍一份《摩尔时报》号外",
          closeAndDo: function () {
            actions.openPostcard("newspaper");
          },
        },
        { label: "待会再来聊", close: true },
      ],
    };
  }

  if (npcId === "npc_tutu") {
    return {
      speaker: "兔兔主编",
      role: "《摩尔时报》总编辑",
      avatarColor: "#e65e95",
      lines: [
        "欢迎光临编辑部！后面的绿色档案柜收藏着 2008 年到 2015 年的每一期珍贵摩尔时报。",
        "点一点桌子上的打字机或稿纸堆，还能听到清脆的采编声呢。",
      ],
      choices: [
        {
          label: "领取主编金羽章",
          action: function () {
            var added = actions.awardStamp("stamp_tutu", "获得「主编金羽章」");
            return added ? "盖章完成！谢谢你喜欢《摩尔时报》。" : "主编金羽章已经在你的本子上闪烁啦。";
          },
        },
        {
          label: "换上清爽学生套装",
          closeAndDo: function () {
            actions.setOutfit("outfit_student");
          },
        },
        { label: "好的主编", close: true },
      ],
    };
  }

  // npc_jessie
  var count = state.stamps.length;
  return {
    speaker: "杰西向导",
    role: "摩尔向导社主任",
    avatarColor: "#2c89d6",
    lines: [
      "嗨！欢迎来到爱心向导社！你已经收集了 " + count + " / " + STAMPS.length + " 枚爱心广场印章。",
      count >= STAMPS.length
        ? "太了不起啦！你已经集齐全部纪念印章，是当之无愧的荣誉向导！"
        : "去拜访许愿池、克劳神父、艾尔警官、艾米记者和兔兔主编，就能集齐整本通行证哦。",
    ],
    choices: [
      {
        label: "领取向导勋章",
        action: function () {
          var added = actions.awardStamp("stamp_jessie", "获得「向导勋章」");
          return added ? "向导勋章已盖章！热心助人的摩尔最闪亮。" : "已经盖过向导勋章啦，去拍张大合影吧！";
        },
      },
      {
        label: "看看我的集章通行证",
        closeAndDo: function () {
          actions.openPassport();
        },
      },
      { label: "我继续探索", close: true },
    ],
  };
}
