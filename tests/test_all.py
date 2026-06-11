"""
青途 Agent - 测试用例
============================
测试九大工作流和核心Agent功能
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.qingtu_agent import QingtuAgent, detect_intent, build_qingtu_graph
from config.settings import settings, EmotionLevel, UserStage


class TestQingtuAgent:
    """青途 Agent 核心功能测试"""

    def setup_method(self):
        """测试初始化"""
        self.agent = QingtuAgent(user_id="test_user", user_name="测试同学")

    def test_agent_initialization(self):
        """测试 Agent 初始化"""
        assert self.agent.user_id == "test_user"
        assert self.agent.user_name == "测试同学"
        assert self.agent.state.get("emotion_level") == EmotionLevel.CALM
        print("✅ Agent 初始化测试通过")

    def test_user_profile_setting(self):
        """测试用户画像设置"""
        self.agent.set_user_profile(
            stage=UserStage.SOPHOMORE,
            university="测试大学",
            major="计算机科学",
            grade=2,
        )
        assert self.agent.state["user_stage"] == UserStage.SOPHOMORE
        assert self.agent.state["university"] == "测试大学"
        assert self.agent.state["major"] == "计算机科学"
        print("✅ 用户画像设置测试通过")

    def test_emotion_status(self):
        """测试情绪状态查询"""
        status = self.agent.get_emotion_status()
        assert "level" in status
        assert "score" in status
        print("✅ 情绪状态查询测试通过")

    def test_growth_archive(self):
        """测试成长档案"""
        archive = self.agent.get_growth_archive()
        assert isinstance(archive, dict)
        print("✅ 成长档案测试通过")


class TestIntentRecognition:
    """意图识别测试"""

    def test_course_parse_intent(self):
        assert detect_intent("帮我解析课件") == "course_parse"
        print("✅ 课件解析意图识别通过")

    def test_task_plan_intent(self):
        assert detect_intent("规划任务") == "task_plan"
        print("✅ 任务规划意图识别通过")

    def test_review_gen_intent(self):
        assert detect_intent("生成复习资料") == "review_gen"
        print("✅ 复习生成意图识别通过")

    def test_competition_intent(self):
        assert detect_intent("竞赛选题") == "competition"
        print("✅ 竞赛选题意图识别通过")

    def test_resume_intent(self):
        assert detect_intent("简历修改") == "resume"
        print("✅ 简历打磨意图识别通过")

    def test_edu_parse_intent(self):
        assert detect_intent("培养方案") == "edu_parse"
        print("✅ 教务解读意图识别通过")

    def test_emotion_intent(self):
        assert detect_intent("我很焦虑") == "emotion_detect"
        print("✅ 情绪识别意图识别通过")

    def test_counseling_intent(self):
        assert detect_intent("心理疏导") == "counseling"
        print("✅ 疏导意图识别通过")

    def test_growth_archive_intent(self):
        assert detect_intent("成长档案") == "growth_archive"
        print("✅ 成长档案意图识别通过")

    def test_general_intent(self):
        assert detect_intent("今天天气怎么样") == "general_chat"
        print("✅ 通用对话意图识别通过")


class TestWorkflowGraph:
    """工作流图构建测试"""

    def test_graph_build(self):
        """测试工作流图构建"""
        graph = build_qingtu_graph()
        assert graph is not None
        print("✅ 工作流图构建测试通过")

    def test_graph_compilation(self):
        """测试工作流图编译"""
        graph = build_qingtu_graph()
        compiled = graph.compile()
        assert compiled is not None
        print("✅ 工作流图编译测试通过")


class TestWorkflowModules:
    """各工作流模块独立测试"""

    def test_course_parser(self):
        """测试课程文档解析模块"""
        from workflows.course_parser.workflow import (
            extract_chapters, extract_key_points, course_parser_node
        )

        # 测试章节提取
        sample_text = "第1章 绪论\n这是绪论内容。重点：理解基本概念\n第2章 方法\n这是方法内容。难点：算法设计"
        chapters = extract_chapters(sample_text)
        assert len(chapters) > 0

        # 测试重难点提取
        key_points = extract_key_points(sample_text, chapters)
        assert len(key_points) > 0
        print("✅ 课程文档解析模块测试通过")

    def test_task_planner(self):
        """测试智能任务规划模块"""
        from workflows.task_planner.workflow import (
            decompose_task, calculate_priority, allocate_time_blocks,
            detect_conflicts, task_planner_node
        )

        # 测试任务拆解
        subtasks = decompose_task("毕业论文", "2025-06-01", 20)
        assert len(subtasks) > 0

        # 测试优先级计算
        priority = calculate_priority("2025-01-15", "high")
        assert priority == "high"

        # 测试时间分配
        tasks = [
            {"name": "论文", "estimated_hours": 10, "priority": "high"},
            {"name": "复习", "estimated_hours": 6, "priority": "medium"},
        ]
        schedule = allocate_time_blocks(tasks)
        assert len(schedule) > 0
        print("✅ 智能任务规划模块测试通过")

    def test_review_generator(self):
        """测试复习资料生成模块"""
        from workflows.review_generator.workflow import (
            generate_outline, generate_mind_map, generate_mock_questions,
            review_generator_node
        )

        outline = generate_outline("数据结构", "", 2)
        assert len(outline) == 5

        mind_map = generate_mind_map(outline, "数据结构")
        assert "root" in mind_map

        questions = generate_mock_questions("数据结构", outline, 5)
        assert len(questions) == 5
        print("✅ 复习资料生成模块测试通过")

    def test_competition_advisor(self):
        """测试竞赛选题辅助模块"""
        from workflows.competition_advisor.workflow import (
            recommend_topics, COMPETITION_DATABASE, competition_advisor_node
        )

        topics = recommend_topics("计算机", ["AI", "教育"], "大创")
        assert len(topics) > 0

        assert "大创" in COMPETITION_DATABASE
        assert "挑战杯" in COMPETITION_DATABASE
        print("✅ 竞赛选题辅助模块测试通过")

    def test_resume_polisher(self):
        """测试简历打磨模块"""
        from workflows.resume_polisher.workflow import (
            score_resume, generate_suggestions, generate_interview_questions,
            resume_polisher_node
        )

        score = score_resume("教育：本科 经历：项目经历 技能：Python", "开发")
        assert "dimensions" in score
        assert "total_score" in score

        suggestions = generate_suggestions("测试简历", score)
        assert isinstance(suggestions, list)

        questions = generate_interview_questions("开发", "测试简历")
        assert len(questions) > 0
        print("✅ 简历打磨模块测试通过")

    def test_edu_parser(self):
        """测试教务文件解读模块"""
        from workflows.edu_parser.workflow import (
            suggest_courses, plan_certifications, check_graduation_requirements,
            CREDIT_TEMPLATES, edu_parser_node
        )

        courses = suggest_courses("计算机", 1)
        assert len(courses) > 0

        certs = plan_certifications("计算机", 2)
        assert len(certs) > 0

        check = check_graduation_requirements({"通识必修": 38, "学科基础": 40})
        assert "总计" in check
        print("✅ 教务文件解读模块测试通过")

    def test_emotion_detector(self):
        """测试语音情绪识别模块"""
        from workflows.emotion_detector.workflow import (
            analyze_text_emotion, fuse_emotion, generate_coping_suggestions,
            emotion_detector_node
        )

        text_emotion = analyze_text_emotion("我很焦虑，考试压力大")
        assert "dominant_emotion" in text_emotion

        emotion_result = fuse_emotion(
            {"energy": 0.5, "pitch_std": 30, "speech_rate": 4.0},
            text_emotion,
        )
        assert "anxiety_score" in emotion_result

        suggestions = generate_coping_suggestions(emotion_result)
        assert len(suggestions) > 0
        print("✅ 语音情绪识别模块测试通过")

    def test_counseling(self):
        """测试焦虑疏导对话模块"""
        from workflows.counseling.workflow import (
            identify_anxiety_type, generate_counseling_response,
            COUNSELING_STRATEGIES, MINDFULNESS_EXERCISES, counseling_node
        )

        anxiety_type = identify_anxiety_type("考试快到了，我很紧张")
        assert anxiety_type == "学业焦虑"

        response = generate_counseling_response("学业焦虑", "moderate", "考试压力大", 1)
        assert "strategy" in response
        assert len(response["response_parts"]) > 0

        assert len(COUNSELING_STRATEGIES) >= 5
        assert len(MINDFULNESS_EXERCISES) >= 3
        print("✅ 焦虑疏导对话模块测试通过")

    def test_growth_archive(self):
        """测试成长档案可视化模块"""
        from workflows.growth_archive.workflow import (
            track_academic_progress, generate_skill_radar,
            analyze_emotion_trend, generate_milestones, growth_archive_node
        )

        progress = track_academic_progress({
            "semesters": [
                {"credits_earned": 20, "gpa": 3.5},
                {"credits_earned": 22, "gpa": 3.6},
            ],
            "total_credits_required": 160,
        })
        assert "progress_percentage" in progress

        radar = generate_skill_radar({
            "experiences": [
                {"type": "课程"}, {"type": "项目"},
                {"type": "竞赛"}, {"type": "实习"},
            ],
        })
        assert "dimensions" in radar

        milestones = generate_milestones({})
        assert len(milestones) > 0
        print("✅ 成长档案可视化模块测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("🧪 青途 Agent 测试套件")
    print("="*60 + "\n")

    test_classes = [
        ("Agent核心", TestQingtuAgent),
        ("意图识别", TestIntentRecognition),
        ("工作流图", TestWorkflowGraph),
        ("工作流模块", TestWorkflowModules),
    ]

    total_passed = 0
    total_failed = 0

    for name, test_class in test_classes:
        print(f"\n--- {name}测试 ---")
        instance = test_class()
        if hasattr(instance, 'setup_method'):
            instance.setup_method()

        methods = [m for m in dir(instance) if m.startswith('test_')]
        for method_name in methods:
            try:
                method = getattr(instance, method_name)
                method()
                total_passed += 1
            except Exception as e:
                print(f"  ❌ {method_name} 失败: {e}")
                total_failed += 1

    print(f"\n{'='*60}")
    print(f"🧪 测试结果: ✅ {total_passed} 通过, ❌ {total_failed} 失败")
    print(f"{'='*60}\n")

    return total_failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
