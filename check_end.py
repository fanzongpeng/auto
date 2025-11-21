with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()
    
    # 打印最后20行
    for i, line in enumerate(lines[-20:], start=max(len(lines)-19, 1)):
        print(f"{i:4d}: {repr(line)}")