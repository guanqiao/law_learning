import ast
import sys

# 检查 questions.py 文件
filepath = "app/data/questions.py"
try:
    with open(filepath, 'r', encoding='utf-8') as f:
        source = f.read()
    
    # 尝试解析
    tree = ast.parse(source)
    print(f"✓ {filepath} - 语法正确")
    
    # 统计题目数量
    exec(source, globals())
    if 'QUESTIONS' in globals():
        total = sum(len(v) for v in QUESTIONS.values())
        print(f"  题目数量: {total}")
        for k, v in QUESTIONS.items():
            print(f"  {k}: {len(v)} 题")
            
except SyntaxError as e:
    print(f"✗ {filepath} - 语法错误: {e.msg} at line {e.lineno}")
    sys.exit(1)
except Exception as e:
    print(f"✗ {filepath} - 错误: {e}")
    sys.exit(1)

print("\nDone")
