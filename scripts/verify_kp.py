import sys
sys.path.insert(0, '.')

from app.data import QUESTIONS

total = 0
kp_count = 0
kp_set = set()

for subject, qs in QUESTIONS.items():
    for q in qs:
        total += 1
        if 'knowledge_point' in q:
            kp_count += 1
            kp_set.add(q['knowledge_point'])

print(f"总题数: {total}")
print(f"含知识点的题目数: {kp_count}")
print(f"知识点种类: {len(kp_set)}")