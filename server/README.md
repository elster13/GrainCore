# GrainCore 服务端

FastAPI + SQLAlchemy，默认 SQLite。给 App 提供数据、接收网关写入、代理大模型调用。

## 从零搭起来（别人拿到源码后照着做）

**第 0 步：环境**

需要 Python 3.10 或以上（开发时用的是 3.10.6）。Windows / macOS / Linux 都可以。

```powershell
python --version
```

**第 1 步：装依赖**

```powershell
cd server
python -m venv .venv
.\.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

装不动就把源换掉：`pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/`

⚠️ **`.venv` 目录不能跟着代码一起拷。** 虚拟环境里记录的是创建它的那台机器上的 Python 路径，换一台机器或换一个 Python 版本就会出各种奇怪的导入错误（典型的是 `pydantic_core` 相关）。拿到别人的代码时，一定要删掉旧的 `.venv`，用自己机器的 Python 重新建一个。

**第 2 步：配置（只有一项）**

```powershell
copy .env.example .env            # macOS/Linux: cp .env.example .env
```

打开 `.env`，把 `DS_KEY` 换成自己的大模型 Key。**这是唯一需要填的东西**，其余保持默认。

⚠️ 保存时用 UTF-8 **不带 BOM**（Windows 记事本另存为时选 UTF-8，不要选“带 BOM”）。带 BOM 会导致 Key 读出来是空，服务能启动但模型用不了，表现为一直走规则兜底。

没 Key 也能跑，只是 `/agent/chat` 直接返回规则结果，`source` 字段是“规则”。

**第 3 步：启动**

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

也可以双击脚本，三种方式效果不同：

| 脚本 | 表现 | 关掉窗口会怎样 |
|---|---|---|
| `start.bat` | 弹一个命令行窗口，显示日志 | 服务停止 |
| `start-hidden.bat` | 不弹窗口，后台运行 | 不受影响 |
| `stop.bat` | 停掉后台运行的服务 | — |

演示时想看着日志就用 `start.bat`；想让它一直在就 `start-hidden.bat`。

**第 4 步：确认**

浏览器打开 <http://127.0.0.1:8000/docs>，能看到接口列表；或者：

```powershell
curl http://127.0.0.1:8000/api/health
# {"ok":true,"time":"...","model":"已配置"}
```

`model` 显示“已配置”说明 Key 生效了。

**第 5 步（可选）：让数据动起来**

另开一个终端：

```powershell
python mock_gateway.py
```

每 30 秒给 6 个罐写一条读数，模拟现场传感器。不跑也能用，只是数据是静态的。

### 建库说明

第一次启动会自动建表并灌初始数据：12 个罐、每个罐 49 条历史读数、4 条历史工单、若干告警。不需要手动执行 SQL，也不需要单独装数据库。

数据库文件是 `server/graincore.db`，想重置就直接删掉，下次启动会重建。

### 让别人（或真机）访问

服务要监听 `0.0.0.0`（上面命令已经是），然后：

1. 查本机局域网 IP：`ipconfig`，找形如 `192.168.x.x` 的地址
2. 放行防火墙 8000 端口（Windows 首次运行会弹窗，点“允许”）
3. App 的「关于」页把服务器地址改成 `http://192.168.x.x:8000`

模拟器不用改，用默认的 `http://10.0.2.2:8000` 即可（它指向宿主机）。

## 常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 启动报端口占用 | 8000 被别的程序占了 | 换端口，或 `netstat -ano \| findstr 8000` 找到进程结束掉 |
| `model` 显示“未配置” | `.env` 没读到 | 检查文件名是不是 `.env`（不是 `.env.txt`）、编码是否带 BOM |
| 别的设备连不上 | 监听地址或防火墙 | 确认启动参数有 `--host 0.0.0.0`，并放行端口 |
| 数据不对 | 之前测试留下的库 | 删掉 `graincore.db` 重启 |
| `ImportError: cannot import name 'ArgsKwargs' from 'pydantic_core._pydantic_core'` | 用了别人的 `.venv`，包是为另一个 Python 版本编译的 | 删掉 `.venv`，用本机 Python 重新 `python -m venv .venv` 再装依赖 |

## 起来（速查）

```powershell
cd server
.\.venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

或者双击 `start.bat`。

浏览器打开 http://127.0.0.1:8000/docs 能看到所有接口。

## 配模型

复制 `.env.example` 为 `.env`，填上 Key：

```
DS_KEY=sk-xxxx
```

没填也能跑，只是 `/agent/chat` 会直接返回本地规则的结果（带 `"source": "规则"`）。

## 模拟网关

```powershell
.\.venv\Scripts\activate
python mock_gateway.py
```

每 30 秒给 6 个罐写一条读数，温度做随机游走。演示时让它在后台跑，App 里刷新就能看到数字在动。

## 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康检查，顺便看模型配没配 |
| GET | `/api/tanks` | 罐列表（含最新读数与风险） |
| GET | `/api/tanks/{id}` | 罐详情（24 小时趋势 + 规则建议） |
| POST | `/api/readings` | 网关写读数 |
| GET | `/api/alarms` | 告警列表 |
| POST | `/api/alarms/{id}/handle` | 标记已处理 |
| GET/POST | `/api/work_orders` | 工单查询 / 创建 |
| POST | `/api/outcomes` | 记录处置效果 |
| POST | `/agent/chat` | Agent 对话（模型调工具） |

## 数据库

默认 `server/graincore.db`，首次启动自动建表并灌 12 个罐、24 小时读数、4 条历史工单。

要换 MySQL：改 `.env` 里的

```
DATABASE_URL=mysql+pymysql://user:pass@127.0.0.1:3306/graincore?charset=utf8mb4
```

再 `pip install pymysql`。表结构会自动建。

## 目录

```
server/
├─ app/
│  ├─ main.py     接口
│  ├─ db.py       连接（SQLite/MySQL 切换点）
│  ├─ models.py   表：tanks / readings / work_orders / outcomes / alarms
│  ├─ seed.py     初始数据
│  ├─ rules.py    规则引擎（与 App 端算法一致）
│  ├─ tools.py    Agent 的 5 个工具
│  └─ agent.py    模型调用与工具循环（最多 3 轮，失败降级）
├─ mock_gateway.py 假网关
├─ requirements.txt
├─ .env.example
└─ start.bat
```

## 安全

大模型 Key 只放在服务器的 `.env` 里，App 里没有任何密钥。
App 调 `/agent/chat`，服务端带着 Key 去调模型，这样即使 App 被人解包也拿不到。
