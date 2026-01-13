"""
工单相关API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid

from app.core.database import get_db
from app.models.models import Ticket, AnalysisHistory
from app.models.schemas import (
    TicketCreateRequest,
    TicketUpdateRequest,
    TicketResponse,
    TicketListResponse,
    AnalysisResult
)
from app.services.sensitive_detector import get_sensitive_detector
from app.services.ai_analyzer import get_ai_analyzer
from app.services.alert_manager import get_alert_manager
from loguru import logger

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


@router.post("/", response_model=TicketResponse, summary="创建工单并分析")
async def create_ticket(
    request: TicketCreateRequest,
    db: Session = Depends(get_db)
):
    """
    创建新工单，自动进行敏感内容分析和风险评估
    """
    try:
        # 1. 敏感词检测
        detector = get_sensitive_detector()
        matched_keywords = detector.detect(request.content)
        keyword_risk_score = detector.calculate_risk_score(matched_keywords)
        
        # 2. AI语义分析
        analyzer = get_ai_analyzer()
        ai_result = await analyzer.analyze_content(request.content, matched_keywords)
        
        # 3. 综合风险评估
        # 结合敏感词分数、AI分析的舆情风险
        combined_risk_score = (
            keyword_risk_score * 0.6 + 
            ai_result.get("public_opinion_risk", 0) * 0.4
        )
        
        # 4. 确定风险等级
        alert_mgr = get_alert_manager()
        risk_level = alert_mgr.get_risk_level(combined_risk_score)
        priority = alert_mgr.calculate_priority(risk_level, combined_risk_score)
        
        # 5. 创建工单
        ticket_id = f"TK{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:8].upper()}"
        
        ticket = Ticket(
            ticket_id=ticket_id,
            content=request.content,
            customer_name=request.customer_name,
            customer_contact=request.customer_contact,
            risk_level=risk_level,
            risk_score=combined_risk_score,
            sentiment_score=ai_result.get("sentiment_score", 0),
            matched_keywords=[
                {
                    "word": kw["word"],
                    "category": kw["category"],
                    "severity": kw["severity"],
                    "count": len(kw["positions"])
                }
                for kw in matched_keywords
            ],
            keyword_categories=list(set(kw["category"] for kw in matched_keywords)),
            ai_analysis=ai_result.get("risk_analysis", ""),
            ai_summary=ai_result.get("summary", ""),
            entities=ai_result.get("entities", {}),
            status="pending",
            priority=priority,
            alert_triggered=False
        )
        
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        
        # 6. 记录分析历史
        history = AnalysisHistory(
            ticket_id=ticket_id,
            analysis_type="full_analysis",
            input_text=request.content,
            output_result={
                "matched_keywords": matched_keywords,
                "ai_analysis": ai_result,
                "risk_score": combined_risk_score,
                "risk_level": risk_level
            },
            processing_time=ai_result.get("processing_time", 0),
            model_used="OpenAI GPT-4" if analyzer.use_openai else "Rule-based"
        )
        db.add(history)
        db.commit()
        
        # 7. 触发预警（如果需要）
        if alert_mgr.should_trigger_alert(combined_risk_score, risk_level):
            alert_result = await alert_mgr.send_alert(
                ticket_id=ticket_id,
                risk_level=risk_level,
                risk_score=combined_risk_score,
                content=request.content,
                matched_keywords=matched_keywords,
                ai_summary=ai_result.get("summary", ""),
                assigned_to=ticket.assigned_to
            )
            
            if alert_result["success"]:
                ticket.alert_triggered = True
                ticket.alert_sent_at = datetime.now()
                ticket.alert_channels = alert_result["channels"]
                db.commit()
                db.refresh(ticket)
        
        logger.info(f"工单创建成功: {ticket_id}, 风险等级: {risk_level}, 风险分数: {combined_risk_score}")
        
        return ticket
        
    except Exception as e:
        logger.error(f"创建工单失败: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建工单失败: {str(e)}")


@router.get("/", response_model=TicketListResponse, summary="获取工单列表")
def get_tickets(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="状态筛选"),
    risk_level: Optional[str] = Query(None, description="风险等级筛选"),
    db: Session = Depends(get_db)
):
    """
    获取工单列表，支持分页和筛选
    """
    query = db.query(Ticket)
    
    # 筛选
    if status:
        query = query.filter(Ticket.status == status)
    if risk_level:
        query = query.filter(Ticket.risk_level == risk_level)
    
    # 排序：优先级高的在前，创建时间新的在前
    query = query.order_by(Ticket.priority.desc(), Ticket.created_at.desc())
    
    # 总数
    total = query.count()
    
    # 分页
    tickets = query.offset((page - 1) * page_size).limit(page_size).all()
    
    return TicketListResponse(
        total=total,
        items=tickets,
        page=page,
        page_size=page_size
    )


@router.get("/{ticket_id}", response_model=TicketResponse, summary="获取工单详情")
def get_ticket(
    ticket_id: str,
    db: Session = Depends(get_db)
):
    """
    获取指定工单的详细信息
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    return ticket


