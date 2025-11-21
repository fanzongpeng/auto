import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('C:\\Users\\Administrator\\Desktop\\auto_platfrom\\test_platform.db')
cursor = conn.cursor()

print("检查数据库结构和数据...")

# 检查表结构
print("\n1. Environments表结构:")
cursor.execute('PRAGMA table_info(environments);')
for row in cursor.fetchall():
    print(f"   {row}")

# 检查现有数据
print("\n2. 现有环境数据:")
cursor.execute('SELECT * FROM environments')
rows = cursor.fetchall()
for row in rows:
    print(f"   {row}")

# 检查是否有不一致的数据
print("\n3. 检查可能的问题数据:")
cursor.execute('SELECT id, name, project_id FROM environments WHERE project_id IS NULL OR project_id = ""')
null_project_rows = cursor.fetchall()
if null_project_rows:
    print("   发现项目ID为空的环境:")
    for row in null_project_rows:
        print(f"   - ID: {row[0]}, 名称: {row[1]}, 项目ID: {row[2]}")
else:
    print("   未发现项目ID为空的环境")

conn.close()
print("\n检查完成")