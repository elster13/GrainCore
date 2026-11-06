import { router, promptAction } from '@kit.ArkUI';
import { Theme } from '../common/Theme';
import { Suggestion, TankInfo, TrendPoint } from '../model/TankModels';
import { ApiTankDetail, ApiTrendPoint } from '../model/ApiModels';
import { MockRepo } from '../service/MockRepo';
import { ProcessBrain } from '../service/ProcessBrain';
import { ApiClient } from '../service/ApiClient';
import { TankGauge } from '../components/TankGauge';

interface DetailParams {
  tankId: string;
}

/** 复制一份并补上风险分，避免直接改到 MockRepo 里的原始数据 */
function withRisk(src: TankInfo): TankInfo {
  const out: TankInfo = {
    id: src.id,
    name: src.name,
    batch: src.batch,
    capacity: src.capacity,
    temps: src.temps,
    humidity: src.humidity,
    co2: src.co2,
    level: src.level,
    energy: src.energy,
    risk: ProcessBrain.riskOf(src)
  };
  return out;
}

@Entry
@Component
struct TankDetail {
  @State tank: TankInfo = withRisk(MockRepo.byId('T-003'));
  @State suggestion: Suggestion = ProcessBrain.suggest(withRisk(MockRepo.byId('T-003')));
  @State trend: TrendPoint[] = MockRepo.trend();
  @State loading: boolean = false;
  @State fromServer: boolean = false;
  @State picked: TrendPoint | null = null;

  aboutToAppear(): void {
    const p: DetailParams = router.getParams() as DetailParams;
    if (p !== undefined && p.tankId !== undefined) {
      this.tank = withRisk(MockRepo.byId(p.tankId));
      this.suggestion = ProcessBrain.suggest(this.tank);
      this.loadFromServer(p.tankId);
    }
  }

  /** 优先用服务端数据，失败就保留本地那份 */
  private async loadFromServer(tankId: string): Promise<void> {
    try {
      const d: ApiTankDetail = await ApiClient.tankDetail(tankId);
      const t: TankInfo = {
        id: d.id, name: d.name, batch: d.batch, capacity: d.capacity,
        temps: d.temps, humidity: d.humidity, co2: d.co2, level: d.levelPct,
        energy: 0, risk: d.risk
      };
      this.tank = t;
      if (d.suggestion !== null) {
        this.suggestion = d.suggestion;
      }
      if (d.trend.length > 0) {
        this.trend = d.trend.map((p: ApiTrendPoint) => {
          const out: TrendPoint = { label: p.t, value: p.v };
          return out;
        });
      }
      this.fromServer = true;
    } catch (e) {
      this.fromServer = false;
    }
  }

  /** 以 12℃ 为基线画柱高，放大差异，避免所有柱子看起来一样高 */
  private barHeight(v: number): number {
    const base: number = 12.0;
    const span: number = Math.max(2.5, this.maxTrend() - base);
    const h: number = 58 * (v - base) / span;
    return Math.max(6, Math.min(58, h));
  }

  private maxTrend(): number {
    let m: number = 1;
    for (let i = 0; i < this.trend.length; i++) {
      if (this.trend[i].value > m) {
        m = this.trend[i].value;
      }
    }
    return m;
  }

  private openChat(): void {
    router.pushUrl({ url: 'pages/Chat', params: { tankId: this.tank.id } });
  }

  private async makeOrder(): Promise<void> {
    try {
      await ApiClient.createWorkOrder(this.tank.id, this.suggestion.conclusion, this.suggestion.actions);
      promptAction.showToast({ message: '工单已生成', duration: 1800 });
    } catch (e) {
      promptAction.showToast({ message: '生成失败：连不上服务端', duration: 2000 });
    }
  }

