import sys
sys.path.insert(0, '.')

from app.core import DataManager, ProgressManager, AnalysisService, LearningPlanService

dm = DataManager()
pm = ProgressManager()
analysis = AnalysisService(pm)
plan_service = LearningPlanService(dm, pm, analysis)

print("=== LearningPlanService 测试 ===")

print("\n1. 测试 set_learning_goal:")
plan_service.set_learning_goal("daily_questions", 20)
plan_service.set_learning_goal("total_questions", 500)
goals = plan_service.get_goals()
print(f"   学习目标: {goals}")

print("\n2. 测试 generate_daily_plan:")
daily_plan = plan_service.generate_daily_plan()
print(f"   日期: {daily_plan['date']}")
print(f"   任务数量: {len(daily_plan['tasks'])}")
for task in daily_plan['tasks'][:3]:
    print(f"   - {task['title']} ({task['priority']})")

print("\n3. 测试 mark_task_completed:")
if daily_plan['tasks']:
    task_id = daily_plan['tasks'][0]['id']
    plan_service.mark_task_completed(daily_plan['date'], task_id)
    status = plan_service.get_plan_status(daily_plan['date'])
    print(f"   计划状态: {status}")

print("\n4. 测试 get_weekly_plan:")
weekly_plan = plan_service.get_weekly_plan()
print(f"   周起始: {weekly_plan['week_start']}")
print(f"   周总结: {weekly_plan['summary']}")

print("\n5. 测试 get_plan_history:")
history = plan_service.get_plan_history(3)
print(f"   历史记录数量: {len(history)}")

print("\n测试完成！")