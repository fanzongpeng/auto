import re

# 读取文件
with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 统一缩进为4个空格
updated_lines = []
for line in lines:
    # 将制表符替换为4个空格
    line = line.replace('\t', '    ')
    
    # 检查行首的空格数，将其规范化为4的倍数
    leading_spaces = len(line) - len(line.lstrip(' '))
    if leading_spaces > 0:
        normalized_indent = (leading_spaces // 4) * 4
        line = ' ' * normalized_indent + line.lstrip(' ')
    
    updated_lines.append(line)

# 写回文件
with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'w', encoding='utf-8') as f:
    f.writelines(updated_lines)

print('缩进已统一为4个空格格式')