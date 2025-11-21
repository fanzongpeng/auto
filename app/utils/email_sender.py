"""
邮件发送模块
负责发送邮件通知和管理邮件配置
"""

import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List
from app.models.database import EmailConfigModel, EmailNotificationModel


def send_email_notification(
    subject: str, 
    content: str, 
    recipients: List[str], 
    email_config_id: int = None
) -> Dict[str, str]:
    """
    发送邮件通知
    
    Args:
        subject: 邮件主题
        content: 邮件内容
        recipients: 接收者邮箱列表
        email_config_id: 邮箱配置ID，如果为None则使用默认配置
        
    Returns:
        Dict: 发送结果
    """
    try:
        # 获取邮箱配置
        if email_config_id:
            email_config = EmailConfigModel.get_by_id(email_config_id)
        else:
            # 使用默认配置
            email_config = EmailConfigModel.get_default()
        
        if not email_config:
            return {'status': 'error', 'message': '未找到邮箱配置'}
        
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = email_config['email_address']
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = subject
        
        msg.attach(MIMEText(content, 'html', 'utf-8'))
        
        # 连接SMTP服务器并发送邮件
        server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
        server.starttls()  # 启用TLS加密
        server.login(email_config['email_address'], email_config['email_password'])
        
        text = msg.as_string()
        server.sendmail(email_config['email_address'], recipients, text)
        server.quit()
        
        return {'status': 'success', 'message': '邮件发送成功'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


def check_and_send_notifications(event_type: str, event_data: Dict[str, Any]) -> None:
    """
    检查是否有匹配的通知规则，并发送邮件通知
    
    Args:
        event_type: 事件类型 ('test_failure', 'test_success', 'scheduled_task', 'daily_report')
        event_data: 事件数据
    """
    # 获取匹配的通知规则
    all_rules = EmailNotificationModel.get_all()
    rules = [rule for rule in all_rules if rule['trigger_event'] == event_type and rule['is_active']]
    
    for rule in rules:
        recipients = json.loads(rule['recipients'])
        
        # 使用模板生成邮件内容
        subject = rule['subject_template'] or f"测试平台通知 - {event_type}"
        content = rule['content_template'] or f"事件类型: {event_type}\n事件数据: {json.dumps(event_data, ensure_ascii=False, indent=2)}"
        
        # 替换模板中的变量
        try:
            subject = subject.format(**event_data) if event_data else subject
            content = content.format(**event_data) if event_data else content
        except KeyError as e:
            # 如果模板中有未定义的变量，使用原始内容
            pass
        
        # 发送邮件
        result = send_email_notification(
            subject,
            content,
            recipients,
            rule['email_config_id']
        )
        
        print(f"邮件通知结果: {result}")