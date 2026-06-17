import ast
import os

def check_syntax(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            source = f.read()
        ast.parse(source)
        return True, None
    except SyntaxError as e:
        return False, f"SyntaxError: {e.msg} at line {e.lineno}"
    except Exception as e:
        return False, f"Error: {e}"

files_to_check = [
    'app/__init__.py',
    'app/data/__init__.py',
    'app/data/questions.py',
    'app/data/knowledge_points.py',
    'app/data/memory_cards.py',
    'app/core/__init__.py',
    'app/core/data_manager.py',
    'app/core/progress_manager.py',
    'app/core/app_state.py',
    'app/ui/__init__.py',
    'app/ui/theme.py',
    'app/ui/base_page.py',
    'app/ui/main_frame.py',
    'app/ui/practice_page.py',
    'app/ui/notes_page.py',
    'app/ui/progress_page.py',
    'app/ui/memory_page.py',
    'app/ui/exam_page.py',
    'app/ui/wrong_page.py',
    'main.py'
]

print("Checking Python files syntax...")
errors = []
for filepath in files_to_check:
    success, msg = check_syntax(filepath)
    if success:
        print(f"✓ {filepath}")
    else:
        print(f"✗ {filepath}: {msg}")
        errors.append((filepath, msg))

if errors:
    print(f"\nFound {len(errors)} errors:")
    for filepath, msg in errors:
        print(f"  {filepath}: {msg}")
else:
    print("\nAll files passed syntax check!")
