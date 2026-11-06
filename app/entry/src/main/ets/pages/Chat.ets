import { router, promptAction } from '@kit.ArkUI';
import { Theme } from '../common/Theme';
import { AgentReply, AgentStep } from '../model/ApiModels';
import { ApiClient } from '../service/ApiClient';
import { ProcessBrain } from '../service/ProcessBrain';
import { MockRepo } from '../service/MockRepo';
import { Suggestion, TankInfo } from '../model/TankModels';

interface ChatParams {
  tankId: string;
}

interface Msg {
  id: string;
  role: string; // user / agent / error
  text: string;
  steps: AgentStep[];
  source: string;
  canOrder: boolean;
}

@Entry
@Component
struct Chat {
  @State messages: Msg[] = [];
  @State input: string = '';
  @State sending: boolean = false;
  @State tankId: string = 'T-003';
  @State endpoint: string = '';

  private seq: number = 0;

  aboutToAppear(): void {
    const p: ChatParams = router.getParams() as ChatParams;
    if (p !== undefined && p.tankId !== undefined) {
      this.tankId = p.tankId;
    }
    this.endpoint = ApiClient.getBase();
    this.pushAgent(
      '我是罐区值守助手。可以问我 ' + this.tankId + ' 现在的情况，或者直接说「三号罐要不要处理」。',
      '开场', false
    );
  }

  private nextId(): string {
    this.seq += 1;
    return 'm' + this.seq;
  }

  private pushUser(text: string): void {
    this.messages = this.messages.concat([{
      id: this.nextId(), role: 'user', text: text, steps: [], source: '', canOrder: false
    }]);
  }

  private pushAgent(text: string, source: string, canOrder: boolean): void {
    this.messages = this.messages.concat([{
      id: this.nextId(), role: 'agent', text: text, steps: [], source: source, canOrder: canOrder
    }]);
  }

  private pushAgentWithSteps(text: string, steps: AgentStep[], source: string, canOrder: boolean): void {
    this.messages = this.messages.concat([{
      id: this.nextId(), role: 'agent', text: text, steps: steps, source: source, canOrder: canOrder
    }]);
  }

  private pushError(text: string): void {
    this.messages = this.messages.concat([{
      id: this.nextId(), role: 'error', text: text, steps: [], source: '', canOrder: false
    }]);
  }

  private async send(): Promise<void> {
    const q: string = this.input.trim();
    if (q.length === 0 || this.sending) {
      return;
    }
    this.input = '';
    this.pushUser(q);
    this.sending = true;

    try {
      const reply: AgentReply = await ApiClient.chat(q, this.tankId);
      const src: string = reply.source === '模型' ? '大模型' : '本地规则';
      let text: string = reply.answer;
      if (reply.note.length > 0) {
        text = text + '\n（' + reply.note + '）';
      }
      this.pushAgentWithSteps(text, reply.steps, src, reply.source === '模型');
    } catch (e) {
      // 连不上服务端时，用本地规则给一个结果，界面不至于空着
      const tank: TankInfo = MockRepo.byId(this.tankId);
      const s: Suggestion = ProcessBrain.suggest(tank);
      this.pushError('连不上服务端（' + ApiClient.getBase() + '），以下为本地规则结果：');
      this.pushAgent(s.conclusion + '。' + s.actions, '本地规则', false);
    } finally {
      this.sending = false;
    }
  }

  private async makeOrder(text: string): Promise<void> {
    try {
      // 标题带一句摘要，方便在工单列表里一眼看出是什么事
      const summary: string = text.replace(/\n/g, ' ').trim().substring(0, 22);
      await ApiClient.createWorkOrder(this.tankId, this.tankId + ' ' + summary, text);
      promptAction.showToast({ message: '工单已生成，可在工单页查看建议', duration: 1800 });
    } catch (e) {
      promptAction.showToast({ message: '生成失败，检查服务端连接', duration: 2000 });
    }
  }

