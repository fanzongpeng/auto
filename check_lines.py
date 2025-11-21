with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'r', encoding='utf-8') as f:
    content = f.read()
    lines = content.splitlines()
    print('Total lines:', len(lines))
    print('Last 10 lines:')
    for i, line in enumerate(lines[-10:], start=max(1, len(lines)-9)):
        print(f'{i:4d}: {repr(line)}')