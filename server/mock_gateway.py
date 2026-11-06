"""模拟网关：假装是罐上的传感器，每 30 秒往服务端写一条读数。

真实场景里这一段是 Modbus/PLC 采集程序干的活，
这里用随机游走模拟温度缓慢变化，让演示时数据是"活"的。
"""
import os
import random
import time

import httpx

BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")
INTERVAL = int(os.getenv("INTERVAL", "30"))

# 罐号 -> [上层, 中层, 下层, 水分, 液位]
STATE = {
    "T-003": [14.2, 12.8, 9.6, 13.9, 78.0],
    "T-004": [13.4, 13.0, 11.2, 14.1, 66.0],
    "T-007": [15.6, 14.9, 12.2, 14.8, 88.0],
    "T-012": [14.8, 14.1, 13.2, 14.3, 69.0],
    "T-001": [12.8, 12.1, 10.4, 13.9, 74.0],
    "T-008": [12.3, 12.0, 11.4, 13.4, 63.0],
}


def step(values):
    top, mid, bot, hum, level = values
    top = round(min(18.0, max(8.0, top + random.uniform(-0.25, 0.35))), 2)
    mid = round(mid + (top - mid) * 0.05, 2)
    bot = round(bot + random.uniform(-0.08, 0.08), 2)
    hum = round(min(16.0, max(12.0, hum + random.uniform(-0.08, 0.1))), 2)
    return [top, mid, bot, hum, level]


def main():
    print(f"[gateway] 目标 {BASE}，每 {INTERVAL}s 写一批")
    client = httpx.Client(timeout=5)
    while True:
        for tank_id, values in list(STATE.items()):
            values = step(values)
            STATE[tank_id] = values
            payload = {
                "tank_id": tank_id,
                "temp_top": values[0],
                "temp_mid": values[1],
                "temp_bot": values[2],
                "humidity": values[3],
                "co2": 0.4,
                "level": values[4],
            }
            try:
                client.post(f"{BASE}/api/readings", json=payload)
                print(f"[gateway] {tank_id} -> {values[0]}℃")
            except Exception as e:
                print(f"[gateway] 写入失败：{e}")
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
