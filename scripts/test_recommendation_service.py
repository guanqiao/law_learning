import sys
sys.path.insert(0, '.')

from app.core import DataManager, ProgressManager, AnalysisService, RecommendationService

dm = DataManager()
pm = ProgressManager()
analysis = AnalysisService(pm)
recommendation = RecommendationService(dm, pm, analysis)

print("=== RecommendationService 测试 ===")

print("\n1. 测试 recommend_focus_questions:")
questions = recommendation.recommend_focus_questions(count=5)
print(f"   推荐题目数量: {len(questions)}")
for q in questions[:2]:
    print(f"   - {q.get('subject')}: {q.get('question', '')[:50]}...")

print("\n2. 测试 recommend_knowledge_point_review:")
kps = recommendation.recommend_knowledge_point_review(limit=3)
print(f"   推荐知识点数量: {len(kps)}")

print("\n3. 测试 generate_daily_recommendation:")
daily = recommendation.generate_daily_recommendation()
print(f"   学习建议: {daily['learning_tips']}")

print("\n4. 测试 get_personalized_plan:")
plan = recommendation.get_personalized_plan()
print(f"   当前状态: {plan['current_status']}")
print(f"   推荐数量: {len(plan['recommendations'])}")

print("\n测试完成！")