  build() {
    Column() {
      Row() {
        Text('‹').fontSize(24).fontColor(Theme.INK).width(28)
          .onClick(() => router.back())
        Column() {
          Text('Agent 对话').fontSize(17).fontWeight(FontWeight.Bold).fontColor(Theme.INK)
          Text('关注 ' + this.tankId + ' · ' + this.endpoint).fontSize(9).fontColor(Theme.GREY)
            .margin({ top: 2 })
        }.alignItems(HorizontalAlign.Start)
        Blank()
        Text(this.sending ? '思考中' : '在线').fontSize(10)
          .fontColor(this.sending ? Theme.GOLD_DARK : Theme.GREEN)
      }
      .width('100%').padding({ left: 16, right: 16, top: 10, bottom: 10 })

      Divider().color(Theme.LINE)

      List({ space: 12 }) {
        ForEach(this.messages, (m: Msg) => {
          ListItem() {
            if (m.role === 'user') {
              Row() {
                Blank()
                Text(m.text)
                  .fontSize(12).fontColor(Theme.WHITE)
                  .padding({ left: 14, right: 14, top: 10, bottom: 10 })
                  .backgroundColor(Theme.GREEN).borderRadius(14)
                  .constraintSize({ maxWidth: '78%' })
              }.width('100%').padding({ left: 56, right: 16 })
            } else if (m.role === 'error') {
              Text(m.text).fontSize(10).fontColor(Theme.DANGER)
                .width('100%').padding({ left: 16, right: 16 })
            } else {
              // 外层留出左右边距，内层自适应宽度，避免内容超出卡片
              Row() {
                Column() {
                  if (m.steps.length > 0) {
                    Column() {
                      ForEach(m.steps, (s: AgentStep) => {
                        Row() {
                          Circle().width(6).height(6).fill(Theme.GREEN).margin({ right: 8 })
                          Text(s.label).fontSize(10).fontColor(Theme.GREY)
                          Blank()
                          Text('✓').fontSize(10).fontColor(Theme.GREEN)
                        }.width('100%').padding({ top: 4, bottom: 4 })
                      }, (s: AgentStep) => s.tool + s.label)
                    }
                    .padding(10).width('100%')
                    .backgroundColor(Theme.GREY_LIGHT).borderRadius(10)
                    .margin({ bottom: 8 })
                  }
                  Text(m.text).fontSize(12).fontColor(Theme.INK).lineHeight(20)
                    .width('100%').textAlign(TextAlign.Start)
                  Row() {
                    Text(m.source).fontSize(9)
                      .fontColor(m.source === '大模型' ? Theme.INK : Theme.GREY)
                    Blank()
                    if (m.canOrder) {
                      Text('生成工单 ›').fontSize(10).fontColor(Theme.GREEN)
                        .onClick(() => { this.makeOrder(m.text); })
                    }
                  }.width('100%').margin({ top: 8 })
                }
                .alignItems(HorizontalAlign.Start)
                .padding(14)
                .layoutWeight(1)
                .backgroundColor(Theme.WHITE).borderRadius(14)
              }
              .width('100%')
              .padding({ left: 16, right: 16 })
            }
          }
        }, (m: Msg) => m.id)
      }
      .layoutWeight(1).width('100%').padding({ top: 12 }).scrollBar(BarState.Off)

      Scroll() {
        Row({ space: 8 }) {
          ForEach(['这个罐现在怎么样', '最近升温了吗', '要不要处理'], (q: string) => {
            Text(q).fontSize(10).fontColor(Theme.GREY)
              .padding({ left: 12, right: 12, top: 7, bottom: 7 })
              .borderRadius(14).border({ width: 1, color: Theme.LINE })
              .onClick(() => { this.input = q; })
          }, (q: string) => q)
        }.padding({ left: 16, right: 16 })
      }
      .scrollable(ScrollDirection.Horizontal).scrollBar(BarState.Off)
      .width('100%').margin({ bottom: 8 })

      Row({ space: 10 }) {
        TextInput({ placeholder: '问点什么…', text: this.input })
          .layoutWeight(1).height(42).fontSize(12)
          .backgroundColor(Theme.GREY_LIGHT).borderRadius(21)
          .onChange((v: string) => { this.input = v; })
          .onSubmit(() => { this.send(); })
        Button(this.sending ? '…' : '发送')
          .width(64).height(42).fontSize(12)
          .backgroundColor(this.sending ? Theme.GREY : Theme.GREEN)
          .fontColor(Theme.WHITE).borderRadius(21)
          .onClick(() => { this.send(); })
      }
      .width('100%').padding({ left: 16, right: 16, top: 8, bottom: 14 })
    }
    .width('100%').height('100%').backgroundColor(Theme.BG)
  }
}
