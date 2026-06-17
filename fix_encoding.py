# 修复数据文件编码问题
import os

def fix_encoding(filepath):
    try:
        # 尝试读取文件
        with open(filepath, 'rb') as f:
            content = f.read()
        
        # 检测编码
        try:
            # 尝试 UTF-8
            text = content.decode('utf-8')
            print(f"{filepath}: 已经是 UTF-8 编码")
            return
        except UnicodeDecodeError:
            pass
        
        # 尝试 GBK
        try:
            text = content.decode('gbk')
            # 重新保存为 UTF-8
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"{filepath}: 已从 GBK 转换为 UTF-8")
            return
        except UnicodeDecodeError:
            pass
        
        print(f"{filepath}: 无法识别编码")
        
    except Exception as e:
        print(f"{filepath}: {e}")

files = [
    'app/data/questions.py',
    'app/data/knowledge_points.py',
    'app/data/memory_cards.py'
]

for f in files:
    fix_encoding(f)

print("Done")
