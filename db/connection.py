# -*- coding: utf-8 -*-
"""数据库连接管理模块"""

import pymysql
from db.config import DB_CONFIG


def get_connection():
    """获取数据库连接"""
    return pymysql.connect(**DB_CONFIG)


def init_db():
    """初始化数据库：创建数据库和表"""
    # 先连接 MySQL（不指定数据库），创建数据库
    config = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = pymysql.connect(**config)
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS todo_db "
                "DEFAULT CHARACTER SET utf8mb4 DEFAULT COLLATE utf8mb4_unicode_ci"
            )
        conn.commit()
    finally:
        conn.close()

    # 连接到 todo_db，创建表
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id          INT AUTO_INCREMENT PRIMARY KEY,
                    title       VARCHAR(255) NOT NULL,
                    description TEXT,
                    priority    ENUM('low', 'medium', 'high') DEFAULT 'medium',
                    status      ENUM('pending', 'completed') DEFAULT 'pending',
                    due_date    DATE,
                    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
        conn.commit()
    finally:
        conn.close()