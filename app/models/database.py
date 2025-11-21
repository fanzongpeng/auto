"""
数据库模型定义模块
定义了平台中所有实体的数据模型
"""

import sqlite3
import json
from datetime import datetime
import os
from typing import Optional, List, Dict, Any
from app.utils.logger import model_logger


class DatabaseManager:
    """数据库管理器，负责数据库连接和初始化"""
    
    def __init__(self, db_path: str = 'test_platform.db'):
        """
        初始化数据库管理器
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """
        获取数据库连接
        
        Returns:
            sqlite3.Connection: 数据库连接对象
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 使结果可以通过列名访问
        return conn
    
    def init_db(self):
        """初始化数据库表结构"""
        model_logger.info("开始初始化数据库表结构")
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 检查environments表是否存在及结构
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='environments';")
            table_exists = cursor.fetchone()
            
            if not table_exists:
                # 如果表不存在，创建新表
                cursor.execute('''
                    CREATE TABLE environments (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        project_id INTEGER,
                        name TEXT NOT NULL,
                        base_url TEXT NOT NULL,
                        headers TEXT,
                        description TEXT,
                        FOREIGN KEY (project_id) REFERENCES projects (id)
                    )
                ''')
            else:
                # 如果表存在，检查是否已有project_id列
                cursor.execute('PRAGMA table_info(environments);')
                columns = [column[1] for column in cursor.fetchall()]
                
                if 'project_id' not in columns:
                    # 添加project_id列（允许NULL值，用于兼容现有数据）
                    cursor.execute('ALTER TABLE environments ADD COLUMN project_id INTEGER')
                    model_logger.info("为environments表添加project_id列")
                    
                    # 为现有数据设置默认项目ID（如果需要）
                    # 这里可以为现有环境分配默认项目ID或保持为NULL
                    
            # 项目表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 接口表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS interfaces (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER,
                    name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    method TEXT NOT NULL,
                    headers TEXT,
                    params TEXT,
                    body TEXT,
                    description TEXT,
                    body_type TEXT DEFAULT 'json',  -- 请求体类型
                    expected_status TEXT,  -- 预期状态码
                    expected_response TEXT,  -- 预期响应内容
                    pre_operations TEXT,  -- 前置操作
                    post_operations TEXT,  -- 后置操作
                    FOREIGN KEY (project_id) REFERENCES projects (id)
                )
            ''')
            
            # 检查接口表是否已有新字段，如果不存在则添加
            cursor.execute('PRAGMA table_info(interfaces);')
            interface_columns = [column[1] for column in cursor.fetchall()]
            
            if 'body_type' not in interface_columns:
                cursor.execute("ALTER TABLE interfaces ADD COLUMN body_type TEXT DEFAULT 'json'")
                model_logger.info("为interfaces表添加body_type列")
            if 'expected_status' not in interface_columns:
                cursor.execute("ALTER TABLE interfaces ADD COLUMN expected_status TEXT")
                model_logger.info("为interfaces表添加expected_status列")
            if 'expected_response' not in interface_columns:
                cursor.execute("ALTER TABLE interfaces ADD COLUMN expected_response TEXT")
                model_logger.info("为interfaces表添加expected_response列")
            if 'pre_operations' not in interface_columns:
                cursor.execute("ALTER TABLE interfaces ADD COLUMN pre_operations TEXT")
                model_logger.info("为interfaces表添加pre_operations列")
            if 'post_operations' not in interface_columns:
                cursor.execute("ALTER TABLE interfaces ADD COLUMN post_operations TEXT")
                model_logger.info("为interfaces表添加post_operations列")
            
            # 用例表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    interface_id INTEGER,
                    name TEXT NOT NULL,
                    params TEXT,
                    body TEXT,
                    expected_result TEXT,
                    headers TEXT,
                    description TEXT,
                    is_scene INTEGER DEFAULT 0,  -- 是否为场景用例
                    scene_steps TEXT,  -- 场景步骤，JSON格式
                    FOREIGN KEY (interface_id) REFERENCES interfaces (id)
                )
            ''')
            
            # 测试记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id INTEGER,
                    execution_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT,  -- PASS/FAIL
                    response_data TEXT,
                    execution_details TEXT,
                    report_path TEXT,
                    FOREIGN KEY (case_id) REFERENCES test_cases (id)
                )
            ''')
            
            # 测试数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    type TEXT NOT NULL,  -- 'global', 'project', 'interface', 'case'
                    scope_id INTEGER,    -- 对应的项目、接口或用例ID
                    data_content TEXT,   -- 存储JSON格式的测试数据
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 定时任务表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scheduled_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    task_type TEXT NOT NULL,  -- 'single', 'batch', 'scene'
                    target_ids TEXT NOT NULL,  -- 要执行的用例ID列表(JSON)
                    environment_id INTEGER,
                    cron_expression TEXT NOT NULL,  -- Cron表达式
                    is_active INTEGER DEFAULT 1,  -- 是否激活
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_run TIMESTAMP,
                    next_run TIMESTAMP,
                    FOREIGN KEY (environment_id) REFERENCES environments (id)
                )
            ''')
            
            # 邮件配置表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS email_configs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    smtp_server TEXT NOT NULL,
                    smtp_port INTEGER NOT NULL,
                    email_address TEXT NOT NULL,
                    email_password TEXT NOT NULL,  -- 存储加密后的密码
                    is_default INTEGER DEFAULT 0,  -- 是否为默认配置
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 邮件通知规则表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS email_notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email_config_id INTEGER,
                    trigger_event TEXT NOT NULL,  -- 'test_failure', 'test_success', 'scheduled_task', 'daily_report'
                    recipients TEXT NOT NULL,  -- 接收者邮箱列表(JSON)
                    subject_template TEXT,
                    content_template TEXT,
                    is_active INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (email_config_id) REFERENCES email_configs (id)
                )
            ''')
            
            # 插入默认项目
            cursor.execute("SELECT COUNT(*) FROM projects")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO projects (name, description) VALUES (?, ?)", 
                              ("示例项目", "用于演示的示例项目"))
                model_logger.info("插入默认项目")
            
            # 如果environments表是新建的或为空，插入默认环境
            cursor.execute("SELECT COUNT(*) FROM environments")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO environments (name, base_url, description) VALUES (?, ?, ?)", 
                              ("默认环境", "http://localhost:8080", "默认测试环境"))
                model_logger.info("插入默认环境配置")
            
            conn.commit()
            model_logger.info("数据库初始化完成")
            
        except Exception as e:
            model_logger.error(f"数据库初始化错误: {e}")
            conn.rollback()
        finally:
            conn.close()


class EnvironmentModel:
    """环境配置数据模型"""
    
    @staticmethod
    def get_all(project_id: Optional[int] = None, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        获取环境配置列表
        
        Args:
            project_id: 项目ID，如果提供则只返回该项目的环境
            page: 页码，默认为1
            page_size: 每页数量，默认为10
            
        Returns:
            List[Dict]: 环境配置列表
        """
        model_logger.debug(f"获取环境配置，项目ID: {project_id}, 页码: {page}, 每页数量: {page_size}")
        db = DatabaseManager()
        conn = db.get_connection()
        
        offset = (page - 1) * page_size
        
        if project_id:
            environments = conn.execute(
                "SELECT * FROM environments WHERE project_id=? LIMIT ? OFFSET ?", 
                (project_id, page_size, offset)
            ).fetchall()
        else:
            environments = conn.execute(
                "SELECT * FROM environments LIMIT ? OFFSET ?", 
                (page_size, offset)
            ).fetchall()
        
        conn.close()
        result = [dict(env) for env in environments]
        model_logger.info(f"成功获取 {len(result)} 个环境配置")
        return result
    
    @staticmethod
    def get_total_count(project_id: Optional[int] = None) -> int:
        """
        获取环境配置总数
        
        Args:
            project_id: 项目ID，如果提供则只返回该项目的环境总数
            
        Returns:
            int: 环境配置总数
        """
        model_logger.debug(f"获取环境配置总数，项目ID: {project_id}")
        db = DatabaseManager()
        conn = db.get_connection()
        
        if project_id:
            count = conn.execute(
                "SELECT COUNT(*) FROM environments WHERE project_id=?", 
                (project_id,)
            ).fetchone()[0]
        else:
            count = conn.execute("SELECT COUNT(*) FROM environments").fetchone()[0]
        
        conn.close()
        return count
    
    @staticmethod
    def get_by_id(env_id: int) -> Optional[Dict[str, Any]]:
        """
        根据ID获取环境配置
        
        Args:
            env_id: 环境ID
            
        Returns:
            Dict: 环境配置信息，不存在返回None
        """
        model_logger.debug(f"获取环境配置，ID: {env_id}")
        db = DatabaseManager()
        conn = db.get_connection()
        environment = conn.execute("SELECT * FROM environments WHERE id=?", (env_id,)).fetchone()
        conn.close()
        result = dict(environment) if environment else None
        if result:
            model_logger.info(f"成功获取环境配置，ID: {env_id}, 项目ID: {result.get('project_id')}")
        else:
            model_logger.warning(f"未找到环境配置，ID: {env_id}")
        return result
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建环境配置
        
        Args:
            data: 环境配置数据
            
        Returns:
            int: 新创建环境的ID
        """
        project_id = data.get('project_id')
        name = data.get('name', 'Unknown')
        
        model_logger.info(f"创建环境配置: {name}, 项目ID: {project_id}")
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO environments (project_id, name, base_url, headers, description) VALUES (?, ?, ?, ?, ?)",
                (project_id, name, data['base_url'], 
                 json.dumps(data.get('headers', {})), data.get('description'))
            )
            env_id = cursor.lastrowid
            conn.commit()
            model_logger.info(f"成功创建环境配置，ID: {env_id}")
            return env_id
        except Exception as e:
            model_logger.error(f"创建环境配置失败: {str(e)}")
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    @staticmethod
    def update(env_id: int, data: Dict[str, Any]) -> bool:
        """
        更新环境配置
        
        Args:
            env_id: 环境ID
            data: 环境配置数据
            
        Returns:
            bool: 更新是否成功
        """
        model_logger.info(f"更新环境配置，ID: {env_id}")
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "UPDATE environments SET project_id=?, name=?, base_url=?, headers=?, description=? WHERE id=?",
                (data.get('project_id'), data.get('name'), data.get('base_url'), 
                 json.dumps(data.get('headers', {})), data.get('description'), env_id)
            )
            conn.commit()
            success = cursor.rowcount > 0
            
            if success:
                model_logger.info(f"成功更新环境配置，ID: {env_id}")
            else:
                model_logger.warning(f"未找到要更新的环境配置，ID: {env_id}")
                
            return success
        except Exception as e:
            model_logger.error(f"更新环境配置失败，ID: {env_id}, 错误: {str(e)}")
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    @staticmethod
    def delete(env_id: int) -> bool:
        """
        删除环境配置
        
        Args:
            env_id: 环境ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM environments WHERE id=?", (env_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success


class ProjectModel:
    """项目数据模型"""
    
    @staticmethod
    def get_all(page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        获取所有项目
        
        Args:
            page: 页码，默认为1
            page_size: 每页数量，默认为10
            
        Returns:
            List[Dict]: 项目列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        offset = (page - 1) * page_size
        projects = conn.execute(
            "SELECT * FROM projects ORDER BY created_at DESC LIMIT ? OFFSET ?", 
            (page_size, offset)
        ).fetchall()
        
        conn.close()
        return [dict(proj) for proj in projects]
    
    @staticmethod
    def get_total_count() -> int:
        """
        获取项目总数
        
        Returns:
            int: 项目总数
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        count = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        
        conn.close()
        return count
    
    @staticmethod
    def get_by_id(proj_id: int) -> Optional[Dict[str, Any]]:
        """
        根据ID获取项目
        
        Args:
            proj_id: 项目ID
            
        Returns:
            Dict: 项目信息，不存在返回None
        """
        db = DatabaseManager()
        conn = db.get_connection()
        project = conn.execute("SELECT * FROM projects WHERE id=?", (proj_id,)).fetchone()
        conn.close()
        return dict(project) if project else None
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建项目
        
        Args:
            data: 项目数据
            
        Returns:
            int: 新创建项目的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # 由于SQLite的CURRENT_TIMESTAMP使用UTC，我们依赖数据库自动生成时间戳
        cursor.execute(
            "INSERT INTO projects (name, description) VALUES (?, ?)",
            (data['name'], data.get('description'))
        )
        proj_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return proj_id
    
    @staticmethod
    def update(proj_id: int, data: Dict[str, Any]) -> bool:
        """
        更新项目
        
        Args:
            proj_id: 项目ID
            data: 项目数据
            
        Returns:
            bool: 更新是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE projects SET name=?, description=? WHERE id=?",
            (data['name'], data.get('description'), proj_id)
        )
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    @staticmethod
    def delete(proj_id: int) -> bool:
        """
        删除项目
        
        Args:
            proj_id: 项目ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM projects WHERE id=?", (proj_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success


class InterfaceModel:
    """接口数据模型"""
    
    @staticmethod
    def get_all(project_id: Optional[int] = None, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        获取接口列表
        
        Args:
            project_id: 项目ID，如果提供则只返回该项目的接口
            page: 页码，默认为1
            page_size: 每页数量，默认为10
            
        Returns:
            List[Dict]: 接口列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        offset = (page - 1) * page_size
        
        if project_id:
            interfaces = conn.execute(
                "SELECT * FROM interfaces WHERE project_id=? ORDER BY id DESC LIMIT ? OFFSET ?", 
                (project_id, page_size, offset)
            ).fetchall()
        else:
            interfaces = conn.execute(
                "SELECT * FROM interfaces ORDER BY id DESC LIMIT ? OFFSET ?", 
                (page_size, offset)
            ).fetchall()
        
        conn.close()
        return [dict(iface) for iface in interfaces]
    
    @staticmethod
    def get_total_count(project_id: Optional[int] = None) -> int:
        """
        获取接口总数
        
        Args:
            project_id: 项目ID，如果提供则只返回该项目的接口总数
            
        Returns:
            int: 接口总数
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        if project_id:
            count = conn.execute(
                "SELECT COUNT(*) FROM interfaces WHERE project_id=?", 
                (project_id,)
            ).fetchone()[0]
        else:
            count = conn.execute("SELECT COUNT(*) FROM interfaces").fetchone()[0]
        
        conn.close()
        return count
    
    @staticmethod
    def get_by_id(iface_id: int) -> Optional[Dict[str, Any]]:
        """
        根据ID获取接口
        
        Args:
            iface_id: 接口ID
            
        Returns:
            Dict: 接口信息，不存在返回None
        """
        db = DatabaseManager()
        conn = db.get_connection()
        interface = conn.execute("SELECT * FROM interfaces WHERE id=?", (iface_id,)).fetchone()
        conn.close()
        return dict(interface) if interface else None
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建接口
        
        Args:
            data: 接口数据
            
        Returns:
            int: 新创建接口的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO interfaces (project_id, name, url, method, headers, params, body, description, body_type, expected_status, expected_response, pre_operations, post_operations) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (data['project_id'], data['name'], data['url'], data['method'], 
             json.dumps(data.get('headers', {})), json.dumps(data.get('params', {})), 
             json.dumps(data.get('body', {})), data.get('description'),
             data.get('body_type', 'json'), data.get('expected_status'), data.get('expected_response'),
             data.get('pre_operations'), data.get('post_operations'))
        )
        iface_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return iface_id
    
    @staticmethod
    def update(iface_id: int, data: Dict[str, Any]) -> bool:
        """
        更新接口
        
        Args:
            iface_id: 接口ID
            data: 接口数据
            
        Returns:
            bool: 更新是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE interfaces SET project_id=?, name=?, url=?, method=?, headers=?, params=?, body=?, description=?, body_type=?, expected_status=?, expected_response=?, pre_operations=?, post_operations=? WHERE id=?",
            (data['project_id'], data['name'], data['url'], data['method'], 
             json.dumps(data.get('headers', {})), json.dumps(data.get('params', {})), 
             json.dumps(data.get('body', {})), data.get('description'),
             data.get('body_type', 'json'), data.get('expected_status'), data.get('expected_response'),
             data.get('pre_operations'), data.get('post_operations'), iface_id)
        )
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    @staticmethod
    def delete(iface_id: int) -> bool:
        """
        删除接口
        
        Args:
            iface_id: 接口ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM interfaces WHERE id=?", (iface_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success


class TestCaseModel:
    """测试用例数据模型"""
    
    @staticmethod
    def get_all(interface_id: Optional[int] = None, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        获取测试用例列表
        
        Args:
            interface_id: 接口ID，如果提供则只返回该接口的用例
            page: 页码，默认为1
            page_size: 每页数量，默认为10
            
        Returns:
            List[Dict]: 测试用例列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        offset = (page - 1) * page_size
        
        if interface_id:
            # 对于非场景用例，根据接口ID获取
            cases = conn.execute(
                "SELECT * FROM test_cases WHERE interface_id=? ORDER BY id DESC LIMIT ? OFFSET ?", 
                (interface_id, page_size, offset)
            ).fetchall()
        else:
            # 获取所有用例，包括场景用例
            cases = conn.execute(
                "SELECT * FROM test_cases ORDER BY id DESC LIMIT ? OFFSET ?", 
                (page_size, offset)
            ).fetchall()
        
        conn.close()
        return [dict(case) for case in cases]
    
    @staticmethod
    def get_by_id(case_id: int) -> Optional[Dict[str, Any]]:
        """
        根据ID获取测试用例
        
        Args:
            case_id: 用例ID
            
        Returns:
            Dict: 测试用例信息，不存在返回None
        """
        db = DatabaseManager()
        conn = db.get_connection()
        test_case = conn.execute("SELECT * FROM test_cases WHERE id=?", (case_id,)).fetchone()
        conn.close()
        return dict(test_case) if test_case else None
    
    @staticmethod
    def get_by_project_id(project_id: int, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        根据项目ID获取所有测试用例（包括场景用例）
        
        Args:
            project_id: 项目ID
            page: 页码，默认为1
            page_size: 每页数量，默认为10
            
        Returns:
            List[Dict]: 测试用例列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        offset = (page - 1) * page_size
        
        # 获取该项目下的所有接口ID
        interface_ids = conn.execute("SELECT id FROM interfaces WHERE project_id=?", (project_id,)).fetchall()
        interface_ids = [iface['id'] for iface in interface_ids]
        
        # 获取与这些接口相关的用例
        placeholders = ','.join('?' * len(interface_ids)) if interface_ids else 'NULL'
        if interface_ids:
            query = f"SELECT * FROM test_cases WHERE interface_id IN ({placeholders}) ORDER BY id DESC LIMIT ? OFFSET ?"
            cases = conn.execute(query + f", {page_size}, {offset}", interface_ids).fetchall()
        else:
            # 如果项目下没有接口，只返回场景用例
            cases = conn.execute(
                "SELECT * FROM test_cases WHERE is_scene=1 ORDER BY id DESC LIMIT ? OFFSET ?", 
                (page_size, offset)
            ).fetchall()
        
        # 获取场景用例（可能关联到项目中的多个接口）
        scene_cases = conn.execute(
            "SELECT * FROM test_cases WHERE is_scene=1 ORDER BY id DESC LIMIT ? OFFSET ?", 
            (page_size, offset)
        ).fetchall()
        
        all_cases = list(cases) + [case for case in scene_cases if case not in cases]
        
        conn.close()
        return [dict(case) for case in all_cases]
    
    @staticmethod
    def get_project_id_by_case_id(case_id: int) -> Optional[int]:
        """
        根据用例ID获取关联的项目ID
        
        Args:
            case_id: 用例ID
            
        Returns:
            int: 项目ID，如果是场景用例则通过其步骤中的用例确定项目
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        # 获取用例信息
        test_case = conn.execute("SELECT * FROM test_cases WHERE id=?", (case_id,)).fetchone()
        if not test_case:
            conn.close()
            return None
        
        if test_case['is_scene']:
            # 对于场景用例，需要通过其步骤中的用例来确定项目
            scene_steps = json.loads(test_case['scene_steps'] or '[]')
            if scene_steps:
                first_step_case_id = scene_steps[0].get('case_id')
                if first_step_case_id:
                    # 递归获取第一个步骤用例的项目ID
                    interface_id = conn.execute(
                        "SELECT interface_id FROM test_cases WHERE id=?", (first_step_case_id,)
                    ).fetchone()
                    if interface_id and interface_id['interface_id']:
                        project_id = conn.execute(
                            "SELECT project_id FROM interfaces WHERE id=?", (interface_id['interface_id'],)
                        ).fetchone()
                        conn.close()
                        return project_id['project_id'] if project_id else None
        else:
            # 对于普通用例，通过接口获取项目ID
            if test_case['interface_id']:
                interface = conn.execute(
                    "SELECT project_id FROM interfaces WHERE id=?", (test_case['interface_id'],)
                ).fetchone()
                conn.close()
                return interface['project_id'] if interface else None
        
        conn.close()
        return None
    
    @staticmethod
    def get_total_count(interface_id: Optional[int] = None, project_id: Optional[int] = None) -> int:
        """
        获取测试用例总数
        
        Args:
            interface_id: 接口ID，如果提供则只返回该接口的用例总数
            project_id: 项目ID，如果提供则只返回该项目的用例总数
            
        Returns:
            int: 测试用例总数
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        if interface_id:
            count = conn.execute(
                "SELECT COUNT(*) FROM test_cases WHERE interface_id=?", 
                (interface_id,)
            ).fetchone()[0]
        elif project_id:
            # 获取该项目下的所有接口ID
            interface_ids = conn.execute("SELECT id FROM interfaces WHERE project_id=?", (project_id,)).fetchall()
            interface_ids = [iface['id'] for iface in interface_ids]
            
            if interface_ids:
                placeholders = ','.join('?' * len(interface_ids))
                query = f"SELECT COUNT(*) FROM test_cases WHERE interface_id IN ({placeholders})"
                count = conn.execute(query, interface_ids).fetchone()[0]
            else:
                # 如果项目下没有接口，只计算场景用例
                count = conn.execute("SELECT COUNT(*) FROM test_cases WHERE is_scene=1").fetchone()[0]
        else:
            count = conn.execute("SELECT COUNT(*) FROM test_cases").fetchone()[0]
        
        conn.close()
        return count
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建测试用例
        
        Args:
            data: 测试用例数据
            
        Returns:
            int: 新创建用例的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO test_cases (interface_id, name, params, body, expected_result, headers, description, is_scene, scene_steps) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (data.get('interface_id'), data['name'], 
             json.dumps(data.get('params', {})), json.dumps(data.get('body', {})), 
             json.dumps(data.get('expected_result', {})), json.dumps(data.get('headers', {})), 
             data.get('description'), data.get('is_scene', 0), 
             json.dumps(data.get('scene_steps', [])))
        )
        case_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return case_id
    
    @staticmethod
    def update(case_id: int, data: Dict[str, Any]) -> bool:
        """
        更新测试用例
        
        Args:
            case_id: 用例ID
            data: 测试用例数据
            
        Returns:
            bool: 更新是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE test_cases SET interface_id=?, name=?, params=?, body=?, expected_result=?, headers=?, description=?, is_scene=?, scene_steps=? WHERE id=?",
            (data.get('interface_id'), data['name'], 
             json.dumps(data.get('params', {})), json.dumps(data.get('body', {})), 
             json.dumps(data.get('expected_result', {})), json.dumps(data.get('headers', {})), 
             data.get('description'), data.get('is_scene', 0), 
             json.dumps(data.get('scene_steps', [])), case_id)
        )
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    @staticmethod
    def delete(case_id: int) -> bool:
        """
        删除测试用例
        
        Args:
            case_id: 用例ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM test_cases WHERE id=?", (case_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success


class TestRecordModel:
    """测试记录数据模型"""
    
    @staticmethod
    def get_all(case_id: Optional[int] = None, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        获取测试记录列表
        
        Args:
            case_id: 用例ID，如果提供则只返回该用例的记录
            page: 页码，默认为1
            page_size: 每页数量，默认为10
            
        Returns:
            List[Dict]: 测试记录列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        offset = (page - 1) * page_size
        
        if case_id:
            records = conn.execute(
                "SELECT * FROM test_records WHERE case_id=? ORDER BY execution_time DESC LIMIT ? OFFSET ?", 
                (case_id, page_size, offset)
            ).fetchall()
        else:
            records = conn.execute(
                "SELECT * FROM test_records ORDER BY execution_time DESC LIMIT ? OFFSET ?", 
                (page_size, offset)
            ).fetchall()
        
        conn.close()
        return [dict(record) for record in records]
    
    @staticmethod
    def get_total_count(case_id: Optional[int] = None) -> int:
        """
        获取测试记录总数
        
        Args:
            case_id: 用例ID，如果提供则只返回该用例的记录总数
            
        Returns:
            int: 测试记录总数
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        if case_id:
            count = conn.execute(
                "SELECT COUNT(*) FROM test_records WHERE case_id=?", 
                (case_id,)
            ).fetchone()[0]
        else:
            count = conn.execute("SELECT COUNT(*) FROM test_records").fetchone()[0]
        
        conn.close()
        return count
    
    @staticmethod
    def get_by_id(record_id: int) -> Optional[Dict[str, Any]]:
        """
        根据ID获取测试记录
        
        Args:
            record_id: 记录ID
            
        Returns:
            Dict: 测试记录信息，不存在返回None
        """
        db = DatabaseManager()
        conn = db.get_connection()
        record = conn.execute("SELECT * FROM test_records WHERE id=?", (record_id,)).fetchone()
        conn.close()
        return dict(record) if record else None
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建测试记录
        
        Args:
            data: 测试记录数据
            
        Returns:
            int: 新创建记录的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO test_records (case_id, status, response_data, execution_details) VALUES (?, ?, ?, ?)",
            (data['case_id'], data['status'], data['response_data'], data['execution_details'])
        )
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id


class TestDataModel:
    """测试数据模型"""
    
    @staticmethod
    def get_all(data_type: str = None, scope_id: int = None) -> List[Dict[str, Any]]:
        """
        获取测试数据列表
        
        Args:
            data_type: 数据类型 ('global', 'project', 'interface', 'case')
            scope_id: 范围ID
            
        Returns:
            List[Dict]: 测试数据列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        
        query = "SELECT * FROM test_data WHERE 1=1"
        params = []
        
        if data_type:
            query += " AND type=?"
            params.append(data_type)
        if scope_id:
            query += " AND scope_id=?"
            params.append(scope_id)
        
        query += " ORDER BY created_at DESC"
        
        data = conn.execute(query, params).fetchall()
        conn.close()
        return [dict(d) for d in data]
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建测试数据
        
        Args:
            data: 测试数据
            
        Returns:
            int: 新创建数据的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO test_data (name, type, scope_id, data_content, description) VALUES (?, ?, ?, ?, ?)",
            (data['name'], data['type'], data.get('scope_id'), 
             json.dumps(data.get('data_content', {})), data.get('description'))
        )
        data_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return data_id
    
    @staticmethod
    def update(data_id: int, data: Dict[str, Any]) -> bool:
        """
        更新测试数据
        
        Args:
            data_id: 数据ID
            data: 测试数据
            
        Returns:
            bool: 更新是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE test_data SET name=?, type=?, scope_id=?, data_content=?, description=? WHERE id=?",
            (data['name'], data['type'], data.get('scope_id'), 
             json.dumps(data.get('data_content', {})), data.get('description'), data_id)
        )
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    @staticmethod
    def delete(data_id: int) -> bool:
        """
        删除测试数据
        
        Args:
            data_id: 数据ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM test_data WHERE id=?", (data_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success


class ScheduledTaskModel:
    """定时任务数据模型"""
    
    @staticmethod
    def get_all() -> List[Dict[str, Any]]:
        """
        获取所有定时任务
        
        Returns:
            List[Dict]: 定时任务列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        tasks = conn.execute("SELECT * FROM scheduled_tasks ORDER BY created_at DESC").fetchall()
        conn.close()
        return [dict(task) for task in tasks]
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建定时任务
        
        Args:
            data: 定时任务数据
            
        Returns:
            int: 新创建任务的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO scheduled_tasks (name, task_type, target_ids, environment_id, cron_expression, is_active) VALUES (?, ?, ?, ?, ?, ?)",
            (data['name'], data['task_type'], json.dumps(data['target_ids']), 
             data.get('environment_id'), data['cron_expression'], data.get('is_active', 1))
        )
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return task_id
    
    @staticmethod
    def update(task_id: int, data: Dict[str, Any]) -> bool:
        """
        更新定时任务
        
        Args:
            task_id: 任务ID
            data: 定时任务数据
            
        Returns:
            bool: 更新是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE scheduled_tasks SET name=?, task_type=?, target_ids=?, environment_id=?, cron_expression=?, is_active=? WHERE id=?",
            (data['name'], data['task_type'], json.dumps(data['target_ids']), 
             data.get('environment_id'), data['cron_expression'], 
             data.get('is_active', 1), task_id)
        )
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    @staticmethod
    def delete(task_id: int) -> bool:
        """
        删除定时任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM scheduled_tasks WHERE id=?", (task_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success


class EmailConfigModel:
    """邮箱配置数据模型"""
    
    @staticmethod
    def get_all() -> List[Dict[str, Any]]:
        """
        获取所有邮箱配置
        
        Returns:
            List[Dict]: 邮箱配置列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        configs = conn.execute("SELECT * FROM email_configs ORDER BY created_at DESC").fetchall()
        conn.close()
        return [dict(config) for config in configs]
    
    @staticmethod
    def get_default() -> Optional[Dict[str, Any]]:
        """
        获取默认邮箱配置
        
        Returns:
            Dict: 默认邮箱配置，不存在返回None
        """
        db = DatabaseManager()
        conn = db.get_connection()
        config = conn.execute("SELECT * FROM email_configs WHERE is_default=1 LIMIT 1").fetchone()
        conn.close()
        return dict(config) if config else None
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建邮箱配置
        
        Args:
            data: 邮箱配置数据
            
        Returns:
            int: 新创建配置的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO email_configs (name, smtp_server, smtp_port, email_address, email_password, is_default) VALUES (?, ?, ?, ?, ?, ?)",
            (data['name'], data['smtp_server'], data['smtp_port'], 
             data['email_address'], data['email_password'], data.get('is_default', 0))
        )
        config_id = cursor.lastrowid
        
        # 如果设置为默认，取消其他配置的默认状态
        if data.get('is_default'):
            cursor.execute("UPDATE email_configs SET is_default=0 WHERE id!=?", (config_id,))
        
        conn.commit()
        conn.close()
        
        return config_id
    
    @staticmethod
    def update(config_id: int, data: Dict[str, Any]) -> bool:
        """
        更新邮箱配置
        
        Args:
            config_id: 配置ID
            data: 邮箱配置数据
            
        Returns:
            bool: 更新是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE email_configs SET name=?, smtp_server=?, smtp_port=?, email_address=?, email_password=?, is_default=? WHERE id=?",
            (data['name'], data['smtp_server'], data['smtp_port'], 
             data['email_address'], data['email_password'], 
             data.get('is_default', 0), config_id)
        )
        
        # 如果设置为默认，取消其他配置的默认状态
        if data.get('is_default'):
            cursor.execute("UPDATE email_configs SET is_default=0 WHERE id!=?", (config_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    @staticmethod
    def delete(config_id: int) -> bool:
        """
        删除邮箱配置
        
        Args:
            config_id: 配置ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM email_configs WHERE id=?", (config_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success


class EmailNotificationModel:
    """邮件通知规则数据模型"""
    
    @staticmethod
    def get_all() -> List[Dict[str, Any]]:
        """
        获取所有邮件通知规则
        
        Returns:
            List[Dict]: 邮件通知规则列表
        """
        db = DatabaseManager()
        conn = db.get_connection()
        notifications = conn.execute("SELECT * FROM email_notifications ORDER BY created_at DESC").fetchall()
        conn.close()
        return [dict(notification) for notification in notifications]
    
    @staticmethod
    def create(data: Dict[str, Any]) -> int:
        """
        创建邮件通知规则
        
        Args:
            data: 邮件通知规则数据
            
        Returns:
            int: 新创建规则的ID
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO email_notifications (name, email_config_id, trigger_event, recipients, subject_template, content_template, is_active) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (data['name'], data.get('email_config_id'), data['trigger_event'], 
             json.dumps(data['recipients']), data.get('subject_template'), 
             data.get('content_template'), data.get('is_active', 1))
        )
        notification_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return notification_id
    
    @staticmethod
    def update(notification_id: int, data: Dict[str, Any]) -> bool:
        """
        更新邮件通知规则
        
        Args:
            notification_id: 规则ID
            data: 邮件通知规则数据
            
        Returns:
            bool: 更新是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE email_notifications SET name=?, email_config_id=?, trigger_event=?, recipients=?, subject_template=?, content_template=?, is_active=? WHERE id=?",
            (data['name'], data.get('email_config_id'), data['trigger_event'], 
             json.dumps(data['recipients']), data.get('subject_template'), 
             data.get('content_template'), data.get('is_active', 1), notification_id)
        )
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    @staticmethod
    def delete(notification_id: int) -> bool:
        """
        删除邮件通知规则
        
        Args:
            notification_id: 规则ID
            
        Returns:
            bool: 删除是否成功
        """
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM email_notifications WHERE id=?", (notification_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success