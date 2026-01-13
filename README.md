# 敏感内容识别与预警系统

基于AI大模型的智能客服投诉内容分析与风险预警系统

## 🚀 核心功能

### 1. 智能内容分析
- **敏感词库匹配**：支持自定义敏感词库，快速识别关键词
- **AI语义分析**：集成大语言模型（OpenAI GPT-4 / 本地模型），深度理解语义和情感
- **多维度风险评估**：综合评估敏感度、情感倾向、舆情风险等级

### 2. 自动预警系统
- **实时风险识别**：投诉内容提交后立即分析
- **智能分级预警**：高、中、低三级风险自动分类
- **优先级调度**：高风险工单自动置顶
- **多渠道通知**：邮件、短信、WebSocket实时推送

### 3. 工单管理
- **智能队列**：基于风险等级自动排序
- **状态追踪**：待处理、处理中、已解决、已关闭
- **处理人分配**：自动或手动分配责任人
- **历史记录**：完整的工单处理日志

### 4. 移动端支持
- **响应式设计**：完美适配手机、平板、桌面
- **实时查看**：随时随地查看高风险工单
- **快速处理**：移动端快速响应和备注

## 🏗️ 技术架构

### 后端
- **框架**：FastAPI (Python 3.10+)
- **AI集成**：OpenAI API / Transformers (本地模型)
- **数据库**：SQLite / PostgreSQL
- **异步任务**：Celery + Redis
- **实时通信**：WebSocket

### 前端
- **框架**：React 18 + TypeScript
- **UI组件库**：Ant Design
- **状态管理**：React Query + Zustand
- **实时更新**：WebSocket客户端

### AI能力
- **大语言模型**：GPT-4 / Claude / 本地LLM
- **情感分析**：基于Transformer的情感识别
- **NER识别**：命名实体识别敏感信息

## 📦 项目结构

```
sensitive-content-detection/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   │   ├── ai_analyzer.py      # AI分析服务
│   │   │   ├── sensitive_detector.py # 敏感词检测
│   │   │   └── alert_manager.py     # 预警管理
│   │   ├── core/           # 核心配置
│   │   └── utils/          # 工具函数
│   ├── requirements.txt
│   └── main.py
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── components/    # React组件
│   │   ├── pages/         # 页面
│   │   ├── services/      # API服务
│   │   └── hooks/         # 自定义Hooks
│   ├── package.json
│   └── vite.config.ts
├── data/                  # 数据文件
│   └── sensitive_words.json  # 敏感词库
└── docs/                  # 文档
```

## 🚀 快速开始

### 1. 后端启动

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 前端启动

```bash
cd frontend
npm install
npm run dev
```

### 3. 配置AI模型

编辑 `backend/.env` 文件：

```env
# OpenAI配置（推荐）
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4

# 或使用本地模型
USE_LOCAL_MODEL=false
LOCAL_MODEL_PATH=models/chinese-roberta
```

## 📊 使用流程

1. **内容提交**：客服人员提交客户投诉内容
2. **AI分析**：系统自动进行敏感词匹配和语义分析
3. **风险评估**：计算综合风险评分和等级
4. **自动预警**：高风险内容触发预警，工单置顶
5. **通知推送**：向处理人发送实时提醒
6. **移动查看**：处理人在移动端查看和处理
7. **跟踪记录**：完整记录处理过程

## 🎯 核心优势

- ✅ **高准确率**：大模型语义理解 + 敏感词库双重保障
- ⚡ **响应迅速**：毫秒级敏感词匹配，秒级AI分析
- 🔒 **安全可控**：支持本地模型部署，数据不出库
- 📱 **移动优先**：完美适配各种设备
- 🎨 **可视化强**：直观的风险等级和趋势展示

## 📝 License

MIT License
