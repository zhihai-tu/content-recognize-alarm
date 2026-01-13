"""
预警管理服务
负责触发预警和发送通知
"""
from typing import Dict, List, Optional
from datetime import datetime
from loguru import logger

from app.core.config import settings


class AlertManager:
    """预警管理器"""
    
    def __init__(self):
        self.enable_email = settings.ENABLE_EMAIL_NOTIFICATION
        self.enable_sms = settings.ENABLE_SMS_NOTIFICATION
        self.enable_websocket = settings.ENABLE_WEBSOCKET_NOTIFICATION
        
        self.high_threshold = settings.HIGH_RISK_THRESHOLD
        self.medium_threshold = settings.MEDIUM_RISK_THRESHOLD
        
        # 存储WebSocket连接
        self.websocket_connections = []
    
    def should_trigger_alert(self, risk_score: float, risk_level: str) -> bool:
        """判断是否应该触发预警"""
        if risk_level == "high":
            return True
        elif risk_level == "medium" and risk_score >= self.medium_threshold:
            return True
        return False
    
    async def send_alert(
        self,
        ticket_id: str,
        risk_level: str,
        risk_score: float,
        content: str,
        matched_keywords: List[Dict],
        ai_summary: str,
        assigned_to: Optional[str] = None
    ) -> Dict:
        """
        发送预警通知
        
        Returns:
            {
                "success": bool,
                "channels": list,  # 发送的渠道
                "errors": list     # 错误信息
            }
        """
        result = {
            "success": False,
            "channels": [],
            "errors": []
        }
        
        # 构建预警消息
        alert_message = self._build_alert_message(
            ticket_id, risk_level, risk_score, content, matched_keywords, ai_summary
        )
        
        # WebSocket通知（实时）
        if self.enable_websocket:
            try:
                await self._send_websocket_alert(alert_message, assigned_to)
                result["channels"].append("websocket")
            except Exception as e:
                logger.error(f"WebSocket通知失败: {e}")
                result["errors"].append(f"WebSocket: {str(e)}")
        
        # 邮件通知
        if self.enable_email and assigned_to:
            try:
                await self._send_email_alert(alert_message, assigned_to)
                result["channels"].append("email")
            except Exception as e:
                logger.error(f"邮件通知失败: {e}")
                result["errors"].append(f"Email: {str(e)}")
        
        # 短信通知（高风险）
        if self.enable_sms and risk_level == "high" and assigned_to:
            try:
                await self._send_sms_alert(alert_message, assigned_to)
                result["channels"].append("sms")
            except Exception as e:
                logger.error(f"短信通知失败: {e}")
                result["errors"].append(f"SMS: {str(e)}")
        
        result["success"] = len(result["channels"]) > 0
        return result
    
    def _build_alert_message(
        self,
        ticket_id: str,
        risk_level: str,
        risk_score: float,
        content: str,
        matched_keywords: List[Dict],
        ai_summary: str
    ) -> Dict:
        """构建预警消息"""
        risk_level_map = {
            "high": "🔴 高风险",
            "medium": "🟡 中风险",
            "low": "🟢 低风险"
        }
        
        keywords_text = "、".join([kw["word"] for kw in matched_keywords[:5]])
        if len(matched_keywords) > 5:
            keywords_text += f" 等{len(matched_keywords)}个"
        
        return {
            "ticket_id": ticket_id,
            "risk_level": risk_level,
            "risk_level_display": risk_level_map.get(risk_level, risk_level),
            "risk_score": risk_score,
            "title": f"{risk_level_map.get(risk_level, risk_level)} - 工单 {ticket_id}",
            "summary": ai_summary or content[:100],
            "keywords": keywords_text if matched_keywords else "无",
            "content_preview": content[:200],
            "timestamp": datetime.now().isoformat(),
            "action_required": risk_level == "high"
        }
    
    async def _send_websocket_alert(self, message: Dict, target: Optional[str] = None):
        """通过WebSocket发送实时通知"""
        # 发送给所有连接的客户端
        disconnected = []
        
        for connection in self.websocket_connections:
            try:
                await connection.send_json({
                    "type": "alert",
                    "data": message
                })
                logger.info(f"WebSocket通知已发送: {message['ticket_id']}")
            except Exception as e:
                logger.warning(f"WebSocket连接失效: {e}")
                disconnected.append(connection)
        
        # 清理断开的连接
        for conn in disconnected:
            if conn in self.websocket_connections:
                self.websocket_connections.remove(conn)
    
    async def _send_email_alert(self, message: Dict, recipient: str):
        """发送邮件通知"""
        # 这里实现邮件发送逻辑
        # 可以集成 aiosmtplib 或其他邮件库
        logger.info(f"邮件通知: {recipient} - {message['title']}")
        
        # 模拟邮件发送
        if not settings.SMTP_HOST or not settings.SMTP_USER:
            logger.warning("邮件配置未完成，跳过邮件发送")
            return
        
        # TODO: 实现真实的邮件发送
        # import aiosmtplib
        # from email.message import EmailMessage
        # ...
    
    async def _send_sms_alert(self, message: Dict, recipient: str):
        """发送短信通知"""
        # 这里实现短信发送逻辑
        # 可以集成阿里云短信、腾讯云短信等
        logger.info(f"短信通知: {recipient} - {message['title']}")
        
        # 模拟短信发送
        # TODO: 实现真实的短信发送
    
    def register_websocket(self, websocket):
        """注册WebSocket连接"""
        if websocket not in self.websocket_connections:
            self.websocket_connections.append(websocket)
            logger.info(f"WebSocket连接已注册，当前连接数: {len(self.websocket_connections)}")
    
    def unregister_websocket(self, websocket):
        """注销WebSocket连接"""
        if websocket in self.websocket_connections:
            self.websocket_connections.remove(websocket)
            logger.info(f"WebSocket连接已注销，当前连接数: {len(self.websocket_connections)}")
    
    def get_risk_level(self, risk_score: float) -> str:
        """根据风险分数确定风险等级"""
        if risk_score >= self.high_threshold:
            return "high"
        elif risk_score >= self.medium_threshold:
            return "medium"
        elif risk_score > 0:
            return "low"
        else:
            return "none"
    
    def calculate_priority(self, risk_level: str, risk_score: float) -> int:
        """计算工单优先级（用于排序）"""
        level_weight = {
            "high": 1000,
            "medium": 500,
            "low": 100,
            "none": 0
        }
        
        base_priority = level_weight.get(risk_level, 0)
        score_bonus = int(risk_score)
        
        return base_priority + score_bonus


# 创建全局单例
_alert_manager_instance = None

def get_alert_manager() -> AlertManager:
    """获取预警管理器实例"""
    global _alert_manager_instance
    if _alert_manager_instance is None:
        _alert_manager_instance = AlertManager()
    return _alert_manager_instance
