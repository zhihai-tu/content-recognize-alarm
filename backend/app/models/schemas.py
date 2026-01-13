from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class RiskLevelEnum(str, Enum):
    """风险等级"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


class TicketStatusEnum(str, Enum):
    """工单状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketCreateRequest(BaseModel):
    """创建工单请求"""
    content: str = Field(..., min_length=1, description="投诉内容")
    customer_name: Optional[str] = Field(None, description="客户姓名")
    customer_contact: Optional[str] = Field(None, description="客户联系方式")


class TicketUpdateRequest(BaseModel):
    """更新工单请求"""
    status: Optional[TicketStatusEnum] = None
    assigned_to: Optional[str] = None
    handler_notes: Optional[str] = None


class KeywordMatch(BaseModel):
    """敏感词匹配结果"""
    word: str
    category: str
    severity: int
    positions: List[int]


class AnalysisResult(BaseModel):
    """分析结果"""
    risk_level: RiskLevelEnum
    risk_score: float
    sentiment_score: float
    matched_keywords: List[KeywordMatch]
    ai_summary: str
    ai_analysis: str
    entities: Dict[str, List[str]]
    processing_time: float


class TicketResponse(BaseModel):
    """工单响应"""
    id: int
    ticket_id: str
    content: str
    customer_name: Optional[str]
    customer_contact: Optional[str]
    
    risk_level: str
    risk_score: float
    sentiment_score: float
    
    matched_keywords: Optional[List[Dict]]
    keyword_categories: Optional[List[str]]
    
    ai_analysis: Optional[str]
    ai_summary: Optional[str]
    entities: Optional[Dict]
    
    status: str
    priority: int
    
    assigned_to: Optional[str]
    handler_notes: Optional[str]
    resolved_at: Optional[datetime]
    
    alert_triggered: bool
    alert_sent_at: Optional[datetime]
    
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TicketListResponse(BaseModel):
    """工单列表响应"""
    total: int
    items: List[TicketResponse]
    page: int
    page_size: int


class SensitiveWordCreate(BaseModel):
    """创建敏感词"""
    word: str
    category: str
    severity: int = Field(5, ge=1, le=10)
    description: Optional[str] = None


class SensitiveWordResponse(BaseModel):
    """敏感词响应"""
    id: int
    word: str
    category: str
    severity: int
    enabled: bool
    description: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class StatisticsResponse(BaseModel):
    """统计数据响应"""
    total_tickets: int
    pending_tickets: int
    high_risk_tickets: int
    medium_risk_tickets: int
    low_risk_tickets: int
    resolved_tickets: int
    average_risk_score: float
    recent_alerts: int


class HealthCheckResponse(BaseModel):
    """健康检查响应"""
    status: str
    version: str
    timestamp: datetime
    database: str
    ai_model: str
