import pytest
from app.data.memory_cards import MEMORY_CARDS, get_stats


class TestMemoryCards:
    """测试记忆卡片模块"""

    def test_memory_cards_exists(self):
        """测试记忆卡片数据存在"""
        assert MEMORY_CARDS is not None
        assert isinstance(MEMORY_CARDS, list)
        assert len(MEMORY_CARDS) > 0

    def test_memory_card_structure(self):
        """测试记忆卡片结构正确"""
        card = MEMORY_CARDS[0]
        assert "front" in card
        assert "back" in card
        assert "category" in card
        assert "tags" in card
        assert isinstance(card["front"], str)
        assert isinstance(card["back"], str)
        assert isinstance(card["category"], str)
        assert isinstance(card["tags"], list)

    def test_get_stats(self):
        """测试获取统计信息"""
        stats = get_stats()
        assert "total" in stats
        assert "categories" in stats
        assert stats["total"] == len(MEMORY_CARDS)
        assert isinstance(stats["categories"], dict)
        for cat, count in stats["categories"].items():
            assert isinstance(cat, str)
            assert isinstance(count, int)
            assert count > 0
