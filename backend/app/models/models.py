from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, JSON
from sqlalchemy.sql import func
from app.core.database import Base


class Ticket(Base):
    """工单模型"""
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String(50), unique=True, index=True, nullable=False)
    
    # 投诉内容
    content = Column(Text, nullable=False)
    customer_name = Column(String(100))
    customer_contact = Column(String(100))
    
    # 分析结果
    risk_level = Column(String(20), index=True)  # high, medium, low, none
    risk_score = Column(Float, default=0.0)
    sentiment_score = Column(Float, default=0.0)  # 情感分值 -1到1
    
    # 敏感词匹配
    matched_keywords = Column(JSON)  # 匹配到的敏感词列表
    keyword_categories = Column(JSON)  # 敏感词分类
    
    # AI分析
    ai_analysis = Column(Text)  # AI分析结果
    ai_summary = Column(Text)  # AI生成的摘要
    entities = Column(JSON)  # 识别的实体信息
    
    # 工单状态
    status = Column(String(20), default="pending", index=True)  # pending, in_progress, resolved, closed
    priority = Column(Integer, default=0, index=True)  # 优先级，数值越大越优先
    
    # 处理信息
    assigned_to = Column(String(100))  # 分配给谁
    handler_notes = Column(Text)  # 处理人备注
    resolved_at = Column(DateTime(timezone=True))
    
    # 预警信息
    alert_triggered = Column(Boolean, default=False)
    alert_sent_at = Column(DateTime(timezone=True))
    alert_channels = Column(JSON)  # 预警发送的渠道
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class SensitiveWord(Base):
    """敏感词模型"""
    __tablename__ = "sensitive_words"
    
    id = Column(Integer, primary_key=True, index=True)
    word = Column(String(200), unique=True, index=True, nullable=False)
    category = Column(String(50), index=True)  # 分类：政治、色情、暴力、诈骗等
    severity = Column(Integer, default=5)  # 严重程度 1-10
    enabled = Column(Boolean, default=True)
    description = Column(Text)  # 描述
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AlertLog(Base):
    """预警日志模型"""
    __tablename__ = "alert_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String(50), index=True)
    risk_level = Column(String(20))
    risk_score = Column(Float)
    
    # 预警内容
    alert_message = Column(Text)
    alert_type = Column(String(50))  # email, sms, websocket
    
    # 发送状态
    sent = Column(Boolean, default=False)
    sent_to = Column(String(200))  # 接收人
    sent_at = Column(DateTime(timezone=True))
    error_message = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AnalysisHistory(Base):
    """分析历史模型"""
    __tablename__ = "analysis_history"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String(50), index=True)
    
    # 分析详情
    analysis_type = Column(String(50))  # keyword, sentiment, semantic, ner
    input_text = Column(Text)
    output_result = Column(JSON)
    
    # 性能指标
    processing_time = Column(Float)  # 处理耗时（秒）
    model_used = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
