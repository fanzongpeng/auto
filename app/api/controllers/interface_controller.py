"""
接口管理控制器
处理接口相关的API请求
"""

from flask import request, jsonify
from app.models.database import InterfaceModel
from app.utils.logger import api_logger


def get_interfaces():
    """获取接口列表"""
    project_id = request.args.get('project_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    interfaces = InterfaceModel.get_all(project_id, page, page_size)
    total_count = InterfaceModel.get_total_count(project_id)
    
    # 计算总页数
    total_pages = (total_count + page_size - 1) // page_size
    
    result = {
        'data': interfaces,
        'pagination': {
            'current_page': page,
            'page_size': page_size,
            'total_count': total_count,
            'total_pages': total_pages
        }
    }
    
    return jsonify(result)


def create_interface():
    """创建接口"""
    data = request.get_json()
    iface_id = InterfaceModel.create(data)
    return jsonify({'id': iface_id, 'message': '接口创建成功'})


def update_interface(iface_id):
    """更新接口"""
    data = request.get_json()
    success = InterfaceModel.update(iface_id, data)
    if success:
        return jsonify({'message': '接口更新成功'})
    else:
        return jsonify({'error': '接口不存在'}), 404


def delete_interface(iface_id):
    """删除接口"""
    success = InterfaceModel.delete(iface_id)
    if success:
        return jsonify({'message': '接口删除成功'})
    else:
        return jsonify({'error': '接口不存在'}), 404