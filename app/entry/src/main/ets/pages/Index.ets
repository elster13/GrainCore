import { router, promptAction } from '@kit.ArkUI';
import { common } from '@kit.AbilityKit';
import { Theme } from '../common/Theme';
import { TankInfo } from '../model/TankModels';
import { AlarmItem, ApiTank, TankListResp } from '../model/ApiModels';
import { MockRepo } from '../service/MockRepo';
import { ProcessBrain } from '../service/ProcessBrain';
import { ApiClient } from '../service/ApiClient';

@Entry
@Component
struct Index {
  @State tab: number = 0;
  @State tanks: TankInfo[] = [];
  @State alarms: AlarmItem[] = [];
  @State lastRefresh: string = '';
  @State baseInput: string = ApiClient.getBase();
  @State source: string = '本地数据';
  @State loading: boolean = false;
  @State refreshing: boolean = false;
  @State onlyRisk: boolean = false;

  aboutToAppear(): void {
    const ctx: common.UIAbilityContext = getContext(this) as common.UIAbilityContext;
    ApiClient.init(ctx).then(() => {
      this.baseInput = ApiClient.getBase();
      this.reload();
    });
  }

  /** 先请求服务端，失败则回落本地数据；两种来源都在界面上标明 */
  private async reload(): Promise<void> {
    this.loading = true;
    try {
      const resp: TankListResp = await ApiClient.listTanks();
      const list: TankInfo[] = resp.items.map((t: ApiTank) => {
        const out: TankInfo = {
          id: t.id, name: t.name, batch: t.batch, capacity: t.capacity,
          temps: t.temps, humidity: t.humidity, co2: t.co2, level: t.levelPct,
          energy: 0, risk: t.risk
        };
        return out;
      });
      this.tanks = this.sortByRisk(list);
      this.alarms = await ApiClient.listAlarms();
      this.source = '服务端';
    } catch (e) {
      const base: TankInfo[] = MockRepo.jitter(MockRepo.all());
      this.tanks = this.sortByRisk(base.map((t: TankInfo) => {
        const out: TankInfo = {
          id: t.id, name: t.name, batch: t.batch, capacity: t.capacity,
          temps: t.temps, humidity: t.humidity, co2: t.co2, level: t.level,
          energy: t.energy, risk: ProcessBrain.riskOf(t)
        };
        return out;
      }));
      this.alarms = MockRepo.alarms();
      this.source = '本地数据';
    } finally {
      this.loading = false;
      this.refreshing = false;
      this.lastRefresh = '刚刚刷新';
    }
  }

  private sortByRisk(list: TankInfo[]): TankInfo[] {
    return list.sort((a: TankInfo, b: TankInfo) => b.risk - a.risk);
  }

  private visibleTanks(): TankInfo[] {
    return this.onlyRisk ? this.tanks.filter((t: TankInfo) => t.risk >= 0.25) : this.tanks;
  }

  private riskColor(risk: number): string {
    if (risk >= 0.6) {
      return Theme.DANGER;
    }
    if (risk >= 0.25) {
      return Theme.GOLD_DARK;
    }
    return Theme.GREEN;
  }

  private openDetail(id: string): void {
    router.pushUrl({ url: 'pages/TankDetail', params: { tankId: id } });
  }

  private async handleAlarm(a: AlarmItem): Promise<void> {
    try {
      const closed: number = await ApiClient.handleAlarm(a.id);
      this.alarms = await ApiClient.listAlarms();
      const msg: string = closed > 0
        ? ('已处理，同步关闭 ' + closed + ' 条工单')
        : '已标记为处理完成';
      promptAction.showToast({ message: msg, duration: 1800 });
    } catch (e) {
      // 服务端不可用时只在内存里标一下，并说明影响
      a.handled = true;
      this.alarms = this.alarms.slice();
      promptAction.showToast({ message: '离线状态，仅本地标记', duration: 1800 });
    }
  }

