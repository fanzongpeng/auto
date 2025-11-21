import requests
import json

# 测试新的场景用例参数提取API
url = "http://localhost:5001/api/execute_scene_test"
headers = {
    "Content-Type": "application/json"
}
data = {
    "case_id": 11,
    "env_id": 1
}

try:
    response = requests.post(url, headers=headers, data=json.dumps(data))
    print("状态码:", response.status_code)
    print("响应内容:", response.text)
except Exception as e:
    print("请求失败:", str(e))