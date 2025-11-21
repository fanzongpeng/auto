import os
file_path = r"C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js"
if os.path.exists(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        lines = content.splitlines()
        print(f"文件总行数: {len(lines)}")
        print("文件末尾10行:")
        for i, line in enumerate(lines[-10:], len(lines)-9):
            print(f"{i}: {repr(line)}")
        
        # 检查括号匹配
        braces = 0
        parens = 0
        for line_num, line in enumerate(lines, 1):
            for char in line:
                if char == '{':
                    braces += 1
                elif char == '}':
                    braces -= 1
                elif char == '(':
                    parens += 1
                elif char == ')':
                    parens -= 1
        print(f"\n括号匹配检查 - 大括号: {braces}, 小括号: {parens}")
        
        # 检查最后100个字符
        print(f"\n文件末尾100个字符: {repr(content[-100:])}")
else:
    print(f"文件不存在: {file_path}")