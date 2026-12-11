[规则.md](https://github.com/user-attachments/files/36202281/default.md)
# 规则总表

## 一、核心定位与运行边界
[README.md](https://github.com/user-attachments/files/36202288/README.md)
[index.html](https://github.com/user-attachments/files/36202286/index.html)
[history.json](https://github.com/user-attachments/files/36202285/history.json)
[fetch.py](https://github.com/user-attachments/files/36202283/fetch.py)
[data.json](https://github.com/user-attachments/files/36202282/data.json)

- 运行环境：部署于 GitHub 私有仓库，整体低成本运行，仅保留必要商业数据源成本（如约 $16/月的 API-Football Pro 订阅）。
- 调度与口径：每 1 小时自动运行一次并保留手动触发；同一天多次运行时，以最新一小时的分析结果为准（需留意 GitHub Actions 调度延迟及长期无提交停用风险）。
- 合规与抓取红线：纯个人自用、仅采公开信息，严禁资金交易与外围渠道；严禁高频抓取足彩网页，体彩网仅作低频场次获取，每小时高频动态刷新全部由 API-Football Pro（及天气接口）承担。
- 赛程过滤基准：只要体彩竞彩开售的场次即可纳入抓取范围，自动过滤已开赛、已取消/延期及已截售场次，不强行在时区换算上做复杂人为裁决。

## 二、三步主流程

1. 获取体彩开售赛程。低频拉取体彩竞彩开售场次与状态（常规提前 1～3 天上线，每日约 11:00 开售），剔除已开赛、取消/延期及截售场次，形成候选池。
2. API-Football Pro 动态拉取与快照比对。抓取候选池场次的赔率时间轴、伤停、临场首发、主客场表现、体能休整间隔、历史交战与开赛时段天气，与本地上一轮快照做前后比对。触发高危红线或未达标场次不作“一刀切直接淘汰”硬斩（尤其非周末场次偏少时），统一转入下方打分清单留痕。
3. 在当日场次里做判断。先有场次，再套上赔率、伤停、首发和天气，然后才分胜平负。每天固定推出 2 场。一场内部的胜、平、负按 100 分取最高的两个结果。未进这 2 场的其余场次全部列在下方打分清单。

## 三、核心评估、变动监测与分级规则

### 1. 方向概率（替代原来的 100 分加权）

- 市场底稿：当前胜平负赔率去水，得到主胜、平、客胜三个概率。
- 实力模型：Dixon-Coles 的攻防强度、Pi-rating 的主客场评分、期望进球评分，三套进球率取平均，再用 Dixon-Coles 低比分修正铺成比分表，加总成三个概率。
- 伤停：按缺阵角色增减期望进球后重算三个概率。核心射手、组织核心、主力门将、主力中卫和后腰才动；边缘替补不动。
- 天气：晴、多云、微风不改进球率；中到大雨、降雪、强风（35 km/h 以上）或极端低温只按比例降低两边期望进球。
- 表达：一场比赛三个结果合计 100 分，例如胜 60、平 20、负 20。推荐取分数最高的两个，双选把握 = 这两个分数之和。平分时平局优先于主胜，主胜优先于客胜。市场与实力模型的前两名不一致时，不进主推、副推。
- 语言模型只把已经算完的理由写成中文，不参与定方向。

### 2. 首发与重要球员变动监测（本地快照比对）

- 重要球员界定：出场时间/首发次数靠前的常规主力，以及核心射手、助攻王、主力门将、主力中卫/后腰、进攻组织核心等关键角色（边缘替补微调不视作核心变动）。
- 触发重算条件：平时无关键变动直接复用上一轮有效结果；仅当已符合基础规则的场次出现“官方首发首次公布”、“已确认首发发生重要球员落选/伤退/阵型重大调整”或“新增关键伤停/盘口异动”时，才触发重算并评估对胜/负及平局副选的影响。
- 临场兜底：首发未确认时不进主推、副推。重算后若市场与模型的前两名不一致，或前两名合计低于 80，立即降级或转入下方打分清单。

### 3. 赔率与盘口异动判断（对比初盘、1 小时前、当前）

- 正常微调：较初盘变动在 ±5% 以内，且 1 小时内波动小于 3%，正常评估。
- 方向确认：目标方向温和降水（约 3%～8%）且前两名没有被盘口带偏，维持原推荐。
- 高危异动：目标方向较初盘升水超 8%，或 1 小时内急升超 5%，禁止进首推，直接降级或转入下方打分清单。
- 低赔提示：单选赔率低于 1.30 时，叠加“平”副选的实际容错价值有限，需谨慎评估。

### 4. 首推（主推）、副推与下方打分清单规则

- 推荐结构：每天先列出足彩开售场次，再看数据，最后从这些场次里固定推出 2 场。每一场内部按 100 分取最高的两个结果（如胜 60、平 20，则该场「胜或平」）。两场各自结算，不要求两场同时命中。
- 当天这 2 场：优先用市场与模型前两名一致、合计 ≥80、首发已确认、且无高危盘口异动的场次。达标不足 2 场时，从当日未开赛场次里按分数递补，并写明递补原因。
- 下方打分与原因清单：非周末开盘场次不作直接淘汰，所有未进首推/副推的其余场次全部列在报告下方，逐场给出具体分数，并写明未入选原因（涵盖历史数据、球队实力、重要球员缺席、轮换变动、盘口、体能及天气）。

## 四、单场命中规则与每 10 场中奖率复盘

- 单场结算标准：每天的 2串1 是两场，但两场分开结算。该场赛果落在本场双选范围内即算命中；另一场不跟着算输。
- 首推与副推独立记账：首推（主推）与副推的单场战绩完全分开记录、独立计算，互不混算。
- 中奖率算法与每 10 场批次参考：
  - 计算公式：中奖率 = 命中场数 ÷ 已结算场数 × 100%（例如：1 场中 1 场 = 100%；2 场中 1 场 = 50%）。
  - 批次统计：从系统做出结果开始计第 1 场，每 10 场为一个完整参考批次（第 1～10 场、第 11～20 场……）。满 10 场时，10 场全中为 100%，中 5 场为 50%，对照 70% 以上目标检验成色；进行中的未满 10 场批次同步显示实时进度与当前中奖率。
- 报告输出顺序：顶部展示首推（主推）与副推（含降级原因，按单场列出）→ 中部展示首推与副推各自的历史每 10 场中奖率统计 → 底部完整列出其余所有场次的打分与原因清单。

{
  "updated_at": "2026-12-11 13:10:43",
  "mode": "mock",
  "schedule_note": "每天最多两场。2串1 的两场分开结算，一场中了就记一场。赛程仍是模拟。",
  "today": "2026-12-11",
  "recommendations": {
    "primary": {
      "legs": [
        {
          "id": "m5",
          "lg": "意甲 2026-12-11 22:00",
          "vs": "都灵 VS 国际米兰",
          "kickoff": "2026-12-11 22:00",
          "cup": false,
          "fat": false,
          "inj": true,
          "sc": 85,
          "stability": 85,
          "pk": "客胜或平",
          "models": "客胜60 平25",
          "consensus": 2,
          "odds_safe": true,
          "started": false,
          "tier": "primary",
          "downgrade": "",
          "dims": {
            "inj": 12,
            "form": 15,
            "hist": 25,
            "weather": 12
          },
          "t1": "客队主力门将未进名单",
          "t2": "期望进球 0.81–1.75；雷雨、微风、6°C",
          "weather_text": "雷雨、微风、6°C",
          "stadium": "主场",
          "odds_note": "盘口正常",
          "probs": {
            "home": 15,
            "draw": 25,
            "away": 60
          },
          "player_note": "有变动",
          "xi": true,
          "market": {
            "home": 13,
            "draw": 26,
            "away": 61
          },
          "lam": 0.81,
          "mu": 1.75,
          "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
        },
        {
          "id": "m3",
          "lg": "英超 2026-12-11 23:00",
          "vs": "莱斯特城 VS 曼联",
          "kickoff": "2026-12-11 23:00",
          "cup": false,
          "fat": false,
          "inj": true,
          "sc": 80,
          "stability": 80,
          "pk": "客胜或平",
          "models": "客胜55 平25",
          "consensus": 2,
          "odds_safe": true,
          "started": false,
          "tier": "primary",
          "downgrade": "",
          "dims": {
            "inj": 12,
            "form": 20,
            "hist": 25,
            "weather": 10
          },
          "t1": "主队主力门将未进名单",
          "t2": "期望进球 0.71–1.59；降雪、微风、偏冷、1°C",
          "weather_text": "降雪、微风、偏冷、1°C",
          "stadium": "主场",
          "odds_note": "盘口正常",
          "probs": {
            "home": 20,
            "draw": 25,
            "away": 55
          },
          "player_note": "有变动",
          "xi": true,
          "market": {
            "home": 24,
            "draw": 24,
            "away": 52
          },
          "lam": 0.71,
          "mu": 1.59,
          "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
        }
      ],
      "incomplete": false,
      "note": ""
    },
    "secondary": null,
    "rule": "每天最多两场。两场分开结算，一场落进自己的双选即算中。首推和副推分开记账。"
  },
  "matches": [
    {
      "id": "m0",
      "lg": "英超 2026-12-12 03:00",
      "vs": "热刺 VS 埃弗顿",
      "kickoff": "2026-12-12 03:00",
      "cup": false,
      "fat": false,
      "inj": false,
      "sc": 84,
      "stability": 84,
      "pk": "主胜或平",
      "models": "主胜55 平29",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "首发尚未公布；目标方向升水，不进首推",
      "dims": {
        "inj": 30,
        "form": 55,
        "hist": 29,
        "weather": 12
      },
      "t1": "首发尚未公布",
      "t2": "期望进球 1.64–0.67；雷雨、微风、6°C",
      "weather_text": "雷雨、微风、6°C",
      "stadium": "热刺球场",
      "odds_note": "目标方向升水，不进首推",
      "probs": {
        "home": 55,
        "draw": 29,
        "away": 16
      },
      "player_note": "有变动",
      "xi": false,
      "market": {
        "home": 50,
        "draw": 32,
        "away": 18
      },
      "lam": 1.64,
      "mu": 0.67,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m1",
      "lg": "意甲 2026-12-11 22:00",
      "vs": "尤文图斯 VS 佛罗伦萨",
      "kickoff": "2026-12-11 22:00",
      "cup": false,
      "fat": false,
      "inj": true,
      "sc": 78,
      "stability": 78,
      "pk": "主胜或平",
      "models": "主胜47 平31",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "目标方向升水，不进首推",
      "dims": {
        "inj": 12,
        "form": 47,
        "hist": 31,
        "weather": 17
      },
      "t1": "主队核心前锋缺阵",
      "t2": "期望进球 1.48–0.83；小雨、微风、7°C",
      "weather_text": "小雨、微风、7°C",
      "stadium": "安联体育场",
      "odds_note": "目标方向升水，不进首推",
      "probs": {
        "home": 47,
        "draw": 31,
        "away": 22
      },
      "player_note": "有变动",
      "xi": true,
      "market": {
        "home": 42,
        "draw": 34,
        "away": 24
      },
      "lam": 1.48,
      "mu": 0.83,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m2",
      "lg": "西甲 2026-12-12 03:00",
      "vs": "皇马 VS 巴列卡诺",
      "kickoff": "2026-12-12 03:00",
      "cup": false,
      "fat": false,
      "inj": true,
      "sc": 97,
      "stability": 97,
      "pk": "主胜或平",
      "models": "主胜86 平11",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "主推项赔率低于 1.30，双选容错有限",
      "dims": {
        "inj": 12,
        "form": 86,
        "hist": 11,
        "weather": 14
      },
      "t1": "客队后腰停赛",
      "t2": "期望进球 2.68–0.4；降雨、微风、9°C",
      "weather_text": "降雨、微风、9°C",
      "stadium": "伯纳乌",
      "odds_note": "主推项赔率低于 1.30，双选容错有限",
      "probs": {
        "home": 86,
        "draw": 11,
        "away": 3
      },
      "player_note": "有变动",
      "xi": true,
      "market": {
        "home": 86,
        "draw": 11,
        "away": 3
      },
      "lam": 2.68,
      "mu": 0.4,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m3",
      "lg": "英超 2026-12-11 23:00",
      "vs": "莱斯特城 VS 曼联",
      "kickoff": "2026-12-11 23:00",
      "cup": false,
      "fat": false,
      "inj": true,
      "sc": 80,
      "stability": 80,
      "pk": "客胜或平",
      "models": "客胜55 平25",
      "consensus": 2,
      "odds_safe": true,
      "started": false,
      "tier": "primary",
      "downgrade": "",
      "dims": {
        "inj": 12,
        "form": 20,
        "hist": 25,
        "weather": 10
      },
      "t1": "主队主力门将未进名单",
      "t2": "期望进球 0.71–1.59；降雪、微风、偏冷、1°C",
      "weather_text": "降雪、微风、偏冷、1°C",
      "stadium": "主场",
      "odds_note": "盘口正常",
      "probs": {
        "home": 20,
        "draw": 25,
        "away": 55
      },
      "player_note": "有变动",
      "xi": true,
      "market": {
        "home": 24,
        "draw": 24,
        "away": 52
      },
      "lam": 0.71,
      "mu": 1.59,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m4",
      "lg": "英超 2026-12-11 22:00",
      "vs": "南安普顿 VS 阿森纳",
      "kickoff": "2026-12-11 22:00",
      "cup": false,
      "fat": true,
      "inj": false,
      "sc": 92,
      "stability": 92,
      "pk": "客胜或平",
      "models": "客胜76 平16",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "主推项赔率低于 1.30，双选容错有限；密集赛程/欧冠分心",
      "dims": {
        "inj": 30,
        "form": 8,
        "hist": 16,
        "weather": 12
      },
      "t1": "暂无核心变动",
      "t2": "期望进球 0.45–2.21；雷雨、微风、6°C",
      "weather_text": "雷雨、微风、6°C",
      "stadium": "主场",
      "odds_note": "主推项赔率低于 1.30，双选容错有限",
      "probs": {
        "home": 8,
        "draw": 16,
        "away": 76
      },
      "player_note": "无变动",
      "xi": true,
      "market": {
        "home": 11,
        "draw": 16,
        "away": 73
      },
      "lam": 0.45,
      "mu": 2.21,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m5",
      "lg": "意甲 2026-12-11 22:00",
      "vs": "都灵 VS 国际米兰",
      "kickoff": "2026-12-11 22:00",
      "cup": false,
      "fat": false,
      "inj": true,
      "sc": 85,
      "stability": 85,
      "pk": "客胜或平",
      "models": "客胜60 平25",
      "consensus": 2,
      "odds_safe": true,
      "started": false,
      "tier": "primary",
      "downgrade": "",
      "dims": {
        "inj": 12,
        "form": 15,
        "hist": 25,
        "weather": 12
      },
      "t1": "客队主力门将未进名单",
      "t2": "期望进球 0.81–1.75；雷雨、微风、6°C",
      "weather_text": "雷雨、微风、6°C",
      "stadium": "主场",
      "odds_note": "盘口正常",
      "probs": {
        "home": 15,
        "draw": 25,
        "away": 60
      },
      "player_note": "有变动",
      "xi": true,
      "market": {
        "home": 13,
        "draw": 26,
        "away": 61
      },
      "lam": 0.81,
      "mu": 1.75,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m6",
      "lg": "英超 2026-12-11 23:00",
      "vs": "伯恩茅斯 VS 阿斯顿维拉",
      "kickoff": "2026-12-11 23:00",
      "cup": false,
      "fat": false,
      "inj": false,
      "sc": 75,
      "stability": 75,
      "pk": "客胜或平",
      "models": "客胜46 平29",
      "consensus": 2,
      "odds_safe": true,
      "started": false,
      "tier": "list",
      "downgrade": "当天 2串1 只取 2 场",
      "dims": {
        "inj": 30,
        "form": 25,
        "hist": 29,
        "weather": 14
      },
      "t1": "暂无核心变动",
      "t2": "期望进球 0.94–1.39；多云、强风、11°C",
      "weather_text": "多云、强风、11°C",
      "stadium": "主场",
      "odds_note": "盘口正常",
      "probs": {
        "home": 25,
        "draw": 29,
        "away": 46
      },
      "player_note": "无变动",
      "xi": true,
      "market": {
        "home": 26,
        "draw": 29,
        "away": 45
      },
      "lam": 0.94,
      "mu": 1.39,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m7",
      "lg": "德甲 2026-12-12 03:00",
      "vs": "多特蒙德 VS 美因茨",
      "kickoff": "2026-12-12 03:00",
      "cup": false,
      "fat": false,
      "inj": true,
      "sc": 93,
      "stability": 93,
      "pk": "主胜或平",
      "models": "主胜77 平16",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "主推项赔率低于 1.30，双选容错有限",
      "dims": {
        "inj": 12,
        "form": 77,
        "hist": 16,
        "weather": 17
      },
      "t1": "客队主力门将未进名单",
      "t2": "期望进球 2.28–0.6；小雨、微风、7°C",
      "weather_text": "小雨、微风、7°C",
      "stadium": "威斯特法伦",
      "odds_note": "主推项赔率低于 1.30，双选容错有限",
      "probs": {
        "home": 77,
        "draw": 16,
        "away": 7
      },
      "player_note": "有变动",
      "xi": true,
      "market": {
        "home": 80,
        "draw": 14,
        "away": 6
      },
      "lam": 2.28,
      "mu": 0.6,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m8",
      "lg": "英超 2026-12-12 03:00",
      "vs": "切尔西 VS 狼队",
      "kickoff": "2026-12-12 03:00",
      "cup": false,
      "fat": false,
      "inj": true,
      "sc": 93,
      "stability": 93,
      "pk": "主胜或平",
      "models": "主胜74 平19",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "主推项赔率低于 1.30，双选容错有限",
      "dims": {
        "inj": 12,
        "form": 74,
        "hist": 19,
        "weather": 14
      },
      "t1": "客队后腰停赛",
      "t2": "期望进球 2.1–0.49；降雨、微风、9°C",
      "weather_text": "降雨、微风、9°C",
      "stadium": "斯坦福桥",
      "odds_note": "主推项赔率低于 1.30，双选容错有限",
      "probs": {
        "home": 74,
        "draw": 19,
        "away": 7
      },
      "player_note": "有变动",
      "xi": true,
      "market": {
        "home": 74,
        "draw": 19,
        "away": 7
      },
      "lam": 2.1,
      "mu": 0.49,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m9",
      "lg": "西甲 2026-12-11 22:00",
      "vs": "巴萨 VS 赫罗纳",
      "kickoff": "2026-12-11 22:00",
      "cup": false,
      "fat": false,
      "inj": true,
      "sc": 92,
      "stability": 92,
      "pk": "主胜或平",
      "models": "主胜74 平18",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "主推项赔率低于 1.30，双选容错有限",
      "dims": {
        "inj": 12,
        "form": 74,
        "hist": 18,
        "weather": 12
      },
      "t1": "客队主力门将未进名单",
      "t2": "期望进球 2.18–0.67；雷雨、微风、6°C",
      "weather_text": "雷雨、微风、6°C",
      "stadium": "诺坎普",
      "odds_note": "主推项赔率低于 1.30，双选容错有限",
      "probs": {
        "home": 74,
        "draw": 18,
        "away": 8
      },
      "player_note": "有变动",
      "xi": true,
      "market": {
        "home": 76,
        "draw": 16,
        "away": 8
      },
      "lam": 2.18,
      "mu": 0.67,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m10",
      "lg": "英超 2026-12-11 23:00",
      "vs": "诺丁汉森林 VS 曼城",
      "kickoff": "2026-12-11 23:00",
      "cup": false,
      "fat": true,
      "inj": false,
      "sc": 91,
      "stability": 91,
      "pk": "客胜或平",
      "models": "客胜71 平20",
      "consensus": 2,
      "odds_safe": true,
      "started": false,
      "tier": "list",
      "downgrade": "密集赛程/欧冠分心",
      "dims": {
        "inj": 30,
        "form": 9,
        "hist": 20,
        "weather": 10
      },
      "t1": "暂无核心变动",
      "t2": "期望进球 0.56–2.02；降雪、微风、偏冷、1°C",
      "weather_text": "降雪、微风、偏冷、1°C",
      "stadium": "主场",
      "odds_note": "盘口正常",
      "probs": {
        "home": 9,
        "draw": 20,
        "away": 71
      },
      "player_note": "无变动",
      "xi": true,
      "market": {
        "home": 9,
        "draw": 20,
        "away": 71
      },
      "lam": 0.56,
      "mu": 2.02,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m11",
      "lg": "德甲 2026-12-12 03:00",
      "vs": "奥格斯堡 VS 拜仁",
      "kickoff": "2026-12-12 03:00",
      "cup": true,
      "fat": false,
      "inj": false,
      "sc": 94,
      "stability": 94,
      "pk": "客胜或平",
      "models": "客胜75 平19",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "首发尚未公布；主推项赔率低于 1.30，双选容错有限；杯赛/友谊赛轮换",
      "dims": {
        "inj": 30,
        "form": 6,
        "hist": 19,
        "weather": 18
      },
      "t1": "首发尚未公布",
      "t2": "期望进球 0.6–2.21；晴、微风、偏冷、4°C",
      "weather_text": "晴、微风、偏冷、4°C",
      "stadium": "主场",
      "odds_note": "主推项赔率低于 1.30，双选容错有限",
      "probs": {
        "home": 6,
        "draw": 19,
        "away": 75
      },
      "player_note": "有变动",
      "xi": false,
      "market": {
        "home": 5,
        "draw": 19,
        "away": 76
      },
      "lam": 0.6,
      "mu": 2.21,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m12",
      "lg": "英超 2026-12-11 19:30",
      "vs": "布莱顿 VS 利物浦",
      "kickoff": "2026-12-11 19:30",
      "cup": false,
      "fat": false,
      "inj": false,
      "sc": 85,
      "stability": 85,
      "pk": "客胜或平",
      "models": "客胜59 平26",
      "consensus": 2,
      "odds_safe": true,
      "started": false,
      "tier": "list",
      "downgrade": "首发尚未公布",
      "dims": {
        "inj": 30,
        "form": 15,
        "hist": 26,
        "weather": 17
      },
      "t1": "首发尚未公布",
      "t2": "期望进球 0.94–1.8；小雨、微风、7°C",
      "weather_text": "小雨、微风、7°C",
      "stadium": "主场",
      "odds_note": "目标方向温和降水",
      "probs": {
        "home": 15,
        "draw": 26,
        "away": 59
      },
      "player_note": "有变动",
      "xi": false,
      "market": {
        "home": 12,
        "draw": 27,
        "away": 61
      },
      "lam": 0.94,
      "mu": 1.8,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    },
    {
      "id": "m13",
      "lg": "英超 2026-12-12 03:00",
      "vs": "纽卡斯尔 VS 西汉姆",
      "kickoff": "2026-12-12 03:00",
      "cup": false,
      "fat": false,
      "inj": false,
      "sc": 82,
      "stability": 82,
      "pk": "主胜或平",
      "models": "主胜53 平29",
      "consensus": 2,
      "odds_safe": false,
      "started": false,
      "tier": "list",
      "downgrade": "目标方向升水，不进首推",
      "dims": {
        "inj": 30,
        "form": 53,
        "hist": 29,
        "weather": 14
      },
      "t1": "暂无核心变动",
      "t2": "期望进球 1.65–0.76；降雨、微风、9°C",
      "weather_text": "降雨、微风、9°C",
      "stadium": "圣詹姆斯公园",
      "odds_note": "目标方向升水，不进首推",
      "probs": {
        "home": 53,
        "draw": 29,
        "away": 18
      },
      "player_note": "无变动",
      "xi": true,
      "market": {
        "home": 48,
        "draw": 32,
        "away": 20
      },
      "lam": 1.65,
      "mu": 0.76,
      "judge": "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
    }
  ],
  "ledger": {
    "primary": {
      "total_settled": 30,
      "total_hits": 24,
      "overall_rate": 80.0,
      "completed_batches": [
        {
          "batch_no": 1,
          "matches": 10,
          "hits": 7,
          "rate": 70.0
        },
        {
          "batch_no": 2,
          "matches": 10,
          "hits": 9,
          "rate": 90.0
        },
        {
          "batch_no": 3,
          "matches": 10,
          "hits": 8,
          "rate": 80.0
        }
      ],
      "in_progress": null,
      "recent": [
        {
          "date": "2026-12-09",
          "settled": true,
          "hit": true,
          "label": "首推",
          "vs": "巴黎圣日耳曼 VS 里尔",
          "pk": "主胜或平",
          "stability": 88,
          "result": "主胜",
          "unit": "match"
        },
        {
          "date": "2026-12-09",
          "settled": true,
          "hit": true,
          "label": "首推",
          "vs": "布莱顿 VS 利物浦",
          "pk": "客胜或平",
          "stability": 84,
          "result": "平",
          "unit": "match"
        },
        {
          "date": "2026-12-10",
          "settled": true,
          "hit": false,
          "label": "首推",
          "vs": "国际米兰 VS 都灵",
          "pk": "主胜或平",
          "stability": 90,
          "result": "客胜",
          "unit": "match"
        },
        {
          "date": "2026-12-11",
          "settled": false,
          "hit": null,
          "label": "今日首推（待赛果）",
          "vs": "都灵 VS 国际米兰",
          "pk": "客胜或平",
          "stability": 85
        },
        {
          "date": "2026-12-11",
          "settled": false,
          "hit": null,
          "label": "今日首推（待赛果）",
          "vs": "莱斯特城 VS 曼联",
          "pk": "客胜或平",
          "stability": 80
        }
      ]
    },
    "secondary": {
      "total_settled": 0,
      "total_hits": 0,
      "overall_rate": null,
      "completed_batches": [],
      "in_progress": null,
      "recent": []
    }
  }
}
"""生成模拟赛程与单场推荐账本。方向由去水赔率、Dixon-Coles、Pi-rating 和期望进球合成，不接外部数据。"""
import json
import datetime
import hashlib
import math
import os
import random

BATCH_SIZE = 10


def _seed(*parts):
    h = hashlib.md5("|".join(str(p) for p in parts).encode()).hexdigest()
    return int(h[:8], 16)


def _pick(rng, items):
    return items[rng.randrange(len(items))]


TEAMS = [
    ("曼城", "诺丁汉森林"),
    ("阿森纳", "南安普顿"),
    ("利物浦", "布莱顿"),
    ("切尔西", "狼队"),
    ("热刺", "埃弗顿"),
    ("纽卡斯尔", "西汉姆"),
    ("阿斯顿维拉", "伯恩茅斯"),
    ("曼联", "莱斯特城"),
    ("皇马", "巴列卡诺"),
    ("巴萨", "赫罗纳"),
    ("拜仁", "奥格斯堡"),
    ("多特蒙德", "美因茨"),
    ("国际米兰", "都灵"),
    ("尤文图斯", "佛罗伦萨"),
    ("巴黎圣日耳曼", "里尔"),
]
LEAGUE_OF = {}
for _name in ("曼城", "阿森纳", "利物浦", "切尔西", "热刺", "纽卡斯尔", "阿斯顿维拉", "曼联", "诺丁汉森林", "南安普顿", "布莱顿", "狼队", "埃弗顿", "西汉姆", "伯恩茅斯", "莱斯特城"):
    LEAGUE_OF[_name] = "英超"
for _name in ("皇马", "巴萨", "巴列卡诺", "赫罗纳"):
    LEAGUE_OF[_name] = "西甲"
for _name in ("拜仁", "多特蒙德", "奥格斯堡", "美因茨"):
    LEAGUE_OF[_name] = "德甲"
for _name in ("国际米兰", "尤文图斯", "都灵", "佛罗伦萨"):
    LEAGUE_OF[_name] = "意甲"
for _name in ("巴黎圣日耳曼", "里尔"):
    LEAGUE_OF[_name] = "法甲"
CST = datetime.timezone(datetime.timedelta(hours=8))
# 主队主场坐标。天气只查开球那一小时，不查“现在”。
STADIUMS = {
    "曼城": ("伊蒂哈德", 53.4831, -2.2002),
    "阿森纳": ("酋长球场", 51.5549, -0.1084),
    "利物浦": ("安菲尔德", 53.4308, -2.9608),
    "切尔西": ("斯坦福桥", 51.4817, -0.1910),
    "热刺": ("热刺球场", 51.6042, -0.0662),
    "纽卡斯尔": ("圣詹姆斯公园", 54.9756, -1.6217),
    "阿斯顿维拉": ("维拉公园", 52.5092, -1.8848),
    "曼联": ("老特拉福德", 53.4631, -2.2913),
    "皇马": ("伯纳乌", 40.4531, -3.6883),
    "巴萨": ("诺坎普", 41.3809, 2.1228),
    "拜仁": ("安联球场", 48.2188, 11.6247),
    "多特蒙德": ("威斯特法伦", 51.4926, 7.4519),
    "国际米兰": ("梅阿查", 45.4781, 9.1240),
    "尤文图斯": ("安联体育场", 45.1096, 7.6413),
    "巴黎圣日耳曼": ("王子公园", 48.8414, 2.2530),
}
# 实力只作模型输入。70 是联赛平均，分差进对数进球率，不直接当推荐分。
STRENGTH = {
    "曼城": 92, "阿森纳": 88, "利物浦": 90, "切尔西": 80, "热刺": 74,
    "纽卡斯尔": 76, "阿斯顿维拉": 75, "曼联": 73, "皇马": 91, "巴萨": 89,
    "拜仁": 90, "多特蒙德": 82, "国际米兰": 86, "尤文图斯": 80, "巴黎圣日耳曼": 91,
    "诺丁汉森林": 62, "南安普顿": 52, "布莱顿": 72, "狼队": 58, "埃弗顿": 60,
    "西汉姆": 64, "伯恩茅斯": 63, "莱斯特城": 55, "巴列卡诺": 58, "赫罗纳": 70,
    "奥格斯堡": 60, "美因茨": 61, "都灵": 64, "佛罗伦萨": 68, "里尔": 74,
}
RHO = -0.08
MARGIN = 0.055


def load_history():
    if os.path.exists("history.json"):
        try:
            with open("history.json", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {"primary": [], "secondary": []}


def save_history(history):
    with open("history.json", "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def batch_stats(rows):
    """rows: list of {settled, hit}，一行一场。"""
    settled = [g for g in rows if g.get("settled")]
    total = len(settled)
    hits = sum(1 for g in settled if g.get("hit"))
    rate = round(hits / total * 100, 1) if total else None
    batch_no = total // BATCH_SIZE + 1 if total % BATCH_SIZE else max(1, total // BATCH_SIZE)
    pos_in_batch = (total % BATCH_SIZE) or (BATCH_SIZE if total else 0)
    if total == 0:
        pos_in_batch = 0
    cur_start = (batch_no - 1) * BATCH_SIZE
    cur_slice = settled[cur_start : cur_start + BATCH_SIZE]
    cur_done = len(cur_slice)
    cur_hits = sum(1 for g in cur_slice if g.get("hit"))
    cur_rate = round(cur_hits / cur_done * 100, 1) if cur_done else None
    completed_batches = []
    for i in range(0, len(settled), BATCH_SIZE):
        chunk = settled[i : i + BATCH_SIZE]
        if len(chunk) < BATCH_SIZE:
            break
        h = sum(1 for g in chunk if g.get("hit"))
        completed_batches.append(
            {
                "batch_no": i // BATCH_SIZE + 1,
                "matches": BATCH_SIZE,
                "hits": h,
                "rate": round(h / BATCH_SIZE * 100, 1),
            }
        )
    in_progress = None
    if total > 0 and total % BATCH_SIZE != 0:
        chunk = settled[-(total % BATCH_SIZE) :]
        h = sum(1 for g in chunk if g.get("hit"))
        in_progress = {
            "batch_no": batch_no,
            "completed": len(chunk),
            "hits": h,
            "rate": round(h / len(chunk) * 100, 1),
        }
    return {
        "total_settled": total,
        "total_hits": hits,
        "overall_rate": rate,
        "completed_batches": completed_batches,
        "in_progress": in_progress,
    }


def _parlay_ledger(history):
    for track in ("primary", "secondary"):
        for row in history.get(track) or []:
            if "2串1" in str(row.get("label", "")) or len(row.get("legs") or []) > 1:
                return True
    return False


def _draw_result(rng, probs):
    roll = rng.randrange(100)
    if roll < probs["home"]:
        return "主胜"
    if roll < probs["home"] + probs["draw"]:
        return "平"
    return "客胜"


def _match_row(rng, day, tier, m):
    result = _draw_result(rng, m["probs"])
    return {
        "date": day,
        "settled": True,
        "hit": result in set(m["pk"].split("或")),
        "label": "首推" if tier == "primary" else "副推",
        "vs": m["vs"],
        "pk": m["pk"],
        "stability": m["stability"],
        "result": result,
        "unit": "match",
    }


def _settled_from_model():
    """每天最多两场，两场分开结算。一场中了就记一场。"""
    history = {"primary": [], "secondary": []}
    base = datetime.date.today() - datetime.timedelta(days=1)
    for back in range(18, 0, -1):
        day = (base - datetime.timedelta(days=back - 1)).isoformat()
        rng = random.Random(_seed("hist-day", day))
        pairs = list(TEAMS)
        rng.shuffle(pairs)
        seated = [(a, h) if rng.random() < 0.45 else (h, a) for h, a in pairs[:6]]
        matches = [make_match(rng, i, day, seated[i]) for i in range(len(seated))]
        attach_mock_context(matches)
        primary = sorted((m for m in matches if m["tier"] == "primary"), key=lambda m: -m["stability"])[:2]
        for m in primary:
            history["primary"].append(_match_row(rng, day, "primary", m))
        if len(primary) < 2:
            secondary = sorted((m for m in matches if m["tier"] == "secondary"), key=lambda m: -m["stability"])[:2]
            for m in secondary:
                history["secondary"].append(_match_row(rng, day, "secondary", m))
    return history


def ensure_mock_history(history, today_str):
    """2串1 的两场分开记。绑成一整组的旧账本换掉。"""
    rows = [r for r in (history.get("primary") or []) + (history.get("secondary") or []) if r.get("settled")]
    stale = (not rows) or any(r.get("unit") != "match" for r in rows)
    if stale:
        fresh = _settled_from_model()
        history["primary"] = fresh["primary"]
        history["secondary"] = fresh["secondary"]
    return history


def kickoff_dt(day, hour):
    """北京时间开球。0 点到 6 点算次日凌晨，仍属于当天这场次安排。"""
    d = datetime.date.fromisoformat(day)
    hh, mm = [int(x) for x in hour.split(":")]
    dt = datetime.datetime(d.year, d.month, d.day, hh, mm, tzinfo=CST)
    if hh < 6:
        dt += datetime.timedelta(days=1)
    return dt


def weather_points(temp, precip, code, wind):
    """开赛时段天气 20 分。晴、多云、微风不扣；中到大雨、降雪、强风（≥35 km/h）、极端低温扣分。"""
    score = 20
    bits = []
    code = int(code or 0)
    precip = float(precip or 0)
    wind = float(wind or 0)
    if code in (71, 73, 75, 77, 85, 86):
        score -= 8
        bits.append("降雪")
    elif code in (95, 96, 99):
        score -= 8
        bits.append("雷雨")
    elif code in (61, 63, 65, 66, 67, 80, 81, 82) or precip >= 1:
        score -= 6
        bits.append("降雨")
    elif code in (51, 53, 55, 56, 57) or precip >= 0.2:
        score -= 3
        bits.append("小雨")
    elif code in (45, 48):
        score -= 2
        bits.append("雾")
    elif code in (2, 3):
        bits.append("多云")
    elif code in (0, 1):
        bits.append("晴")
    else:
        bits.append("阴")
    if wind >= 35:
        score -= 6
        bits.append("强风")
    else:
        bits.append("微风")
    if temp is not None and temp <= 0:
        score -= 4
        bits.append("低温")
    elif temp is not None and temp <= 5:
        score -= 2
        bits.append("偏冷")
    score = max(0, min(20, score))
    temp_txt = f"{round(temp)}°C" if temp is not None else "气温未知"
    return score, "、".join(bits) + "、" + temp_txt


# 模拟开赛时段天气：气温、降水、天气代码、风速。计分规则与正式接口相同。
MOCK_WEATHER = [
    (12, 0, 1, 12),
    (8, 0, 2, 18),
    (4, 0, 0, 10),
    (7, 0.4, 51, 16),
    (9, 2.5, 63, 22),
    (1, 0.2, 71, 20),
    (11, 0, 3, 38),
    (6, 4, 95, 28),
]
# 只写角色，不写真实球员姓名。
MOCK_PLAYERS = [
    "暂无核心变动",
    "暂无核心变动",
    "暂无核心变动",
    "主力门将未进名单",
    "核心前锋缺阵",
    "后腰停赛",
    "首发尚未公布",
]


def _gap(name):
    return (STRENGTH.get(name, 70) - 70) / 18


def goal_rates(home, away):
    """三套进球率取平均：Dixon-Coles 攻防、Pi-rating、期望进球。"""
    zh, za = _gap(home), _gap(away)
    lam_dc = math.exp(0.28 + 0.36 * zh - 0.30 * za)
    mu_dc = math.exp(0.12 + 0.36 * za - 0.30 * zh)
    lam_pi = 1.35 * math.exp(0.50 * zh - 0.32 * za)
    mu_pi = 1.15 * math.exp(0.50 * za - 0.32 * zh)
    lam_xg = max(0.2, 1.45 + 0.85 * zh - 0.55 * za)
    mu_xg = max(0.2, 1.15 + 0.85 * za - 0.55 * zh)
    return (lam_dc + lam_pi + lam_xg) / 3, (mu_dc + mu_pi + mu_xg) / 3


def dixon_coles(lam, mu, rho=RHO, n=8):
    lam = min(4.2, max(0.2, lam))
    mu = min(4.2, max(0.2, mu))
    rho = min(0.2, max(rho, -0.95 / lam, -0.95 / mu))
    total = home = draw = away = 0.0
    for x in range(n + 1):
        px = math.exp(-lam) * lam**x / math.factorial(x)
        for y in range(n + 1):
            py = math.exp(-mu) * mu**y / math.factorial(y)
            if x == 0 and y == 0:
                tau = 1 - lam * mu * rho
            elif x == 0 and y == 1:
                tau = 1 + lam * rho
            elif x == 1 and y == 0:
                tau = 1 + mu * rho
            elif x == 1 and y == 1:
                tau = 1 - rho
            else:
                tau = 1.0
            p = max(0.0, tau) * px * py
            total += p
            if x > y:
                home += p
            elif x == y:
                draw += p
            else:
                away += p
    if total <= 0:
        return 1 / 3, 1 / 3, 1 / 3
    return home / total, draw / total, away / total


def to_100(h, d, a):
    raw = [h * 100, d * 100, a * 100]
    base = [int(math.floor(x)) for x in raw]
    left = 100 - sum(base)
    order = sorted(range(3), key=lambda i: raw[i] - base[i], reverse=True)
    for i in range(left):
        base[order[i % 3]] += 1
    return base[0], base[1], base[2]


def draw_double(ph, pd, pa):
    """主推取胜或负里更高的一边，平固定作副选。"""
    if ph >= pa:
        return "主胜或平", ph + pd
    return "客胜或平", pa + pd


def with_margin(ph, pd, pa):
    return [round(max(1.05, 1 / (p * (1 + MARGIN))), 2) for p in (ph, pd, pa)]


def devig(odds):
    inv = [1 / o for o in odds]
    total = sum(inv)
    return [x / total for x in inv]


def weather_multiplier(points):
    return max(0.84, 1 - (20 - points) * 0.012)


def apply_absence(lam, mu, note, side):
    if note == "核心前锋缺阵":
        if side == "home":
            lam *= 0.84
        else:
            mu *= 0.84
    elif note == "主力门将未进名单":
        if side == "home":
            mu *= 1.10
        else:
            lam *= 1.10
    elif note == "后腰停赛":
        if side == "home":
            lam *= 0.93
            mu *= 1.05
        else:
            mu *= 0.93
            lam *= 1.05
    return lam, mu


def drift_probs(ph, pd, pa, rng):
    shift = rng.choice([0, 0, 0, 0.02, -0.03, 0.05, -0.06, 0.08, -0.10])
    ph = min(0.86, max(0.05, ph + shift))
    rest = max(0.08, 1 - ph)
    scale = rest / max(pd + pa, 1e-6)
    return ph, pd * scale, pa * scale


def attach_mock_context(matches):
    for m in matches:
        home, away = m["vs"].split(" VS ")
        place = STADIUMS.get(home, ("主场", None, None))[0]
        rng = random.Random(_seed("ctx", m["id"], m["kickoff"], home))
        sample = _pick(rng, MOCK_WEATHER)
        points, text = weather_points(*sample)
        mult = weather_multiplier(points)
        note = _pick(rng, MOCK_PLAYERS)
        side = "home" if rng.random() < 0.55 else "away"
        lam, mu = goal_rates(home, away)
        fair_open = dixon_coles(lam, mu)
        lam, mu = apply_absence(lam * mult, mu * mult, note, side)
        model = dixon_coles(lam, mu)
        open_odds = with_margin(*fair_open)
        drifted = drift_probs(*model, rng)
        now_odds = with_margin(*drifted)
        hour_odds = [round((a + b) / 2, 2) for a, b in zip(open_odds, now_odds)]
        market = devig(now_odds)
        blended = [(a + b) / 2 for a, b in zip(model, market)]
        ph, pd, pa = to_100(*blended)
        mh, md, ma = to_100(*market)
        pk, cover = draw_double(ph, pd, pa)
        shown = pk.split("或")
        score_of = {"主胜": ph, "平": pd, "客胜": pa}
        market_pk, _market_cover = draw_double(mh, md, ma)
        agree = pk == market_pk
        names = {"主胜": 0, "平": 1, "客胜": 2}
        main = pk.split("或")[0]
        idx = names[main]
        o_open, o_hour, o_now = open_odds[idx], hour_odds[idx], now_odds[idx]
        vs_open = (o_now - o_open) / o_open
        vs_hour = (o_now - o_hour) / o_hour if o_hour else 0
        odds_safe = vs_open <= 0.08 and vs_hour <= 0.05
        if vs_open > 0.08 or vs_hour > 0.05:
            odds_note = "目标方向升水，不进首推"
        elif -0.08 <= vs_open <= -0.03:
            odds_note = "目标方向温和降水"
        else:
            odds_note = "盘口正常"
        if o_now < 1.30:
            odds_note = "主推项赔率低于 1.30，双选容错有限"
            odds_safe = False
        xi = note != "首发尚未公布"
        inj = note in ("核心前锋缺阵", "后腰停赛", "主力门将未进名单")
        m["stadium"] = place
        m["weather_text"] = text
        m["player_note"] = "无变动" if note == "暂无核心变动" else "有变动"
        m["xi"] = xi
        m["inj"] = inj
        m["probs"] = {"home": ph, "draw": pd, "away": pa}
        m["market"] = {"home": mh, "draw": md, "away": ma}
        m["lam"] = round(lam, 2)
        m["mu"] = round(mu, 2)
        m["pk"] = pk
        m["stability"] = cover
        m["sc"] = cover
        m["odds_safe"] = odds_safe
        m["odds_note"] = odds_note
        m["consensus"] = 2 if agree else 0
        m["models"] = " ".join(f"{name}{score_of[name]}" for name in shown)
        m["judge"] = "Dixon-Coles + Pi-rating + 期望进球，与赔率各半"
        m["dims"] = {"inj": 30 if not inj else 12, "form": ph, "hist": pd, "weather": points}
        who = "主队" if side == "home" else "客队"
        m["t1"] = "首发尚未公布" if not xi else (f"{who}{note}" if inj else "暂无核心变动")
        m["t2"] = f"期望进球 {m['lam']}–{m['mu']}；{text}"
        assign_tier(m)


def assign_tier(m):
    m["tier"] = "list"
    m["downgrade"] = ""
    if m.get("started"):
        m["downgrade"] = "已开赛"
        return
    risk = []
    if not m.get("xi", True):
        risk.append("首发尚未公布")
    if m["consensus"] < 2:
        risk.append("市场与模型的前两名不一致")
    if not m["odds_safe"]:
        risk.append(m.get("odds_note") or "盘口升水")
    if m["cup"]:
        risk.append("杯赛/友谊赛轮换")
    if m["fat"]:
        risk.append("密集赛程/欧冠分心")
    if risk:
        m["downgrade"] = "；".join(risk)
        return
    if m["stability"] >= 70:
        m["tier"] = "primary"
    elif m["stability"] >= 60:
        m["tier"] = "secondary"
        m["downgrade"] = f"稳健度 {m['stability']}%，未到 70%"
    else:
        m["downgrade"] = f"稳健度 {m['stability']}%，低于 60%，不硬凑"


def make_match(rng, i, day_label, pair):
    home, away = pair
    cup = rng.random() < 0.12
    fat = rng.random() < 0.18
    hour = rng.choice(["19:30", "20:00", "22:00", "23:00", "03:00"])
    kick = kickoff_dt(day_label, hour)
    lg = f"{LEAGUE_OF.get(home, '联赛')} {kick.strftime('%Y-%m-%d %H:%M')}"
    return {
        "id": f"m{i}",
        "lg": lg,
        "vs": f"{home} VS {away}",
        "kickoff": kick.strftime("%Y-%m-%d %H:%M"),
        "cup": cup,
        "fat": fat,
        "inj": False,
        "sc": 0,
        "stability": 0,
        "pk": "",
        "models": "",
        "consensus": 0,
        "odds_safe": True,
        "started": False,
        "tier": "list",
        "downgrade": "",
        "dims": {"inj": 0, "form": 0, "hist": 0, "weather": 0},
        "t1": "",
        "t2": "",
        "weather_text": "",
        "stadium": "",
        "odds_note": "",
        "probs": {"home": 0, "draw": 0, "away": 0},
        "_kickoff": kick,
    }


def _pack_group(legs):
    if not legs:
        return None
    if len(legs) < 2:
        return {"legs": legs, "incomplete": True, "note": "不足 2 场，低于 60% 的不硬凑"}
    return {"legs": legs[:2], "incomplete": False, "note": ""}


def build_groups(matches):
    """首推凑当天 1 组 2 场。首推不足 2 场时才出副推，低于 60% 不递补。"""
    open_matches = [m for m in matches if not m.get("started")]
    primary = sorted((m for m in open_matches if m["tier"] == "primary"), key=lambda m: -m["stability"])
    chosen_p = primary[:2]
    chosen_s = []
    if len(chosen_p) < 2:
        chosen_s = sorted((m for m in open_matches if m["tier"] == "secondary"), key=lambda m: -m["stability"])[:2]
    used = {m["id"] for m in chosen_p + chosen_s}
    for m in primary[2:]:
        if m["id"] not in used:
            m["tier"] = "list"
            m["downgrade"] = "当天 2串1 只取 2 场"
    return _pack_group(chosen_p), _pack_group(chosen_s)


def build_today_picks(matches, tier, limit):
    pool = [m for m in matches if m["tier"] == tier and not m["started"]]
    pool.sort(key=lambda x: (-x["stability"], -x["sc"]))
    legs = pool[:limit]
    overflow = pool[limit:]
    for m in overflow:
        m["tier"] = "list"
        m["downgrade"] = "首推名额已满" if tier == "primary" else "副推名额已满"
    if not legs:
        return None
    return {"legs": legs, "note": ""}


def upsert_today_pending(history, today_str, primary_picks, secondary_picks):
    for track, picks in (("primary", primary_picks), ("secondary", secondary_picks)):
        rows = [r for r in history.get(track, []) if not (r.get("date") == today_str and not r.get("settled"))]
        history[track] = rows
        if not picks or not picks.get("legs") or picks.get("incomplete"):
            continue
        name = "首推" if track == "primary" else "副推"
        for m in picks["legs"]:
            rows.append(
                {
                    "date": today_str,
                    "settled": False,
                    "hit": None,
                    "label": f"今日{name}（待赛果）",
                    "vs": m["vs"],
                    "pk": m["pk"],
                    "stability": m["stability"],
                }
            )
    return history


def build_fixture_card(rng, today_str):
    """第一步：先排当天场次。这里仍是模拟赛程，真实运行时换成体彩开售列表。"""
    pairs = list(TEAMS)
    rng.shuffle(pairs)
    seated = [(a, h) if rng.random() < 0.45 else (h, a) for h, a in pairs]
    return [make_match(rng, i, today_str, seated[i]) for i in range(min(14, len(seated)))]


def generate():
    today = datetime.date.today()
    today_str = today.isoformat()
    rng = random.Random(_seed("day", today_str))
    matches = build_fixture_card(rng, today_str)
    now = datetime.datetime.now(CST)
    for m in matches:
        if m["_kickoff"] <= now:
            m["started"] = True
            m["tier"] = "list"
            m["downgrade"] = "已开赛"
    attach_mock_context(matches)
    for m in matches:
        if m["started"]:
            m["tier"] = "list"
            m["downgrade"] = "已开赛"

    primary_picks, secondary_picks = build_groups(matches)

    history = load_history()
    history = ensure_mock_history(history, today_str)
    history = upsert_today_pending(history, today_str, primary_picks, secondary_picks)

    ledger = {
        "primary": {**batch_stats(history["primary"]), "recent": history["primary"][-5:]},
        "secondary": {**batch_stats(history["secondary"]), "recent": history["secondary"][-5:]},
    }
    save_history(history)

    for m in matches:
        m.pop("_kickoff", None)
    now_cst = datetime.datetime.now(CST)
    out = {
        "updated_at": now_cst.strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "mock",
        "schedule_note": "每天最多两场。2串1 的两场分开结算，一场中了就记一场。赛程仍是模拟。",
        "today": today_str,
        "recommendations": {
            "primary": primary_picks,
            "secondary": secondary_picks,
            "rule": "每天最多两场。两场分开结算，一场落进自己的双选即算中。首推和副推分开记账。",
        },
        "matches": matches,
        "ledger": ledger,
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("Wrote data.json + history.json (mock mode)")


if __name__ == "__main__":
    generate()
{
  "primary": [
    {
      "date": "2026-11-23",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "多特蒙德 VS 美因茨",
      "pk": "主胜或平",
      "stability": 91,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-11-23",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "佛罗伦萨 VS 尤文图斯",
      "pk": "客胜或平",
      "stability": 75,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-11-24",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "巴萨 VS 赫罗纳",
      "pk": "主胜或平",
      "stability": 91,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-11-25",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "狼队 VS 切尔西",
      "pk": "客胜或平",
      "stability": 86,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-11-26",
      "settled": true,
      "hit": false,
      "label": "首推",
      "vs": "巴萨 VS 赫罗纳",
      "pk": "主胜或平",
      "stability": 89,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-11-26",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "里尔 VS 巴黎圣日耳曼",
      "pk": "客胜或平",
      "stability": 81,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-11-27",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "热刺 VS 埃弗顿",
      "pk": "主胜或平",
      "stability": 86,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-11-27",
      "settled": true,
      "hit": false,
      "label": "首推",
      "vs": "西汉姆 VS 纽卡斯尔",
      "pk": "客胜或平",
      "stability": 79,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-11-28",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "都灵 VS 国际米兰",
      "pk": "客胜或平",
      "stability": 90,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-11-28",
      "settled": true,
      "hit": false,
      "label": "首推",
      "vs": "狼队 VS 切尔西",
      "pk": "客胜或平",
      "stability": 84,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-11-29",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "切尔西 VS 狼队",
      "pk": "主胜或平",
      "stability": 91,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-11-29",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "赫罗纳 VS 巴萨",
      "pk": "客胜或平",
      "stability": 82,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-11-30",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "切尔西 VS 狼队",
      "pk": "主胜或平",
      "stability": 90,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-11-30",
      "settled": true,
      "hit": false,
      "label": "首推",
      "vs": "埃弗顿 VS 热刺",
      "pk": "客胜或平",
      "stability": 82,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-12-01",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "切尔西 VS 狼队",
      "pk": "主胜或平",
      "stability": 91,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-12-01",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "利物浦 VS 布莱顿",
      "pk": "主胜或平",
      "stability": 89,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-12-02",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "纽卡斯尔 VS 西汉姆",
      "pk": "主胜或平",
      "stability": 83,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-12-03",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "埃弗顿 VS 热刺",
      "pk": "客胜或平",
      "stability": 78,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-12-03",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "伯恩茅斯 VS 阿斯顿维拉",
      "pk": "客胜或平",
      "stability": 77,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-12-04",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "美因茨 VS 多特蒙德",
      "pk": "客胜或平",
      "stability": 91,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-12-04",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "埃弗顿 VS 热刺",
      "pk": "客胜或平",
      "stability": 78,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-12-05",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "伯恩茅斯 VS 阿斯顿维拉",
      "pk": "客胜或平",
      "stability": 73,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-12-06",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "曼联 VS 莱斯特城",
      "pk": "主胜或平",
      "stability": 89,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-12-06",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "里尔 VS 巴黎圣日耳曼",
      "pk": "客胜或平",
      "stability": 89,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-12-07",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "赫罗纳 VS 巴萨",
      "pk": "客胜或平",
      "stability": 83,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-12-08",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "多特蒙德 VS 美因茨",
      "pk": "主胜或平",
      "stability": 92,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-12-08",
      "settled": true,
      "hit": false,
      "label": "首推",
      "vs": "曼联 VS 莱斯特城",
      "pk": "主胜或平",
      "stability": 90,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-12-09",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "巴黎圣日耳曼 VS 里尔",
      "pk": "主胜或平",
      "stability": 88,
      "result": "主胜",
      "unit": "match"
    },
    {
      "date": "2026-12-09",
      "settled": true,
      "hit": true,
      "label": "首推",
      "vs": "布莱顿 VS 利物浦",
      "pk": "客胜或平",
      "stability": 84,
      "result": "平",
      "unit": "match"
    },
    {
      "date": "2026-12-10",
      "settled": true,
      "hit": false,
      "label": "首推",
      "vs": "国际米兰 VS 都灵",
      "pk": "主胜或平",
      "stability": 90,
      "result": "客胜",
      "unit": "match"
    },
    {
      "date": "2026-12-11",
      "settled": false,
      "hit": null,
      "label": "今日首推（待赛果）",
      "vs": "都灵 VS 国际米兰",
      "pk": "客胜或平",
      "stability": 85
    },
    {
      "date": "2026-12-11",
      "settled": false,
      "hit": null,
      "label": "今日首推（待赛果）",
      "vs": "莱斯特城 VS 曼联",
      "pk": "客胜或平",
      "stability": 80
    }
  ],
  "secondary": []
}
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>私人足彩高确定性筛选助手</title>
<style>
body{margin:0;background:#07080d;color:#e8eef8;font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;line-height:1.45}
.wrap{max-width:1120px;margin:0 auto;padding:22px 18px 56px}
.top{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
.actions{display:flex;gap:8px}
.btn{background:#11141b;color:#d9b74d;border:1px solid #4d412c;border-radius:8px;padding:6px 12px;font-size:13px;cursor:pointer}
.btn:disabled{color:#5c6572;border-color:#222;cursor:not-allowed}
.filter{position:relative}
.filter summary{list-style:none;cursor:pointer;background:#11141b;color:#abbad3;border:1px solid #242a36;border-radius:8px;padding:6px 12px;font-size:13px}
.filter summary::-webkit-details-marker{display:none}
.filter-menu{position:absolute;right:0;top:calc(100% + 4px);z-index:3;background:#11141b;border:1px solid #242a36;border-radius:8px;padding:4px;min-width:128px}
.filter-menu label{display:flex;gap:8px;align-items:center;padding:6px 8px;font-size:13px;cursor:pointer}
.head{text-align:center;margin:8px 0 18px}
.head h1{margin:0;font-size:42px;font-weight:800;color:#e6c83d;letter-spacing:.04em}
.head p{margin:6px 0 0;color:#7d8796;font-size:10px}
.pill{display:inline-block;margin-top:10px;padding:4px 8px;border-radius:6px;background:#131720;border:1px solid #252b38;color:#9aa3b0;font-size:10px}
.times{display:flex;gap:8px;overflow:auto;padding:2px 2px 8px}
.time{flex:0 0 112px;background:#0e1016;border:1px solid #242830;border-radius:8px;padding:7px 8px 6px}
.time.on{border-color:#b39540}
.time b{display:block;color:#d9b74d;font-size:13px}
.time span{display:block;margin-top:2px;font-size:10px;color:#8b93a0}
.time em{display:inline-block;margin-top:4px;font-style:normal;font-size:9px;color:#7a828e;border:1px solid #333;border-radius:999px;padding:1px 5px}
.time.on em{color:#d9b74d;border-color:#b39540}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 180px;gap:16px;align-items:start;margin-top:8px}
.side-note,.list-wrap{opacity:.72}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.pair .frame:only-child{grid-column:1 / -1}
.frame{padding:1px;border-radius:16px;background:linear-gradient(90deg,#286846,#3d4a44 50%,#833a47)}
.frame.sub{background:#2a3038}
.inner{background:#0c1018;border-radius:15px;padding:18px 16px 16px}
#secondaryParlay{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px}
#secondaryParlay .frame.sub:only-child{grid-column:1 / -1}
.inner.empty{padding:12px 16px}
.frame.sub .inner{padding:12px 12px 10px}
.frame.sub .kicker,.frame.sub .meta{font-size:10px}
.frame.sub .chip b{font-size:9px}
.frame.sub .code.home,.frame.sub .code.away{filter:saturate(.55)}
.frame.sub .glow.win,.frame.sub .glow.draw{filter:saturate(.75)}
.kicker{font-size:12px;color:#9aa6b8}
.teams{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;margin-top:10px;text-align:center}
.teams > div:first-child,.teams > div:last-child{display:flex;flex-direction:column;align-items:center}
.code{font-weight:800}
.code.home,.code.away{height:70px;display:inline-flex;align-items:center;justify-content:center;white-space:nowrap;box-sizing:border-box;text-align:center;border-radius:10px}
.code.home{color:#f4fff7;letter-spacing:.12em;font-size:40px;min-width:122px;padding:6px 16px 6px 18px;background:linear-gradient(180deg,#020902 0%,#041606 22%,#08370d 48%,#06520d 74%,#0e6809 100%)}
.code.away{color:#fff5f5;letter-spacing:.28em;font-size:45px;min-width:135px;padding:6px 18px 6px 22px;filter:saturate(.62);background:linear-gradient(180deg,#100305 0%,#27070b 22%,#5e0c16 48%,#8d0b16 74%,#ad1910 100%)}
.full{color:#9aa6b8;font-size:8px;margin-top:2px;line-height:12px}
.teams > div:last-child .full{font-size:6.4px}
.vs{color:#667084;font-weight:700;padding:0 8px}
.picks{display:flex;justify-content:center;align-items:center;gap:10px;margin:16px 0 6px}
.glow.win,.glow.draw{width:62px;height:46px;padding:4px 6px;border-radius:7px;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;font-size:13px;font-weight:800;line-height:1;filter:saturate(.8)}
.glow.win i,.glow.draw i{font-style:normal;font-size:11px;font-weight:700;letter-spacing:.02em}
.glow.win{color:#ffe495;border:1px solid #d8a825;box-shadow:0 0 12px rgba(216,168,37,.28);background:#0f131a linear-gradient(90deg,rgba(255,211,21,.96),rgba(178,128,17,.88)) left / var(--p,50%) 100% no-repeat}
.glow.draw{color:#f4fff7;border:1px solid #199d47;box-shadow:0 0 16px rgba(17,126,51,.4);background:#0f131a linear-gradient(90deg,#053414,#148b3f) left / var(--p,30%) 100% no-repeat}
.or{color:#667084;font-size:14px}
.cap{text-align:center;color:#8b93a3;font-size:11px;letter-spacing:.12em}
.bar{display:flex;height:10px;border-radius:99px;overflow:hidden;margin:20px 4px 6px;background:#171c25}
.bar i{display:block;height:100%}
.bar .h{background:linear-gradient(90deg,#021408 0%,#094e1d 42%,#0f8b33 100%)}
.bar .d{background:linear-gradient(90deg,#312207 0%,#75550e 45%,#d39e22 100%)}
.bar .a{background:linear-gradient(90deg,#24050a 0%,#750e14 45%,#be141b 100%)}
.labs{display:flex;justify-content:space-between;font-size:11px;color:#9aa6b8;padding:0 2px}
.chips{display:flex;gap:6px;margin-top:10px}
.chip{flex:1;background:#0f141d;border:1px solid #202530;border-radius:8px;padding:6px 5px;text-align:center}
.chip b{display:block;font-size:11px}
.chip em{font-style:normal;font-size:9px;color:#8b93a3}
.chip.hot.tone-h{background:linear-gradient(180deg,rgba(255,218,21,.82) 0%,rgba(198,143,20,.55) 55%,rgba(102,61,7,.32) 100%);border-color:rgba(255,203,21,.9);color:#ffea95;filter:saturate(.8)}
.chip.hot.tone-h em{color:#ffdb62}
.chip.hot.tone-d{background:linear-gradient(180deg,#241d07,#75550e 58%,#a77c22);border-color:#d39e22;color:#ffe495}
.chip.hot.tone-d em{color:#ffd569}
.chip.hot.tone-a{background:linear-gradient(180deg,#24050a,#750e14 58%,#a7111b);border-color:#be141b;color:#fff5f5}
.chip.hot.tone-a em{color:#ff909b}
.meta{margin-top:10px;color:#8b93a3;font-size:12px;text-align:center}
.empty{padding:28px 12px;text-align:center;color:#8b93a3}
.card{background:#0e1118;border:1px solid #202530;border-radius:12px;padding:10px;margin-bottom:8px}
.card h3{margin:0 0 6px;font-size:12px;color:#c6aa53}
.card p{margin:3px 0;font-size:11px;color:#b7c0cc}
.warn{background:#1e1a0f;border-color:#5d4c22}
.mini{border-top:1px solid #202530;margin-top:8px;padding-top:8px}
.mini b{display:block;font-size:13px}
.mini span{color:#8b93a3;font-size:12px}
.rate{font-size:18px;font-weight:800;color:#d9b74d}
.muted{color:#8b93a3;font-size:12px}
.list-wrap{margin-top:6px}
.row{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid #181d29}
.name{font-weight:700}
.status{font-size:12px;color:#8b93a3;white-space:nowrap}
.status.hit{color:#68c585}
.status.alt{color:#d9b74d}
.pager{display:flex;justify-content:center;align-items:center;gap:14px;margin-top:12px}
@media(max-width:860px){
  .layout,.pair{grid-template-columns:1fr}
  .head h1{font-size:32px}
  .code{font-size:44px}
}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div class="muted" id="upd"></div>
    <div class="actions">
      <details class="filter">
        <summary id="filterSum">过滤 3</summary>
        <div class="filter-menu">
          <label><input type="checkbox" id="c1" checked onchange="run()">杯赛</label>
          <label><input type="checkbox" id="c2" checked onchange="run()">密集赛程</label>
          <label><input type="checkbox" id="c3" checked onchange="run()">核心伤停</label>
        </div>
      </details>
      <button class="btn" onclick="loadData()">刷新</button>
    </div>
  </div>
  <header class="head">
    <h1 id="title">今日比赛预测</h1>
    <p>每天两场。2串1 分开结算，一场中了就记一场</p>
    <div class="pill" id="pill">北京时间</div>
  </header>
  <div class="times" id="times"></div>
  <div class="layout">
    <div>
      <div class="pair" id="primaryParlay"></div>
      <div id="secondaryParlay"></div>
    </div>
    <aside class="side-note" id="side"></aside>
  </div>
  <section class="card list-wrap">
    <h3>全部场次 <span class="muted">第 <span id="pNum">1</span> / <span id="pTotal">1</span> 页</span></h3>
    <div id="list"></div>
    <div class="pager">
      <button class="btn" id="prevBtn" onclick="changePage(-1)">上一页</button>
      <span id="pageInfo" class="muted">1 / 1</span>
      <button class="btn" id="nextBtn" onclick="changePage(1)">下一页</button>
    </div>
  </section>
</div>
<script>
let payload=null, allRes=[], curPage=1, pageSize=6, primIds=[];

function esc(s){ return String(s??"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }
function splitVs(vs){
  const p=String(vs||"").split(/\s+VS\s+/i);
  return {home:p[0]||"主队", away:p[1]||"客队"};
}
function short(name){ return String(name).replace(/\s/g,"").slice(0,2); }
function clock(lg){ const m=String(lg||"").match(/(\d{2}:\d{2})/); return m?m[1]:"--:--"; }
function pctOf(label, w){
  if(/客胜/.test(label)) return w.away;
  if(/平/.test(label)) return w.draw;
  return w.home;
}
function pois(k, rate){
  let p=Math.exp(-rate);
  for(let i=1;i<=k;i++) p*=rate/i;
  return p;
}
function scoreFor(label, lam, mu){
  const home=Number(lam), away=Number(mu);
  if(!(home>=0)||!(away>=0)) return "";
  let best="", bestP=-1;
  for(let h=0;h<=5;h++){
    for(let a=0;a<=5;a++){
      const ok=/客胜/.test(label)?a>h:/平/.test(label)?h===a:h>a;
      if(!ok) continue;
      const p=pois(h, home)*pois(a, away);
      if(p>bestP){ bestP=p; best=`${h}-${a}`; }
    }
  }
  return best;
}
function pickBox(label, w, score){
  const pct=pctOf(label, w);
  const kind=/平/.test(label)?"draw":"win";
  const line=score?`<i>${esc(score)}</i>`:"";
  return `<div class="glow ${kind}" style="--p:${pct}%"><b>${esc(label)}</b>${line}</div>`;
}
function leftOut(pk){
  const used=String(pk||"").split("或");
  return ["主胜","平","客胜"].find(x=>!used.includes(x))||"客胜";
}
function splitPk(pk){
  const p=String(pk||"主胜或平").split("或");
  return {main:p[0]||"主胜", side:p[1]||"平"};
}
function probsOf(m){
  const p=m&&m.probs;
  if(p&&p.home!=null&&(p.home+p.draw+p.away)===100) return {home:p.home, draw:p.draw, away:p.away};
  return lean(m&&m.pk, m&&m.stability);
}
function pairRows(m){
  const d=splitPk(m&&m.pk), w=probsOf(m);
  const row=label=>{
    const away=/客胜/.test(label), draw=/平/.test(label);
    return {cls:away?"a":draw?"d":"h", label, p:pctOf(label, w)};
  };
  return [row(d.main), row(d.side)];
}
function lean(pk, stability){
  const s=Math.max(55, Math.min(96, Number(stability)||70));
  let home=20, draw=20, away=20;
  if(/主胜/.test(pk) && /平/.test(pk)){ home=Math.round(s*0.62); draw=Math.round(s*0.30); away=100-home-draw; }
  else if(/客胜/.test(pk) && /平/.test(pk)){ away=Math.round(s*0.62); draw=Math.round(s*0.30); home=100-away-draw; }
  else if(/客胜/.test(pk)){ away=s; draw=Math.round((100-s)*0.55); home=100-away-draw; }
  else { home=s; draw=Math.round((100-s)*0.55); away=100-home-draw; }
  home=Math.max(4,home); draw=Math.max(4,draw); away=Math.max(4,away);
  const sum=home+draw+away;
  home=Math.round(home/sum*100); draw=Math.round(draw/sum*100); away=100-home-draw;
  return {home,draw,away};
}

function board(m, kind){
  const t=splitVs(m.vs), d=splitPk(m.pk), w=probsOf(m);
  return `<article class="frame ${kind==="secondary"?"sub":""}"><div class="inner">
    <div class="kicker">${kind==="primary"?"主推 · 2串1":"副推"} · ${esc(m.lg||"")}</div>
    <div class="teams">
      <div><div class="code home">${esc(short(t.home))}</div><div class="full">${esc(t.home)}</div></div>
      <div class="vs">VS</div>
      <div><div class="code away">${esc(short(t.away))}</div><div class="full">${esc(t.away)}</div></div>
    </div>
    <div class="picks">${pickBox(d.main,w,scoreFor(d.main,m.lam,m.mu))}<div class="or">或</div>${pickBox(d.side,w,scoreFor(d.side,m.lam,m.mu))}</div>
    <div class="cap">主推方向 · 副选</div>
    <div class="bar"><i class="h" style="width:${w.home}%"></i><i class="d" style="width:${w.draw}%"></i><i class="a" style="width:${w.away}%"></i></div>
    <div class="labs"><span>主胜 ${w.home}%</span><span>平 ${w.draw}%</span><span>客胜 ${w.away}%</span></div>
    <div class="chips">
      <div class="chip hot tone-${/客胜/.test(d.main)?"a":/平/.test(d.main)?"d":"h"}"><b>${esc(d.main)}</b><em>主推</em></div>
      <div class="chip"><b>${esc(d.side)}</b><em>副选</em></div>
      <div class="chip"><b>${esc(leftOut(m.pk))}</b><em>未选</em></div>
    </div>
    <div class="meta">稳健度 ${m.stability??"—"}</div>
    ${m.downgrade?`<div class="meta">${esc(m.downgrade)}</div>`:""}
  </div></article>`;
}

function renderParlay(elId, data, kind){
  const el=document.getElementById(elId);
  if(!data||!data.legs||!data.legs.length){
    el.innerHTML=kind==="primary"?`<article class="frame"><div class="inner empty">今天凑不齐一组 2串1，低于 60% 的不硬凑。</div></article>`:`<article class="frame sub"><div class="inner empty">今天不用副推。</div></article>`;
    return;
  }
  el.innerHTML=data.legs.map(m=>board(m,kind)).join("");
}

function renderTimes(matches){
  document.getElementById("times").innerHTML=(matches||[]).map(m=>{
    const on=primIds.includes(m.vs);
    const t=splitVs(m.vs);
    return `<div class="time${on?" on":""}"><b>${clock(m.lg)}</b><span>${esc(short(t.home))} vs ${esc(short(t.away))}</span><em>${on?"主推":esc((m.lg||"").split(" ")[0]||"")}</em></div>`;
  }).join("");
}

function renderSide(prim){
  const leg=(prim&&prim.legs&&prim.legs[0])||null;
  const lp=payload.ledger&&payload.ledger.primary;
  const ls=payload.ledger&&payload.ledger.secondary;
  document.getElementById("side").innerHTML=`
    <section class="card"><h3>预测信息</h3><p>日期 ${esc(payload.today||"—")}</p><p>更新 ${esc(payload.updated_at||"—")}</p><p>${payload.mode==="mock"?"当前为模拟数据":"云端数据"}</p><p>判断：Dixon-Coles、Pi-rating、期望进球，与去水赔率各半</p></section>
    <section class="card warn"><h3>变数提醒</h3><p>${esc(leg&&leg.odds_note||"暂无盘口变数")}</p></section>
    <section class="card"><h3>核心依据</h3>
      <div class="mini"><b>推荐</b><span>${leg?pairRows(leg).map(r=>`${r.label} ${r.p}`).join(" · "):"—"}</span></div>
      <div class="mini"><b>伤停与首发</b><span>${esc(leg&&leg.t1||"—")}</span></div>
      <div class="mini"><b>天气</b><span>${esc(leg&&leg.weather_text||"待查")}</span></div>
      <div class="mini"><b>球员</b><span>${esc(leg?(leg.player_note==="有变动"||leg.inj?"有变动":"无变动"):"—")}</span></div>
    </section>
    <section class="card"><h3>中奖率</h3>
      <p>首推</p><div class="rate">${lp&&lp.overall_rate!=null?lp.overall_rate+"%":"—"}</div>
      <p class="muted">已结算 ${lp?lp.total_settled:0} 场，中 ${lp?lp.total_hits:0} 场</p>
      ${lp&&lp.in_progress?`<p class="muted">当前第 ${lp.in_progress.batch_no} 批：已完赛 ${lp.in_progress.completed} 场中 ${lp.in_progress.hits} 场，当前中奖率 ${lp.in_progress.rate}%</p>`:""}
      <p style="margin-top:10px">副推</p><div class="rate">${ls&&ls.overall_rate!=null?ls.overall_rate+"%":"—"}</div>
      <p class="muted">已结算 ${ls?ls.total_settled:0} 场，中 ${ls?ls.total_hits:0} 场</p>
      ${ls&&ls.in_progress?`<p class="muted">当前第 ${ls.in_progress.batch_no} 批：已完赛 ${ls.in_progress.completed} 场中 ${ls.in_progress.hits} 场，当前中奖率 ${ls.in_progress.rate}%</p>`:""}
    </section>`;
}

function tierBadge(m, recPrimary, recSecondary){
  const pLegs=(recPrimary&&recPrimary.legs)||[], sLegs=(recSecondary&&recSecondary.legs)||[];
  if(pLegs.some(x=>x.vs===m.vs)) return `<div class="status hit">主推</div>`;
  if(sLegs.some(x=>x.vs===m.vs)) return `<div class="status alt">副推</div>`;
  if(!m.ok) return `<div class="status">去掉 · ${esc(m.r.join("、"))}</div>`;
  return `<div class="status">${esc(m.downgrade||"未入选")}</div>`;
}

async function loadData(){
  try{
    const r=await fetch("data.json?t="+Date.now());
    if(!r.ok) throw new Error();
    payload=await r.json();
    document.getElementById("upd").innerText=(payload.mode==="mock"?"模拟数据":"云端数据")+" · "+(payload.updated_at||"");
  }catch(e){
    payload=null;
    document.getElementById("upd").innerText="读不到 data.json";
  }
  curPage=1; run();
}
function syncFilterLabel(){
  const n=["c1","c2","c3"].filter(id=>document.getElementById(id).checked).length;
  document.getElementById("filterSum").textContent=n?`过滤 ${n}`:"过滤";
}
function run(){
  syncFilterLabel();
  if(!payload){
    document.getElementById("primaryParlay").innerHTML="";
    document.getElementById("secondaryParlay").innerHTML="";
    document.getElementById("side").innerHTML="";
    document.getElementById("times").innerHTML="";
    document.getElementById("list").innerHTML="";
    return;
  }
  const day=(payload.today||"").split("-");
  document.getElementById("title").textContent=day.length===3?`${Number(day[1])}月${Number(day[2])}日比赛预测`:"今日比赛预测";
  document.getElementById("pill").textContent=`${payload.today||""} · 北京时间 · ${payload.mode==="mock"?"模拟数据":"云端数据"}`;
  const rec=payload.recommendations||{};
  const byVs=Object.fromEntries((payload.matches||[]).map(m=>[m.vs,m]));
  const enrich=p=>!p||!p.legs?p:{...p,legs:p.legs.map(l=>({...byVs[l.vs],...l}))};
  const prim=enrich(rec.primary), sec=enrich(rec.secondary);
  primIds=(prim&&prim.legs||[]).map(m=>m.vs);
  renderParlay("primaryParlay", prim, "primary");
  renderParlay("secondaryParlay", sec, "secondary");
  renderSide(prim);
  const c1=document.getElementById("c1").checked,c2=document.getElementById("c2").checked,c3=document.getElementById("c3").checked;
  allRes=(payload.matches||[]).map(m=>{
    const r=[];
    if(c1&&m.cup) r.push("杯赛轮换");
    if(c2&&m.fat) r.push("密集赛程");
    if(c3&&m.inj) r.push("核心伤停");
    return {...m,r,ok:r.length===0};
  });
  renderTimes(payload.matches||[]);
  renderPage(rec.primary, rec.secondary);
}
function changePage(d){ curPage+=d; renderPage((payload&&payload.recommendations&&payload.recommendations.primary)||null,(payload&&payload.recommendations&&payload.recommendations.secondary)||null); }
function renderPage(recPrimary, recSecondary){
  const total=Math.max(1,Math.ceil(allRes.length/pageSize));
  if(curPage<1) curPage=1;
  if(curPage>total) curPage=total;
  document.getElementById("pNum").innerText=curPage;
  document.getElementById("pTotal").innerText=total;
  document.getElementById("pageInfo").innerText=`第 ${curPage} 页 / 共 ${total} 页`;
  document.getElementById("prevBtn").disabled=curPage===1;
  document.getElementById("nextBtn").disabled=curPage===total;
  document.getElementById("list").innerHTML=allRes.slice((curPage-1)*pageSize, curPage*pageSize).map(m=>{
    const rows=pairRows(m);
    return `<div class="row"><div><div class="name">${esc(m.vs)}</div><div class="muted">${esc(m.lg)} · ${rows.map(r=>esc(r.label)+r.p).join(" ")}</div></div>${tierBadge(m, recPrimary, recSecondary)}</div>`;
  }).join("");
}
loadData();
</script>
</body>
</html>

# 每日赛程同步

页面上的比赛、分数和「今日最稳 2 场」都来自仓库根目录的 `data.json`。这个文件不会手写：GitHub Actions 工作流 **Daily Match Scan**（`.github/workflows/auto.yml`）每天拉一次真实赛程，交给智谱模型打分，再把结果提交回仓库。页面只是读取这份文件。

仓库里目前还没有 `data.json`。工作流成功跑完一次之前，打开 `index.html` 只会看到示例场次，提示去 GitHub Actions 里手动运行。

时间按北京时间理解：定时任务写的是 UTC 9:00，也就是每天 **17:00**。GitHub 的定时任务经常晚几分钟到几十分钟，仓库超过约 60 天没有任何活动时，定时任务会被停掉，需要再手动跑一次才会恢复。

## 这条流程在做什么

1. `fetch.py` 用 `FOOTBALL_TOKEN` 请求 [football-data.org](https://www.football-data.org/)：今天和明天的比赛，最多 20 场。
2. 把联赛、开球时间（UTC 的时:分）、主客队发给智谱 `glm-4-flash`。
3. 模型为每场返回固定字段：是否杯赛/友谊赛（`cup`）、是否有欧战密集赛程（`fat`）、是否有核心伤停（`inj`）、确定性分数 `sc`（50–98）、方向 `pk`、伤病体能简评 `t1`、舆情战意简评 `t2`。
4. 脚本把结果写成 `data.json`。`updated_at` 是 UTC 加 8 小时，给页面显示用。
5. 工作流提交 `data.json` 并推回 `main`。没有变化时提交会跳过，这一步不算失败。

页面再做第二层筛选：三个开关默认都打开（去掉杯赛、密集赛程、核心伤停）。剩下的场次按分数取前 2 场。

## 准备

需要一个 GitHub 仓库（当前远程是 `origin`，默认分支 `main`）、一个 football-data 令牌、一个智谱 API Key。脚本只用 Python 标准库，Actions 里用 3.11，本机 3.9 及以上即可，不用安装依赖。

### 1. 两个密钥

| 密钥 | 去哪申请 | 仓库里的名字 |
| --- | --- | --- |
| football-data | [注册](https://www.football-data.org/client/register) 后在账户里复制 API token | `FOOTBALL_TOKEN` |
| 智谱 | [开放平台](https://open.bigmodel.cn/) 创建 API Key，确认账户里 `glm-4-flash` 可用 | `ZHIPU_API_KEY` |

在 GitHub 仓库打开 **Settings → Secrets and variables → Actions → New repository secret**，按上表的名字各建一条。名字必须完全一致，工作流读的是这两个 secret，不是环境变量页面里的 Variables。

免费的 football-data 令牌有调用频率限制（大约每分钟 10 次），也只覆盖它免费计划里的联赛。每天跑一次不会碰到频率限制。

### 2. 允许工作流把数据推回来

`.github/workflows/auto.yml` 最后一步是 `git push`。很多仓库的默认权限是只读，这样拉取和分析都会成功，推送却报 `403` 或 `Permission denied`，`data.json` 永远不会出现在网页上。

任选一种：

- 仓库 **Settings → Actions → General → Workflow permissions**，选 **Read and write permissions**。
- 或者在 `auto.yml` 的 `jobs:` 上面加上：

```yaml
permissions:
  contents: write
```

### 3. 用网页打开，而不是直接双击 HTML

`index.html` 用相对路径请求 `data.json`。用浏览器直接打开本地文件时，这个请求会被拦住，页面会一直停在示例数据。

- 本机：在仓库根目录执行 `python3 -m http.server 8080`，打开 `http://localhost:8080`。
- 给别人看：仓库 **Settings → Pages**，Source 选 **Deploy from a branch**，分支 `main`，目录 **/ (root)**。页面地址是 `https://<用户名>.github.io/zuqiu-tool/`。Pages 有自己的缓存，推送后刷新时用页面上的「刷新云端数据」，它会给 `data.json` 加上时间戳。

定时任务和 **Run workflow** 只对默认分支上的这份工作流生效。改 `auto.yml` 后要先推到 `main`。

## 第一次跑通

1. 确认两个 secret 已保存，并且 Actions 有写仓库的权限。
2. 打开 **Actions → Daily Match Scan → Run workflow**，分支选 `main`。
3. 等这一次跑完。绿色表示成功。
4. 仓库根目录应出现新的提交 `update daily matches`，以及 `data.json`。
5. 用上面的网页地址打开，标题旁应显示「最后更新：」加上一次写入时间，而不是「当前为演示数据」。

之后每个北京时间 17:00 左右会自动再跑。想立刻更新，再点一次 **Run workflow** 即可。

## 每天怎么用页面

- **刷新云端数据**：重新读取仓库里的 `data.json`，不重新请求赛程，也不调用模型。
- 三个开关随时改，只影响当前浏览器里的筛选，不会改 `data.json`。
- 上方两张卡片是「通过全部已勾选条件、并且分数最高」的两场。下方列表每页 5 场，标出淘汰原因或「备选（未进前 2）」。
- 列表里的开球时间是模型收到的 UTC 时间，不是北京时间。北京时间大约要再加 8 小时。`updated_at` 已经是北京时间。

## 在本机先跑一遍

在仓库根目录执行。密钥只放在当前终端里，不要写进文件，也不要提交。

```bash
export FOOTBALL_TOKEN="你的 football-data token"
export ZHIPU_API_KEY="你的智谱 API Key"
python3 fetch.py
python3 -m http.server 8080
```

成功时当前目录会多出 `data.json`，终端没有 `Fetch error` 或 `AI error`。然后打开 `http://localhost:8080`。

本机生成的 `data.json` 不会自动进仓库。要更新网站，仍然用 Actions，或者你自己提交并推送这个文件。

## 排错

对照 Actions 日志里失败的那一步。`fetch.py` 出错时不会让整次任务失败：它打印一行错误，照样写出一份 `matches` 为空的 `data.json`。页面看到空列表会改显示示例数据，所以「还是演示数据」不等于工作流没跑，也可能是跑了但两步接口都没拿到内容。

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 页面一直是「演示数据 / 等待首次云端同步」 | 还没有 `data.json`，或文件里的 `matches` 是空数组；也可能是用 `file://` 打开的 | 看 Actions 是否绿、仓库里有没有 `data.json`。用 Pages 或本地 `http.server` 打开 |
| 日志里 `Fetch error: HTTP Error 400/403` | `FOOTBALL_TOKEN` 没配、配错仓库、或名字不是 `FOOTBALL_TOKEN` | 在 Actions secrets 里重存。免费令牌过期或被重置后也会 403 |
| 日志里 `Fetch error` 且是超时或网络错误 | football-data 暂时不可用，或本机网络不通 | 过几分钟再 **Run workflow**。本机需要能访问 `api.football-data.org` |
| 日志里 `AI error: HTTP Error 401` | `ZHIPU_API_KEY` 无效 | 在智谱控制台重新复制 Key，更新同名 secret |
| 日志里 `AI error` 且提到 JSON，或 `Expecting value` | 模型没有返回纯 JSON（多了说明文字，或超时 45 秒） | 再跑一次。反复失败时看智谱账户是否还能调用 `glm-4-flash` |
| 分析步骤是绿的，`data.json` 里 `matches` 为 `[]` | 今天和明天在该令牌可见的联赛里没有比赛，或上面两个接口有一个失败 | 有比赛日再跑。若日志里已有 `Fetch error` / `AI error`，先解决那一行 |
| 提交步骤 `Permission denied` / `403` | `GITHUB_TOKEN` 不能写仓库 | 打开上面的 Workflow permissions，或给工作流加上 `contents: write` |
| 提交步骤因为 user.email 失败 | 工作流里写的是 `bot@https://github.com`，个别环境会拒绝这个地址 | 把 `auto.yml` 里的 `git config user.email` 改成普通地址，例如 `bot@users.noreply.github.com` |
| 定时任务到点没有出现 | 不在默认分支、Actions 被关掉、或仓库长期没有任何活动 | 在 `main` 上手动 **Run workflow** 一次。定时只在 `main` 上的这份文件生效 |
| 分数或方向和预期差很多 | 模型只收到队名和开球时间，伤病和舆情是按常识估计的，不是实时伤停表 | 三个开关用来丢掉它标成杯赛、密集赛程或伤停的场次；它标错时，结果会跟着错 |
| 只有很少几场 | 脚本只保留接口返回的前 20 场，且受免费令牌的联赛范围限制 | 这是当前脚本的上限，不是页面筛掉的 |

本地排错时看终端里的 `Fetch error:` 或 `AI error:`。两条都没有、`data.json` 里有比赛，但网页仍是示例，就是打开方式不对：换成 `http://localhost:8080`。