  build() {
    Column() {
      // 顶栏
      Row() {
        Column() {
          Text(this.tab === 0 ? '罐区' : this.tab === 1 ? '告警' : '关于')
            .fontSize(20).fontWeight(FontWeight.Bold).fontColor(Theme.INK)
          if (this.tab !== 2) {
            Text(this.tab === 0 ? ('三号浸出车间 · ' + this.tanks.length + ' 个罐 · ' + this.source)
              : ('共 ' + this.alarms.length + ' 条，' + this.alarms.filter((a: AlarmItem) => !a.handled).length + ' 条未处理'))
              .fontSize(10).fontColor(Theme.GREY).margin({ top: 3 })
          }
        }.alignItems(HorizontalAlign.Start)
        Blank()
        if (this.tab === 0) {
          Button(this.loading ? '刷新中' : '刷新')
            .fontSize(11).height(30)
            .backgroundColor(Theme.GREY_LIGHT).fontColor(Theme.INK)
            .enabled(!this.loading)
            .onClick(() => { this.reload(); })
        }
      }
      .width('100%').padding({ left: 16, right: 16, top: 10, bottom: 10 })

      Divider().color(Theme.LINE)

      if (this.tab === 0) {
        Row({ space: 10 }) {
          Column() {
            Text(String(this.tanks.length)).fontSize(22).fontWeight(FontWeight.Bold).fontColor(Theme.INK)
            Text('在库罐数').fontSize(9).fontColor(Theme.GREY).margin({ top: 2 })
          }.alignItems(HorizontalAlign.Start).padding(12).layoutWeight(1)
          .backgroundColor(Theme.WHITE).borderRadius(Theme.CARD_RADIUS).border({ width: 1, color: Theme.LINE })

          Column() {
            Text(String(this.alarms.filter((a: AlarmItem) => !a.handled).length))
              .fontSize(22).fontWeight(FontWeight.Bold).fontColor(Theme.DANGER)
            Text('未处理告警').fontSize(9).fontColor(Theme.GREY).margin({ top: 2 })
          }.alignItems(HorizontalAlign.Start).padding(12).layoutWeight(1)
          .backgroundColor(Theme.WHITE).borderRadius(Theme.CARD_RADIUS).border({ width: 1, color: Theme.LINE })

          Column() {
            Text(String(this.tanks.filter((t: TankInfo) => t.risk >= 0.6).length))
              .fontSize(22).fontWeight(FontWeight.Bold).fontColor(Theme.GOLD_DARK)
            Text('高风险罐').fontSize(9).fontColor(Theme.GREY).margin({ top: 2 })
          }.alignItems(HorizontalAlign.Start).padding(12).layoutWeight(1)
          .backgroundColor(Theme.WHITE).borderRadius(Theme.CARD_RADIUS).border({ width: 1, color: Theme.LINE })
        }
        .width('100%').padding({ left: 16, right: 16, top: 12 })
        this.tankList()
      } else if (this.tab === 1) {
        this.alarmList()
      } else {
        this.aboutPage()
      }

      this.bottomBar()
    }
    .width('100%').height('100%').backgroundColor(Theme.BG)
  }

  @Builder
  tankList() {
    Column() {

      Row() {
        Text('按风险从高到低').fontSize(10).fontColor(Theme.GREY)
        Blank()
        Text(this.onlyRisk ? '只看高风险 ✓' : '只看高风险')
          .fontSize(10).fontColor(this.onlyRisk ? Theme.INK : Theme.GREY)
          .padding({ left: 10, right: 10, top: 5, bottom: 5 })
          .borderRadius(12)
          .backgroundColor(this.onlyRisk ? Theme.GREY_LIGHT : Theme.WHITE)
          .border({ width: 1, color: Theme.LINE })
          .onClick(() => { this.onlyRisk = !this.onlyRisk; })
      }.width('100%').margin({ bottom: 8 })

      if (this.loading && this.tanks.length === 0) {
        Column() {
          LoadingProgress().width(28).height(28).color(Theme.GREY)
          Text('正在加载').fontSize(11).fontColor(Theme.GREY).margin({ top: 8 })
        }.width('100%').height(160).justifyContent(FlexAlign.Center)
      } else {
        Refresh({ refreshing: $$this.refreshing }) {
          List({ space: 10 }) {
            ForEach(this.visibleTanks(), (t: TankInfo) => {
              ListItem() {
                this.tankRow(t)
              }
            }, (t: TankInfo) => t.id)
            ListItem() {
              Text('共 ' + this.visibleTanks().length + ' 个罐').fontSize(10).fontColor(Theme.GREY)
                .width('100%').textAlign(TextAlign.Center).padding({ top: 8, bottom: 16 })
            }
          }
          .layoutWeight(1).scrollBar(BarState.Off)
        }
        .layoutWeight(1)
        .onRefreshing(() => { this.reload(); })
      }
    }
    .layoutWeight(1)
    .padding({ left: 16, right: 16 })
  }

