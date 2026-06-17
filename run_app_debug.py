import sys
import traceback

sys.stdout = open('app_stdout.txt', 'w', encoding='utf-8')
sys.stderr = open('app_stderr.txt', 'w', encoding='utf-8')

try:
    print('Starting app...')
    exec(open('main.py', encoding='utf-8').read())
except Exception as e:
    print(f'Exception: {e}')
    traceback.print_exc()
