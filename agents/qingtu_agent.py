"""
青途 Agent - 核心 Agent 定义
============================
基于 LangGraph 的 Stateful Agent，调度九大工作流模块
支持多轮对话、上下文记忆、情绪感知、个性化推荐
"""

from typing import TypedDict, Literal, Optional, Annotated
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from config.settings import settings, EmotionLevel, UserStage


# ==================== 状态定义 ====================

class QingtuState(TypedDict, total=False):
    """青途 Agent 全局状态"""
    # 用户信息
    user_id: str
    user_name: str
    user_stage: UserStage
    university: str
    major: str
    grade: int

    # 对话上下文
    messages: list
    current_intent: str  # 当前用户意图

    # 情绪状态
    emotion_level: EmotionLevel
    emotion_score: float  # 0.0 ~ 1.0
    emotion_source: str  # 情绪来源描述

    # 工作流输出
    workflow_results: dict

    # 成长档案
    growth_archive: dict


# ==================== 意图识别 ====================

INTENT_MAP = {
    "course_parse": ["解析课件", "整理课件", "提取知识点", "课件整理", "PDF解析"],
    "task_plan": ["规划任务", "安排日程", "DDL提醒", "考试安排", "时间规划"],
    "review_gen": ["复习资料", "复习提纲", "生成笔记", "知识总结", "考点整理"],
    "competition": ["竞赛选题", "大创选题", "挑战杯", "互联网+", "竞赛方向"],
    "resume": ["简历修改", "简历打磨", "求职简历", "模拟面试", "简历优化"],
    "edu_parse": ["培养方案", "学分查询", "选课建议", "教务通知", "考证规划"],
    "emotion_detect": ["我很焦虑", "压力大", "心情不好", "情绪识别"],
    "counseling": ["聊聊", "倾诉", "心理疏导", "焦虑疏导", "不开心"],
    "growth_archive": ["成长档案", "学习记录", "进度查看", "成长轨迹"],
}


def detect_intent(user_input: str) -> str:
    """基于关键词的意图识别（可替换为 LLM 意图分类）"""
    user_input_lower = user_input.lower()
    for intent, keywords in INTENT_MAP.items():
        for kw in keywords:
            if kw in user_input_lower:
                return intent
    return "general_chat"


# ==================== 节点函数 ====================

def intent_recognition(state: QingtuState) -> dict:
    """节点：意图识别"""
    last_message = state.get("messages", [])[-1] if state.get("messages") else ""
    if isinstance(last_message, HumanMessage):
        user_input = last_message.content
    elif isinstance(last_message, str):
        user_input = last_message
    else:
        user_input = str(last_message)

    intent = detect_intent(user_input)
    return {"current_intent": intent}


def emotion_check(state: QingtuState) -> dict:
    """节点：情绪预检 - 检测用户输入中的情绪信号"""
    last_message = state.get("messages", [])[-1] if state.get("messages") else ""
    if isinstance(last_message, HumanMessage):
        user_input = last_message.content
    elif isinstance(last_message, str):
        user_input = last_message
    else:
        user_input = str(last_message)

    # 关键词情绪检测
    anxiety_keywords = settings.emotion.anxiety_keywords
    hit_count = sum(1 for kw in anxiety_keywords if kw in user_input)
    emotion_score = min(hit_count / 5.0, 1.0)

    if emotion_score >= settings.emotion.severe_threshold:
        emotion_level = EmotionLevel.SEVERE_ANXIETY
    elif emotion_score >= settings.emotion.moderate_threshold:
        emotion_level = EmotionLevel.MODERATE_ANXIETY
    elif emotion_score >= settings.emotion.mild_threshold:
        emotion_level = EmotionLevel.MILD_ANXIETY
    else:
        emotion_level = EmotionLevel.CALM

    return {
        "emotion_score": emotion_score,
        "emotion_level": emotion_level,
        "emotion_source": user_input if emotion_score > 0 else "",
    }


def route_by_intent(state: QingtuState) -> str:
    """条件路由：根据意图分发到对应工作流"""
    intent = state.get("current_intent", "general_chat")
    emotion_level = state.get("emotion_level", EmotionLevel.CALM)

    # 如果检测到中重度焦虑，优先进入疏导流程
    if emotion_level in [EmotionLevel.MODERATE_ANXIETY, EmotionLevel.SEVERE_ANXIETY]:
        return "counseling"

    # 意图路由
    route_map = {
        "course_parse": "course_parser",
        "task_plan": "task_planner",
        "review_gen": "review_generator",
        "competition": "competition_advisor",
        "resume": "resume_polisher",
        "edu_parse": "edu_parser",
        "emotion_detect": "emotion_detector",
        "counseling": "counseling",
        "growth_archive": "growth_archive",
    }
    return route_map.get(intent, "general_chat")


def general_chat(state: QingtuState) -> dict:
    """节点：通用对话"""
    system_prompt = f"""你是「青途 Agent」，一位温暖、专业的大学生成长伙伴。
你了解高校生活的方方面面，能提供学业、规划、心理等多方面支持。
当前用户阶段：{state.get('user_stage', '未知')}
当前情绪状态：{state.get('emotion_level', '平静')}
请用简洁友好的语言回应用户。"""

    messages = [SystemMessage(content=system_prompt)] + state.get("messages", [])
    llm = ChatOpenAI(
        model=settings.llm.model_name,
        temperature=settings.llm.temperature,
        api_key=settings.llm.api_key,
        base_url=settings.llm.base_url,
    )
    response = llm.invoke(messages)
    return {"messages": [response]}


