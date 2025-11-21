import re

# 读取文件
with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找 deleteTestCase 函数结束处多余的 }
# 模式：找到 deleteTestCase 函数，然后找到连续的两个或三个右大括号
pattern = r'(function deleteTestCase\(id\) \{.*?catch\(error => console\.error\('Error deleting test case:', error\)\);\s*\}\s*\}\s*\}\s*\n\s*// 复制测试用例)'

# 更简单的方式：直接查找连续的两个 } 后跟注释的部分
# 我们查找 "}\n}\n\n// 复制测试用例" 并将其替换为 "}\n\n// 复制测试用例"
fixed_content = re.sub(r'(\}\s*\n\s*\}\s*\n\s*\n\s*// 复制测试用例)', r'}\n\n// 复制测试用例', content)

# 如果上面的替换没有成功，尝试另一种模式
if fixed_content == content:
    # 尝试查找 "}\n}\n// 复制测试用例" 模式
    fixed_content = re.sub(r'(\}\s*\n\s*\}\s*\n\s*// 复制测试用例)', r'}\n// 复制测试用例', content)

# 如果上面的替换没有成功，尝试更简单的模式
if fixed_content == content:
    # 查找 "}\n}\n" 形式并替换为 "}\n"
    fixed_content = re.sub(r'(\}\s*\n\s*\}\s*\n\s*\n)', r'}\n\n', content)

# 再次检查是否修复了问题，如果仍未修复，尝试最直接的方式
if fixed_content == content:
    # 用更简单的方式：查找 deleteTestCase 函数结束部分
    lines = content.splitlines()
    for i in range(len(lines)):
        if 'loadTestCases();' in lines[i] and i+1 < len(lines) and '}' in lines[i+1] and i+2 < len(lines) and '}' in lines[i+2]:
            # 检查是否是连续的两个 }，需要删除一个
            if lines[i+1].strip() == '}' and lines[i+2].strip() == '}' and '//' in lines[i+3]:
                # 删除多余的 }
                del lines[i+2]
                fixed_content = '\n'.join(lines)
                break

with open(r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js', 'w', encoding='utf-8') as f:
    f.write(fixed_content)

print("Fixed the extra } in deleteTestCase function")