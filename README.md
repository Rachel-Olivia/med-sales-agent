# 医疗销售助理

基于 LangChain + Google Gemini 的欧洲医院筛选系统，包含 Python 后端 API 与微信小程序前端。

## 项目结构

```
backend/
  data.py      # 欧洲医院数据
  filter.py    # 医院筛选工具（修复了原代码逻辑）
  agent.py     # LangChain ReAct Agent
  api.py       # FastAPI 接口服务
miniprogram/   # 微信小程序
requirements.txt
```

## 快速开始

### 1. 启动后端

```bash
cd backend
pip install -r ../requirements.txt
cp ../.env.example ../.env   # 填入 GOOGLE_API_KEY
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

### 2. 打开微信小程序

1. 使用 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html) 导入 `miniprogram/` 目录
2. 在「详情 → 本地设置」中勾选 **不校验合法域名**（开发阶段）
3. 默认 API 地址为 `http://127.0.0.1:8000`，可在小程序内「服务器设置」中修改

### 3. 运行模式

| 模式 | 说明 |
|------|------|
| **AI Agent** | 使用 Gemini + LangChain ReAct，理解自然语言并调用筛选工具 |
| **本地筛选** | 关闭 Agent 开关，直接调用 `filter_hospitals`，无需 API Key |

## API 接口

### `GET /health`

健康检查，返回服务状态及是否已配置 API Key。

### `POST /api/chat`

```json
{
  "question": "请帮我找出预算超过100万欧元、年手术量大于5000台的医院",
  "use_agent": true
}
```

响应：

```json
{
  "answer": "符合条件的医院有：...",
  "mode": "agent"
}
```

## 原代码修复说明

原 `filter_hospitals` 存在两个问题：

1. **逻辑错误**：`return` 写在 `for` 循环内部，导致只检查第一家医院就返回
2. **未使用 query 参数**：现已支持从自然语言中解析预算、手术量等条件

## 示例查询

```
请帮我找出欧洲那些拥有腹腔镜机器人、预算超过100万欧元、年手术量大于5000台的医院。
```
