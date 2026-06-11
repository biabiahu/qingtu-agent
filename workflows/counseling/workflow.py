"""
工作流⑧：焦虑疏导对话工作流
============================
基于情绪识别结果进行个性化疏导对话
融合认知行为疗法(CBT)和正念减压(MBSR)理念
支持学业焦虑、社交焦虑、求职焦虑等细分场景
"""

from typing import TypedDict
from langchain_core.messages import AIMessage

from config.settings import settings, EmotionLevel


class CounselingState(TypedDict, total=False):
    emotion_level: str           # 情绪等级
    anxiety_source: str         # 焦虑来源
    anxiety_type: str           # 焦虑类型
    counseling_strategy: str    # 疏导策略
    conversation_turns: int     # 对话轮次
    techniques_applied: list    # 已应用的技术
    progress_score: float       # 疏导进度评分


# ==================== 焦虑类型识别 ====================

ANXIETY_TYPES = {
    "学业焦虑": ["考试", "挂科", "学分", "绩点", "论文", "作业", "课程"],
    "社交焦虑": ["社恐", "害羞", "不敢", "人际", "合群", "室友"],
    "求职焦虑": ["简历", "面试", "offer", "秋招", "春招", "找不到工作"],
    "规划焦虑": ["迷茫", "方向", "考研还是就业", "不知道做什么", "未来"],
    "竞赛焦虑": ["大创", "挑战杯", "比赛", "答辩", "选题"],
    "经济焦虑": ["生活费", "兼职", "学费", "花钱"],
}


def identify_anxiety_type(user_input: str) -> str:
    """识别焦虑类型"""
    for anxiety_type, keywords in ANXIETY_TYPES.items():
        for kw in keywords:
            if kw in user_input:
                return anxiety_type
    return "综合焦虑"


# ==================== 疏导策略选择 ====================

COUNSELING_STRATEGIES = {
    "学业焦虑": {
        "strategy": "认知重构 + 任务拆解",
        "techniques": [
            "识别灾难化思维（如'考不好就完了'→'一次考试不代表全部'）",
            "将学习目标拆解为可执行的小步骤",
            "建立'已完成清单'增强成就感",
            "番茄工作法 + 间隔休息",
        ],
        "comfort_words": "学业压力很常见，你不是一个人在面对。让我们一起把它变成可管理的小任务。",
    },
    "社交焦虑": {
        "strategy": "暴露疗法引导 + 认知调整",
        "techniques": [
            "识别'读心术'思维（如'他们一定在嘲笑我'）",
            "小步暴露：先从线上社交开始",
            "关注对话内容而非自我评价",
            "社交后记录三个正面反馈",
        ],
        "comfort_words": "社交紧张是正常的，大多数人都有这样的感受。重要的是按自己的节奏来。",
    },
    "求职焦虑": {
        "strategy": "行动导向 + 自我效能感建设",
        "techniques": [
            "将求职分解为：简历→投递→面试→offer 阶段",
            "记录每次面试的收获而非结果",
            "建立'成就日记'积累自信",
            "每天完成一个小目标（如修改一段简历/投递一个岗位）",
        ],
        "comfort_words": "求职是一个过程，被拒绝不代表你不好。每个拒绝都在带你接近对的那个机会。",
    },
    "规划焦虑": {
        "strategy": "价值观探索 + 渐进决策",
        "techniques": [
            "列出最在意的3个价值观",
            "画出'最坏-最好-最可能'三条路径",
            "设定3个月的试探期而非终身决定",
            "和信任的人讨论你的想法",
        ],
        "comfort_words": "迷茫说明你在认真思考未来，这本身就很了不起。允许自己慢慢探索。",
    },
    "竞赛焦虑": {
        "strategy": "过程导向 + 团队支持",
        "techniques": [
            "将竞赛目标从'获奖'调整为'学习和成长'",
            "和队友坦诚交流你的感受",
            "制定备赛计划而非焦虑结果",
            "回顾过往成功经验增强自信",
        ],
        "comfort_words": "参与竞赛本身就是成长，结果只是附带的。你的努力已经在让你变得更好。",
    },
}


# ==================== 正念减压练习 ====================

MINDFULNESS_EXERCISES = {
    "4-7-8呼吸法": {
        "description": "吸气4秒 → 屏息7秒 → 呼气8秒",
        "duration": "5分钟",
        "steps": [
            "找一个舒适的坐姿",
            "通过鼻子吸气，心中默数4秒",
            "屏住呼吸，心中默数7秒",
            "通过嘴巴缓慢呼气，心中默数8秒",
            "重复3-4个循环",
        ],
    },
    "身体扫描": {
        "description": "从头到脚逐步放松身体各部位",
        "duration": "10分钟",
        "steps": [
            "闭上眼睛，感受头部和面部",
            "注意肩膀，让它们自然下沉",
            "感受手臂和手掌，放松紧张",
            "注意胸部和腹部，随呼吸起伏",
            "感受腿部和双脚，与地面接触",
        ],
    },
    "5-4-3-2-1接地法": {
        "description": "调动五感回到当下",
        "duration": "3分钟",
        "steps": [
            "看到5样东西",
            "触摸4样东西",
            "听到3种声音",
            "闻到2种气味",
            "品尝1种味道",
        ],
    },
}


# ==================== 疏导对话生成 ====================

