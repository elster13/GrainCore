/**
 * 设计令牌。
 * 说明：常量名沿用早期版本（GREEN / GOLD），值已改为中性色；
 * 只有表达风险等级时才使用彩色。改版时刻意不重命名，避免大面积改动引入错误。
 */
export class Theme {
  /** 主色 / 强调色：近黑，用于主按钮与标题 */
  static readonly GREEN: string = '#1A1A1A';
  static readonly GREEN_DARK: string = '#111111';
  /** 浅底：卡片内的次级块 */
  static readonly GREEN_LIGHT: string = '#F2F2F2';

  /** 警示色（中风险） */
  static readonly GOLD: string = '#B7791F';
  static readonly GOLD_DARK: string = '#8A5A14';
  static readonly GOLD_LIGHT: string = '#FBF3E4';

  /** 告警色（高风险） */
  static readonly DANGER: string = '#C0392B';
  static readonly DANGER_LIGHT: string = '#FAEDEB';

  static readonly INK: string = '#1A1A1A';
  static readonly GREY: string = '#6B6B6B';
  static readonly GREY_LIGHT: string = '#F2F2F2';
  static readonly LINE: string = '#E8E8E8';
  static readonly BG: string = '#F7F7F7';
  static readonly WHITE: string = '#FFFFFF';

  static readonly PAGE_PADDING: number = 16;
  static readonly CARD_RADIUS: number = 12;
  static readonly GAP: number = 12;
}
