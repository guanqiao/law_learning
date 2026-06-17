# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, '.')
from app.data.memory_cards import MEMORY_CARDS, get_stats
from app.data.knowledge_points import KNOWLEDGE_POINTS

print('=== 背诵卡片统计 ===')
card_stats = get_stats()
print(f'总卡片数: {card_stats["total"]}')
for cat, count in card_stats['categories'].items():
    print(f'  {cat}: {count}张')

print()
print('=== 知识点统计 ===')
kp_stats = {}
for cat, points in KNOWLEDGE_POINTS.items():
    kp_stats[cat] = len(points)
    print(f'  {cat}: {len(points)}个知识点')

print()
print('=== 差距分析 ===')
for cat in card_stats['categories']:
    card_count = card_stats['categories'].get(cat, 0)
    kp_count = kp_stats.get(cat, 0)
    diff = kp_count - card_count
    print(f'  {cat}: 卡片{card_count}张 vs 知识点{kp_count}个, 差距: {diff}')

print()
print('=== 理论法知识点详细对比 ===')
print('知识点标题:')
for point in KNOWLEDGE_POINTS['理论法']:
    print(f'  - {point["title"]}')

print()
print('背诵卡片正面:')
for card in MEMORY_CARDS:
    if card['category'] == '理论法':
        print(f'  - {card["front"]}')
