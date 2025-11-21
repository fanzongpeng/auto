import requests

# 测试API
base_url = "http://localhost:5000"

print("测试API功能...")

# 获取所有项目
print("\n获取所有项目:")
response = requests.get(f"{base_url}/api/projects")
print(f"状态码: {response.status_code}")
projects = response.json()
print(f"项目数量: {len(projects)}")
for proj in projects:
    print(f"  - ID: {proj['id']}, 名称: {proj['name']}")

# 获取所有环境
print("\n获取所有环境:")
response = requests.get(f"{base_url}/api/environments")
print(f"状态码: {response.status_code}")
environments = response.json()
print(f"环境数量: {len(environments)}")
for env in environments:
    print(f"  - ID: {env['id']}, 名称: {env['name']}, 项目ID: {env.get('project_id', 'None')}")

# 尝试创建一个新环境
print("\n尝试创建一个与项目关联的新环境:")
new_env_data = {
    "project_id": 4,  # 使用存在的项目ID
    "name": "测试环境",
    "base_url": "http://test.com",
    "headers": {},
    "description": "测试环境"
}
response = requests.post(f"{base_url}/api/environments", json=new_env_data)
print(f"创建环境状态码: {response.status_code}")
print(f"创建环境响应: {response.text}")

# 再次获取环境
print("\n再次获取所有环境:")
response = requests.get(f"{base_url}/api/environments")
print(f"状态码: {response.status_code}")
environments = response.json()
print(f"环境数量: {len(environments)}")
for env in environments:
    print(f"  - ID: {env['id']}, 名称: {env['name']}, 项目ID: {env.get('project_id', 'None')}")