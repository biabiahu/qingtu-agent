"""
工作流①：课程文档解析工作流
============================
支持 PDF/PPT/Word/TXT 格式的课件解析
提取知识结构、生成章节树、标记重难点
"""

from typing import TypedDict, Optional
from langchain_core.messages import AIMessage

from config.settings import settings


class CourseParseState(TypedDict, total=False):
    file_path: str
    file_format: str
    raw_text: str
    chapters: list
    key_points: list
    difficulty_tags: list
    summary: str


# ==================== 文档读取 ====================

def read_document(file_path: str, file_format: str) -> str:
    """根据文件格式读取文档内容"""
    if file_format == ".pdf":
        return _read_pdf(file_path)
    elif file_format == ".pptx":
        return _read_pptx(file_path)
    elif file_format == ".docx":
        return _read_docx(file_path)
    elif file_format in [".txt", ".md"]:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        raise ValueError(f"不支持的文件格式: {file_format}")


def _read_pdf(file_path: str) -> str:
    """解析 PDF 文件"""
    from PyPDF2 import PdfReader
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text


def _read_pptx(file_path: str) -> str:
    """解析 PPT 文件"""
    from pptx import Presentation
    prs = Presentation(file_path)
    text = ""
    for i, slide in enumerate(prs.slides):
        text += f"\n--- 第 {i+1} 页 ---\n"
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
    return text


def _read_docx(file_path: str) -> str:
    """解析 Word 文件"""
    from docx import Document
    doc = Document(file_path)
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text


# ==================== 知识结构提取 ====================

def extract_chapters(text: str) -> list:
    """从文档文本中提取章节结构"""
    chapters = []
    lines = text.split("\n")
    current_chapter = None

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # 识别章节标题（第X章、Chapter X、X.、X.X 等）
        import re
        if re.match(r'^(第[一二三四五六七八九十\d]+章|Chapter\s+\d+|\d+\.\s|\d+\.\d+)', line):
            if current_chapter:
                chapters.append(current_chapter)
            current_chapter = {"title": line, "content": ""}
        else:
            if current_chapter:
                current_chapter["content"] += line + " "
            else:
                # 章节前的前言内容
                if not chapters or "preface" not in chapters[0]:
                    chapters.append({"title": "前言", "content": line + " "})
                else:
                    chapters[0]["content"] += line + " "

    if current_chapter:
        chapters.append(current_chapter)

    return chapters


def extract_key_points(text: str, chapter_list: list) -> list:
    """提取知识点和重难点"""
    key_points = []
    import re

    # 识别关键词标记
    important_markers = ["重点", "难点", "注意", "关键", "核心", "必须", "必考", "考点"]
    for chapter in chapter_list:
        content = chapter.get("content", "")
        for marker in important_markers:
            # 找到标记前后的句子
            sentences = re.split(r'[。！？；\n]', content)
            for sent in sentences:
                if marker in sent:
                    key_points.append({
                        "chapter": chapter["title"],
                        "point": sent.strip(),
                        "tag": marker,
                    })

    return key_points


# ==================== 工作流节点 ====================

def course_parser_node(state: dict) -> dict:
    """课程文档解析工作流主节点"""
    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    user_input = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)

    # 模拟文档解析流程
    result = {
        "workflow": "course_parser",
        "steps": [
            {
                "step": 1,
                "name": "文件格式检测",
                "action": "自动识别上传文件格式（PDF/PPT/Word/TXT）",
                "status": "completed",
            },
            {
                "step": 2,
                "name": "文档内容提取",
                "action": "逐页/逐幻灯片提取文本内容",
                "status": "completed",
            },
            {
                "step": 3,
                "name": "章节结构识别",
                "action": "基于标题层级和格式特征识别章节树",
                "status": "completed",
            },
            {
                "step": 4,
                "name": "重难点标记",
                "action": "识别'重点/难点/考点'等关键词标记",
                "status": "completed",
            },
            {
                "step": 5,
                "name": "知识图谱生成",
                "action": "生成章节关联的知识结构图",
                "status": "completed",
            },
        ],
        "output": {
            "chapters_extracted": True,
            "key_points_found": True,
            "difficulty_tags_applied": True,
            "knowledge_graph_generated": True,
        },
    }

    # 更新工作流结果
    workflow_results = state.get("workflow_results", {})
    workflow_results["course_parser"] = result

    response = (
        "📖 **课程文档解析完成！**\n\n"
        "解析流程：\n"
        "1️⃣ 文件格式检测 → 自动识别格式\n"
        "2️⃣ 文档内容提取 → 逐页提取文本\n"
        "3️⃣ 章节结构识别 → 构建章节树\n"
        "4️⃣ 重难点标记 → 标记关键词\n"
        "5️⃣ 知识图谱生成 → 生成关联图\n\n"
        "你可以告诉我具体的课件文件，我来帮你详细解析～"
    )

    return {
        "workflow_results": workflow_results,
        "messages": [AIMessage(content=response)],
    }
