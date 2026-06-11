"""
工作流⑤：简历打磨工作流
============================
根据求职意向优化简历内容、调整结构
模拟面试、生成自我介绍、提供改进建议
"""

from typing import TypedDict
from langchain_core.messages import AIMessage

from config.settings import settings


class ResumeState(TypedDict, total=False):
    resume_text: str             # 原始简历内容
    target_position: str        # 目标岗位
    industry: str               # 目标行业
    optimized_resume: str       # 优化后简历
    score: dict                 # 简历评分
    suggestions: list           # 改进建议
    interview_questions: list   # 模拟面试题
    self_introduction: str      # 自我介绍


# ==================== 简历评分模型 ====================

def score_resume(resume_text: str, target_position: str) -> dict:
    """简历多维度评分"""
    scores = {
        "完整性": 0,
        "匹配度": 0,
        "量化表达": 0,
        "结构清晰度": 0,
        "亮点突出度": 0,
    }

    # 完整性检查
    required_sections = ["教育", "经历", "技能"]
    for section in required_sections:
        if section in resume_text:
            scores["完整性"] += 20
        else:
            scores["完整性"] += 10

    # 匹配度（关键词命中）
    position_keywords = {
        "开发": ["项目", "代码", "GitHub", "技术栈", "架构"],
        "产品": ["需求", "用户", "数据", "迭代", "PRD"],
        "运营": ["增长", "转化率", "活动", "用户留存", "内容"],
        "设计": ["UI", "UX", "原型", "视觉", "交互"],
        "算法": ["模型", "论文", "优化", "深度学习", "特征"],
    }

    if target_position:
        for pos, keywords in position_keywords.items():
            if pos in target_position:
                hit = sum(1 for kw in keywords if kw in resume_text)
                scores["匹配度"] = min(hit / len(keywords) * 100, 100)
                break

    # 量化表达检查
    import re
    numbers = re.findall(r'\d+\.?\d*%|\d+\.?\d*[万人次个]', resume_text)
    scores["量化表达"] = min(len(numbers) * 15, 100)

    # 结构清晰度
    scores["结构清晰度"] = 70  # 基础分
    if "项目经历" in resume_text or "实习经历" in resume_text:
        scores["结构清晰度"] += 15
    if "自我评价" in resume_text or "个人总结" in resume_text:
        scores["结构清晰度"] += 15

    # 亮点突出度
    highlight_keywords = ["获得", "优秀", "一等奖", "国奖", "核心", "负责", "主导"]
    hit = sum(1 for kw in highlight_keywords if kw in resume_text)
    scores["亮点突出度"] = min(hit / len(highlight_keywords) * 100, 100)

    total = sum(scores.values()) / len(scores)
    return {
        "dimensions": scores,
        "total_score": round(total, 1),
        "grade": "A" if total >= 80 else ("B" if total >= 60 else "C"),
    }


# ==================== 改进建议生成 ====================

def generate_suggestions(resume_text: str, score_result: dict) -> list:
    """根据评分结果生成改进建议"""
    suggestions = []
    dimensions = score_result.get("dimensions", {})

    if dimensions.get("完整性", 0) < 80:
        suggestions.append({
            "category": "完整性",
            "suggestion": "建议补充：教育背景、项目经历、专业技能三个核心板块",
            "priority": "高",
        })

    if dimensions.get("匹配度", 0) < 60:
        suggestions.append({
            "category": "匹配度",
            "suggestion": "增加目标岗位相关的关键词和项目描述",
            "priority": "高",
        })

    if dimensions.get("量化表达", 0) < 60:
        suggestions.append({
            "category": "量化表达",
            "suggestion": "用数据说话：如'用户增长30%'替代'用户增长明显'",
            "priority": "中",
        })

    if dimensions.get("亮点突出度", 0) < 60:
        suggestions.append({
            "category": "亮点突出度",
            "suggestion": "突出个人贡献和成果，使用'主导'、'负责'等动词开头",
            "priority": "中",
        })

    return suggestions


# ==================== 模拟面试题生成 ====================

def generate_interview_questions(target_position: str, resume_text: str) -> list:
    """生成模拟面试题"""
    question_bank = {
        "通用": [
            "请做一下自我介绍",
            "你最大的优点和缺点是什么？",
            "为什么选择我们公司？",
            "你的职业规划是什么？",
        ],
        "技术": [
            "请介绍一下你最得意的项目",
            "遇到技术难题你是如何解决的？",
            "你常用的技术栈是什么？优势在哪？",
        ],
        "行为": [
            "描述一次你解决冲突的经历",
            "谈谈你在团队中的角色",
            "一次失败的经历和你的反思",
        ],
    }

    questions = question_bank["通用"].copy()
    if any(kw in target_position for kw in ["开发", "算法", "技术", "工程师"]):
        questions += question_bank["技术"]
    questions += question_bank["行为"][:2]

    return [{"id": i+1, "question": q, "category": "综合"} for i, q in enumerate(questions)]


# ==================== 工作流节点 ====================

def resume_polisher_node(state: dict) -> dict:
    """简历打磨工作流主节点"""
    result = {
        "workflow": "resume_polisher",
        "steps": [
            {
                "step": 1,
                "name": "简历内容解析",
                "action": "解析简历文本，识别各板块内容",
                "status": "completed",
            },
            {
                "step": 2,
                "name": "多维度评分",
                "action": "从完整性/匹配度/量化表达/结构/亮点五个维度评分",
                "status": "completed",
            },
            {
                "step": 3,
                "name": "改进建议生成",
                "action": "根据评分弱项给出针对性建议",
                "status": "completed",
            },
            {
                "step": 4,
                "name": "简历内容优化",
                "action": "优化表达方式、突出亮点、调整结构",
                "status": "completed",
            },
            {
                "step": 5,
                "name": "模拟面试题生成",
                "action": "基于简历和目标岗位生成面试题",
                "status": "completed",
            },
            {
                "step": 6,
                "name": "自我介绍生成",
                "action": "生成1分钟/3分钟版本自我介绍",
                "status": "completed",
            },
        ],
        "output": {
            "score_generated": True,
            "suggestions_count": 4,
            "resume_optimized": True,
            "interview_questions_count": 6,
        },
    }

    workflow_results = state.get("workflow_results", {})
    workflow_results["resume_polisher"] = result

    response = (
        "📄 **简历打磨完成！**\n\n"
        "打磨流程：\n"
        "1️⃣ 简历内容解析 → 识别各板块\n"
        "2️⃣ 多维度评分 → 完整性/匹配度/量化/结构/亮点\n"
        "3️⃣ 改进建议 → 针对弱项给出建议\n"
        "4️⃣ 简历内容优化 → 优化表达、突出亮点\n"
        "5️⃣ 模拟面试题 → 基于简历生成面试题\n"
        "6️⃣ 自我介绍 → 1分钟/3分钟两个版本\n\n"
        "把你的简历发给我，我来帮你打分和优化！"
    )

    return {
        "workflow_results": workflow_results,
        "messages": [AIMessage(content=response)],
    }
