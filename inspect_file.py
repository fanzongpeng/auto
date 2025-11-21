import os
file_path = r'C:\Users\potato\Desktop\auto_platfrom\app\static\js\main.js'
with open(file_path, 'rb') as f:
    f.seek(0, os.SEEK_END)
    size = f.tell()
    f.seek(max(0, size - 100), os.SEEK_SET)  # 从文件末尾前100个字节开始读取
    content = f.read()
    print('Last 100 bytes of file:')
    print(repr(content))
    print()
    print('Last 100 bytes as string:')
    print(content.decode('utf-8', errors='replace'))