"""
测试执行控制器
处理测试执行相关的API请求
"""

from flask import request, jsonify
from app.models.database import TestCaseModel
from app.utils.test_executor import execute_single_test_case, execute_scene_test_case, execute_batch_test_cases
from app.utils.email_sender import check_and_send_notifications
from app.utils.logger import api_logger


def execute_test():
    """执行单个测试用例"""
    data = request.get_json()
    case_id = data['case_id']
    env_id = data.get('env_id', 1)  # 默认环境
    
    test_case = TestCaseModel.get_by_id(case_id)
    if not test_case:
        return jsonify({'status': 'FAIL', 'message': '用例不存在'})
    
    if test_case['is_scene']:
        result = execute_scene_test_case(case_id, env_id)
    else:
        result = execute_single_test_case(case_id, env_id)
    
    # 检查是否需要发送邮件通知
    if result['status'] == 'FAIL':
        event_data = {
            'case_id': case_id,
            'case_name': test_case['name'],
            'status': 'FAIL',
            'message': result.get('message', ''),
            'assertion_details': result.get('assertion_details', [])
        }
        check_and_send_notifications('test_failure', event_data)
    elif result['status'] == 'PASS':
        event_data = {
            'case_id': case_id,
            'case_name': test_case['name'],
            'status': 'PASS'
        }
        check_and_send_notifications('test_success', event_data)
    
    return jsonify(result)


def execute_batch():
    """批量执行测试用例"""
    data = request.get_json()
    case_ids = data['case_ids']
    env_id = data.get('env_id', 1)  # 默认环境
    
    results = []
    for case_id in case_ids:
        test_case = TestCaseModel.get_by_id(case_id)
        if not test_case:
            results.append({'case_id': case_id, 'status': 'FAIL', 'message': '用例不存在'})
            continue
        
        if test_case['is_scene']:
            result = execute_scene_test_case(case_id, env_id)
        else:
            result = execute_single_test_case(case_id, env_id)
        
        results.append({'case_id': case_id, 'result': result})
    
    return jsonify({'results': results})