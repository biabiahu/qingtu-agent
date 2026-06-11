"""
青途 Agent - 全局配置模块
============================
集中管理 LLM API、工作流参数、情绪识别阈值等全局配置
"""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class LLMProvider(Enum):
    """支持的 LLM 提供商"""
    OPENAI = "openai"
    ZHIPU = "zhipu"       # 智谱
    QWEN = "qwen"         # 通义千问
    SPARK = "spark"        # 讯飞星火
    DEEPSEEK = "deepseek"  # DeepSeek


class EmotionLevel(Enum):
    """情绪等级"""
    CALM = "calm"           # 平静
    MILD_ANXIETY = "mild"   # 轻度焦虑
    MODERATE_ANXIETY = "moderate"  # 中度焦虑
    SEVERE_ANXIETY = "severe"      # 重度焦虑


class UserStage(Enum):
    """用户所处大学阶段"""
    FRESHMAN = "freshman"           # 大一新生
    SOPHOMORE = "sophomore"         # 大二
    JUNIOR = "junior"               # 大三
    SENIOR = "senior"               # 大四
    POSTGRAD_PREP = "postgrad_prep" # 考研备考
    JOB_SEEKING = "job_seeking"     # 求职中


@dataclass
class LLMConfig:
    """LLM 配置"""
    provider: LLMProvider = LLMProvider.OPENAI
    api_key: str = os.getenv("OPENAI_API_KEY", "")
    base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model_name: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 4096


@dataclass
class EmotionConfig:
    """情绪识别配置"""
    # 语音情绪识别阈值
    voice_energy_threshold: float = 0.5
    voice_pitch_threshold: float = 0.6
    # 文本情绪关键词
    anxiety_keywords: List[str] = field(default_factory=lambda: [
        "焦虑", "紧张", "压力大", "失眠", "崩溃", "内耗",
        "迷茫", "害怕", "来不及", "跟不上", "不想学"
    ])
    # 焦虑等级阈值
    mild_threshold: float = 0.3
    moderate_threshold: float = 0.6
    severe_threshold: float = 0.8
    # 疏导触发阈值
    counseling_trigger: EmotionLevel = EmotionLevel.MODERATE_ANXIETY


@dataclass
class WorkflowConfig:
    """工作流通用配置"""
    # 课程文档解析
    max_file_size_mb: int = 50
    supported_formats: List[str] = field(default_factory=lambda: [
        ".pdf", ".pptx", ".docx", ".txt", ".md"
    ])
    # 任务规划
    max_subtasks: int = 10
    default_study_hours: float = 6.0
    # 复习资料生成
    review_depth_levels: int = 3  # 简要/标准/详细
    # 成长档案
    archive_update_interval_days: int = 7


@dataclass
class Settings:
    """全局设置"""
    app_name: str = "青途 Agent"
    app_version: str = "1.0.0"
    llm: LLMConfig = field(default_factory=LLMConfig)
    emotion: EmotionConfig = field(default_factory=EmotionConfig)
    workflow: WorkflowConfig = field(default_factory=WorkflowConfig)
    debug: bool = os.getenv("QINGTU_DEBUG", "false").lower() == "true"
    log_level: str = "INFO"


# 全局配置实例
settings = Settings()
