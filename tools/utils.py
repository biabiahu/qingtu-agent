"""
青途 Agent - 通用工具集
============================
提供文件处理、日期解析、文本处理等通用工具
"""

import re
from datetime import datetime, timedelta
from typing import Optional


def extract_deadline(text: str) -> Optional[str]:
    """从自然语言中提取截止日期"""
    # 匹配 YYYY-MM-DD 格式
    date_match = re.search(r'(\d{4})-(\d{1,2})-(\d{1,2})', text)
    if date_match:
        return date_match.group(0)

    # 匹配"下周X"格式
    weekday_map = {"一": 0, "二": 1, "三": 2, "四": 3, "五": 4, "六": 5, "日": 6}
    next_week_match = re.search(r'下周([一二三四五六日天])', text)
    if next_week_match:
        target_day = weekday_map.get(next_week_match.group(1), 0)
        today = datetime.now()
        days_ahead = target_day - today.weekday() + 7
        if days_ahead <= 0:
            days_ahead += 7
        target_date = today + timedelta(days=days_ahead)
        return target_date.strftime("%Y-%m-%d")

    # 匹配"X天后"
    days_match = re.search(r'(\d+)天后', text)
    if days_match:
        target_date = datetime.now() + timedelta(days=int(days_match.group(1)))
        return target_date.strftime("%Y-%m-%d")

    return None


def extract_hours(text: str) -> float:
    """从自然语言中提取时长"""
    hours_match = re.search(r'(\d+\.?\d*)\s*(小时|h|hour)', text)
    if hours_match:
        return float(hours_match.group(1))
    return 2.0  # 默认2小时


def clean_text(text: str) -> str:
    """清理文本：去除多余空格和特殊字符"""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s\u4e00-\u9fff，。！？；：""''（）【】、]', '', text)
    return text.strip()


def truncate_text(text: str, max_length: int = 500) -> str:
    """截断文本到指定长度"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def format_date(date_str: str, input_format: str = "%Y-%m-%d",
                output_format: str = "%m月%d日") -> str:
    """格式化日期"""
    try:
        dt = datetime.strptime(date_str, input_format)
        return dt.strftime(output_format)
    except ValueError:
        return date_str
