"""
报告生成器模块
负责生成各种格式的测试报告
"""

import json
from datetime import datetime
from typing import Dict, Any, Optional
from app.models.database import DatabaseManager, TestCaseModel


def generate_test_report(case_id: Optional[int] = None) -> Dict[str, Any]:
    """
    生成测试报告
    
    Args:
        case_id: 用例ID，如果提供则只生成该用例的报告
        
    Returns:
        Dict: 测试报告
    """
    db = DatabaseManager()
    conn = db.get_connection()
    
    try:
        if case_id:
            records = conn.execute(
                "SELECT * FROM test_records WHERE case_id=? ORDER BY execution_time DESC", (case_id,)
            ).fetchall()
        else:
            records = conn.execute(
                "SELECT * FROM test_records ORDER BY execution_time DESC"
            ).fetchall()
    finally:
        conn.close()
    
    if not records:
        return {
            'summary': {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'pass_rate': 0
            },
            'details': []
        }
    
    total = len(records)
    passed = sum(1 for record in records if record['status'] == 'PASS')
    failed = total - passed
    pass_rate = (passed / total) * 100 if total > 0 else 0
    
    details = []
    for record in records:
        detail = dict(record)
        # 将JSON字符串转换回对象
        if record['response_data']:
            try:
                detail['response_data'] = json.loads(record['response_data'])
            except:
                pass
        if record['execution_details']:
            try:
                detail['execution_details'] = json.loads(record['execution_details'])
            except:
                pass
        details.append(detail)
    
    return {
        'summary': {
            'total': total,
            'passed': passed,
            'failed': failed,
            'pass_rate': round(pass_rate, 2)
        },
        'details': details
    }


def generate_html_report(case_id: Optional[int] = None) -> str:
    """
    生成HTML格式的测试报告
    
    Args:
        case_id: 用例ID，如果提供则只生成该用例的报告
        
    Returns:
        str: HTML格式的报告内容
    """
    report = generate_test_report(case_id)
    
    # 构建HTML报告
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>接口自动化测试报告</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .summary {{ background: #f0f8ff; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .summary-item {{ display: inline-block; margin-right: 20px; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .pass {{ color: green; }}
            .fail {{ color: red; }}
            .details {{ background: #f9f9f9; padding: 10px; margin: 5px 0; border-left: 3px solid #ccc; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>接口自动化测试报告</h1>
            <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <h3>测试摘要</h3>
            <div class="summary-item">总计: <strong>{report['summary']['total']}</strong></div>
            <div class="summary-item">通过: <span class="pass"><strong>{report['summary']['passed']}</strong></span></div>
            <div class="summary-item">失败: <span class="fail"><strong>{report['summary']['failed']}</strong></span></div>
            <div class="summary-item">通过率: <strong>{report['summary']['pass_rate']}%</strong></div>
        </div>
        
        <h3>测试详情</h3>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>用例名称</th>
                    <th>执行时间</th>
                    <th>状态</th>
                    <th>详细信息</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for record in report['details']:
        # 获取用例名称
        test_case = TestCaseModel.get_by_id(record['case_id'])
        case_name = test_case['name'] if test_case else f'未知用例(ID: {record["case_id"]})'
        
        # 处理执行详情
        details = record['execution_details']
        if details:
            try:
                details_obj = details if isinstance(details, dict) else json.loads(details)
                details_html = f"""
                <div class="details">
                    <details>
                        <summary>查看详情</summary>
                        <pre>{json.dumps(details_obj, ensure_ascii=False, indent=2)}</pre>
                    </details>
                </div>
                """
            except:
                details_html = f'<div class="details">{details}</div>'
        else:
            details_html = '<div class="details">无详细信息</div>'
        
        html_content += f"""
                <tr>
                    <td>{record['id']}</td>
                    <td>{case_name}</td>
                    <td>{record['execution_time']}</td>
                    <td class="{record['status'].lower()}">{record['status']}</td>
                    <td>{details_html}</td>
                </tr>
        """
    
    html_content += """
            </tbody>
        </table>
    </body>
    </html>
    """
    
    return html_content


def generate_pdf_report(case_id: Optional[int] = None) -> str:
    """
    生成PDF格式的测试报告（返回HTML格式，前端转换为PDF）
    
    Args:
        case_id: 用例ID，如果提供则只生成该用例的报告
        
    Returns:
        str: 为PDF优化的HTML格式报告内容
    """
    report = generate_test_report(case_id)
    
    # 为PDF优化的HTML内容
    pdf_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>接口自动化测试报告</title>
        <style>
            @page {{
                margin: 2cm;
            }}
            body {{
                font-family: Arial, sans-serif;
                font-size: 12px;
                line-height: 1.4;
            }}
            .header {{
                text-align: center;
                margin-bottom: 20px;
                padding-bottom: 10px;
                border-bottom: 2px solid #333;
            }}
            .summary {{
                background: #f0f8ff;
                padding: 10px;
                border-radius: 4px;
                margin-bottom: 15px;
            }}
            .summary-item {{
                display: inline-block;
                margin-right: 15px;
                font-weight: bold;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                font-size: 10px;
            }}
            th, td {{
                border: 1px solid #999;
                padding: 4px;
                text-align: left;
            }}
            th {{
                background-color: #f2f2f2;
                font-weight: bold;
            }}
            .pass {{
                color: green;
            }}
            .fail {{
                color: red;
            }}
            .details {{
                font-size: 8px;
                background: #f9f9f9;
                padding: 4px;
                margin: 2px 0;
                max-height: 100px;
                overflow-y: auto;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>接口自动化测试报告</h1>
            <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <h3>测试摘要</h3>
            <div class="summary-item">总计: {report['summary']['total']}</div>
            <div class="summary-item">通过: {report['summary']['passed']}</div>
            <div class="summary-item">失败: {report['summary']['failed']}</div>
            <div class="summary-item">通过率: {report['summary']['pass_rate']}%</div>
        </div>
        
        <h3>测试详情</h3>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>用例名称</th>
                    <th>执行时间</th>
                    <th>状态</th>
                    <th>详细信息</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for record in report['details']:
        # 获取用例名称
        test_case = TestCaseModel.get_by_id(record['case_id'])
        case_name = test_case['name'] if test_case else f'未知用例(ID: {record["case_id"]})'
        
        # 简化详细信息以适应PDF格式
        details = record['execution_details']
        if details:
            try:
                details_obj = details if isinstance(details, dict) else json.loads(details)
                # 只显示关键信息
                simplified_details = {
                    'status_code': details_obj.get('response', {}).get('status_code'),
                    'url': details_obj.get('request', {}).get('url'),
                    'method': details_obj.get('request', {}).get('method'),
                }
                details_html = f'<div class="details"><pre>{json.dumps(simplified_details, ensure_ascii=False, indent=1)}</pre></div>'
            except:
                details_html = f'<div class="details">详细信息不可解析</div>'
        else:
            details_html = '<div class="details">无详细信息</div>'
        
        pdf_html += f"""
                <tr>
                    <td>{record['id']}</td>
                    <td>{case_name}</td>
                    <td>{record['execution_time']}</td>
                    <td class="{record['status'].lower()}">{record['status']}</td>
                    <td>{details_html}</td>
                </tr>
        """
    
    pdf_html += """
            </tbody>
        </table>
    </body>
    </html>
    """
    
    return pdf_html