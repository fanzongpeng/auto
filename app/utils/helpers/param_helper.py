"""
参数处理工具函数
包含参数提取、替换等功能
"""

import json
import re
from typing import Dict, Any, List, Optional
from app.utils.logger import utils_logger


def extract_parameter_from_response(response_data, extraction_config):
    """
    从响应数据中提取参数值
    
    Args:
        response_data: 响应数据
        extraction_config: 提取配置，包含 type, source, expression 等字段
        
    Returns:
        提取到的参数值，如果提取失败则返回 None
    """
    extraction_type = extraction_config.get('type')
    expression = extraction_config.get('expression')
    source = extraction_config.get('source', 'response_body')

    # 获取需要提取的源数据
    if source == 'response_body':
        source_data = response_data.get('body', '')
    elif source == 'response_headers':
        source_data = response_data.get('headers', {})
    elif source == 'status_code':
        return response_data.get('status_code')
    else:
        return None

    try:
        if extraction_type == 'jsonpath':
            # JSONPath 提取
            try:
                # 尝试将响应体解析为JSON
                json_data = json.loads(source_data) if isinstance(source_data, str) else source_data
                
                # 检查是否安装了jsonpath-ng库
                try:
                    from jsonpath_ng import parse as jsonpath_parse
                except ImportError:
                    utils_logger.error("jsonpath-ng库未安装，无法执行JSONPath提取")
                    return None
                
                jsonpath_expr = jsonpath_parse(expression)
                matches = [match.value for match in jsonpath_expr.find(json_data)]
                return matches[0] if matches else None
            except (json.JSONDecodeError, ValueError):
                # 如果源数据本身是JSON对象，直接使用
                try:
                    from jsonpath_ng import parse as jsonpath_parse
                except ImportError:
                    utils_logger.error("jsonpath-ng库未安装，无法执行JSONPath提取")
                    return None
                    
                jsonpath_expr = jsonpath_parse(expression)
                matches = [match.value for match in jsonpath_expr.find(source_data)]
                return matches[0] if matches else None
        elif extraction_type == 'xpath':
            # XPath 提取
            if isinstance(source_data, str):
                # 检查是否安装了lxml库
                try:
                    from lxml import etree
                except ImportError:
                    utils_logger.error("lxml库未安装，无法执行XPath提取")
                    return None
                    
                tree = etree.fromstring(source_data)
                elements = tree.xpath(expression)
                return elements[0] if elements else None
            else:
                return None
        elif extraction_type == 'regex':
            # 正则表达式提取
            if isinstance(source_data, str):
                match = re.search(expression, source_data)
                return match.group(1) if match and match.lastindex else (match.group(0) if match else None)
            else:
                return None
        else:
            return None
    except Exception as e:
        utils_logger.error(f"参数提取失败: {extraction_type}, 表达式: {expression}, 错误: {str(e)}")
        return None


def update_nested_dict(data, key, value):
    """
    递归更新嵌套字典中的值
    """
    if isinstance(data, dict):
        for k, v in data.items():
            if k == key:
                data[k] = value
            else:
                update_nested_dict(v, key, value)
    elif isinstance(data, list):
        for item in data:
            update_nested_dict(item, key, value)


