import pytest
import tempfile
import os


@pytest.fixture
def temp_data_dir():
    """创建临时数据目录，用于文件操作测试"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def mock_progress_manager(temp_data_dir):
    """创建带有临时目录的ProgressManager实例"""
    from app.core.progress_manager import ProgressManager
    return ProgressManager(data_dir=temp_data_dir)


@pytest.fixture
def sample_question():
    """返回一个示例题目字典"""
    return {
        "id": 1,
        "subject": "民法",
        "chapter": "民法总则",
        "type": "单选",
        "question": "测试题目内容",
        "options": ["A. 选项A", "B. 选项B", "C. 选项C", "D. 选项D"],
        "answer": "A",
        "explanation": "答案解析",
        "difficulty": 2,
        "knowledge_point": "测试知识点"
    }


@pytest.fixture
def sample_wrong_questions():
    """返回示例错题列表"""
    return [
        {
            "id": 1,
            "subject": "民法",
            "chapter": "民法总则",
            "question": "错题1",
            "options": ["A. 选项A", "B. 选项B"],
            "answer": "A",
            "explanation": "解析1",
            "knowledge_point": "知识点A"
        },
        {
            "id": 2,
            "subject": "民法",
            "chapter": "民法总则",
            "question": "错题2",
            "options": ["A. 选项A", "B. 选项B"],
            "answer": "B",
            "explanation": "解析2",
            "knowledge_point": "知识点A"
        },
        {
            "id": 3,
            "subject": "刑法",
            "chapter": "刑法总则",
            "question": "错题3",
            "options": ["A. 选项A", "B. 选项B"],
            "answer": "A",
            "explanation": "解析3",
            "knowledge_point": "知识点B"
        }
    ]


@pytest.fixture
def data_manager():
    """返回DataManager实例"""
    from app.core.data_manager import DataManager
    return DataManager()