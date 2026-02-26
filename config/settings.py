"""
应用配置管理
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置类"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # Claude API配置
    anthropic_api_key: str = ""
    anthropic_model: str = "glm-4.5-air"
    base_url: str = ""

    # 应用配置
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    streamlit_port: int = 8501

    # 对话配置
    max_conversation_history: int = 20
    temperature: float = 0.7
    max_tokens: int = 1000


# 全局配置实例
settings = Settings()
