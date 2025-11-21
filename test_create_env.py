import requests
import json

# 测试API
base_url = "http://localhost:5000"

print("测试创建环境API...")

# 测试数据
env_data = {
    "project_id": 4,
    "name": "测试环境",
    "base_url": "http://test.com",
    "headers": {},
    "description": "测试环境"
}

try:
    response = requests.post(f"{base_url}/api/environments", json=env_data)
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
    
    if response.status_code == 200:
        print("环境创建成功！")
    else:
        print("环境创建失败！")
except Exception as e:
    print(f"请求失败: {e}")