/** 数据模型：罐、告警、建议。字段尽量少，够页面用就行。 */

export interface TankInfo {
  id: string;
  name: string;
  batch: string;
  capacity: number;
  temps: number[]; // [上层, 中层, 下层]，℃
  humidity: number; // 水分 %
  co2: number; // 气相 CO2 %
  level: number; // 液位 %
  energy: number; // 近 24h 能耗 kWh
  risk: number; // 0~1，由 ProcessBrain 计算
}

export interface AlarmItem {
  id: string;
  tankId: string;
  level: string; // 高 / 中 / 低
  title: string;
  time: string;
  handled: boolean;
}

export interface Suggestion {
  tankId: string;
  riskLevel: string; // 低 / 中 / 高
  conclusion: string;
  actions: string;
  expected: string;
  evidence: string[];
  source: string; // 规则 / 大模型
}

export interface TrendPoint {
  label: string;
  value: number;
}
