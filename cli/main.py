# -*- coding: utf-8 -*-
"""命令行交互界面"""

import shlex
from datetime import date
from models.todo import TodoDAO


# 优先级显示映射
PRIORITY_LABELS = {"low": "低", "medium": "中", "high": "高"}
STATUS_LABELS = {"pending": "待办", "completed": "已完成"}


def print_table(todos):
    """以表格形式打印待办事项列表"""
    if not todos:
        print("暂无待办事项。")
        return

    print(f"\n{'ID':<5} {'状态':<8} {'优先级':<6} {'标题':<30} {'截止日期':<12} {'描述'}")
    print("-" * 90)
    for t in todos:
        status = STATUS_LABELS.get(t.status, t.status)
        priority = PRIORITY_LABELS.get(t.priority, t.priority)
        due = str(t.due_date) if t.due_date else "-"
        desc = (t.description or "")[:20] + ("..." if t.description and len(t.description) > 20 else "")
        print(f"{t.id:<5} {status:<8} {priority:<6} {t.title:<30} {due:<12} {desc}")


def cmd_add():
    """添加待办事项"""
    print("\n--- 添加待办事项 ---")
    title = input("标题: ").strip()
    if not title:
        print("标题不能为空！")
        return
    description = input("描述 (可选): ").strip() or None
    priority = input("优先级 (low/medium/high, 默认 medium): ").strip() or "medium"
    if priority not in ("low", "medium", "high"):
        print("无效优先级，使用默认 medium")
        priority = "medium"
    due_str = input("截止日期 (YYYY-MM-DD, 可选): ").strip()
    due_date = None
    if due_str:
        try:
            due_date = date.fromisoformat(due_str)
        except ValueError:
            print("日期格式无效，已忽略截止日期")

    todo = TodoDAO.add(title, description, priority, due_date)
    print(f"已添加: #{todo.id} {todo.title}")


def cmd_list():
    """列出所有待办事项"""
    todos = TodoDAO.list_all()
    print_table(todos)


def cmd_done(todo_id):
    """标记完成"""
    if TodoDAO.complete(todo_id):
        print(f"#{todo_id} 已标记为完成。")
    else:
        print(f"未找到 #{todo_id}。")


def cmd_undo(todo_id):
    """取消完成"""
    if TodoDAO.undo(todo_id):
        print(f"#{todo_id} 已恢复为待办。")
    else:
        print(f"未找到 #{todo_id}。")


def cmd_edit(todo_id):
    """编辑待办事项"""
    todo = TodoDAO.get_by_id(todo_id)
    if not todo:
        print(f"未找到 #{todo_id}。")
        return

    print(f"\n编辑 #{todo_id}: {todo.title}")
    title = input(f"标题 [{todo.title}]: ").strip()
    description = input(f"描述 [{todo.description or ''}]: ").strip()
    priority = input(f"优先级 [{todo.priority}]: ").strip()
    due_str = input(f"截止日期 [{todo.due_date or ''}]: ").strip()

    kwargs = {}
    if title:
        kwargs["title"] = title
    if description:
        kwargs["description"] = description
    if priority:
        if priority in ("low", "medium", "high"):
            kwargs["priority"] = priority
        else:
            print("无效优先级，已跳过")
    if due_str:
        try:
            kwargs["due_date"] = date.fromisoformat(due_str)
        except ValueError:
            print("日期格式无效，已跳过")

    if kwargs:
        TodoDAO.update(todo_id, **kwargs)
        print(f"#{todo_id} 已更新。")
    else:
        print("未做任何修改。")


def cmd_delete(todo_id):
    """删除待办事项"""
    todo = TodoDAO.get_by_id(todo_id)
    if not todo:
        print(f"未找到 #{todo_id}。")
        return
    confirm = input(f"确认删除 #{todo_id} '{todo.title}'? (y/n): ").strip().lower()
    if confirm == "y":
        TodoDAO.delete(todo_id)
        print(f"#{todo_id} 已删除。")


def cmd_search(keyword):
    """搜索待办事项"""
    todos = TodoDAO.search(keyword)
    print(f"\n搜索 '{keyword}' 结果 ({len(todos)} 条):")
    print_table(todos)


def cmd_filter(filter_type, value):
    """筛选待办事项"""
    if filter_type == "status":
        if value not in ("pending", "completed"):
            print("状态值: pending 或 completed")
            return
        todos = TodoDAO.list_all(status_filter=value)
    elif filter_type == "priority":
        if value not in ("low", "medium", "high"):
            print("优先级值: low, medium, high")
            return
        todos = TodoDAO.list_all(priority_filter=value)
    else:
        print("筛选类型: status 或 priority")
        return
    print_table(todos)


def show_help():
    """显示帮助信息"""
    print("""
可用命令:
  add                        添加待办事项
  list / ls                  列出所有待办事项
  done <id>                  标记完成
  undo <id>                  取消完成
  edit <id>                  编辑待办事项
  delete / rm <id>           删除待办事项
  search <关键词>             按标题搜索
  filter status <值>          按状态筛选 (pending / completed)
  filter priority <值>        按优先级筛选 (low / medium / high)
  help                       显示此帮助
  exit / quit                退出
    """)


def run_cli():
    """命令行主循环"""
    print("=" * 50)
    print("  待办事项管理系统 (Todo CLI)")
    print("  输入 help 查看命令，exit 退出")
    print("=" * 50)

    while True:
        try:
            raw = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break

        if not raw:
            continue

        try:
            parts = shlex.split(raw)
        except ValueError:
            print("命令格式错误，注意引号配对")
            continue

        cmd = parts[0].lower()
        args = parts[1:]

        if cmd in ("exit", "quit"):
            print("再见！")
            break
        elif cmd == "help":
            show_help()
        elif cmd == "add":
            cmd_add()
        elif cmd in ("list", "ls"):
            cmd_list()
        elif cmd == "done":
            if not args:
                print("用法: done <id>")
            else:
                try:
                    cmd_done(int(args[0]))
                except ValueError:
                    print("ID 必须是数字")
        elif cmd == "undo":
            if not args:
                print("用法: undo <id>")
            else:
                try:
                    cmd_undo(int(args[0]))
                except ValueError:
                    print("ID 必须是数字")
        elif cmd == "edit":
            if not args:
                print("用法: edit <id>")
            else:
                try:
                    cmd_edit(int(args[0]))
                except ValueError:
                    print("ID 必须是数字")
        elif cmd in ("delete", "rm"):
            if not args:
                print("用法: delete <id>")
            else:
                try:
                    cmd_delete(int(args[0]))
                except ValueError:
                    print("ID 必须是数字")
        elif cmd == "search":
            if not args:
                print("用法: search <关键词>")
            else:
                cmd_search(args[0])
        elif cmd == "filter":
            if len(args) < 2:
                print("用法: filter <status|priority> <值>")
            else:
                cmd_filter(args[0], args[1])
        else:
            print(f"未知命令: {cmd}，输入 help 查看帮助")