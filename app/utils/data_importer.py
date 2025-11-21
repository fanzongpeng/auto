"""
数据导入模块
负责导入测试用例和其他数据
"""

import json
from typing import Dict, Any
from app.models.database import DatabaseManager, ProjectModel, InterfaceModel, TestCaseModel


def import_testcases(import_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    导入测试用例
    
    Args:
        import_data: 导入的数据
        
    Returns:
        Dict: 导入结果
    """
    db = DatabaseManager()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    try:
        # 如果导入数据中包含项目信息，先检查或创建项目
        if 'project' in import_data and import_data['project']:
            project = import_data['project']
            # 检查项目是否已存在
            existing_project = conn.execute(
                "SELECT id FROM projects WHERE name=?", (project['name'],)
            ).fetchone()
            
            if existing_project:
                project_id = existing_project['id']
            else:
                # 创建新项目
                cursor.execute(
                    "INSERT INTO projects (name, description) VALUES (?, ?)",
                    (project['name'], project.get('description', ''))
                )
                project_id = cursor.lastrowid
        else:
            # 使用默认项目或创建一个临时项目
            project_id = 1  # 使用默认项目
        
        # 处理接口数据
        interface_mapping = {}  # 旧ID到新ID的映射
        for iface in import_data['interfaces']:
            # 检查接口是否已存在
            existing_iface = conn.execute(
                "SELECT id FROM interfaces WHERE project_id=? AND name=? AND url=?",
                (project_id, iface['name'], iface['url'])
            ).fetchone()
            
            if existing_iface:
                new_iface_id = existing_iface['id']
            else:
                # 创建新接口
                cursor.execute(
                    "INSERT INTO interfaces (project_id, name, url, method, headers, params, body, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (project_id, iface['name'], iface['url'], iface['method'],
                     iface.get('headers'), iface.get('params'), iface.get('body'), iface.get('description'))
                )
                new_iface_id = cursor.lastrowid
            
            # 记录ID映射
            interface_mapping[iface['id']] = new_iface_id
        
        # 处理测试用例数据
        imported_cases = 0
        for case in import_data['test_cases']:
            # 获取映射后的新接口ID
            new_interface_id = interface_mapping.get(case['interface_id'])
            if not new_interface_id:
                continue  # 跳过没有找到对应接口的用例
            
            # 检查用例是否已存在
            existing_case = conn.execute(
                "SELECT id FROM test_cases WHERE interface_id=? AND name=?",
                (new_interface_id, case['name'])
            ).fetchone()
            
            if existing_case:
                # 更新现有用例
                cursor.execute(
                    """UPDATE test_cases SET 
                       params=?, body=?, expected_result=?, headers=?, description=?, 
                       is_scene=?, scene_steps=?
                       WHERE id=?""",
                    (case.get('params'), case.get('body'), case.get('expected_result'),
                     case.get('headers'), case.get('description'),
                     case.get('is_scene', 0), case.get('scene_steps'), existing_case['id'])
                )
            else:
                # 创建新用例
                cursor.execute(
                    "INSERT INTO test_cases (interface_id, name, params, body, expected_result, headers, description, is_scene, scene_steps) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (new_interface_id, case['name'], case.get('params'), case.get('body'),
                     case.get('expected_result'), case.get('headers'), case.get('description'),
                     case.get('is_scene', 0), case.get('scene_steps'))
                )
                imported_cases += 1
        
        conn.commit()
        
        return {
            'message': '测试用例导入成功',
            'imported_interfaces': len(import_data['interfaces']),
            'imported_test_cases': imported_cases
        }
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()