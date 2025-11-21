"""
测试用例管理控制器
处理测试用例相关的API请求
"""

from flask import request, jsonify
from app.models.database import TestCaseModel, InterfaceModel
from app.utils.test_executor import execute_single_test_case, execute_scene_test_case, execute_scene_test_case_with_params
from app.utils.email_sender import check_and_send_notifications
from app.utils.logger import api_logger
import json
import pytz
from datetime import datetime


def get_test_cases():
    """获取测试用例列表"""
    interface_id = request.args.get('interface_id', type=int)
    project_id = request.args.get('project_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    if project_id:
        # 根据项目ID获取用例
        test_cases = TestCaseModel.get_by_project_id(project_id, page, page_size)
        total_count = TestCaseModel.get_total_count(project_id=project_id)
        # 处理场景用例步骤信息
        beijing_tz = pytz.timezone('Asia/Shanghai')
        for case in test_cases:
            # 如果是场景用例，获取步骤信息
            if case.get('is_scene') and case.get('scene_steps'):
                try:
                    scene_steps = json.loads(case['scene_steps'])
                    for step in scene_steps:
                        # 获取步骤中用例的详细信息
                        if 'case_id' in step:
                            step_case = TestCaseModel.get_by_id(step['case_id'])
                            if step_case:
                                step['case_name'] = step_case.get('name', f'用例 {step["case_id"]}')
                                # 获取关联的接口和项目信息
                                if step_case.get('interface_id'):
                                    interface = InterfaceModel.get_by_id(step_case['interface_id'])
                                    if interface:
                                        step['interface_name'] = interface.get('name', f'接口 {step_case["interface_id"]}')
                                        step['project_id'] = interface.get('project_id')  # 添加项目ID信息
                except:
                    pass  # 如果解析失败，保持原有数据不变
    elif interface_id:
        test_cases = TestCaseModel.get_all(interface_id, page, page_size)
        total_count = TestCaseModel.get_total_count(interface_id=interface_id)
    else:
        test_cases = TestCaseModel.get_all(None, page, page_size)
        total_count = TestCaseModel.get_total_count()
    
    # 计算总页数
    total_pages = (total_count + page_size - 1) // page_size
    
    result = {
        'data': test_cases,
        'pagination': {
            'current_page': page,
            'page_size': page_size,
            'total_count': total_count,
            'total_pages': total_pages
        }
    }
    
    return jsonify(result)


def create_test_case():
    """创建测试用例"""
    data = request.get_json()
    case_id = TestCaseModel.create(data)
    return jsonify({'id': case_id, 'message': '用例创建成功'})


def update_test_case(case_id):
    """更新测试用例"""
    data = request.get_json()
    success = TestCaseModel.update(case_id, data)
    if success:
        return jsonify({'message': '用例更新成功'})
    else:
        return jsonify({'error': '用例不存在'}), 404


def delete_test_case(case_id):
    """删除测试用例"""
    success = TestCaseModel.delete(case_id)
    if success:
        return jsonify({'message': '用例删除成功'})
    else:
        return jsonify({'error': '用例不存在'}), 404


def execute_scene_test():
    """执行场景用例，支持参数提取和替换"""
    data = request.get_json()
    case_id = data['case_id']
    env_id = data.get('env_id', 1)  # 默认环境
    
    test_case = TestCaseModel.get_by_id(case_id)
    if not test_case:
        return jsonify({'status': 'FAIL', 'message': '用例不存在'})
    
    if not test_case['is_scene']:
        return jsonify({'status': 'FAIL', 'message': '不是场景用例'})
    
    # 执行场景用例
    result = execute_scene_test_case_with_params(case_id, env_id)
    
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