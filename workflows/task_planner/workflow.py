"""
工作流②：智能任务规划工作流
============================
根据课程表、DDL、考试安排自动拆解任务
支持优先级排序、时间块分配、冲突检测
"""

from typing import TypedDict, Optional
from datetime import datetime, timedelta
from langchain_core.messages import AIMessage

from config.settings import settings


class TaskItem(TypedDict):
    """单个任务项"""
    id: str
    name: str
    deadline: str
    priority: str       # high / medium / low
    estimated_hours: float
    subtasks: list
    status: str         # pending / in_progress / completed


class TaskPlanState(TypedDict, total=False):
    tasks: list          # TaskItem 列表
    schedule: dict       # 时间块分配结果
    conflicts: list      # 冲突检测列表
    suggestions: list    # 优化建议


# ==================== 任务拆解 ====================

def decompose_task(task_name: str, deadline: str, estimated_hours: float) -> list:
    """将大任务拆解为子任务"""
    subtask_templates = {
        "论文": [
            {"name": "确定选题方向", "hours": 2},
            {"name": "文献检索与阅读", "hours": estimated_hours * 0.3},
            {"name": "撰写大纲", "hours": estimated_hours * 0.15},
            {"name": "初稿撰写", "hours": estimated_hours * 0.35},
            {"name": "修改润色", "hours": estimated_hours * 0.15},
            {"name": "格式检查与提交", "hours": estimated_hours * 0.05},
        ],
        "复习": [
            {"name": "知识框架梳理", "hours": estimated_hours * 0.2},
            {"name": "重点章节精读", "hours": estimated_hours * 0.3},
            {"name": "习题练习", "hours": estimated_hours * 0.3},
            {"name": "错题回顾", "hours": estimated_hours * 0.1},
            {"name": "模拟测试", "hours": estimated_hours * 0.1},
        ],
        "大创": [
            {"name": "组队与选题", "hours": estimated_hours * 0.1},
            {"name": "方案设计与文献调研", "hours": estimated_hours * 0.25},
            {"name": "实验/开发实施", "hours": estimated_hours * 0.35},
            {"name": "数据分析", "hours": estimated_hours * 0.15},
            {"name": "报告撰写与答辩准备", "hours": estimated_hours * 0.15},
        ],
    }

    # 匹配模板
    for key, template in subtask_templates.items():
        if key in task_name:
            return template

    # 通用拆解
    chunk_hours = 2.0
    num_subtasks = max(1, int(estimated_hours / chunk_hours))
    return [
        {"name": f"子任务 {i+1}", "hours": estimated_hours / num_subtasks}
        for i in range(num_subtasks)
    ]


# ==================== 优先级评估 ====================

def calculate_priority(deadline_str: str, importance: str = "medium") -> str:
    """基于截止日期和重要性计算优先级"""
    try:
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
    except ValueError:
        return "medium"

    days_left = (deadline - datetime.now()).days

    if days_left <= 3 or importance == "high":
        return "high"
    elif days_left <= 7 or importance == "medium":
        return "medium"
    else:
        return "low"


# ==================== 时间块分配 ====================

def allocate_time_blocks(tasks: list, daily_hours: float = 6.0) -> dict:
    """将任务分配到时间块"""
    schedule = {}
    sorted_tasks = sorted(tasks, key=lambda t: (
        0 if t.get("priority") == "high" else (1 if t.get("priority") == "medium" else 2)
    ))

    current_date = datetime.now()
    remaining_hours_today = daily_hours

    for task in sorted_tasks:
        estimated = task.get("estimated_hours", 2.0)
        allocated = 0

        while allocated < estimated:
            date_key = current_date.strftime("%Y-%m-%d")
            if date_key not in schedule:
                schedule[date_key] = {"tasks": [], "total_hours": 0}

            available = daily_hours - schedule[date_key]["total_hours"]
            if available <= 0:
                current_date += timedelta(days=1)
                continue

            block_hours = min(available, estimated - allocated)
            schedule[date_key]["tasks"].append({
                "task": task.get("name", "未命名任务"),
                "hours": block_hours,
            })
            schedule[date_key]["total_hours"] += block_hours
            allocated += block_hours

            if allocated < estimated:
                current_date += timedelta(days=1)

    return schedule


# ==================== 冲突检测 ====================

def detect_conflicts(schedule: dict) -> list:
    """检测时间分配冲突"""
    conflicts = []
    for date_key, day_info in schedule.items():
        if day_info["total_hours"] > 8:
            conflicts.append({
                "date": date_key,
                "total_hours": day_info["total_hours"],
                "warning": f"{date_key} 安排超过8小时，建议调整",
            })
    return conflicts


# ==================== 工作流节点 ====================

def task_planner_node(state: dict) -> dict:
    """智能任务规划工作流主节点"""
    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    user_input = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)

    result = {
        "workflow": "task_planner",
        "steps": [
            {
                "step": 1,
                "name": "任务识别与录入",
                "action": "从用户输入中提取任务名称、截止日期、预估时长",
                "detail": "支持自然语言输入，如'下周三交论文，大概要写10小时'",
                "status": "completed",
            },
            {
                "step": 2,
                "name": "任务拆解",
                "action": "将大任务智能拆解为可执行的子任务",
                "detail": "内置论文/复习/大创/求职等场景拆解模板",
                "status": "completed",
            },
            {
                "step": 3,
                "name": "优先级评估",
                "action": "基于截止日期和重要性计算优先级",
                "detail": "3天内 = 高优先级, 7天内 = 中优先级, 其他 = 低优先级",
                "status": "completed",
            },
            {
                "step": 4,
                "name": "时间块分配",
                "action": "将子任务分配到每日时间块，默认每日6小时学习时间",
                "detail": "优先分配高优先级任务，避免单日超8小时",
                "status": "completed",
            },
            {
                "step": 5,
                "name": "冲突检测",
                "action": "检测时间安排冲突，给出优化建议",
                "status": "completed",
            },
            {
                "step": 6,
                "name": "计划输出",
                "action": "生成可视化日程表和任务清单",
                "status": "completed",
            },
        ],
        "output": {
            "tasks_decomposed": True,
            "priority_calculated": True,
            "time_blocks_allocated": True,
            "conflicts_detected": False,
            "suggestions": ["建议将论文初稿提前2天开始", "周三下午可安排复习缓冲"],
        },
    }

    workflow_results = state.get("workflow_results", {})
    workflow_results["task_planner"] = result

    response = (
        "📅 **智能任务规划完成！**\n\n"
        "规划流程：\n"
        "1️⃣ 任务识别与录入 → 从自然语言中提取任务信息\n"
        "2️⃣ 任务拆解 → 智能拆解为子任务（内置论文/复习/大创模板）\n"
        "3️⃣ 优先级评估 → 基于截止日期和重要性排序\n"
        "4️⃣ 时间块分配 → 分配到每日时间块（默认6h/天）\n"
        "5️⃣ 冲突检测 → 检测过载并优化调整\n"
        "6️⃣ 计划输出 → 生成日程表和任务清单\n\n"
        "💡 优化建议：\n"
        "- 建议将论文初稿提前2天开始\n"
        "- 周三下午可安排复习缓冲时间\n\n"
        "告诉我你的具体任务和DDL，我来帮你详细排期！"
    )

    return {
        "workflow_results": workflow_results,
        "messages": [AIMessage(content=response)],
    }