  @Builder
  summaryCard(value: string, label: string, color: string) {
    Column() {
      Text(value).fontSize(22).fontWeight(FontWeight.Bold).fontColor(color)
      Text(label).fontSize(9).fontColor(Theme.GREY).margin({ top: 2 })
    }
    .alignItems(HorizontalAlign.Start)
    .padding(12).layoutWeight(1)
    .backgroundColor(Theme.WHITE).borderRadius(Theme.CARD_RADIUS)
    .border({ width: 1, color: Theme.LINE })
  }

  @Builder
  tankRow(t: TankInfo) {
    Row() {
      Column() {
        Row() {
          Text(t.id).fontSize(14).fontWeight(FontWeight.Bold).fontColor(Theme.INK)
          Text(t.name).fontSize(10).fontColor(Theme.GREY).margin({ left: 6 })
        }
        Text('上层 ' + t.temps[0].toFixed(1) + '℃ · 水分 ' + t.humidity.toFixed(1)
          + '% · 液位 ' + Math.round(t.level) + '%')
          .fontSize(10).fontColor(Theme.GREY).margin({ top: 6 })
      }.alignItems(HorizontalAlign.Start).layoutWeight(1)

      Column() {
        Text(t.risk.toFixed(2)).fontSize(13).fontWeight(FontWeight.Medium)
          .fontColor(this.riskColor(t.risk))
        Text(ProcessBrain.levelOf(t.risk)).fontSize(9).fontColor(Theme.GREY).margin({ top: 2 })
      }.alignItems(HorizontalAlign.End)
    }
    .width('100%').padding(14)
    .backgroundColor(Theme.WHITE)
    .borderRadius(Theme.CARD_RADIUS)
    .border({ width: 1, color: Theme.LINE })
    .onClick(() => this.openDetail(t.id))
  }

  @Builder
  alarmList() {
    Column() {
      List({ space: 10 }) {
        ForEach(this.alarms, (a: AlarmItem) => {
          ListItem() {
            Column() {
              Row() {
                Text(a.level + '级').fontSize(9)
                  .fontColor(a.level === '高' ? Theme.DANGER : Theme.GOLD_DARK)
                  .backgroundColor(a.level === '高' ? Theme.DANGER_LIGHT : Theme.GOLD_LIGHT)
                  .padding({ left: 8, right: 8, top: 2, bottom: 2 }).borderRadius(8)
                Text(a.tankId).fontSize(10).fontColor(Theme.GREY).margin({ left: 8 })
                Blank()
                Text(a.handled ? '已处理' : '未处理').fontSize(9)
                  .fontColor(a.handled ? Theme.GREY : Theme.DANGER)
              }.width('100%')
              Text(a.title).fontSize(12).fontColor(Theme.INK).margin({ top: 8 })
              Row() {
                Text(a.time).fontSize(9).fontColor(Theme.GREY)
                Blank()
                if (!a.handled) {
                  Button('标记已处理').fontSize(10).height(26)
                    .backgroundColor(Theme.GREY_LIGHT).fontColor(Theme.INK)
                    .onClick(() => { this.handleAlarm(a); })
                }
              }.width('100%').margin({ top: 8 })
            }
            .alignItems(HorizontalAlign.Start)
            .padding(14).width('100%').backgroundColor(Theme.WHITE)
            .borderRadius(Theme.CARD_RADIUS).border({ width: 1, color: Theme.LINE })
          }
        }, (a: AlarmItem) => String(a.id) + (a.handled ? '_done' : '_open'))
      }
      .layoutWeight(1).scrollBar(BarState.Off)
    }
    .layoutWeight(1)
    .padding({ left: 16, right: 16, top: 12 })
  }

