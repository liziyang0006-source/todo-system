# -*- coding: utf-8 -*-
"""Todo 数据模型与 CRUD 操作"""

from datetime import date
from db.connection import get_connection


class Todo:
    """待办事项数据类"""

    def __init__(self, id, title, description, priority, status, due_date, created_at, updated_at):
        self.id = id
        self.title = title
        self.description = description
        self.priority = priority
        self.status = status
        self.due_date = due_date
        self.created_at = created_at
        self.updated_at = updated_at

    def __repr__(self):
        return f"<Todo #{self.id}: {self.title} [{self.status}]>"


class TodoDAO:
    """待办事项数据访问对象"""

    @staticmethod
    def add(title, description=None, priority="medium", due_date=None):
        """添加待办事项，返回新创建的 Todo 对象"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO todos (title, description, priority, due_date) VALUES (%s, %s, %s, %s)",
                    (title, description, priority, due_date),
                )
                conn.commit()
                return TodoDAO.get_by_id(cursor.lastrowid)
        finally:
            conn.close()

    @staticmethod
    def list_all(status_filter=None, priority_filter=None):
        """列出所有待办事项，支持按状态和优先级筛选"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                sql = "SELECT id, title, description, priority, status, due_date, created_at, updated_at FROM todos WHERE 1=1"
                params = []
                if status_filter:
                    sql += " AND status = %s"
                    params.append(status_filter)
                if priority_filter:
                    sql += " AND priority = %s"
                    params.append(priority_filter)
                sql += " ORDER BY created_at DESC"
                cursor.execute(sql, params)
                rows = cursor.fetchall()
                return [Todo(*row) for row in rows]
        finally:
            conn.close()

    @staticmethod
    def get_by_id(todo_id):
        """按 ID 查询待办事项"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, title, description, priority, status, due_date, created_at, updated_at FROM todos WHERE id = %s",
                    (todo_id,),
                )
                row = cursor.fetchone()
                return Todo(*row) if row else None
        finally:
            conn.close()

    @staticmethod
    def update(todo_id, **kwargs):
        """更新待办事项字段（title, description, priority, status, due_date）"""
        allowed_fields = {"title", "description", "priority", "status", "due_date"}
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        if not updates:
            return False

        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                set_clause = ", ".join(f"{k} = %s" for k in updates)
                values = list(updates.values()) + [todo_id]
                cursor.execute(f"UPDATE todos SET {set_clause} WHERE id = %s", values)
                conn.commit()
                return cursor.rowcount > 0
        finally:
            conn.close()

    @staticmethod
    def complete(todo_id):
        """标记为已完成"""
        return TodoDAO.update(todo_id, status="completed")

    @staticmethod
    def undo(todo_id):
        """取消完成，恢复为待办"""
        return TodoDAO.update(todo_id, status="pending")

    @staticmethod
    def delete(todo_id):
        """删除待办事项"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
                conn.commit()
                return cursor.rowcount > 0
        finally:
            conn.close()

    @staticmethod
    def search(keyword):
        """按标题关键词搜索"""
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, title, description, priority, status, due_date, created_at, updated_at FROM todos WHERE title LIKE %s ORDER BY created_at DESC",
                    (f"%{keyword}%",),
                )
                rows = cursor.fetchall()
                return [Todo(*row) for row in rows]
        finally:
            conn.close()