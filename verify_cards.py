# -*- coding: utf-8 -*-
import ast

with open('app/data/memory_cards.py', 'r', encoding='utf-8') as f:
    content = f.read()

data = ast.parse(content)
cards = None
for node in ast.walk(data):
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == 'MEMORY_CARDS':
                cards = node.value
                break

if cards:
    total = len(cards.elts)
    categories = {}
    for card in cards.elts:
        for key_node, value_node in zip(card.keys, card.values):
            key = key_node.s if isinstance(key_node, ast.Constant) else key_node.id
            value = value_node.s if isinstance(value_node, ast.Constant) else None
            if key == 'category' and value:
                categories[value] = categories.get(value, 0) + 1
                break
    
    print(f'总卡片数: {total}')
    for cat, count in categories.items():
        print(f'  {cat}: {count}张')
    
    print()
    print('=== 验证结果 ===')
    if categories.get('理论法', 0) == 11:
        print('✓ 理论法卡片数量正确: 11张')
    else:
        print(f'✗ 理论法卡片数量错误: {categories.get("理论法", 0)}张 (应为11张)')
    
    if total == 74:
        print('✓ 总卡片数正确: 74张')
    else:
        print(f'✗ 总卡片数错误: {total}张 (应为74张)')
else:
    print('未找到MEMORY_CARDS')
