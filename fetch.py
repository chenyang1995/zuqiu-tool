import os, re, json, datetime, urllib.request

FOOTBALL_TOKEN = re.sub(r'\s+', '', os.environ.get("FOOTBALL_TOKEN", ""))
ZHIPU_API_KEY = re.sub(r'\s+', '', os.environ.get("ZHIPU_API_KEY", ""))

def get_matches():
    today = datetime.date.today().isoformat()
    end_day = (datetime.date.today() + datetime.timedelta(days=7)).isoformat()
    host = "api." + "football-data.org"
    url = f"https://{host}/v4/matches?dateFrom={today}&dateTo={end_day}"
    req = urllib.request.Request(url, headers={"X-Auth-Token": FOOTBALL_TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            matches = data.get("matches", [])
            print("Fetched raw count:", len(matches))
            return matches[:20], ""
    except Exception as e:
        print("Fetch error:", e)
        return [], str(e)

def analyze_with_ai(raw_matches):
    if not raw_matches:
        return [], "接口返回0场比赛"
    brief = []
    for m in raw_matches:
        comp = m.get("competition", {}).get("name", "")
        home = m.get("homeTeam", {}).get("name", "")
        away = m.get("awayTeam", {}).get("name", "")
        utc = m.get("utcDate", "")[5:16].replace("T", " ")
        brief.append(f"{comp} {utc} | {home} vs {away}")

    prompt = f"""你是专业足球数据分析师。以下是未来几日赛程（UTC时间）：
{chr(10).join(brief)}

请结合该联赛、球队近期基本面、伤病常规情况及赛程密度，执行极致求稳策略，对每场比赛评估：
1. cup: 是否为杯赛/友谊赛（布尔值 true 或 false，欧冠正赛算 false，国内杯赛算 true）
2. fat: 是否有密集赛程体能隐患（布尔值 true 或 false）
3. inj: 是否有已知核心主力伤停（布尔值 true 或 false）
4. sc: 综合确定性评分（50到98之间的整数，越稳越高）
5. pk: 最稳方向（如“主胜”、“客胜”或“主队不败”）
6. t1: 伤病与体能简评（中文，30字以内）
7. t2: 论坛舆论与战意简评（中文，30字以内）

请直接输出合法的 JSON 数组，不要输出任何解释文字，格式如下：
[{{"lg":"英超 12-12 20:00","vs":"主队中文名 VS 客队中文名","cup":false,"fat":false,"inj":false,"sc":90,"pk":"主胜","t1":"简评1","t2":"简评2"}}]"""

    body = json.dumps({
        "model": "glm-4-flash",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2
    }).encode("utf-8")
    ai_host = "open." + "bigmodel.cn"
    req = urllib.request.Request(
        f"https://{ai_host}/api/paas/v4/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {ZHIPU_API_KEY}"}
    )
    try:
        with urllib.request.urlopen(req, timeout=50) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            txt = res["choices"][0]["message"]["content"].strip()
            match_json = re.search(r'\[.*\]', txt, re.DOTALL)
            if match_json:
                return json.loads(match_json.group(0)), ""
            return json.loads(txt), ""
    except Exception as e:
        print("AI error:", e)
        return [], str(e)

matches, err1 = get_matches()
analyzed, err2 = analyze_with_ai(matches)
out = {
    "updated_at": (datetime.datetime.utcnow() + datetime.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S"),
    "debug": err1 or err2 or f"成功抓到 {len(analyzed)} 场比赛",
    "matches": analyzed
}
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
