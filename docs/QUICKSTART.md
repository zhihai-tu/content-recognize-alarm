# 快速启动指南

## 环境要求

- Python 3.10+
- Node.js 18+
- npm 或 yarn

## 一键启动

### 1. 后端启动

```bash
cd backend

# 复制环境配置文件
cp .env.example .env

# 安装依赖
pip install -r requirements.txt

# 启动后端服务
python main.py
```

后端服务将在 http://localhost:8000 启动

- API文档: http://localhost:8000/docs
- WebSocket: ws://localhost:8000/api/ws

### 2. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端应用将在 http://localhost:5173 启动

## 配置说明

### 后端配置 (backend/.env)

如果你有OpenAI API Key，建议配置以获得最佳AI分析效果：

```env
USE_OPENAI=true
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4
```

如果没有OpenAI API Key，系统会自动降级使用规则引擎：

```env
USE_OPENAI=false
```

## 功能测试

1. **访问首页**: http://localhost:5173
2. **提交测试投诉**:
   - 点击 "提交投诉" 菜单
   - 输入包含敏感词的内容，例如：
     ```
     我要投诉你们公司！产品是假货，准备找律师起诉，
     并向媒体曝光，已经联系了12315消协。
     这是欺诈行为，我要让所有人知道你们是骗子公司！
     ```
   - 点击"提交并分析"
   - 查看AI分析结果

3. **查看工单列表**:
   - 点击 "工单管理" 菜单
   - 查看所有工单，高风险工单会自动置顶
   - 点击"查看"可以看详情和更新状态

4. **数据看板**:
   - 查看统计数据
   - 风险分布
   - 实时更新的系统状态

## 测试敏感词

系统内置了以下敏感词类别：

- **法律风险**: 起诉、律师、法院、维权
- **舆情风险**: 曝光、媒体、记者、新闻
- **监管风险**: 消协、工商局、12315
- **严重问题**: 欺诈、诈骗、假货
- **服务问题**: 投诉、退款、赔偿

## 实时预警测试

1. 打开多个浏览器标签页
2. 在一个页面提交高风险投诉（包含"起诉"、"曝光"等敏感词）
3. 其他页面会立即收到实时预警通知

## 故障排查

### 后端无法启动
- 检查Python版本: `python --version`
- 检查依赖安装: `pip list`
- 查看日志: `logs/app.log`

### 前端无法启动
- 检查Node版本: `node --version`
- 清除缓存: `rm -rf node_modules && npm install`

### WebSocket无法连接
- 确保后端服务已启动
- 检查浏览器控制台错误信息
- 确认防火墙未阻止8000端口

## 性能优化建议

1. **使用PostgreSQL替代SQLite**（生产环境）
   ```env
   DATABASE_URL=postgresql://user:password@localhost/dbname
   ```

2. **启用Redis缓存**
   ```env
   REDIS_URL=redis://localhost:6379/0
   ```

3. **配置OpenAI API**（提升AI分析准确度）

## API接口文档

访问 http://localhost:8000/docs 查看完整的API文档

主要接口：
- `POST /api/tickets/` - 创建工单
- `GET /api/tickets/` - 获取工单列表
- `GET /api/statistics` - 获取统计数据
- `WebSocket /api/ws` - 实时通知

## 技术支持

如有问题，请查看：
- README.md - 完整功能说明
- backend/app/services/ - 核心服务代码
- frontend/src/pages/ - 页面组件

祝使用愉快！🚀
