# -*- coding: utf-8 -*-
import ast

with open('app/data/memory_cards.py', 'r', encoding='utf-8') as f:
    cards_content = f.read()

cards_data = ast.parse(cards_content)
cards = None
for node in ast.walk(cards_data):
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == 'MEMORY_CARDS':
                cards = node.value
                break

card_count = {}
if cards:
    for card in cards.elts:
        for key_node, value_node in zip(card.keys, card.values):
            key = key_node.value if isinstance(key_node, ast.Constant) else key_node.id
            value = value_node.value if isinstance(value_node, ast.Constant) else None
            if key == 'category' and value:
                card_count[value] = card_count.get(value, 0) + 1
                break

with open('app/data/knowledge_points.py', 'r', encoding='utf-8') as f:
    kp_content = f.read()

kp_data = ast.parse(kp_content)
kp = None
for node in ast.walk(kp_data):
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == 'KNOWLEDGE_POINTS':
                kp = node.value
                break

kp_count = {}
kp_details = {}
if kp:
    for item in kp.items:
        cat = item.key.value if isinstance(item.key, ast.Constant) else item.key.id
        points = item.value.elts
        kp_count[cat] = len(points)
        kp_details[cat] = []
        for point in points:
            for key_node, value_node in zip(point.keys, point.values):
                key = key_node.value if isinstance(key_node, ast.Constant) else key_node.id
                value = value_node.value if isinstance(value_node, ast.Constant) else None
                if key == 'title' and value:
                    kp_details[cat].append(value)
                    break

print('=== 各科目知识点与卡片对比 ===')
print(f'{"科目":<10} {"知识点数":>8} {"卡片数":>6} {"差距":>6}')
print('-' * 40)
total_kp = 0
total_cards = 0
for cat in kp_count:
    kp = kp_count[cat]
    cards = card_count.get(cat, 0)
    diff = kp - cards
    total_kp += kp
    total_cards += cards
    print(f'{cat:<10} {kp:>8} {cards:>6} {diff:>6}')
print('-' * 40)
print(f'{"总计":<10} {total_kp:>8} {total_cards:>6} {total_kp-total_cards:>6}')

print()
print('=== 各科目知识点列表 ===')
for cat, points in kp_details.items():
    print(f'\n【{cat}】({len(points)}个知识点)')
    for i, point in enumerate(points, 1):
        print(f'  {i}. {point}')
