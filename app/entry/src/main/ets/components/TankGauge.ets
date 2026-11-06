import { Theme } from '../common/Theme';

/**
 * 罐体剖面：把抽象遥测映射成有物理位置的色带。
 * 上层热、中层温、下层凉，一眼能读出「哪一层出了问题」——这是针对"测温盲区"的设计。
 */
@Component
export struct TankGauge {
  @Prop temps: number[] = [12, 12, 10];
  @Prop level: number = 70;
  @Prop humidity: number = 13.9;

  private colorOf(t: number): string {
    if (t > 13.4) {
      return '#F7E3E0';
    }
    if (t > 12.4) {
      return '#F5EAD6';
    }
    return '#F0F0F0';
  }

  private dotOf(t: number): string {
    if (t > 13.4) {
      return Theme.DANGER;
    }
    if (t > 12.4) {
      return Theme.GOLD;
    }
    return Theme.GREEN;
  }

  @Builder
  band(title: string, temp: number, height: number) {
    Row() {
      Column() {
        Text(title).fontSize(10).fontColor(Theme.GREY)
        Text(temp.toFixed(1) + '℃').fontSize(13).fontWeight(FontWeight.Medium)
          .fontColor(this.dotOf(temp))
      }.alignItems(HorizontalAlign.Start).width(56)

      Row() {
        Text(title + ' ' + temp.toFixed(1) + '℃')
          .fontSize(10).fontColor('#4A4A4A')
          .margin({ left: 10 })
      }
      .layoutWeight(1).height(height)
      .backgroundColor(this.colorOf(temp))
      .borderRadius(6)
      .alignItems(VerticalAlign.Center)

      Circle().width(7).height(7).fill(this.dotOf(temp)).margin({ left: 8 })
    }
    .width('100%')
    .margin({ bottom: 6 })
  }

  build() {
    Column() {
      Row() {
        Text('罐内分层').fontSize(12).fontWeight(FontWeight.Medium).fontColor(Theme.INK)
        Blank()
        Text('液位 ' + this.level + '%　水分 ' + this.humidity.toFixed(1) + '%')
          .fontSize(10).fontColor(Theme.GREY)
      }.width('100%').margin({ bottom: 10 })

      this.band('上层', this.temps[0], 56)
      this.band('中层', this.temps[1], 62)
      this.band('下层', this.temps[2], 50)
    }
    .width('100%')
    .padding(14)
    .backgroundColor(Theme.WHITE)
    .borderRadius(Theme.CARD_RADIUS)
  }
}
