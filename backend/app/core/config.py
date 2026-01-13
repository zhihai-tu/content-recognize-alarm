from pydantic_settings import BaseSettings
from typing import List
import os
import json


class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    APP_NAME: str = "敏感内容识别与预警系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    
    # API配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: str = '["http://localhost:5173", "http://localhost:3000"]'
    
    @property
    def cors_origins_list(self) -> List[str]:
        """获取CORS列表"""
        try:
            if isinstance(self.CORS_ORIGINS, str):
                return json.loads(self.CORS_ORIGINS)
            return self.CORS_ORIGINS
        except:
            return ["http://localhost:5173", "http://localhost:3000"]
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./data/app.db"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # OpenAI配置
    USE_OPENAI: bool = True
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    
    # 本地模型配置
    USE_LOCAL_MODEL: bool = False
    LOCAL_MODEL_NAME: str = "THUDM/chatglm3-6b"
    LOCAL_MODEL_PATH: str = "./models/chatglm3-6b"
    
    # 敏感词库配置
    SENSITIVE_WORDS_PATH: str = "./data/sensitive_words.json"
    CUSTOM_WORDS_PATH: str = "./data/custom_words.json"
    
    # 风险阈值配置
    HIGH_RISK_THRESHOLD: int = 80
    MEDIUM_RISK_THRESHOLD: int = 50
    LOW_RISK_THRESHOLD: int = 20
    
    # 通知配置
    ENABLE_EMAIL_NOTIFICATION: bool = False
    ENABLE_SMS_NOTIFICATION: bool = False
    ENABLE_WEBSOCKET_NOTIFICATION: bool = True
    
    # 邮件配置
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@company.com"
    
    # JWT配置
    JWT_SECRET_KEY: str = "your-secret-key-change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取配置实例"""
    return settings
