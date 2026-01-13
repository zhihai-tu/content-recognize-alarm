#!/bin/bash

# 敏感内容识别与预警系统 - 启动脚本

echo "=========================================="
echo "  敏感内容识别与预警系统"
echo "  基于AI大模型的智能分析平台"
echo "=========================================="
echo ""

# 检查Python版本
echo "检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到Python3，请先安装Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python版本: $PYTHON_VERSION"

# 启动后端
echo ""
echo "正在启动后端服务..."
cd backend

# 复制环境配置（如果不存在）
if [ ! -f ".env" ]; then
    echo "📝 创建环境配置文件..."
    cp .env.example .env
    echo "⚠️  请编辑 backend/.env 文件配置OpenAI API Key（可选）"
fi

# 安装依赖
if [ ! -d "venv" ]; then
    echo "📦 首次运行，正在安装后端依赖..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# 启动后端服务（后台运行）
echo "🚀 启动后端服务 (http://localhost:8000)..."
python3 main.py &
BACKEND_PID=$!
echo "   后端进程 PID: $BACKEND_PID"

cd ..

# 等待后端启动
echo "⏳ 等待后端服务就绪..."
sleep 3

# 启动前端
echo ""
echo "正在启动前端服务..."
cd frontend

# 检查Node.js
if ! command -v node &> /dev/null; then
    echo "❌ 未找到Node.js，请先安装Node.js 18+"
    kill $BACKEND_PID
    exit 1
fi

NODE_VERSION=$(node --version)
echo "✅ Node.js版本: $NODE_VERSION"

# 安装依赖
if [ ! -d "node_modules" ]; then
    echo "📦 首次运行，正在安装前端依赖..."
    npm install
fi

# 启动前端服务
echo "🚀 启动前端服务 (http://localhost:5173)..."
npm run dev &
FRONTEND_PID=$!
echo "   前端进程 PID: $FRONTEND_PID"

cd ..

# 显示信息
echo ""
echo "=========================================="
echo "✅ 系统启动成功！"
echo "=========================================="
echo ""
echo "📋 服务地址："
echo "   - 前端应用: http://localhost:5173"
echo "   - 后端API:  http://localhost:8000"
echo "   - API文档:  http://localhost:8000/docs"
echo ""
echo "🎯 快速测试："
echo "   1. 访问前端应用"
echo "   2. 点击'提交投诉'提交包含敏感词的测试内容"
echo "   3. 查看AI分析结果和风险评级"
echo ""
echo "⚠️  提示："
echo "   - 配置OpenAI API Key可获得最佳AI分析效果"
echo "   - 未配置时将使用规则引擎进行分析"
echo "   - 编辑 backend/.env 文件进行配置"
echo ""
echo "🛑 停止服务："
echo "   按 Ctrl+C 或执行: kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "=========================================="

# 保持脚本运行
wait
