import os, json, datetime, urllib.request

FOOTBALL_TOKEN = os.environ.get("FOOTBALL_TOKEN", "")
ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")

def get_matches():
    today = datetime.date.today().isoformat()
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    url = f"https://api.football-data.org/v4/matches?dateFrom={today}&dateTo={tomorrow}"
    req = urllib.request.Request(url, headers={"X-Auth-Token": FOOTBALL_TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("matches", [])[:20]
    except Exception as e:
        print("Fetch error:", e)
        return []

def analyze_with_ai(raw_matches):
    if not raw_matches:
        return []
    brief = []
    for m in raw_matches:
        comp = m.get("competition", {}).get("name", "")
        home = m.get("homeTeam", {}).get("name", "")
        away = m.get("awayTeam", {}).get("name", "")
        utc = m.get("utcDate", "")[11:16]
        brief.append(f"{comp} {utc} | {home} vs {away}")
    
    prompt = f"""你是专业足球数据分析师。以下是今日赛程：
{chr(10).join(brief)}

请结合该联赛、球队近期基本面、伤病常规情况及赛程密度，执行极致求稳策略：
1. 识别是否为杯赛/友谊赛(cup: true/false)、是否有欧冠密集赛程隐患(fat: true/false)、是否有已知核心伤停(inj: true/false)。
2. 给出综合确定性评分(sc: 50-98的整数)、最稳方向(pk，如主胜或不败)、伤病与体能简评(t1，30字内)、舆论与战意简评(t2，30字内)。
3. 严格返回纯 JSON 数组格式，不要包含任何多余文字，字段名必须完全一致：
[{{"lg":"联赛 时间","vs":"主队 VS 客队","cup":false,"fat":false,"inj":false,"sc":92,"pk":"主胜","t1":"简评1","t2":"简评2"}}]"""

    body = json.dumps({
        "model": "glm-4-flash",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://open.bigmodel.cn/api/paas/v4/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {ZHIPU_API_KEY}"}
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            txt = res["choices"][0]["message"]["content"].strip()
            txt = txt.replace("```json", "").replace("```", "").strip()
            return json.loads(txt)
    except Exception as e:
        print("AI error:", e)
        return []

matches = get_matches()
analyzed = analyze_with_ai(matches)
out = {
    "updated_at": (datetime.datetime.utcnow() + datetime.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S"),
    "matches": analyzed
}
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