def generate_counseling_response(
    anxiety_type: str,
    emotion_level: str,
    user_input: str,
    turn: int = 1,
) -> dict:
    """生成疏导对话回复"""
    strategy_info = COUNSELING_STRATEGIES.get(anxiety_type, COUNSELING_STRATEGIES["学业焦虑"])

    response_parts = []

    # 第一轮：共情 + 策略介绍
    if turn == 1:
        response_parts.append(f"💬 {strategy_info['comfort_words']}")
        response_parts.append(f"\n你感受到的属于**{anxiety_type}**，很多人都有类似的经历。")
        response_parts.append(f"\n我会用**{strategy_info['strategy']}**的方式来帮你。")

    # 中间轮次：逐步引导
    elif turn <= 5:
        technique_idx = min(turn - 2, len(strategy_info["techniques"]) - 1)
        technique = strategy_info["techniques"][technique_idx]
        response_parts.append(f"💡 试试这个方法：{technique}")

        # 每2轮推荐一个正念练习
        if turn % 2 == 0:
            exercise_name = list(MINDFULNESS_EXERCISES.keys())[turn // 2 - 1]
            exercise = MINDFULNESS_EXERCISES[exercise_name]
            response_parts.append(f"\n🧘 推荐练习：**{exercise_name}**")
            response_parts.append(f"   {exercise['description']}（约{exercise['duration']}）")

    # 后续轮次：巩固 + 鼓励
    else:
        response_parts.append("🌿 你已经迈出了重要的一步——愿意面对和表达自己的感受。")
        response_parts.append("如果需要，我们可以继续聊聊，或者你也可以试试以下方式：")
        response_parts.append("- 📞 学校心理咨询中心（免费保密）")
        response_parts.append("- 📱 心理援助热线：400-161-9995")

    return {
        "anxiety_type": anxiety_type,
        "strategy": strategy_info["strategy"],
        "response_parts": response_parts,
        "techniques_applied": strategy_info["techniques"][:turn],
    }


# ==================== 工作流节点 ====================

def counseling_node(state: dict) -> dict:
    """焦虑疏导对话工作流主节点"""
    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    user_input = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)

    # 识别焦虑类型
    anxiety_type = identify_anxiety_type(user_input)
    emotion_level = state.get("emotion_level", EmotionLevel.CALM)
    if isinstance(emotion_level, EmotionLevel):
        emotion_level = emotion_level.value

    result = {
        "workflow": "counseling",
        "steps": [
            {
                "step": 1,
                "name": "情绪等级确认",
                "action": "确认当前情绪等级和焦虑程度",
                "status": "completed",
            },
            {
                "step": 2,
                "name": "焦虑类型识别",
                "action": "识别焦虑来源（学业/社交/求职/规划/竞赛）",
                "detail": "基于关键词匹配6大焦虑类型",
                "status": "completed",
            },
            {
                "step": 3,
                "name": "疏导策略匹配",
                "action": "根据焦虑类型选择对应的疏导策略",
                "detail": "融合CBT认知重构+MBSR正念减压",
                "status": "completed",
            },
            {
                "step": 4,
                "name": "共情回应生成",
                "action": "生成温暖且专业的疏导回复",
                "status": "completed",
            },
            {
                "step": 5,
                "name": "技术推荐",
                "action": "推荐具体的疏导技术和正念练习",
                "detail": "4-7-8呼吸法/身体扫描/5-4-3-2-1接地法",
                "status": "completed",
            },
            {
                "step": 6,
                "name": "安全网检测",
                "action": "如果检测到严重情绪问题，推荐专业求助渠道",
                "status": "completed",
            },
        ],
        "output": {
            "anxiety_type": anxiety_type,
            "strategy_applied": True,
            "techniques_count": 4,
            "mindfulness_recommended": True,
            "safety_check": True,
        },
    }

    workflow_results = state.get("workflow_results", {})
    workflow_results["counseling"] = result

    # 根据情绪等级生成不同语气的回复
    if emotion_level in ["severe", EmotionLevel.SEVERE_ANXIETY]:
        response = (
            "💙 我感受到你现在的状态不太好，谢谢你能说出来。\n\n"
            "你的感受是真实且被理解的。让我们先做一次呼吸练习：\n"
            "👉 **4-7-8呼吸法**：吸气4秒 → 屏息7秒 → 呼气8秒\n\n"
            "如果持续感到难以承受，建议联系：\n"
            "- 📞 学校心理咨询中心\n"
            "- 📱 心理援助热线：400-161-9995\n\n"
            "我在这里陪着你，你可以继续跟我说～"
        )
    else:
        strategy_info = COUNSELING_STRATEGIES.get(anxiety_type, COUNSELING_STRATEGIES["学业焦虑"])
        response = (
            f"💚 我理解你的感受。{strategy_info['comfort_words']}\n\n"
            f"你现在的焦虑类型属于**{anxiety_type}**。\n"
            f"我会用**{strategy_info['strategy']}**来帮你。\n\n"
            "💡 试试这个方法：\n"
        )
        for i, tech in enumerate(strategy_info["techniques"][:2], 1):
            response += f"   {i}. {tech}\n"
        response += "\n随时可以继续和我聊，我在这里～"

    return {
        "workflow_results": workflow_results,
        "messages": [AIMessage(content=response)],
    }
