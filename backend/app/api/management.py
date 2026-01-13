"""
统计和管理相关API
"""
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.models import Ticket, SensitiveWord, AlertLog
from app.models.schemas import (
    StatisticsResponse,
    SensitiveWordCreate,
    SensitiveWordResponse,
    HealthCheckResponse
)
from app.services.sensitive_detector import get_sensitive_detector
from app.services.alert_manager import get_alert_manager
from app.core.config import settings
from loguru import logger

router = APIRouter(prefix="/api", tags=["management"])


@router.get("/statistics", response_model=StatisticsResponse, summary="获取统计数据")
def get_statistics(db: Session = Depends(get_db)):
    """
    获取系统统计数据
    """
    total_tickets = db.query(Ticket).count()
    pending_tickets = db.query(Ticket).filter(Ticket.status == "pending").count()
    high_risk_tickets = db.query(Ticket).filter(Ticket.risk_level == "high").count()
    medium_risk_tickets = db.query(Ticket).filter(Ticket.risk_level == "medium").count()
    low_risk_tickets = db.query(Ticket).filter(Ticket.risk_level == "low").count()
    resolved_tickets = db.query(Ticket).filter(Ticket.status == "resolved").count()
    
    # 平均风险分数
    avg_risk_score = db.query(func.avg(Ticket.risk_score)).scalar() or 0.0
    
    # 最近24小时的预警数
    yesterday = datetime.now() - timedelta(days=1)
    recent_alerts = db.query(Ticket).filter(
        Ticket.alert_triggered == True,
        Ticket.alert_sent_at >= yesterday
    ).count()
    
    return StatisticsResponse(
        total_tickets=total_tickets,
        pending_tickets=pending_tickets,
        high_risk_tickets=high_risk_tickets,
        medium_risk_tickets=medium_risk_tickets,
        low_risk_tickets=low_risk_tickets,
        resolved_tickets=resolved_tickets,
        average_risk_score=round(avg_risk_score, 2),
        recent_alerts=recent_alerts
    )


@router.get("/sensitive-words", summary="获取敏感词列表")
def get_sensitive_words(
    category: str = None,
    db: Session = Depends(get_db)
):
    """
    获取敏感词列表
    """
    query = db.query(SensitiveWord).filter(SensitiveWord.enabled == True)
    
    if category:
        query = query.filter(SensitiveWord.category == category)
    
    words = query.order_by(SensitiveWord.severity.desc()).all()
    
    return {
        "total": len(words),
        "items": words
    }


@router.post("/sensitive-words", response_model=SensitiveWordResponse, summary="添加敏感词")
def add_sensitive_word(
    request: SensitiveWordCreate,
    db: Session = Depends(get_db)
):
    """
    添加新的敏感词
    """
    # 检查是否已存在
    existing = db.query(SensitiveWord).filter(SensitiveWord.word == request.word).first()
    if existing:
        raise HTTPException(status_code=400, detail="该敏感词已存在")
    
    # 创建敏感词
    word = SensitiveWord(
        word=request.word,
        category=request.category,
        severity=request.severity,
        description=request.description,
        enabled=True
    )
    
    db.add(word)
    db.commit()
    db.refresh(word)
    
    # 更新检测器
    detector = get_sensitive_detector()
    detector.add_word(request.word, request.category, request.severity)
    
    logger.info(f"添加敏感词: {request.word}")
    
    return word


@router.delete("/sensitive-words/{word_id}", summary="删除敏感词")
def delete_sensitive_word(
    word_id: int,
    db: Session = Depends(get_db)
):
    """
    删除敏感词
    """
    word = db.query(SensitiveWord).filter(SensitiveWord.id == word_id).first()
    
    if not word:
        raise HTTPException(status_code=404, detail="敏感词不存在")
    
    word_text = word.word
    db.delete(word)
    db.commit()
    
    # 更新检测器
    detector = get_sensitive_detector()
    detector.remove_word(word_text)
    
    logger.info(f"删除敏感词: {word_text}")
    
    return {"message": "删除成功", "word": word_text}


@router.get("/categories", summary="获取敏感词分类")
def get_categories():
    """
    获取所有敏感词分类
    """
    detector = get_sensitive_detector()
    categories = detector.get_categories()
    
    return {
        "categories": categories
    }


@router.get("/health", response_model=HealthCheckResponse, summary="健康检查")
def health_check(db: Session = Depends(get_db)):
    """
    系统健康检查
    """
    try:
        # 测试数据库连接
        db.execute("SELECT 1")
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    # AI模型状态
    ai_model = "OpenAI GPT-4" if settings.USE_OPENAI else "Rule-based"
    
    return HealthCheckResponse(
        status="healthy",
        version=settings.APP_VERSION,
        timestamp=datetime.now(),
        database=db_status,
        ai_model=ai_model
    )


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket连接端点，用于实时推送预警
    """
    await websocket.accept()
    
    alert_mgr = get_alert_manager()
    alert_mgr.register_websocket(websocket)
    
    try:
        logger.info("WebSocket客户端已连接")
        
        # 发送欢迎消息
        await websocket.send_json({
            "type": "connected",
            "message": "已连接到预警系统",
            "timestamp": datetime.now().isoformat()
        })
        
        # 保持连接并接收消息
        while True:
            data = await websocket.receive_text()
            
            # 处理心跳
            if data == "ping":
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                })
            
    except WebSocketDisconnect:
        logger.info("WebSocket客户端断开连接")
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
    finally:
        alert_mgr.unregister_websocket(websocket)
