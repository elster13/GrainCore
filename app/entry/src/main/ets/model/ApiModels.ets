import { Suggestion } from './TankModels';

/** 与服务端接口一一对应的类型，字段名保持一致，避免来回映射出错。 */

export interface ApiTank {
  id: string;
  name: string;
  batch: string;
  capacity: number;
  material: string;
  temps: number[];
  humidity: number;
  co2: number;
  levelPct: number;
  risk: number;
  riskLevel: string;
  updatedAt: string;
}

export interface ApiTrendPoint {
  t: string;
  v: number;
}

export interface ApiTankDetail {
  id: string;
  name: string;
  batch: string;
  capacity: number;
  material: string;
  temps: number[];
  humidity: number;
  co2: number;
  levelPct: number;
  risk: number;
  riskLevel: string;
  hits: string[];
  trend: ApiTrendPoint[];
  suggestion: Suggestion | null;
}

export interface TankListResp {
  count: number;
  items: ApiTank[];
}

export interface AgentStep {
  tool: string;
  label: string;
}

export interface AgentReply {
  answer: string;
  steps: AgentStep[];
  source: string;
  note: string;
}

export interface WorkOrderItem {
  id: number;
  tankId: string;
  title: string;
  detail: string;
  status: string;
  source: string;
  time: string;
}

export interface WorkOrderResp {
  items: WorkOrderItem[];
}

export interface AlarmItem {
  id: number;
  tankId: string;
  level: string;
  title: string;
  handled: boolean;
  time: string;
}

export interface AlarmResp {
  items: AlarmItem[];
}

export interface HealthResp {
  ok: boolean;
  time: string;
  model: string;
}

export interface HandleResp {
  ok: boolean;
  closedOrders?: number;
  closed_orders: number;
}