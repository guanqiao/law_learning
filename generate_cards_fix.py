# -*- coding: utf-8 -*-
"""
基于知识点自动生成背诵卡片（不导入损坏模块）
"""
import ast
import re

def read_knowledge_points():
    """直接读取知识点文件"""
    with open('app/data/knowledge_points.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    data = ast.parse(content)
    kp = None
    for node in ast.walk(data):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == 'KNOWLEDGE_POINTS':
                    kp = node.value
                    break
    
    result = {}
    if kp:
        for cat_key, cat_value in zip(kp.keys, kp.values):
            cat = cat_key.value if isinstance(cat_key, ast.Constant) else cat_key.id
            points = []
            for point in cat_value.elts:
                point_dict = {}
                for p_key, p_value in zip(point.keys, point.values):
                    key = p_key.value if isinstance(p_key, ast.Constant) else p_key.id
                    if isinstance(p_value, ast.Constant):
                        point_dict[key] = p_value.value
                    elif isinstance(p_value, ast.List):
                        point_dict[key] = [v.value for v in p_value.elts]
                points.append(point_dict)
            result[cat] = points
    return result

def read_subjects():
    """直接读取科目列表"""
    with open('app/data/__init__.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    match = re.search(r'SUBJECTS\s*=\s*(\[.*?\])', content, re.DOTALL)
    if match:
        return ast.literal_eval(match.group(1))
    return []

def escape_string(s):
    """转义字符串中的特殊字符"""
    s = s.replace('\\', '\\\\')
    s = s.replace('"', '\\"')
    s = s.replace('\n', '\\n')
    s = s.replace('\r', '')
    return s

def generate_card(knowledge_point, category):
    """从知识点生成背诵卡片"""
    title = knowledge_point['title']
    content = knowledge_point['content']
    key_points = knowledge_point['key_points']
    related_law = knowledge_point.get('related_law', '')
    
    front = f"{title}？"
    
    back_lines = []
    back_lines.append(content)
    back_lines.append("")
    back_lines.append("关键要点：")
    for i, kp in enumerate(key_points, 1):
        back_lines.append(f"（{i}）{kp}")
    if related_law:
        back_lines.append("")
        back_lines.append(f"相关法条：{related_law}")
    
    back = "\\n".join(back_lines)
    
    tags = [title]
    if '公司' in title:
        tags.append('公司法')
    if '合伙' in title:
        tags.append('合伙企业法')
    if '破产' in title:
        tags.append('破产法')
    if '票据' in title:
        tags.append('票据法')
    if '保险' in title:
        tags.append('保险法')
    if '证券' in title:
        tags.append('证券法')
    if '反垄断' in title:
        tags.append('反垄断法')
    if '不正当竞争' in title:
        tags.append('反不正当竞争法')
    if '消费者' in title:
        tags.append('消费者权益保护法')
    if '劳动' in title:
        tags.append('劳动法')
    if '合同' in title:
        tags.append('劳动合同法')
    if '环境' in title:
        tags.append('环境保护法')
    if '资源' in title:
        tags.append('自然资源法')
    if '司法' in title:
        tags.append('司法制度')
    if '律师' in title:
        tags.append('律师法')
    if '公证' in title:
        tags.append('公证法')
    if '仲裁' in title:
        tags.append('仲裁法')
    if '国际' in title:
        tags.append('国际法')
    if '条约' in title:
        tags.append('国际条约法')
    if '著作权' in title:
        tags.append('著作权法')
    if '专利' in title:
        tags.append('专利法')
    if '商标' in title:
        tags.append('商标法')
    if '知识产权' in title:
        tags.append('知识产权法')
    
    return {
        "front": front,
        "back": back,
        "category": category,
        "tags": list(set(tags))[:5]
    }

def main():
    KNOWLEDGE_POINTS = read_knowledge_points()
    SUBJECTS = read_subjects()
    
    all_cards = []
    card_count = {}
    
    for subject in SUBJECTS:
        if subject not in KNOWLEDGE_POINTS:
            continue
        
        points = KNOWLEDGE_POINTS[subject]
        card_count[subject] = len(points)
        all_cards.append(f"    # ========= {subject}（{len(points)}张）=========")
        
        for point in points:
            card = generate_card(point, subject)
            front_escaped = escape_string(card['front'])
            back_escaped = escape_string(card['back'])
            
            card_str = f"""    {{
        "front": "{front_escaped}",
        "back": "{back_escaped}",
        "category": "{card['category']}",
        "tags": [{', '.join(f'"{escape_string(t)}"' for t in card['tags'])}]
    }}"""
            all_cards.append(card_str)
    
    total_cards = sum(card_count.values())
    
    header = f'''# -*- coding: utf-8 -*-
"""
2026法考背诵卡片数据
{len(card_count)}大科目，每科8+张，总计{total_cards}张
"""

MEMORY_CARDS = [

'''
    
    footer = '''

]


def get_stats():
    categories = {}
    for card in MEMORY_CARDS:
        cat = card["category"]
        categories[cat] = categories.get(cat, 0) + 1
    return {"total": len(MEMORY_CARDS), "categories": categories}


if __name__ == "__main__":
    stats = get_stats()
    print(f"总卡片数：{{stats['total']}}")
    for cat, count in stats["categories"].items():
        print(f"  {{cat}}: {{count}} 张")
'''
    
    content = header + ",\n\n".join(all_cards) + "\n" + footer
    
    with open('app/data/memory_cards.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"已生成{total_cards}张卡片，{len(card_count)}个科目")
    for cat, count in card_count.items():
        print(f"  {cat}: {count}张")

if __name__ == "__main__":
    main()
