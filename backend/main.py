"""
FastAPI主应用入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import sys
from pathlib import Path

# 添加app目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import settings
from app.core.database import init_db
from app.api import tickets, management
from loguru import logger


# 配置日志
logger.add(
    settings.LOG_FILE,
    rotation="500 MB",
    retention="10 days",
    level=settings.LOG_LEVEL
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("正在启动应用...")
    
    # 初始化数据库
    try:
        init_db()
        logger.info("数据库初始化成功")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
    
    # 创建必要的目录
    Path("./data").mkdir(exist_ok=True)
    Path("./logs").mkdir(exist_ok=True)
    
    # 初始化敏感词库
    _init_sensitive_words()
    
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} 启动成功")
    logger.info(f"环境: {settings.ENVIRONMENT}")
    logger.info(f"AI模型: {'OpenAI ' + settings.OPENAI_MODEL if settings.USE_OPENAI else '本地规则引擎'}")
    
    yield
    
    # 关闭时
    logger.info("正在关闭应用...")


def _init_sensitive_words():
    """初始化敏感词库文件"""
    import json
    
    sensitive_words_path = Path(settings.SENSITIVE_WORDS_PATH)
    
    if not sensitive_words_path.exists():
        default_words = {
            "投诉": {"category": "服务问题", "severity": 5},
            "退款": {"category": "服务问题", "severity": 6},
            "欺诈": {"category": "严重问题", "severity": 9},
            "诈骗": {"category": "严重问题", "severity": 9},
            "起诉": {"category": "法律风险", "severity": 8},
            "律师": {"category": "法律风险", "severity": 7},
            "法院": {"category": "法律风险", "severity": 8},
            "曝光": {"category": "舆情风险", "severity": 8},
            "媒体": {"category": "舆情风险", "severity": 7},
            "记者": {"category": "舆情风险", "severity": 7},
            "新闻": {"category": "舆情风险", "severity": 7},
            "微博": {"category": "舆情风险", "severity": 6},
            "抖音": {"category": "舆情风险", "severity": 6},
            "消协": {"category": "监管风险", "severity": 8},
            "工商局": {"category": "监管风险", "severity": 8},
            "质监局": {"category": "监管风险", "severity": 8},
            "12315": {"category": "监管风险", "severity": 8},
            "黑心": {"category": "恶意评价", "severity": 7},
            "骗子": {"category": "恶意评价", "severity": 8},
            "垃圾": {"category": "恶意评价", "severity": 6},
            "差评": {"category": "负面评价", "severity": 5},
            "失望": {"category": "负面情绪", "severity": 4},
            "气愤": {"category": "负面情绪", "severity": 5},
            "愤怒": {"category": "负面情绪", "severity": 6},
            "维权": {"category": "法律风险", "severity": 7},
            "赔偿": {"category": "服务问题", "severity": 6},
            "假货": {"category": "产品问题", "severity": 8},
            "三无": {"category": "产品问题", "severity": 9},
            "过期": {"category": "产品问题", "severity": 7}
        }
        
        sensitive_words_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(sensitive_words_path, 'w', encoding='utf-8') as f:
            json.dump(default_words, f, ensure_ascii=False, indent=2)
        
        logger.info(f"已创建默认敏感词库: {sensitive_words_path}")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="基于AI大模型的智能客服投诉内容分析与风险预警系统",
    lifespan=lifespan
)


# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 注册路由
app.include_router(tickets.router)
app.include_router(management.router)


# 根路径
@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "api": {
            "tickets": "/api/tickets",
            "statistics": "/api/statistics",
            "websocket": "/api/ws"
        }
    }


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理器"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc) if settings.DEBUG else "服务器内部错误"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
