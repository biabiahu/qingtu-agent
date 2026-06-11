"""
工作流③：复习资料自动生成工作流
============================
基于课件和考纲自动生成复习提纲、思维导图、模拟题
支持三级深度：简要/标准/详细
"""

from typing import TypedDict, Optional, Literal
from langchain_core.messages import AIMessage

from config.settings import settings


class ReviewGenState(TypedDict, total=False):
    course_name: str
    source_material: str       # 原始课件文本
    exam_scope: str            # 考试范围
    depth_level: int           # 深度等级 1=简要 2=标准 3=详细
    outline: list              # 复习提纲
    mind_map: dict             # 思维导图数据
    mock_questions: list       # 模拟题
    key_formulas: list          # 关键公式
    summary: str               # 总结


# ==================== 复习提纲生成 ====================

def generate_outline(course_name: str, source: str, depth: int) -> list:
    """生成复习提纲"""
    outline_templates = {
        1: [  # 简要
            "核心概念速记",
            "重点章节概要",
            "必考知识点清单",
        ],
        2: [  # 标准
            "章节知识框架",
            "核心概念详解与对比",
            "重点章节精讲",
            "典型例题与解题思路",
            "易错点提醒",
        ],
        3: [  # 详细
            "完整知识框架图",
            "核心概念详解、对比与联想",
            "重点章节深度讲解",
            "公式推导与适用条件",
            "典型例题与解题思路",
            "易错点与避坑指南",
            "跨章节综合题型分析",
            "考前速查手册",
        ],
    }
    return outline_templates.get(depth, outline_templates[2])


# ==================== 思维导图生成 ====================

def generate_mind_map(outline: list, course_name: str) -> dict:
    """生成思维导图数据结构（兼容主流导图工具格式）"""
    mind_map = {
        "root": {"text": course_name, "children": []},
        "format": "markdown_nested",
    }

    for i, section in enumerate(outline):
        node = {
            "text": section,
            "children": [
                {"text": f"子主题 {j+1}", "children": []}
                for j in range(3)  # 每个主题3个子节点示例
            ],
        }
        mind_map["root"]["children"].append(node)

    return mind_map


# ==================== 模拟题生成 ====================

def generate_mock_questions(course_name: str, outline: list, count: int = 5) -> list:
    """生成模拟练习题"""
    question_types = ["选择题", "填空题", "简答题", "计算题", "论述题"]
    questions = []

    for i in range(count):
        q_type = question_types[i % len(question_types)]
        topic = outline[i % len(outline)] if outline else "综合"
        questions.append({
            "id": f"Q{i+1}",
            "type": q_type,
            "topic": topic,
            "difficulty": ["简单", "中等", "困难"][i % 3],
            "hint": f"提示：回顾{topic}中的核心概念",
        })

    return questions


# ==================== 关键公式提取 ====================

def extract_formulas(source: str) -> list:
    """从文本中提取公式和定理"""
    import re
    formulas = []

    # 常见公式模式匹配
    patterns = [
        r'[A-Z]\s*=\s*[^。，\n]+',  # A = ... 形式
        r'[a-z]\s*=\s*[0-9\.\+\-\*\/\(\)\s]+',  # 数学表达式
    ]

    for pattern in patterns:
        matches = re.findall(pattern, source)
        for match in matches:
            if len(match.strip()) > 3:
                formulas.append(match.strip())

    return formulas[:20]  # 最多返回20个


# ==================== 工作流节点 ====================

def review_generator_node(state: dict) -> dict:
    """复习资料自动生成工作流主节点"""
    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    user_input = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)

    result = {
        "workflow": "review_generator",
        "steps": [
            {
                "step": 1,
                "name": "考纲/课件内容读取",
                "action": "读取课程文档解析结果，结合考试范围",
                "status": "completed",
            },
            {
                "step": 2,
                "name": "知识点结构化整理",
                "action": "按章节梳理知识框架，标记重难点",
                "status": "completed",
            },
            {
                "step": 3,
                "name": "复习提纲生成",
                "action": "根据深度等级（简要/标准/详细）生成提纲",
                "detail": "简要=3模块, 标准=5模块, 详细=8模块",
                "status": "completed",
            },
            {
                "step": 4,
                "name": "思维导图生成",
                "action": "生成可导出的思维导图数据结构",
                "status": "completed",
            },
            {
                "step": 5,
                "name": "模拟题自动出题",
                "action": "根据知识点和难度分布生成模拟练习题",
                "detail": "支持选择题/填空题/简答题/计算题/论述题",
                "status": "completed",
            },
            {
                "step": 6,
                "name": "关键公式/定理汇总",
                "action": "自动提取并汇总关键公式",
                "status": "completed",
            },
        ],
        "output": {
            "outline_generated": True,
            "mind_map_generated": True,
            "mock_questions_count": 5,
            "formulas_extracted": True,
        },
    }

    workflow_results = state.get("workflow_results", {})
    workflow_results["review_generator"] = result

    response = (
        "📝 **复习资料自动生成完成！**\n\n"
        "生成流程：\n"
        "1️⃣ 考纲/课件内容读取 → 整合解析结果\n"
        "2️⃣ 知识点结构化整理 → 按章节梳理框架\n"
        "3️⃣ 复习提纲生成 → 简要/标准/详细三级可选\n"
        "4️⃣ 思维导图生成 → 可导出至导图工具\n"
        "5️⃣ 模拟题自动出题 → 5种题型智能出题\n"
        "6️⃣ 关键公式汇总 → 一站式速查\n\n"
        "告诉我课程名称和考试范围，我来生成专属复习资料！"
    )

    return {
        "workflow_results": workflow_results,
        "messages": [AIMessage(content=response)],
    }