  build() {
    Column() {
      // 顶栏固定在页面顶部，不随内容滚动
      Row() {
        Text('‹').fontSize(24).fontColor(Theme.INK).width(28)
          .onClick(() => router.back())
        Column() {
          Text(this.tank.id + ' ' + this.tank.name)
            .fontSize(17).fontWeight(FontWeight.Bold).fontColor(Theme.INK)
          Text(this.tank.batch + ' · 容积 ' + this.tank.capacity + ' m³')
            .fontSize(9).fontColor(Theme.GREY).margin({ top: 2 })
        }.alignItems(HorizontalAlign.Start)
        Blank()
        Text(ProcessBrain.levelOf(this.tank.risk) + '风险')
          .fontSize(10)
          .fontColor(this.tank.risk >= 0.6 ? Theme.DANGER : Theme.GREEN)
          .backgroundColor(this.tank.risk >= 0.6 ? Theme.DANGER_LIGHT : Theme.GREY_LIGHT)
          .padding({ left: 10, right: 10, top: 4, bottom: 4 }).borderRadius(10)
      }
      .width('100%').padding({ left: 16, right: 16, top: 10, bottom: 10 })

      Divider().color(Theme.LINE)

      Scroll() {
        Column() {
          TankGauge({
            temps: this.tank.temps,
            level: this.tank.level,
            humidity: this.tank.humidity
          })

          // 指标
          Row({ space: 10 }) {
            this.metric('CO2', this.tank.co2.toFixed(1) + '%', Theme.GREEN)
            this.metric('水分', this.tank.humidity.toFixed(1) + '%', Theme.GREEN)
            this.metric('能耗', this.tank.energy.toFixed(1) + ' kWh', Theme.GREY)
          }.width('100%').margin({ top: 10 })

          // 趋势
          Column() {
            Row() {
              Text('近 24 小时上层温度').fontSize(12).fontWeight(FontWeight.Medium).fontColor(Theme.INK)
              Blank()
              Text('上限 13.4℃').fontSize(9).fontColor(Theme.DANGER)
            }.width('100%')

            Text(this.picked === null ? '点击柱体查看某点数值'
              : (this.picked.label + '　' + this.picked.value.toFixed(2) + '℃'))
              .fontSize(9).fontColor(this.picked === null ? Theme.GREY : Theme.INK)
              .width('100%').margin({ top: 4, bottom: 8 })

            Row() {
              ForEach(this.trend, (p: TrendPoint) => {
                Column() {
                  Column()
                    .width('62%')
                    .height(this.barHeight(p.value))
                    .backgroundColor(p.value > 13.4 ? Theme.DANGER : Theme.GREEN)
                    .borderRadius(2)
                    .opacity(this.picked !== null && this.picked.label === p.label ? 1 : 0.85)
                }
                .height(64).justifyContent(FlexAlign.End).layoutWeight(1)
                .onClick(() => { this.picked = p; })
              }, (p: TrendPoint) => p.label)
            }.width('100%').alignItems(VerticalAlign.Bottom)

            Row() {
              Text('0 点').fontSize(8).fontColor(Theme.GREY)
              Blank()
              Text('22 点').fontSize(8).fontColor(Theme.GREY)
            }.width('100%').margin({ top: 6 })
          }
          .width('100%').padding(14).backgroundColor(Theme.WHITE)
          .borderRadius(12).margin({ top: 10 })

          // 建议
          Column() {
            Row() {
              Text(this.suggestion.source === '大模型' ? 'AI 分析' : '规则判断')
                .fontSize(9).fontColor(Theme.GREEN_DARK)
                .backgroundColor(Theme.GREEN_LIGHT)
                .padding({ left: 8, right: 8, top: 3, bottom: 3 }).borderRadius(9)
              Blank()
              Text('风险 ' + this.tank.risk.toFixed(2)).fontSize(9).fontColor(Theme.GREY)
            }.width('100%')

            Text(this.suggestion.conclusion)
              .fontSize(14).fontWeight(FontWeight.Medium).fontColor(Theme.INK)
              .width('100%').margin({ top: 12 }).lineHeight(22)

            Text(this.suggestion.actions)
              .fontSize(11).fontColor(Theme.GREY).width('100%').margin({ top: 8 }).lineHeight(19)

            if (this.suggestion.expected.length > 0) {
              Text(this.suggestion.expected)
                .fontSize(10).fontColor(Theme.GREEN_DARK).width('100%').margin({ top: 10 }).lineHeight(17)
            }

            Column() {
              Text('依据').fontSize(9).fontColor(Theme.GREY)
              ForEach(this.suggestion.evidence, (e: string) => {
                Text('· ' + e).fontSize(10).fontColor(Theme.GREY).margin({ top: 4 })
              }, (e: string) => e)
            }
            .alignItems(HorizontalAlign.Start).width('100%').margin({ top: 12 })

            Row({ space: 10 }) {
              Button('问 Agent')
                .fontSize(11).height(38).layoutWeight(1)
                .backgroundColor(Theme.GREEN_DARK).fontColor(Theme.WHITE)
                .onClick(() => { this.openChat(); })
              Button('按建议建单')
                .fontSize(11).height(38).layoutWeight(1)
                .backgroundColor(Theme.GREEN_LIGHT).fontColor(Theme.GREEN_DARK)
                .onClick(() => { this.makeOrder(); })
            }.width('100%').margin({ top: 16 })
          }
          .alignItems(HorizontalAlign.Start)
          .padding(16).width('100%').backgroundColor(Theme.WHITE)
          .borderRadius(12).border({ width: 1, color: Theme.LINE })
          .margin({ top: 10, bottom: 20 })
        }
        .padding({ left: 16, right: 16, top: 8 }).width('100%')
      }
      .layoutWeight(1).scrollBar(BarState.Off)
    }
    .width('100%').height('100%').backgroundColor(Theme.BG)
  }

  @Builder
  metric(label: string, value: string, color: string) {
    Column() {
      Text(label).fontSize(9).fontColor(Theme.GREY)
      Text(value).fontSize(13).fontWeight(FontWeight.Medium).fontColor(color).margin({ top: 4 })
    }
    .alignItems(HorizontalAlign.Start)
    .padding(12).layoutWeight(1)
    .backgroundColor(Theme.WHITE).borderRadius(12)
  }
}
