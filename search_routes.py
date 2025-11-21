with open('app/api/routes.py', 'r', encoding='utf-8') as f:
    content = f.read()
    print("Full content of function:")
    start = content.find("def test_cases():")
    if start != -1:
        # 找到函数的结束位置 - 直到下一个非缩进函数定义
        import re
        # 先找到函数完整内容
        end = start
        lines = content[start:].split('\n')
        initial_indent = len(lines[0]) - len(lines[0].lstrip())
        
        i = 1
        for line in lines[1:]:
            if line.strip() == "":
                i += 1
                continue
            current_indent = len(line) - len(line.lstrip())
            # 如果行有内容且缩进小于等于初始缩进，可能是函数结束
            if line.strip() and current_indent <= initial_indent:
                # 检查是否是新的函数定义
                if line.lstrip().startswith('def ') or line.lstrip().startswith('@api_bp'):
                    break
            i += 1
        
        end = start + sum(len(l) + 1 for l in lines[:i])  # +1 for newline
        actual_end = start + len('\n'.join(lines[:i-1]))
        print("Original function content:")
        print(repr(content[start:actual_end]))
        print("\nActual content:")
        print(content[start:actual_end])