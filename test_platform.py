import requests
import json

# 测试API端点
base_url = "http://localhost:5000"

print("开始测试接口自动化测试平台功能...")

# 1. 测试获取环境列表
print("\n1. 测试获取环境列表:")
try:
    response = requests.get(f"{base_url}/api/environments")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
except Exception as e:
    print(f"错误: {e}")

# 2. 测试添加项目
print("\n2. 测试添加项目:")
try:
    project_data = {
        "name": "测试项目",
        "description": "用于测试的项目"
    }
    response = requests.post(f"{base_url}/api/projects", json=project_data)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    project_id = response.json().get('id')
except Exception as e:
    print(f"错误: {e}")

# 3. 测试获取项目列表
print("\n3. 测试获取项目列表:")
try:
    response = requests.get(f"{base_url}/api/projects")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
except Exception as e:
    print(f"错误: {e}")

# 4. 测试添加接口
print("\n4. 测试添加接口:")
try:
    if 'project_id' in locals():
        interface_data = {
            "project_id": project_id,
            "name": "测试接口",
            "url": "/test",
            "method": "GET",
            "headers": {},
            "params": {},
            "body": {},
            "description": "用于测试的接口"
        }
        response = requests.post(f"{base_url}/api/interfaces", json=interface_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        interface_id = response.json().get('id')
except Exception as e:
    print(f"错误: {e}")

# 5. 测试获取接口列表
print("\n5. 测试获取接口列表:")
try:
    if 'project_id' in locals():
        response = requests.get(f"{base_url}/api/interfaces?project_id={project_id}")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
except Exception as e:
    print(f"错误: {e}")

# 6. 测试添加用例
print("\n6. 测试添加用例:")
try:
    if 'interface_id' in locals():
        test_case_data = {
            "interface_id": interface_id,
            "name": "测试用例",
            "params": {"test": "value"},
            "body": {},
            "headers": {},
            "expected_result": {"status_code": 200},
            "description": "用于测试的用例"
        }
        response = requests.post(f"{base_url}/api/test_cases", json=test_case_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        case_id = response.json().get('id')
except Exception as e:
    print(f"错误: {e}")

# 7. 测试执行单个用例
print("\n7. 测试执行单个用例:")
try:
    if 'case_id' in locals():
        execution_data = {
            "case_id": case_id,
            "env_id": 1
        }
        response = requests.post(f"{base_url}/api/execute_test", json=execution_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
except Exception as e:
    print(f"错误: {e}")

# 8. 测试获取测试报告
print("\n8. 测试获取测试报告:")
try:
    response = requests.get(f"{base_url}/api/test_report")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
except Exception as e:
    print(f"错误: {e}")

print("\n功能测试完成！")