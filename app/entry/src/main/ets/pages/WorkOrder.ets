import { router, promptAction } from '@kit.ArkUI';
import { Theme } from '../common/Theme';
import { WorkOrderItem } from '../model/ApiModels';
import { ApiClient } from '../service/ApiClient';

@Entry
@Component
struct WorkOrder {
  @State items: WorkOrderItem[] = [];
  @State loading: boolean = false;
  @State error: string = '';
  @State expandedId: number = -1;

  private sourceLabel(source: string): string {
    if (source === '模型') {
      return '模型建议';
    }
    if (source === 'App') {
      return '人工确认';
    }
    return '规则建议';
  }

  aboutToAppear(): void {
    this.load();
  }

  private async load(): Promise<void> {
    this.loading = true;
    this.error = '';
    try {
      const list: WorkOrderItem[] = await ApiClient.listWorkOrders();
      this.items = list;
    } catch (e) {
      this.error = '连不上服务端（' + ApiClient.getBase() + '）';
      this.items = [];
    } finally {
      this.loading = false;
    }
  }

  private async markDone(id: number): Promise<void> {
    try {
      await ApiClient.updateWorkOrderStatus(id, '处理完成');
      promptAction.showToast({ message: '已标记完成', duration: 1500 });
      this.load();
    } catch (e) {
      promptAction.showToast({ message: '操作失败，检查服务端连接', duration: 2000 });
    }
  }

  private statusColor(status: string): string {
    if (status === '已完成' || status === '处理完成') {
      return Theme.GREY;
    }
    if (status === '处理中') {
      return Theme.GOLD_DARK;
    }
    return Theme.DANGER;
  }

  build() {
    Column() {
      Row() {
        Text('‹').fontSize(24).fontColor(Theme.INK).width(28)
          .onClick(() => router.back())
        Column() {
          Text('工单记录').fontSize(17).fontWeight(FontWeight.Bold).fontColor(Theme.INK)
          Text(this.loading ? '加载中…' : ('共 ' + this.items.length + ' 条')).fontSize(9)
            .fontColor(Theme.GREY).margin({ top: 2 })
        }.alignItems(HorizontalAlign.Start)
        Blank()
        Button('刷新').fontSize(11).height(30)
          .backgroundColor(Theme.GREEN_LIGHT).fontColor(Theme.GREEN_DARK)
          .onClick(() => { this.load(); })
      }
      .width('100%').padding({ left: 16, right: 16, top: 10, bottom: 10 })

      Divider().color(Theme.LINE)

      if (this.error.length > 0) {
        Column() {
          Text(this.error).fontSize(11).fontColor(Theme.DANGER).margin({ top: 40 })
          Text('先在「关于」里确认服务器地址，再刷新').fontSize(10).fontColor(Theme.GREY)
            .margin({ top: 8 })
        }.width('100%').alignItems(HorizontalAlign.Center)
      } else if (this.items.length === 0) {
        Text('还没有工单').fontSize(11).fontColor(Theme.GREY).margin({ top: 40 })
      } else {
        List({ space: 10 }) {
          ForEach(this.items, (w: WorkOrderItem) => {
            ListItem() {
              Column() {
                Row() {
                  Text('#' + w.id).fontSize(10).fontColor(Theme.GREY)
                  Text(w.tankId).fontSize(10).fontColor(Theme.GREY).margin({ left: 8 })
                  Blank()
                  Text(w.status).fontSize(10).fontColor(this.statusColor(w.status))
                }.width('100%')
                Text(w.title).fontSize(12).fontColor(Theme.INK)
                  .width('100%').margin({ top: 6 })

                // 展开后显示完整的处置建议，也就是建单时保存的内容
                if (this.expandedId === w.id) {
                  Text(w.detail.length > 0 ? w.detail : '（这条工单没有保存建议内容）')
                    .fontSize(10).fontColor(Theme.GREY).lineHeight(17)
                    .width('100%').margin({ top: 8 })
                    .padding(10).backgroundColor(Theme.GREY_LIGHT).borderRadius(8)
                }

                Row() {
                  Text(w.time).fontSize(9).fontColor(Theme.GREY)
                  Blank()
                  Text(this.sourceLabel(w.source)).fontSize(9).fontColor(Theme.GREEN)
                  if (w.status !== '处理完成') {
                    Text('标记完成').fontSize(9).fontColor(Theme.INK).margin({ left: 12 })
                      .onClick(() => { this.markDone(w.id); })
                  }
                  Text(this.expandedId === w.id ? '收起' : '查看建议')
                    .fontSize(9).fontColor(Theme.INK).margin({ left: 12 })
                }.width('100%').margin({ top: 8 })
              }
              .alignItems(HorizontalAlign.Start)
              .padding(14).width('100%').backgroundColor(Theme.WHITE)
              .borderRadius(12).border({ width: { left: 3 }, color: this.statusColor(w.status) })
              .onClick(() => {
                this.expandedId = this.expandedId === w.id ? -1 : w.id;
              })
            }
          }, (w: WorkOrderItem) => String(w.id))
        }
        .layoutWeight(1).width('100%').padding({ left: 16, right: 16, top: 12 })
        .scrollBar(BarState.Off)
      }
    }
    .width('100%').height('100%').backgroundColor(Theme.BG)
  }
}
