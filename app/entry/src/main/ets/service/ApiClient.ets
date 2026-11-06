import { http } from '@kit.NetworkKit';
import { preferences } from '@kit.ArkData';
import { common } from '@kit.AbilityKit';
import {
  AgentReply, AlarmItem, AlarmResp, ApiTankDetail, HandleResp, HealthResp, TankListResp,
  WorkOrderItem, WorkOrderResp
} from '../model/ApiModels';

/**
 * 服务端接口封装。
 * 所有方法失败时直接抛异常，由调用方决定是提示还是回落到本地数据。
 * 服务器地址保存在首选项里，重启应用后仍然有效。
 */
export class ApiClient {
  /** 默认地址：模拟器访问宿主机的特殊地址 */
  private static base: string = 'http://10.0.2.2:8000';
  private static store: preferences.Preferences | null = null;
  private static readonly PREF_NAME: string = 'graincore';
  private static readonly KEY_BASE: string = 'server_base';

  /** 应用启动时调用一次，读出上次保存的地址 */
  static async init(ctx: common.UIAbilityContext): Promise<void> {
    try {
      ApiClient.store = await preferences.getPreferences(ctx, ApiClient.PREF_NAME);
      const saved: preferences.ValueType = await ApiClient.store.get(ApiClient.KEY_BASE, ApiClient.base);
      const url: string = saved as string;
      if (url.length > 0) {
        ApiClient.base = url;
      }
    } catch (e) {
      ApiClient.store = null;
    }
  }

  static async setBase(url: string, ctx: common.UIAbilityContext): Promise<void> {
    ApiClient.base = url.trim().replace(/\/+$/, '');
    try {
      if (ApiClient.store === null) {
        ApiClient.store = await preferences.getPreferences(ctx, ApiClient.PREF_NAME);
      }
      await ApiClient.store.put(ApiClient.KEY_BASE, ApiClient.base);
      await ApiClient.store.flush();
    } catch (e) {
      // 保存失败不影响本次运行，内存里的地址仍然有效
    }
  }

  static getBase(): string {
    return ApiClient.base;
  }

  private static async request(path: string, method: http.RequestMethod, body: string): Promise<string> {
    const client: http.HttpRequest = http.createHttp();
    try {
      const options: http.HttpRequestOptions = {
        method: method,
        header: { 'Content-Type': 'application/json' },
        connectTimeout: 5000,
        readTimeout: 30000,
        expectDataType: http.HttpDataType.STRING
      };
      if (body.length > 0) {
        options.extraData = body;
      }
      const resp: http.HttpResponse = await client.request(ApiClient.base + path, options);
      if (resp.responseCode !== 200) {
        throw new Error('HTTP ' + resp.responseCode);
      }
      return resp.result as string;
    } finally {
      client.destroy();
    }
  }

  static async health(): Promise<HealthResp> {
    const text: string = await ApiClient.request('/api/health', http.RequestMethod.GET, '');
    return JSON.parse(text) as HealthResp;
  }

  static async listTanks(): Promise<TankListResp> {
    const text: string = await ApiClient.request('/api/tanks', http.RequestMethod.GET, '');
    return JSON.parse(text) as TankListResp;
  }

  static async tankDetail(tankId: string): Promise<ApiTankDetail> {
    const text: string = await ApiClient.request('/api/tanks/' + tankId, http.RequestMethod.GET, '');
    return JSON.parse(text) as ApiTankDetail;
  }

  static async chat(text: string, tankId: string): Promise<AgentReply> {
    const payload: string = JSON.stringify({ text: text, tankId: tankId });
    const raw: string = await ApiClient.request('/agent/chat', http.RequestMethod.POST, payload);
    return JSON.parse(raw) as AgentReply;
  }

  static async listAlarms(): Promise<AlarmItem[]> {
    const text: string = await ApiClient.request('/api/alarms', http.RequestMethod.GET, '');
    const resp: AlarmResp = JSON.parse(text) as AlarmResp;
    return resp.items;
  }

  static async handleAlarm(id: number): Promise<number> {
    const text: string = await ApiClient.request(
      '/api/alarms/' + id + '/handle', http.RequestMethod.POST, '{}');
    const resp: HandleResp = JSON.parse(text) as HandleResp;
    return resp.closed_orders;
  }

  static async listWorkOrders(): Promise<WorkOrderItem[]> {
    const text: string = await ApiClient.request('/api/work_orders', http.RequestMethod.GET, '');
    const resp: WorkOrderResp = JSON.parse(text) as WorkOrderResp;
    return resp.items;
  }

  static async createWorkOrder(tankId: string, title: string, detail: string): Promise<void> {
    const payload: string = JSON.stringify({
      tank_id: tankId, title: title, detail: detail, source: 'App'
    });
    await ApiClient.request('/api/work_orders', http.RequestMethod.POST, payload);
  }

  /** 单独修改工单状态，返回是否成功 */
  static async updateWorkOrderStatus(orderId: number, status: string): Promise<void> {
    const payload: string = JSON.stringify({ status: status });
    await ApiClient.request(
      '/api/work_orders/' + orderId + '/status', http.RequestMethod.POST, payload);
  }
}