def update_test_case_params(test_case_id, extracted_params, replace_configs):
    """
    根据已提取的参数更新测试用例参数
    
    Args:
        test_case_id: 测试用例ID
        extracted_params: 已提取的参数字典
        replace_configs: 替换配置列表
        
    Returns:
        更新后的测试用例数据
    """
    from app.models.database import DatabaseManager, TestCaseModel, InterfaceModel, EnvironmentModel, TestRecordModel
    
    db = DatabaseManager()
    conn = db.get_connection()
    
    try:
        # 获取原始测试用例数据
        test_case = conn.execute("SELECT * FROM test_cases WHERE id=?", (test_case_id,)).fetchone()
        if not test_case:
            return None

        # 转换为可修改的字典
        updated_case = dict(test_case)
        
        # 应用参数替换
        for replace_config in replace_configs:
            param_name = replace_config.get('param_name')
            target_field = replace_config.get('target_field')  # 'body', 'params', 'headers' 等
            extracted_param_name = replace_config.get('extracted_param_name')
            
            if extracted_param_name in extracted_params:
                param_value = extracted_params[extracted_param_name]
                
                if target_field == 'body':
                    # 更新请求体中的参数
                    if updated_case['body']:
                        body = json.loads(updated_case['body'])
                        # 使用参数名更新body中的值
                        update_nested_dict(body, param_name, param_value)
                        updated_case['body'] = json.dumps(body, ensure_ascii=False)
                elif target_field == 'params':
                    # 更新URL参数
                    if updated_case['params']:
                        params = json.loads(updated_case['params'])
                        params[param_name] = param_value
                        updated_case['params'] = json.dumps(params, ensure_ascii=False)
                elif target_field == 'headers':
                    # 更新请求头
                    if updated_case['headers']:
                        headers = json.loads(updated_case['headers'])
                        headers[param_name] = param_value
                        updated_case['headers'] = json.dumps(headers, ensure_ascii=False)
                elif target_field == 'interface_url':
                    # 更新接口URL（如果需要）
                    if updated_case['interface_url']:
                        updated_case['interface_url'] = updated_case['interface_url'].replace(f'{{{param_name}}}', str(param_value))
                        
        return updated_case
    finally:
        conn.close()


