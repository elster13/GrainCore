import { http } from '@kit.NetworkKit';
import { Suggestion, TankInfo } from '../model/TankModels';
import { ProcessBrain } from './ProcessBrain';

interface ChatMsg {
  role: string;
  content: string;
}

interface ChatReq {
  model: string;
  messages: ChatMsg[];
  temperature: number;
  max_tokens: number;
}

interface ChatChoice {
  message: ChatMsg;
}

interface ChatResp {
  choices: ChatChoice[];
}

const ENDPOINT: string = 'https://api.deepseek.com/chat/completions';

/**
 * 大模型调用（可选）。
 * 没有填 key 或者没网的时候，这里会直接返回规则引擎的结果，不会让界面卡住。
 */
export class AiService {
  private static key: string = '';

  static setKey(k: string): void {
    AiService.key = k.trim();
  }

  static hasKey(): boolean {
    return AiService.key.length > 0;
  }

  static buildPrompt(t: TankInfo): string {
    return `你在帮一个粮油酿造厂的罐区值守。下面是 ${t.id}（${t.name}）的实时数据：
- 上层温度 ${t.temps[0]}℃，中层 ${t.temps[1]}℃，下层 ${t.temps[2]}℃
- 物料水分 ${t.humidity}%
- 气相 CO2 ${t.co2}%
- 液位 ${t.level}%
工艺要求：发酵温度 8~12℃，储粮安全水分不超过 14.5%。
请用三句话回答：第一句判断现在是否正常，第二句给出具体处置动作，第三句说预计多久见效。不要用列表，不要超过 120 字。`;
  }

  /** 调大模型；失败就退回规则引擎，保证界面一定有结果 */
  static async analyze(t: TankInfo): Promise<Suggestion> {
    const fallback: Suggestion = ProcessBrain.suggest(t);
    if (!AiService.hasKey()) {
      return fallback;
    }

    const body: ChatReq = {
      model: 'deepseek-chat',
      messages: [
        { role: 'system', content: '你是一个严谨的工业罐区工艺助手，说话简短，只给结论和动作。' },
        { role: 'user', content: AiService.buildPrompt(t) }
      ],
      temperature: 0.3,
      max_tokens: 300
    };

    const req: http.HttpRequest = http.createHttp();
    try {
      const resp: http.HttpResponse = await req.request(ENDPOINT, {
        method: http.RequestMethod.POST,
        header: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer ' + AiService.key
        },
        extraData: JSON.stringify(body),
        connectTimeout: 10000,
        readTimeout: 30000,
        expectDataType: http.HttpDataType.STRING
      });

      if (resp.responseCode !== 200) {
        return fallback;
      }
      const raw: string = resp.result as string;
      const data: ChatResp = JSON.parse(raw) as ChatResp;
      if (data.choices.length === 0) {
        return fallback;
      }
      const text: string = data.choices[0].message.content;

      return {
        tankId: t.id,
        riskLevel: fallback.riskLevel,
        conclusion: text,
        actions: '（以上为大模型给出的建议，执行前请人工确认）',
        expected: '',
        evidence: ['数据来自本地测点', '规则引擎判定：' + fallback.riskLevel],
        source: '大模型'
      };
    } catch (e) {
      return fallback;
    } finally {
      req.destroy();
    }
  }
}
