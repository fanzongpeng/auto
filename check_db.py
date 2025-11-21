import sqlite3

conn = sqlite3.connect('test_platform.db')
cursor = conn.cursor()

# 检查表结构
print('Environments表结构:')
cursor.execute('PRAGMA table_info(environments);')
for row in cursor.fetchall():
    print(row)

# 查看现有数据
print('\n现有环境数据:')
cursor.execute('SELECT * FROM environments')
for row in cursor.fetchall():
    print(row)

conn.close()
print("\n检查完成")