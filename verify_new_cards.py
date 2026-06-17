# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'app')
from data.memory_cards import MEMORY_CARDS, get_stats
from data import KNOWLEDGE_POINTS, SUBJECTS

stats = get_stats()
print(f"总卡片数: {stats['total']}")
print(f"科目数量: {len(stats['categories'])}")
print()

print("各科目卡片数:")
for cat, count in stats['categories'].items():
    kp_count = len(KNOWLEDGE_POINTS.get(cat, []))
    status = "✓" if count == kp_count else "✗"
    print(f"  {status} {cat}: {count}张 (知识点: {kp_count}个)")

print()
print("验证结果:")
if stats['total'] == 112:
    print("✓ 总卡片数正确: 112张")
else:
    print(f"✗ 总卡片数错误: {stats['total']}张")

if len(stats['categories']) == 13:
    print("✓ 科目数量正确: 13个")
else:
    print(f"✗ 科目数量错误: {len(stats['categories'])}个")

all_match = True
for cat in SUBJECTS:
    if cat not in stats['categories']:
        print(f"✗ 缺失科目: {cat}")
        all_match = False
    else:
        card_count = stats['categories'][cat]
        kp_count = len(KNOWLEDGE_POINTS[cat])
        if card_count != kp_count:
            print(f"✗ {cat}卡片数不匹配: {card_count} vs {kp_count}")
            all_match = False

if all_match:
    print("✓ 所有科目卡片数与知识点一致")
