import { Suggestion, TankInfo } from '../model/TankModels';

/**
 * 规则引擎：所有判断都由这里的固定规则算出，不依赖网络。
 * 这样做的原因是——离线要能用，而且每条判断都能说清楚为什么。
 */
export class ProcessBrain {
  static readonly TEMP_TOP: number = 13.4; // 上层温度上限，℃
  static readonly HUMIDITY_TOP: number = 14.5; // 水分上限，%
  static readonly STRAT_LIMIT: number = 3.5; // 上下层温差超过这个值算对流不足

  static riskOf(t: TankInfo): number {
    const over: number = Math.max(0, t.temps[0] - ProcessBrain.TEMP_TOP);
    const wet: number = Math.max(0, t.humidity - 13.5);
    const strat: number = Math.max(0, t.temps[0] - t.temps[2] - ProcessBrain.STRAT_LIMIT);
    const raw: number = over * 0.35 + wet * 0.2 + strat * 0.1;
    return Math.min(1, Math.round(raw * 100) / 100);
  }

  static levelOf(risk: number): string {
    if (risk >= 0.6) {
      return '高';
    }
    if (risk >= 0.25) {
      return '中';
    }
    return '低';
  }

  /** 命中了哪几条规则，给界面显示用 */
  static hitRules(t: TankInfo): string[] {
    const hits: string[] = [];
    if (t.temps[0] > ProcessBrain.TEMP_TOP) {
      hits.push(`上层 ${t.temps[0].toFixed(1)}℃ 高于上限 ${ProcessBrain.TEMP_TOP}℃`);
    }
    if (t.humidity > ProcessBrain.HUMIDITY_TOP) {
      hits.push(`水分 ${t.humidity.toFixed(1)}% 高于安全线`);
    }
    if (t.temps[0] - t.temps[2] > ProcessBrain.STRAT_LIMIT) {
      hits.push(`上下温差 ${(t.temps[0] - t.temps[2]).toFixed(1)}℃，对流不足`);
    }
    return hits;
  }

  static suggest(t: TankInfo): Suggestion {
    const risk: number = ProcessBrain.riskOf(t);
    const hits: string[] = ProcessBrain.hitRules(t);
    const over: number = t.temps[0] - ProcessBrain.TEMP_TOP;

    if (hits.length === 0) {
      return {
        tankId: t.id,
        riskLevel: '低',
        conclusion: '各项指标正常',
        actions: '保持当前通风节奏，按原计划 2 小时后再看一次',
        expected: '温度继续维持在工艺窗口内',
        evidence: ['温度未越界', '水分低于安全线'],
        source: '规则'
      };
    }

    const minutes: number = over > 0 ? Math.min(60, Math.max(30, Math.round((30 + over * 50) / 5) * 5)) : 0;
    const actions: string = minutes > 0
      ? `启动 2 号风机通风 ${minutes} 分钟，同时把冷机设定值下调 1℃`
      : '先检查罐体密封与通风口，24 小时内复测水分';

    return {
      tankId: t.id,
      riskLevel: ProcessBrain.levelOf(risk),
      conclusion: ProcessBrain.levelOf(risk) === '高' ? '温度偏高，建议尽快处理' : '指标轻微异常，需要关注',
      actions: actions,
      expected: minutes > 0 ? `预计 2 小时内上层降到 13℃ 以下，风险降到 ${(risk * 0.3).toFixed(2)}` : '预计复测后确认是否继续升高',
      evidence: hits,
      source: '规则'
    };
  }
}
