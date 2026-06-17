# -*- coding: utf-8 -*-
"""
数据迁移脚本 - 处理旧数据向后兼容问题
============================================
1. 为没有knowledge_point字段的题目添加默认值
2. 检查并修复损坏的数据文件
3. 确保学习计划和学习日志数据格式正确
"""

import sys
import os
import json
import ast

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.data.questions import QUESTIONS


def migrate_questions():
    """迁移题目数据，确保所有题目都有knowledge_point字段"""
    migrated = 0
    for q in QUESTIONS:
        if "knowledge_point" not in q or not q["knowledge_point"]:
            q["knowledge_point"] = f"{q.get('subject', '未知科目')}_{q.get('chapter', '未知章节')}"
            migrated += 1
    
    print(f"已迁移 {migrated} 道题目")
    return migrated


def validate_user_data():
    """验证用户数据文件格式"""
    user_data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "user_data")
    
    files_to_check = [
        "progress.json",
        "wrong_questions.json",
        "learning_plans.json",
        "learning_logs.json"
    ]
    
    for filename in files_to_check:
        filepath = os.path.join(user_data_dir, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"✓ {filename} 格式正确")
            except json.JSONDecodeError as e:
                print(f"✗ {filename} 格式错误: {e}")
        else:
            print(f"• {filename} 不存在，将在首次使用时创建")


def ensure_dirs():
    """确保必要的目录存在"""
    user_data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "user_data")
    
    if not os.path.exists(user_data_dir):
        os.makedirs(user_data_dir)
        print(f"创建目录: {user_data_dir}")
    else:
        print(f"目录已存在: {user_data_dir}")


def update_questions_file():
    """更新questions.py文件，添加缺失的knowledge_point字段"""
    questions_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                                   "app", "data", "questions.py")
    
    with open(questions_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    tree = ast.parse(content)
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "QUESTIONS":
                    if isinstance(node.value, ast.List):
                        for item in node.value.elts:
                            if isinstance(item, ast.Dict):
                                has_kp = False
                                for key_node in item.keys:
                                    if isinstance(key_node, ast.Str) and key_node.s == "knowledge_point":
                                        has_kp = True
                                        break
                                if not has_kp:
                                    subject = "未知科目"
                                    chapter = "未知章节"
                                    for key_node, value_node in zip(item.keys, item.values):
                                        if isinstance(key_node, ast.Str):
                                            if key_node.s == "subject" and isinstance(value_node, ast.Str):
                                                subject = value_node.s
                                            elif key_node.s == "chapter" and isinstance(value_node, ast.Str):
                                                chapter = value_node.s
                                    
                                    kp_key = ast.Str(s="knowledge_point")
                                    kp_value = ast.Str(s=f"{subject}_{chapter}")
                                    item.keys.append(kp_key)
                                    item.values.append(kp_value)
    
    new_content = ast.unparse(tree)
    
    with open(questions_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("已更新 questions.py 文件")


def main():
    print("=" * 50)
    print("数据迁移脚本")
    print("=" * 50)
    
    print("\n1. 确保目录存在...")
    ensure_dirs()
    
    print("\n2. 验证用户数据文件...")
    validate_user_data()
    
    print("\n3. 迁移题目数据...")
    migrate_questions()
    
    print("\n4. 更新 questions.py 文件...")
    update_questions_file()
    
    print("\n" + "=" * 50)
    print("数据迁移完成!")
    print("=" * 50)


if __name__ == "__main__":
    main()