# 修复main.js文件中的特殊字符和多余括号
with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复特殊的\;字符组合
content = content.replace(';
};
}', ';
}\n}
}')
content = content.replace(';;', ';
')
content = content.replace('
};
}\n}
', '
}\n}\n}
')
# 移除文件末尾的多余}
lines = content.splitlines()
while lines and lines[-1].strip() == '}':
    lines.pop()
content = '\n'.join(lines)

# 确保文件以适当的换行符结尾
if not content.endswith('\n'):
    content += '\n'

with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'w', encoding='utf-8') as f:
    f.write(content)

print("File has been fixed!")