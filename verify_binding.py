import requests

# 测试API
base_url = "http://localhost:5000"

print("测试环境与项目绑定功能...")

# 1. 获取所有项目
print("\n1. 获取所有项目:")
try:
    response = requests.get(f"{base_url}/api/projects")
    projects = response.json()
    print(f"项目数量: {len(projects)}")
    for proj in projects:
        print(f"  - ID: {proj['id']}, 名称: {proj['name']}")
except Exception as e:
    print(f"错误: {e}")

# 2. 获取所有环境
print("\n2. 获取所有环境:")
try:
    response = requests.get(f"{base_url}/api/environments")
    environments = response.json()
    print(f"环境数量: {len(environments)}")
    for env in environments:
        print(f"  - ID: {env['id']}, 名称: {env['name']}, 项目ID: {env.get('project_id', 'None')}")
except Exception as e:
    print(f"错误: {e}")

# 3. 尝试按项目获取环境
print("\n3. 尝试按项目获取环境 (项目ID: 4):")
try:
    response = requests.get(f"{base_url}/api/environments?project_id=4")
    env_by_project = response.json()
    print(f"项目4的环境数量: {len(env_by_project)}")
    for env in env_by_project:
        print(f"  - ID: {env['id']}, 名称: {env['name']}, 项目ID: {env.get('project_id')}")
except Exception as e:
    print(f"错误: {e}")

# 4. 尝试创建一个与项目关联的新环境
print("\n4. 尝试创建一个与项目关联的新环境:")
try:
    new_env_data = {
        "project_id": 4,  # 使用存在的项目ID
        "name": "项目关联环境",
        "base_url": "http://example.com",
        "headers": {},
        "description": "与项目关联的测试环境"
    }
    response = requests.post(f"{base_url}/api/environments", json=new_env_data)
    print(f"创建环境响应: {response.json()}")
except Exception as e:
    print(f"错误: {e}")

# 5. 再次获取项目4的环境，看是否已添加
print("\n5. 再次获取项目4的环境:")
try:
    response = requests.get(f"{base_url}/api/environments?project_id=4")
    env_by_project = response.json()
    print(f"项目4的环境数量: {len(env_by_project)}")
    for env in env_by_project:
        print(f"  - ID: {env['id']}, 名称: {env['name']}, 项目ID: {env.get('project_id')}")
except Exception as e:
    print(f"错误: {e}")