import sys
sys.path.insert(0, '.')
import time

from app.core import ProgressManager, LearningLogService

pm = ProgressManager()
log_service = LearningLogService(pm)

print("=== LearningLogService 测试 ===")

print("\n1. 测试 start_study_session:")
session_id = log_service.start_study_session(subject="民法", session_type="practice")
print(f"   会话ID: {session_id}")

print("\n2. 测试 record_answer:")
log_service.record_answer(session_id, True)
log_service.record_answer(session_id, False)
log_service.record_answer(session_id, True)
detail = log_service.get_session_detail(session_id)
print(f"   答题情况: {detail['questions_answered']}题, 正确{detail['correct_count']}, 错误{detail['wrong_count']}")

print("\n3. 测试 end_study_session:")
time.sleep(1)
log_service.end_study_session(session_id)
detail = log_service.get_session_detail(session_id)
print(f"   会话时长: {detail['duration']}秒")

print("\n4. 测试 get_today_stats:")
today = log_service.get_today_stats()
print(f"   今日统计: {today}")

print("\n5. 测试 get_total_stats:")
total = log_service.get_total_stats()
print(f"   总体统计: {total}")

print("\n6. 测试 get_study_trend:")
trend = log_service.get_study_trend(7)
print(f"   趋势数据数量: {len(trend)}")

print("\n测试完成！")