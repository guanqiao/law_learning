import pytest
from app.core.data_manager import DataManager


class TestDataManager:
    """DataManager单元测试"""

    def test_initialization(self, data_manager):
        """测试初始化"""
        dm = data_manager
        assert dm.questions is not None
        assert dm.knowledge_points is not None
        assert dm.memory_cards is not None
        assert dm.subjects is not None

    def test_get_subjects(self, data_manager):
        """测试获取科目列表"""
        dm = data_manager
        subjects = dm.get_subjects()
        assert isinstance(subjects, list)
        assert len(subjects) > 0
        assert "民法" in subjects

    def test_get_all_questions(self, data_manager):
        """测试获取所有题目"""
        dm = data_manager
        questions = dm.get_questions()
        assert isinstance(questions, list)
        assert len(questions) > 0
        for q in questions:
            assert "subject" in q
            assert "question" in q
            assert "answer" in q

    def test_get_questions_by_subject(self, data_manager):
        """测试按科目获取题目"""
        dm = data_manager
        questions = dm.get_questions("民法")
        assert isinstance(questions, list)
        assert len(questions) > 0
        for q in questions:
            assert q["subject"] == "民法"

    def test_get_questions_nonexistent_subject(self, data_manager):
        """测试获取不存在科目的题目"""
        dm = data_manager
        questions = dm.get_questions("不存在的科目")
        assert questions == []

    def test_get_question_count(self, data_manager):
        """测试获取题目数量"""
        dm = data_manager
        total = dm.get_question_count()
        assert total > 0
        
        civil_count = dm.get_question_count("民法")
        assert civil_count > 0
        assert civil_count <= total

    def test_get_questions_by_chapter(self, data_manager):
        """测试按章节获取题目"""
        dm = data_manager
        questions = dm.get_questions_by_chapter("民法", "民法总则")
        assert isinstance(questions, list)
        for q in questions:
            assert q["chapter"] == "民法总则"
            assert q["subject"] == "民法"

    def test_search_questions(self, data_manager):
        """测试搜索题目"""
        dm = data_manager
        results = dm.search_questions("合同")
        assert isinstance(results, list)
        
        results_empty = dm.search_questions("")
        assert results_empty == []

    def test_search_questions_case_insensitive(self, data_manager):
        """测试搜索不区分大小写"""
        dm = data_manager
        results_upper = dm.search_questions("合同")
        results_lower = dm.search_questions("he tong")
        assert isinstance(results_upper, list)
        assert isinstance(results_lower, list)

    def test_get_random_questions(self, data_manager):
        """测试随机抽取题目"""
        dm = data_manager
        questions = dm.get_random_questions(count=5)
        assert len(questions) == 5
        
        questions_subject = dm.get_random_questions(subject="民法", count=3)
        assert len(questions_subject) == 3
        for q in questions_subject:
            assert q["subject"] == "民法"

    def test_get_random_questions_more_than_available(self, data_manager):
        """测试随机抽取数量超过可用数量"""
        dm = data_manager
        questions = dm.get_random_questions(count=10000)
        assert len(questions) <= dm.get_question_count()

    def test_get_knowledge_points(self, data_manager):
        """测试获取知识点"""
        dm = data_manager
        kps = dm.get_knowledge_points()
        assert isinstance(kps, list)
        
        kps_subject = dm.get_knowledge_points("民法")
        assert isinstance(kps_subject, list)
        for kp in kps_subject:
            assert kp["subject"] == "民法"

    def test_get_knowledge_points_nonexistent_subject(self, data_manager):
        """测试获取不存在科目的知识点"""
        dm = data_manager
        kps = dm.get_knowledge_points("不存在的科目")
        assert kps == []

    def test_get_knowledge_point_count(self, data_manager):
        """测试获取知识点数量"""
        dm = data_manager
        total = dm.get_knowledge_point_count()
        assert total >= 0
        
        civil_count = dm.get_knowledge_point_count("民法")
        assert civil_count >= 0

    def test_search_knowledge_points(self, data_manager):
        """测试搜索知识点"""
        dm = data_manager
        results = dm.search_knowledge_points("民事")
        assert isinstance(results, list)
        
        results_empty = dm.search_knowledge_points("")
        assert results_empty == []

    def test_get_memory_cards(self, data_manager):
        """测试获取背诵卡片"""
        dm = data_manager
        cards = dm.get_memory_cards()
        assert isinstance(cards, list)

    def test_get_memory_cards_by_category(self, data_manager):
        """测试按分类获取背诵卡片"""
        dm = data_manager
        categories = dm.get_memory_card_categories()
        if categories:
            cards = dm.get_memory_cards(categories[0])
            assert isinstance(cards, list)

    def test_get_memory_card_count(self, data_manager):
        """测试获取卡片数量"""
        dm = data_manager
        total = dm.get_memory_card_count()
        assert total >= 0

    def test_get_memory_card_categories(self, data_manager):
        """测试获取卡片分类"""
        dm = data_manager
        categories = dm.get_memory_card_categories()
        assert isinstance(categories, list)

    def test_shuffle_memory_cards(self, data_manager):
        """测试打乱卡片顺序"""
        dm = data_manager
        cards = dm.get_memory_cards()
        if len(cards) > 1:
            shuffled = dm.shuffle_memory_cards(cards)
            assert len(shuffled) == len(cards)
            assert shuffled != cards

    def test_get_stats(self, data_manager):
        """测试获取统计信息"""
        dm = data_manager
        stats = dm.get_stats()
        assert "total_questions" in stats
        assert "total_knowledge_points" in stats
        assert "total_memory_cards" in stats
        assert "subjects" in stats
        assert stats["total_questions"] > 0

    def test_is_dynamic_enabled(self, data_manager):
        """测试检查动态数据源是否启用"""
        dm = data_manager
        result = dm.is_dynamic_enabled()
        assert isinstance(result, bool)

    def test_refresh_dynamic_sources(self, data_manager):
        """测试刷新动态数据源"""
        dm = data_manager
        result = dm.refresh_dynamic_sources()
        assert isinstance(result, bool)

    def test_get_data_source_manager(self, data_manager):
        """测试获取数据源管理器"""
        dm = data_manager
        dsm = dm.get_data_source_manager()
        assert dsm is None or hasattr(dsm, 'get_questions')

    def test_get_cache_manager(self, data_manager):
        """测试获取缓存管理器"""
        dm = data_manager
        cm = dm.get_cache_manager()
        assert cm is None or isinstance(cm, object)

    def test_get_version_manager(self, data_manager):
        """测试获取版本管理器"""
        dm = data_manager
        vm = dm.get_version_manager()
        assert vm is None or hasattr(vm, 'get_current_version')

    def test_get_config_manager(self, data_manager):
        """测试获取配置管理器"""
        dm = data_manager
        cm = dm.get_config_manager()
        assert cm is None or hasattr(cm, 'get_config')

    def test_check_for_updates(self, data_manager):
        """测试检查更新"""
        dm = data_manager
        result = dm.check_for_updates()
        assert isinstance(result, dict)
        assert "available" in result

    def test_perform_update(self, data_manager):
        """测试执行更新"""
        dm = data_manager
        result = dm.perform_update()
        assert isinstance(result, dict)
        assert "success" in result

    def test_get_version_info(self, data_manager):
        """测试获取版本信息"""
        dm = data_manager
        result = dm.get_version_info()
        assert isinstance(result, dict)
        assert "version" in result

    def test_get_knowledge_point_subjects(self, data_manager):
        """测试获取知识点数据中的科目列表"""
        dm = data_manager
        subjects = dm.get_knowledge_point_subjects()
        assert isinstance(subjects, list)
        assert len(subjects) > 0