  @Builder
  aboutPage() {
    Column() {
      Column() {
        Text('服务端连接').fontSize(13).fontWeight(FontWeight.Medium).fontColor(Theme.INK)
        Text('罐区数据、智能问答与工单均由服务端提供，连接失败时自动回落本地数据。')
          .fontSize(10).fontColor(Theme.GREY).margin({ top: 6 }).lineHeight(16)
        TextInput({ placeholder: 'http://10.0.2.2:8000', text: this.baseInput })
          .height(40).fontSize(11).margin({ top: 10 })
          .backgroundColor(Theme.GREY_LIGHT).borderRadius(10)
          .onChange((v: string) => { this.baseInput = v; })
        Row({ space: 10 }) {
          Button('保存地址').fontSize(11).height(32).layoutWeight(1)
            .backgroundColor(Theme.INK).fontColor(Theme.WHITE)
            .onClick(() => {
              const ctx: common.UIAbilityContext = getContext(this) as common.UIAbilityContext;
              ApiClient.setBase(this.baseInput, ctx).then(() => {
                promptAction.showToast({ message: '已保存并切换', duration: 1800 });
                this.reload();
              });
            })
          Button('测试连接').fontSize(11).height(32).width(96)
            .backgroundColor(Theme.GREY_LIGHT).fontColor(Theme.INK)
            .onClick(async () => {
              try {
                await ApiClient.health();
                promptAction.showToast({ message: '服务端在线', duration: 1500 });
                this.reload();
              } catch (e) {
                promptAction.showToast({ message: '连不上服务端', duration: 2000 });
              }
            })
        }.width('100%').margin({ top: 10 })
        Text('当前数据源：' + this.source).fontSize(10).fontColor(Theme.GREY).margin({ top: 8 })
      }
      .alignItems(HorizontalAlign.Start)
      .padding(16).width('100%').backgroundColor(Theme.WHITE)
      .borderRadius(Theme.CARD_RADIUS).border({ width: 1, color: Theme.LINE }).margin({ top: 12 })

      Column() {
        Row() {
          Column() {
            Text('工单记录').fontSize(13).fontWeight(FontWeight.Medium).fontColor(Theme.INK)
            Text('查看已经生成的处置单').fontSize(10).fontColor(Theme.GREY).margin({ top: 4 })
          }.alignItems(HorizontalAlign.Start)
          Blank()
          Button('查看').fontSize(11).height(30)
            .backgroundColor(Theme.GREY_LIGHT).fontColor(Theme.INK)
            .onClick(() => { router.pushUrl({ url: 'pages/WorkOrder' }); })
        }.width('100%')
      }
      .alignItems(HorizontalAlign.Start)
      .padding(16).width('100%').backgroundColor(Theme.WHITE)
      .borderRadius(Theme.CARD_RADIUS).border({ width: 1, color: Theme.LINE }).margin({ top: 12 })

      Column() {
        Text('说明').fontSize(13).fontWeight(FontWeight.Medium).fontColor(Theme.INK)
        Text('· 风险分 = 温度越界 ×0.35 + 水分超标 ×0.2 + 上下温差 ×0.1，截断到 0~1')
          .fontSize(10).fontColor(Theme.GREY).margin({ top: 8 }).lineHeight(17)
        Text('· 工艺窗口：发酵 8~12℃，储粮安全水分 ≤14.5%')
          .fontSize(10).fontColor(Theme.GREY).margin({ top: 4 }).lineHeight(17)
        Text('· 现场设备数据由模拟网关生成，未接入真实传感器')
          .fontSize(10).fontColor(Theme.GREY).margin({ top: 4 }).lineHeight(17)
      }
      .alignItems(HorizontalAlign.Start)
      .padding(16).width('100%').backgroundColor(Theme.WHITE)
      .borderRadius(Theme.CARD_RADIUS).border({ width: 1, color: Theme.LINE }).margin({ top: 12, bottom: 16 })
    }
    .layoutWeight(1)
    .padding({ left: 16, right: 16, top: 12 })
  }

  @Builder
  bottomBar() {
    Row() {
      this.tabItem('罐区', 0)
      this.tabItem('告警', 1)
      this.tabItem('关于', 2)
    }
    .width('100%').height(56)
    .backgroundColor(Theme.WHITE)
    .border({ width: { top: 1 }, color: Theme.LINE })
  }

  @Builder
  tabItem(name: string, idx: number) {
    Column() {
      Text(name).fontSize(12)
        .fontColor(this.tab === idx ? Theme.INK : Theme.GREY)
        .fontWeight(this.tab === idx ? FontWeight.Bold : FontWeight.Normal)
      Circle().width(4).height(4)
        .fill(this.tab === idx ? Theme.INK : Color.Transparent)
        .margin({ top: 4 })
    }
    .layoutWeight(1)
    .justifyContent(FlexAlign.Center)
    .onClick(() => { this.tab = idx; })
  }
}
