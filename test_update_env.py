import requests

# 测试API
base_url = "http://localhost:5000"

print("测试更新环境API...")

# 测试更新环境
env_data = {
    "project_id": 4,
    "name": "测试环境",
    "base_url": "http://59.36.173.55:7003",
    "headers": {},
    "description": "q"
}

try:
    response = requests.put(f"{base_url}/api/environments/2", json=env_data)
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
    
    if response.status_code == 200:
        print("环境更新成功！")
    else:
        print("环境更新失败！")
except Exception as e:
    print(f"请求失败: {e}")