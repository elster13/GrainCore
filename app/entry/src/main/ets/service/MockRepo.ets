import { TankInfo, TrendPoint } from '../model/TankModels';
import { AlarmItem } from '../model/ApiModels';

/**
 * 演示数据。
 * 真实系统这里应该接网关的遥测，现在没有硬件，就用写死的数据 + 手动刷新模拟。
 */
export class MockRepo {
  private static readonly TANKS: TankInfo[] = [
    { id: 'T-001', name: '1 号发酵罐', batch: 'B-20261102-01', capacity: 1200, temps: [12.8, 12.1, 10.4], humidity: 13.9, co2: 0.4, level: 74, energy: 16.8, risk: 0 },
    { id: 'T-002', name: '2 号发酵罐', batch: 'B-20261102-02', capacity: 1200, temps: [11.9, 11.6, 10.1], humidity: 13.7, co2: 0.4, level: 71, energy: 15.9, risk: 0 },
    { id: 'T-003', name: '3 号发酵罐', batch: 'B-20261102-03', capacity: 1200, temps: [14.2, 12.8, 9.6], humidity: 13.9, co2: 0.4, level: 78, energy: 18.2, risk: 0 },
    { id: 'T-004', name: '4 号发酵罐', batch: 'B-20261102-04', capacity: 1200, temps: [13.4, 13.0, 11.2], humidity: 14.1, co2: 0.5, level: 66, energy: 17.4, risk: 0 },
    { id: 'T-005', name: '5 号发酵罐', batch: 'B-20261102-05', capacity: 1200, temps: [12.1, 11.9, 10.8], humidity: 13.6, co2: 0.3, level: 82, energy: 15.2, risk: 0 },
    { id: 'T-006', name: '6 号发酵罐', batch: 'B-20261102-06', capacity: 1200, temps: [10.8, 10.6, 9.9], humidity: 13.5, co2: 0.3, level: 58, energy: 14.1, risk: 0 },
    { id: 'T-007', name: '7 号储料罐', batch: 'B-20261031-11', capacity: 2000, temps: [15.6, 14.9, 12.2], humidity: 14.8, co2: 0.6, level: 88, energy: 22.6, risk: 0 },
    { id: 'T-008', name: '8 号储料罐', batch: 'B-20261031-12', capacity: 2000, temps: [12.3, 12.0, 11.4], humidity: 13.4, co2: 0.4, level: 63, energy: 17.1, risk: 0 },
    { id: 'T-009', name: '9 号储料罐', batch: 'B-20261031-13', capacity: 2000, temps: [11.7, 11.5, 10.9], humidity: 13.2, co2: 0.3, level: 55, energy: 16.3, risk: 0 },
    { id: 'T-010', name: '10 号成品罐', batch: 'B-20261101-07', capacity: 800, temps: [13.9, 13.5, 12.8], humidity: 13.8, co2: 0.4, level: 47, energy: 12.4, risk: 0 },
    { id: 'T-011', name: '11 号成品罐', batch: 'B-20261101-08', capacity: 800, temps: [12.6, 12.4, 12.0], humidity: 13.6, co2: 0.4, level: 91, energy: 11.8, risk: 0 },
    { id: 'T-012', name: '12 号成品罐', batch: 'B-20261101-09', capacity: 800, temps: [14.8, 14.1, 13.2], humidity: 14.3, co2: 0.5, level: 69, energy: 13.7, risk: 0 }
  ];

  private static readonly ALARMS: AlarmItem[] = [
    { id: 1, tankId: 'T-007', level: '高', title: '上层温度 15.6℃，超出工艺窗口', time: '今天 09:12', handled: false },
    { id: 2, tankId: 'T-003', level: '高', title: '上层温度 14.2℃ 且上下温差 4.6℃', time: '今天 08:40', handled: false },
    { id: 3, tankId: 'T-012', level: '中', title: '水分 14.3%，接近安全上限', time: '今天 07:55', handled: false },
    { id: 4, tankId: 'T-004', level: '中', title: '温度连续 3 小时高于 13℃', time: '昨天 22:10', handled: true },
    { id: 5, tankId: 'T-010', level: '低', title: '能耗高于同批次均值 12%', time: '昨天 18:20', handled: true }
  ];

  static all(): TankInfo[] {
    return MockRepo.TANKS;
  }

  static byId(id: string): TankInfo {
    const hit: TankInfo | undefined = MockRepo.TANKS.find((t: TankInfo) => t.id === id);
    return hit === undefined ? MockRepo.TANKS[0] : hit;
  }

  static alarms(): AlarmItem[] {
    return MockRepo.ALARMS;
  }

  /** 手动刷新时给每个罐加一点随机扰动，看起来像在变化 */
  static jitter(base: TankInfo[]): TankInfo[] {
    return base.map((t: TankInfo) => {
      const d: number = (Math.random() - 0.5) * 0.4;
      const temps: number[] = [t.temps[0] + d, t.temps[1] + d * 0.6, t.temps[2] + d * 0.3];
      const out: TankInfo = {
        id: t.id,
        name: t.name,
        batch: t.batch,
        capacity: t.capacity,
        temps: [Math.round(temps[0] * 10) / 10, Math.round(temps[1] * 10) / 10, Math.round(temps[2] * 10) / 10],
        humidity: Math.round((t.humidity + d * 0.2) * 10) / 10,
        co2: t.co2,
        level: t.level,
        energy: t.energy,
        risk: t.risk
      };
      return out;
    });
  }

  /** 近 24 小时上层温度，每 2 小时一个点 */
  static trend(): TrendPoint[] {
    const values: number[] = [13.1, 13.0, 13.2, 13.5, 13.4, 13.7, 13.9, 13.8, 14.0, 14.2, 14.1, 14.2];
    const labels: string[] = ['00', '02', '04', '06', '08', '10', '12', '14', '16', '18', '20', '22'];
    const out: TrendPoint[] = [];
    for (let i = 0; i < values.length; i++) {
      out.push({ label: labels[i], value: values[i] });
    }
    return out;
  }
}