@router.patch("/{ticket_id}", response_model=TicketResponse, summary="更新工单")
def update_ticket(
    ticket_id: str,
    request: TicketUpdateRequest,
    db: Session = Depends(get_db)
):
    """
    更新工单状态、处理人等信息
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    # 更新字段
    if request.status:
        ticket.status = request.status.value
        if request.status.value == "resolved":
            ticket.resolved_at = datetime.now()
    
    if request.assigned_to is not None:
        ticket.assigned_to = request.assigned_to
    
    if request.handler_notes is not None:
        ticket.handler_notes = request.handler_notes
    
    db.commit()
    db.refresh(ticket)
    
    logger.info(f"工单更新成功: {ticket_id}")
    
    return ticket


@router.delete("/{ticket_id}", summary="删除工单")
def delete_ticket(
    ticket_id: str,
    db: Session = Depends(get_db)
):
    """
    删除工单（谨慎使用）
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    db.delete(ticket)
    db.commit()
    
    logger.info(f"工单删除成功: {ticket_id}")
    
    return {"message": "删除成功", "ticket_id": ticket_id}


@router.get("/{ticket_id}/reanalyze", response_model=TicketResponse, summary="重新分析工单")
async def reanalyze_ticket(
    ticket_id: str,
    db: Session = Depends(get_db)
):
    """
    重新分析指定工单
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    try:
        # 重新进行分析
        detector = get_sensitive_detector()
        matched_keywords = detector.detect(ticket.content)
        keyword_risk_score = detector.calculate_risk_score(matched_keywords)
        
        analyzer = get_ai_analyzer()
        ai_result = await analyzer.analyze_content(ticket.content, matched_keywords)
        
        combined_risk_score = (
            keyword_risk_score * 0.6 + 
            ai_result.get("public_opinion_risk", 0) * 0.4
        )
        
        alert_mgr = get_alert_manager()
        risk_level = alert_mgr.get_risk_level(combined_risk_score)
        priority = alert_mgr.calculate_priority(risk_level, combined_risk_score)
        
        # 更新工单
        ticket.risk_level = risk_level
        ticket.risk_score = combined_risk_score
        ticket.sentiment_score = ai_result.get("sentiment_score", 0)
        ticket.ai_analysis = ai_result.get("risk_analysis", "")
        ticket.ai_summary = ai_result.get("summary", "")
        ticket.priority = priority
        
        db.commit()
        db.refresh(ticket)
        
        logger.info(f"工单重新分析成功: {ticket_id}")
        
        return ticket
        
    except Exception as e:
        logger.error(f"重新分析失败: {e}")
        raise HTTPException(status_code=500, detail=f"重新分析失败: {str(e)}")
