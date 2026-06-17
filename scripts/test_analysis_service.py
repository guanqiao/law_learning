import sys
sys.path.insert(0, '.')

from app.core import ProgressManager, AnalysisService

pm = ProgressManager()
analysis = AnalysisService(pm)

print("=== AnalysisService 测试 ===")

print("\n1. 测试 analyze_wrong_questions:")
result = analysis.analyze_wrong_questions()
print(f"   总体摘要: {result['overall_summary']}")
print(f"   科目统计: {result['subject_stats']}")

print("\n2. 测试 get_error_rate:")
error_rates = analysis.get_error_rate()
print(f"   错误率: {error_rates}")

print("\n3. 测试 get_weakest_knowledge_points:")
weak_kps = analysis.get_weakest_knowledge_points(5)
print(f"   薄弱知识点: {weak_kps}")

print("\n4. 测试 get_weakest_subjects:")
weak_subjects = analysis.get_weakest_subjects(3)
print(f"   薄弱科目: {weak_subjects}")

print("\n测试完成！")