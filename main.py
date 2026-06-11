"""
青途 Agent - 主入口
============================
启动青途 Agent 工作流编排引擎
支持 CLI 交互模式和 API 服务模式
"""

import sys
import json
from agents.qingtu_agent import QingtuAgent
from config.settings import settings, UserStage


def print_banner():
    """打印启动横幅"""
    banner = f"""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║     🌿 青 途 Agent 🌿                               ║
║     面向在校大学生的全周期成长协同智能体             ║
║                                                      ║
║     学业效率调度 + 青年情绪陪伴 · 双驱动            ║
║     v{settings.app_version}                                        ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
    """
    print(banner)


def print_help():
    """打印帮助信息"""
    help_text = """
📌 可用命令：
  /help        - 显示帮助信息
  /profile     - 设置用户画像（年级/专业/学校）
  /emotion     - 查看当前情绪状态
  /archive     - 查看成长档案
  /workflows   - 查看所有工作流
  /demo        - 运行演示模式
  /quit        - 退出

📌 九大工作流：
  ① 课程文档解析  - 上传课件，自动提取知识结构
  ② 智能任务规划  - 输入DDL，自动拆解排期
  ③ 复习资料生成  - 指定课程，生成提纲和模拟题
  ④ 竞赛选题辅助  - 说出专业，推荐大创/挑战杯方向
  ⑤ 简历打磨      - 发送简历，多维度评分优化
  ⑥ 教务文件解读  - 培养方案/选课/考证一站式解读
  ⑦ 语音情绪识别  - 语音或文字感知情绪状态
  ⑧ 焦虑疏导对话  - 焦虑时随时倾诉，获取专业疏导
  ⑨ 成长档案可视化 - 查看四年成长轨迹和技能图谱

📌 示例对话：
  "帮我解析这学期的课件"
  "下周三交论文，大概要写10小时"
  "生成数据结构的复习提纲"
  "我是计算机专业，推荐大创选题"
  "帮我看看简历有什么可以改进的"
  "我最近压力好大"
    """
    print(help_text)


def run_demo(agent: QingtuAgent):
    """运行演示模式 - 展示所有工作流"""
    demo_inputs = [
        "帮我解析课件，提取知识点",
        "下周三交论文，帮我规划一下",
        "生成复习资料和模拟题",
        "我是计算机专业，推荐竞赛选题",
        "帮我打磨简历，申请开发岗位",
        "帮我解读培养方案和考证规划",
        "检测一下我现在的情绪状态",
        "我最近考试压力好大，很焦虑",
        "查看我的成长档案",
    ]

    print("\n🎭 ===== 演示模式 ===== 🎭\n")
    print("依次展示九大工作流的运行效果...\n")

    for i, user_input in enumerate(demo_inputs, 1):
        print(f"{'='*60}")
        print(f"📝 用户输入: {user_input}")
        print(f"{'─'*60}")

        try:
            response = agent.chat(user_input)
            print(f"🤖 青途回复:\n{response}")
        except Exception as e:
            print(f"⚠️ 工作流执行提示: {e}")
            print(f"🤖 青途回复: [工作流{i}已触发，请配置LLM API Key以获取完整回复]")

        print()

    # 输出情绪状态
    print(f"{'='*60}")
    print("📊 当前情绪状态:")
    emotion = agent.get_emotion_status()
    print(json.dumps(emotion, ensure_ascii=False, indent=2))

    # 输出工作流执行记录
    print(f"\n📋 工作流执行记录:")
    for wf_name, wf_result in agent.state.get("workflow_results", {}).items():
        steps = wf_result.get("steps", [])
        print(f"  {wf_name}: {len(steps)} 个步骤 ✓")

    print(f"\n🎭 ===== 演示结束 ===== 🎭\n")


def main():
    """主函数"""
    print_banner()

    # 初始化 Agent
    agent = QingtuAgent(user_id="demo_user", user_name="同学")
    print("✅ 青途 Agent 已启动！\n")
    print("输入 /help 查看帮助，输入 /demo 运行演示，或直接开始对话")
    print("输入 /quit 退出\n")

    while True:
        try:
            user_input = input("👤 你: ").strip()

            if not user_input:
                continue

            # 命令处理
            if user_input == "/quit":
                print("👋 再见，祝学业顺利！")
                break
            elif user_input == "/help":
                print_help()
                continue
            elif user_input == "/demo":
                run_demo(agent)
                continue
            elif user_input == "/profile":
                print("\n📋 设置用户画像:")
                university = input("  学校: ").strip()
                major = input("  专业: ").strip()
                grade = int(input("  年级(1-4): ").strip() or "1")
                stage_map = {1: UserStage.FRESHMAN, 2: UserStage.SOPHOMORE,
                             3: UserStage.JUNIOR, 4: UserStage.SENIOR}
                agent.set_user_profile(
                    stage=stage_map.get(grade, UserStage.FRESHMAN),
                    university=university,
                    major=major,
                    grade=grade,
                )
                print("✅ 用户画像已更新！\n")
                continue
            elif user_input == "/emotion":
                emotion = agent.get_emotion_status()
                print(f"\n📊 当前情绪状态: {json.dumps(emotion, ensure_ascii=False, indent=2)}\n")
                continue
            elif user_input == "/archive":
                archive = agent.get_growth_archive()
                print(f"\n📚 成长档案: {json.dumps(archive, ensure_ascii=False, indent=2)}\n")
                continue
            elif user_input == "/workflows":
                print("\n🔄 九大工作流:")
                workflows = [
                    "① 课程文档解析", "② 智能任务规划", "③ 复习资料生成",
                    "④ 竞赛选题辅助", "⑤ 简历打磨", "⑥ 教务文件解读",
                    "⑦ 语音情绪识别", "⑧ 焦虑疏导对话", "⑨ 成长档案可视化",
                ]
                for wf in workflows:
                    print(f"  {wf}")
                print()
                continue

            # 正常对话
            response = agent.chat(user_input)
            print(f"\n🤖 青途: {response}\n")

        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"\n⚠️ 出错了: {e}\n")
            continue


if __name__ == "__main__":
    main()