def execute_single_test_case_with_params(test_case_data, env_id: int):
    """
    使用自定义参数执行单个测试用例
    
    Args:
        test_case_data: 测试用例数据
        env_id: 环境ID
        
    Returns:
        Dict: 执行结果
    """
    from app.utils.test_executor import execute_single_test_case, get_json_value_by_path
    from app.models.database import DatabaseManager, TestCaseModel, InterfaceModel, EnvironmentModel, TestRecordModel
    from app.utils.logger import utils_logger
    import requests
    import time
    
    # 这个函数与execute_single_test_case逻辑相似，但使用传入的用例数据而不是从数据库查询
    utils_logger.info(f"开始执行测试用例，ID: {test_case_data['id']}，环境ID: {env_id}")
    start_time = time.time()  # 记录开始时间
    
    db = DatabaseManager()
    conn = db.get_connection()
    
    try:
        # 获取接口详情
        interface = conn.execute("SELECT * FROM interfaces WHERE id=?", (test_case_data['interface_id'],)).fetchone()
        if not interface:
            utils_logger.warning(f"接口不存在，ID: {test_case_data['interface_id']}")
            return {'status': 'FAIL', 'message': '接口不存在'}
        
        # 获取环境配置
        environment = conn.execute("SELECT * FROM environments WHERE id=?", (env_id,)).fetchone()
        if not environment:
            utils_logger.warning(f"环境不存在，ID: {env_id}")
            return {'status': 'FAIL', 'message': '环境不存在'}
        
        # 构建请求
        url = environment['base_url'] + interface['url']
        method = interface['method'].upper()
        utils_logger.debug(f"构建请求: {method} {url}")
        
        # 解析请求参数 - 使用更新后的用例数据
        headers = json.loads(interface['headers'] or '{}')
        case_headers = json.loads(test_case_data['headers'] or '{}')
        headers.update(case_headers)
        
        params = json.loads(test_case_data['params'] or '{}')
        body = json.loads(test_case_data['body'] or '{}')
        
        # 执行请求
        try:
            utils_logger.debug(f"发送 {method} 请求到 {url}")
            if method == 'GET':
                response = requests.get(url, params=params, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, params=params, json=body, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, params=params, json=body, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, params=params, headers=headers, timeout=30)
            else:
                utils_logger.error(f"不支持的请求方法: {method}")
                return {'status': 'FAIL', 'message': f'不支持的请求方法: {method}'}
            
            # 验证结果
            response_data = {
                'status_code': response.status_code,
                'headers': dict(response.headers),
                'body': response.text
            }
            utils_logger.debug(f"请求响应状态码: {response.status_code}")
            
            # 多样化的断言机制
            expected = json.loads(test_case_data['expected_result'] or '{}')
            status = 'PASS'
            assertion_details = []
            
            # 状态码断言
            if 'status_code' in expected and expected['status_code'] != response.status_code:
                status = 'FAIL'
                assertion_details.append(f"状态码不匹配: 期望 {expected['status_code']}, 实际 {response.status_code}")
            
            # 响应头断言
            if 'headers' in expected:
                for header_name, expected_value in expected['headers'].items():
                    if header_name not in response.headers:
                        status = 'FAIL'
                        assertion_details.append(f"响应头缺失: {header_name}")
                    elif response.headers[header_name] != expected_value:
                        status = 'FAIL'
                        assertion_details.append(f"响应头值不匹配: {header_name}, 期望 {expected_value}, 实际 {response.headers[header_name]}")
            
            # 响应体断言
            try:
                response_json = response.json()
            except:
                response_json = response.text
                
            if 'body_contains' in expected:
                # 检查响应体是否包含特定内容
                if isinstance(response_json, str):
                    if expected['body_contains'] not in response_json:
                        status = 'FAIL'
                        assertion_details.append(f"响应体不包含: {expected['body_contains']}")
                elif isinstance(response_json, dict):
                    # 对于JSON响应，转换为字符串检查
                    if expected['body_contains'] not in json.dumps(response_json, ensure_ascii=False):
                        status = 'FAIL'
                        assertion_details.append(f"响应体不包含: {expected['body_contains']}")
            
            if 'json_path' in expected:
                # JSON路径断言
                for path, expected_val in expected['json_path'].items():
                    try:
                        actual_val = get_json_value_by_path(response_json, path)
                        if actual_val != expected_val:
                            status = 'FAIL'
                            assertion_details.append(f"JSON路径 {path} 值不匹配: 期望 {expected_val}, 实际 {actual_val}")
                    except Exception as e:
                        status = 'FAIL'
                        assertion_details.append(f"JSON路径 {path} 访问失败: {str(e)}")
            
            if 'response_time' in expected:
                # 响应时间断言
                response_time = (time.time() - start_time) * 1000  # 转换为毫秒
                if response_time > expected['response_time']:
                    status = 'FAIL'
                    assertion_details.append(f"响应时间超时: 期望 < {expected['response_time']}ms, 实际 {response_time:.2f}ms")
            
            # 记录测试结果
            execution_details = {
                'request': {
                    'url': url,
                    'method': method,
                    'headers': headers,
                    'params': params,
                    'body': body
                },
                'response': response_data,
                'expected': expected,
                'assertion_details': assertion_details,
                'response_time': (time.time() - start_time) * 1000  # 响应时间（毫秒）
            }
            
            record_data = {
                'case_id': test_case_data['id'],
                'status': status,
                'response_data': json.dumps(response_data),
                'execution_details': json.dumps(execution_details)
            }
            
            TestRecordModel.create(record_data)
            utils_logger.info(f"测试用例执行完成，ID: {test_case_data['id']}，状态: {status}")
            
            return {
                'status': status,
                'response': response_data,
                'assertion_details': assertion_details
            }
        except requests.exceptions.Timeout:
            utils_logger.error(f"请求超时，用例ID: {test_case_data['id']}")
            return {'status': 'FAIL', 'message': '请求超时'}
        except Exception as e:
            utils_logger.error(f"执行测试用例时发生错误，用例ID: {test_case_data['id']}, 错误: {str(e)}")
            return {'status': 'FAIL', 'message': str(e)}
    finally:
        conn.close()