"""Agent 编排：让模型自己决定调哪个工具，最多 3 轮。

模型只做两件事：选工具、把结果说成人话。
数值、规则、写库全在 tools.py 里，模型碰不到。
"""
import json

import httpx

from . import config, rules, tools

MAX_ROUNDS = 3

TOOL_LABELS = {
    "get_tank_data": "查询读数",
    "get_trend": "计算趋势",
    "search_history": "检索历史工况",
    "calc_risk": "计算风险",
    "create_work_order": "生成工单",
}

SYSTEM_PROMPT = """你在帮一个粮油酿造厂的罐区值班员盯罐子。

你的工作是：查到真实数据，判断有没有问题，给出能执行的处置建议。

规则：
1. 只能用工具返回的数据，不要猜。没有数据就说没有。
2. 温度、水分、趋势这些数值，以工具返回的为准，不要自己算。
3. 建议要具体：做什么、做多久、做完预计什么效果。
4. 涉及生成工单时，要用户明确同意后才能调用 create_work_order。
5. 回答控制在 150 字以内，不要用列表，直接说结论和动作。

工艺常识：发酵温度 8~12℃，储粮安全水分不超过 14.5%。"""


def _chat(messages):
    payload = {
        "model": config.get_model(),
        "messages": messages,
        "tools": tools.TOOL_SPECS,
        "temperature": 0.2,
        "max_tokens": 700,
    }
    headers = {
        "Authorization": f"Bearer {config.get_api_key()}",
        "Content-Type": "application/json",
    }
    resp = httpx.post(
        f"{config.get_base_url()}/chat/completions", headers=headers, json=payload, timeout=40
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]


def _fallback(db, tank_id, reason):
    """模型不可用时的兜底：直接走规则，并说明是本地规则给的"""
    if tank_id:
        data = tools.get_tank_data(db, tank_id)
        if "error" not in data:
            s = rules.suggest(tank_id, data["temps"], data["humidity"])
            return {
                "answer": f"（本地规则）{s['conclusion']}。{s['actions']}。{s['expected']}。",
                "steps": [],
                "source": "规则",
                "note": reason,
                "suggestion": s,
            }
    return {
        "answer": "模型暂时不可用，也没能取到罐的数据。请检查网络或稍后再试。",
        "steps": [],
        "source": "规则",
        "note": reason,
        "suggestion": None,
    }


def run_agent(db, user_text: str, tank_id: str = "") -> dict:
    if not config.has_api_key():
        return _fallback(db, tank_id, "未配置模型 Key，走本地规则")

    ctx = f"当前关注的罐：{tank_id}。" if tank_id else ""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n" + ctx},
        {"role": "user", "content": user_text},
    ]
    steps = []

    try:
        for _ in range(MAX_ROUNDS):
            msg = _chat(messages)
            calls = msg.get("tool_calls") or []
            if not calls:
                text = msg.get("content") or ""
                return {
                    "answer": text.strip(),
                    "steps": steps,
                    "source": "模型",
                    "note": "",
                    "suggestion": None,
                }

            messages.append(msg)
            for call in calls:
                name = call["function"]["name"]
                raw_args = call["function"].get("arguments") or "{}"
                try:
                    args = json.loads(raw_args)
                except json.JSONDecodeError:
                    args = {}
                fn = tools.REGISTRY.get(name)
                if fn is None:
                    result = {"error": f"未知工具 {name}"}
                else:
                    try:
                        result = fn(db, **args)
                    except TypeError as e:
                        result = {"error": f"参数不对：{e}"}
                steps.append(
                    {
                        "tool": name,
                        "label": f"{TOOL_LABELS.get(name, name)} {args.get('tank_id', '')}".strip(),
                        "args": args,
                        "result": result,
                    }
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                )

        # 轮次用完了还没收尾，强制用规则给结论
        last = tools.get_tank_data(db, tank_id) if tank_id else {"error": "no tank"}
        if "error" not in last:
            s = rules.suggest(tank_id, last["temps"], last["humidity"])
            return {
                "answer": f"（已达最大轮次，改用规则）{s['conclusion']}。{s['actions']}。",
                "steps": steps,
                "source": "规则",
                "note": "超过工具调用轮次上限",
                "suggestion": s,
            }
        return _fallback(db, tank_id, "超过工具调用轮次上限")

    except httpx.HTTPStatusError as e:
        return _fallback(db, tank_id, f"模型接口返回 {e.response.status_code}")
    except httpx.RequestError as e:
        return _fallback(db, tank_id, f"连不上模型接口：{type(e).__name__}")
    except (KeyError, IndexError, TypeError):
        return _fallback(db, tank_id, "模型返回格式异常")