def update_archive(state: QingtuState) -> dict:
    """节点：更新成长档案"""
    archive = state.get("growth_archive", {})
    intent = state.get("current_intent", "unknown")

    # 记录本次交互
    interaction = {
        "intent": intent,
        "emotion_level": state.get("emotion_level", EmotionLevel.CALM).value,
    }
    if "interactions" not in archive:
        archive["interactions"] = []
    archive["interactions"].append(interaction)

    return {"growth_archive": archive}


# ==================== 工作流图构建 ====================

def build_qingtu_graph() -> StateGraph:
    """构建青途 Agent 主工作流图"""
    graph = StateGraph(QingtuState)

    # 添加节点
    graph.add_node("intent_recognition", intent_recognition)
    graph.add_node("emotion_check", emotion_check)
    graph.add_node("general_chat", general_chat)
    graph.add_node("update_archive", update_archive)

    # 导入各工作流节点（延迟导入避免循环依赖）
    from workflows.course_parser.workflow import course_parser_node
    from workflows.task_planner.workflow import task_planner_node
    from workflows.review_generator.workflow import review_generator_node
    from workflows.competition_advisor.workflow import competition_advisor_node
    from workflows.resume_polisher.workflow import resume_polisher_node
    from workflows.edu_parser.workflow import edu_parser_node
    from workflows.emotion_detector.workflow import emotion_detector_node
    from workflows.counseling.workflow import counseling_node
    from workflows.growth_archive.workflow import growth_archive_node

    graph.add_node("course_parser", course_parser_node)
    graph.add_node("task_planner", task_planner_node)
    graph.add_node("review_generator", review_generator_node)
    graph.add_node("competition_advisor", competition_advisor_node)
    graph.add_node("resume_polisher", resume_polisher_node)
    graph.add_node("edu_parser", edu_parser_node)
    graph.add_node("emotion_detector", emotion_detector_node)
    graph.add_node("counseling", counseling_node)
    graph.add_node("growth_archive", growth_archive_node)

    # 设置入口
    graph.set_entry_point("intent_recognition")

    # 意图识别 → 情绪预检
    graph.add_edge("intent_recognition", "emotion_check")

    # 情绪预检 → 条件路由到各工作流
    graph.add_conditional_edges(
        "emotion_check",
        route_by_intent,
        {
            "course_parser": "course_parser",
            "task_planner": "task_planner",
            "review_generator": "review_generator",
            "competition_advisor": "competition_advisor",
            "resume_polisher": "resume_polisher",
            "edu_parser": "edu_parser",
            "emotion_detector": "emotion_detector",
            "counseling": "counseling",
            "growth_archive": "growth_archive",
            "general_chat": "general_chat",
        },
    )

    # 各工作流 → 更新档案
    for node_name in [
        "course_parser", "task_planner", "review_generator",
        "competition_advisor", "resume_polisher", "edu_parser",
        "emotion_detector", "counseling", "growth_archive",
        "general_chat",
    ]:
        graph.add_edge(node_name, "update_archive")

    # 更新档案 → 结束
    graph.add_edge("update_archive", END)

    return graph


# ==================== Agent 类 ====================

class QingtuAgent:
    """青途 Agent 核心类"""

    def __init__(self, user_id: str = "default", user_name: str = "同学"):
        self.user_id = user_id
        self.user_name = user_name
        self.graph = build_qingtu_graph()
        self.compiled = self.graph.compile()
        self.state = QingtuState(
            user_id=user_id,
            user_name=user_name,
            user_stage=UserStage.FRESHMAN,
            university="",
            major="",
            grade=1,
            messages=[],
            current_intent="",
            emotion_level=EmotionLevel.CALM,
            emotion_score=0.0,
            emotion_source="",
            workflow_results={},
            growth_archive={"interactions": []},
        )

    def chat(self, user_input: str) -> str:
        """主对话入口"""
        self.state["messages"] = self.state.get("messages", []) + [
            HumanMessage(content=user_input)
        ]
        result = self.compiled.invoke(self.state)
        self.state.update(result)

        # 获取最后一条 AI 消息
        messages = result.get("messages", [])
        for msg in reversed(messages):
            if isinstance(msg, AIMessage):
                return msg.content
        return "收到，我会帮你处理的～"

    def set_user_profile(self, stage: UserStage, university: str,
                         major: str, grade: int):
        """设置用户画像"""
        self.state["user_stage"] = stage
        self.state["university"] = university
        self.state["major"] = major
        self.state["grade"] = grade

    def get_emotion_status(self) -> dict:
        """获取当前情绪状态"""
        return {
            "level": self.state.get("emotion_level", EmotionLevel.CALM).value,
            "score": self.state.get("emotion_score", 0.0),
            "source": self.state.get("emotion_source", ""),
        }

    def get_growth_archive(self) -> dict:
        """获取成长档案"""
        return self.state.get("growth_archive", {})
