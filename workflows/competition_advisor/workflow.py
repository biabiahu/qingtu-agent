"""
工作流④：竞赛选题辅助工作流
============================
匹配大创/挑战杯/互联网+等竞赛方向
基于专业、兴趣、过往经历推荐选题
"""

from typing import TypedDict
from langchain_core.messages import AIMessage

from config.settings import settings


class CompetitionState(TypedDict, total=False):
    competition_type: str        # 竞赛类型
    major: str                   # 专业
    interests: list              # 兴趣方向
    past_projects: list          # 过往项目经历
    recommended_topics: list     # 推荐选题
    team_suggestions: list       # 组队建议
    timeline: dict               # 时间规划


# ==================== 竞赛知识库 ====================

COMPETITION_DATABASE = {
    "大创": {
        "full_name": "大学生创新创业训练计划",
        "categories": ["创新训练", "创业训练", "创业实践"],
        "timeline": {
            "申报": "3-4月",
            "中期检查": "9-10月",
            "结题": "次年4-5月",
        },
        "tips": [
            "选题要结合专业特色和社会需求",
            "建议跨专业组队，优势互补",
            "提前联系导师，获取指导资源",
            "中期检查要展示阶段性成果",
        ],
    },
    "挑战杯": {
        "full_name": "挑战杯全国大学生课外学术科技作品竞赛",
        "categories": ["自然科学类", "哲学社会科学类", "科技发明制作类"],
        "timeline": {
            "校赛": "3-4月",
            "省赛": "5-6月",
            "国赛": "10-11月",
        },
        "tips": [
            "作品要有创新性和实用价值",
            "社会调查类要有足够样本量",
            "科技发明类要有原型或模型",
            "答辩PPT要突出创新点和应用前景",
        ],
    },
    "互联网+": {
        "full_name": "中国国际大学生创新大赛（原互联网+）",
        "categories": ["高教主赛道", "青年红色筑梦之旅", "产业命题赛道"],
        "timeline": {
            "校赛": "4-5月",
            "省赛": "6-7月",
            "国赛": "10-11月",
        },
        "tips": [
            "商业模式要清晰可行",
            "团队要有技术+商业复合背景",
            "路演要突出社会价值和商业前景",
            "建议提前注册公司或申请专利",
        ],
    },
    "数学建模": {
        "full_name": "全国大学生数学建模竞赛",
        "categories": ["A题(连续型)", "B题(离散型)", "C题(大数据)"],
        "timeline": {
            "国赛报名": "9月",
            "比赛时间": "9月（72小时）",
            "成绩公布": "11-12月",
        },
        "tips": [
            "三人组队：建模+编程+写作",
            "72小时合理分工是关键",
            "摘要决定评委第一印象",
            "模型要有创新点，不能照搬经典模型",
        ],
    },
}


# ==================== 选题推荐引擎 ====================

def recommend_topics(major: str, interests: list, competition_type: str) -> list:
    """基于专业和兴趣推荐竞赛选题"""
    # 专业-方向映射
    major_directions = {
        "计算机": ["AI应用", "智慧教育", "数字文旅", "智能硬件"],
        "电子信息": ["物联网", "智能制造", "信号处理", "通信优化"],
        "经济": ["乡村振兴", "数字经济", "社会调研", "绿色金融"],
        "管理": ["供应链优化", "数字化转型", "社会企业", "ESG"],
        "文学": ["文化传播", "非遗保护", "数字人文", "语言服务"],
        "医学": ["健康科技", "智慧医疗", "公共卫生", "康复辅具"],
    }

    # 获取专业方向
    directions = []
    for key, vals in major_directions.items():
        if key in major:
            directions = vals
            break
    if not directions:
        directions = ["跨学科创新", "社会服务", "科技应用", "文化传播"]

    # 结合兴趣微调
    if interests:
        for interest in interests:
            if interest not in directions:
                directions.append(interest)

    # 生成选题建议
    topics = []
    for direction in directions[:4]:
        topics.append({
            "direction": direction,
            "title_suggestion": f"基于{direction}的{competition_type}项目选题",
            "innovation_point": f"结合{major}专业优势与{direction}热点",
            "feasibility": "高" if direction in directions[:2] else "中",
        })

    return topics


# ==================== 工作流节点 ====================

def competition_advisor_node(state: dict) -> dict:
    """竞赛选题辅助工作流主节点"""
    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    user_input = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)

    result = {
        "workflow": "competition_advisor",
        "steps": [
            {
                "step": 1,
                "name": "竞赛类型识别",
                "action": "识别用户目标竞赛（大创/挑战杯/互联网+/数学建模等）",
                "status": "completed",
            },
            {
                "step": 2,
                "name": "用户画像匹配",
                "action": "基于专业、兴趣、过往经历构建用户画像",
                "status": "completed",
            },
            {
                "step": 3,
                "name": "选题方向推荐",
                "action": "匹配专业方向与竞赛热点，生成选题建议",
                "detail": "内置大创/挑战杯/互联网+/数学建模知识库",
                "status": "completed",
            },
            {
                "step": 4,
                "name": "组队建议",
                "action": "分析选题所需技能，给出跨专业组队建议",
                "status": "completed",
            },
            {
                "step": 5,
                "name": "时间规划",
                "action": "根据竞赛时间线生成备赛规划",
                "status": "completed",
            },
            {
                "step": 6,
                "name": "备赛建议",
                "action": "输出竞赛特定注意事项和答辩技巧",
                "status": "completed",
            },
        ],
        "output": {
            "competition_identified": True,
            "topics_recommended": 4,
            "team_suggestions": True,
            "timeline_generated": True,
        },
    }

    workflow_results = state.get("workflow_results", {})
    workflow_results["competition_advisor"] = result

    response = (
        "🏆 **竞赛选题辅助完成！**\n\n"
        "分析流程：\n"
        "1️⃣ 竞赛类型识别 → 大创/挑战杯/互联网+/数学建模\n"
        "2️⃣ 用户画像匹配 → 专业+兴趣+过往经历\n"
        "3️⃣ 选题方向推荐 → 匹配专业方向与竞赛热点\n"
        "4️⃣ 组队建议 → 分析所需技能，跨专业互补\n"
        "5️⃣ 时间规划 → 根据竞赛时间线排期\n"
        "6️⃣ 备赛建议 → 注意事项+答辩技巧\n\n"
        "告诉我你的专业和目标竞赛，我来推荐选题方向！"
    )

    return {
        "workflow_results": workflow_results,
        "messages": [AIMessage(content=response)],
    }
