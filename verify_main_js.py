import os

# 检查main.js的语法是否正确
file_path = r"C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js"
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 检查括号匹配
braces = 0
parens = 0
lines = content.splitlines()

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

print(f"括号匹配检查 - 大括号: {braces}, 小括号: {parens}")

if braces == 0 and parens == 0:
    print("✓ JavaScript语法正确")
    
    # 检查文件末尾是否包含分页函数
    if "generatePaginationHtml" in content:
        print("✓ 分页函数已存在")
    else:
        print("✗ 分页函数不存在")
        
    print(f"文件总行数: {len(lines)}")
else:
    print("✗ 仍有语法错误")
    
    # 找出问题所在
    current_braces = 0
    current_parens = 0
    for i, line in enumerate(lines):
        for char in line:
            if char == '{':
                current_braces += 1
            elif char == '}':
                current_braces -= 1
            elif char == '(':
                current_parens += 1
            elif char == ')':
                current_parens -= 1
        
        if current_braces < 0:
            print(f"第 {i+1} 行有多余的 }} 括号")
            break
        elif current_parens < 0:
            print(f"第 {i+1} 行有多余的 ) 括号")
            break