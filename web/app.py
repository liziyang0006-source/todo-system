# -*- coding: utf-8 -*-
"""Streamlit Web 界面 - 待办事项系统"""

import sys
import os

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from datetime import date
from db.connection import init_db
from models.todo import TodoDAO

# 页面配置
st.set_page_config(page_title="待办事项系统", page_icon="✅", layout="wide")
st.title("✅ 待办事项管理系统")

# 初始化数据库
@st.cache_resource
def init_database():
    """初始化数据库（仅执行一次）"""
    init_db()

init_database()

dao = TodoDAO()

# ========== 侧边栏：添加待办事项 ==========
with st.sidebar:
    st.header("➕ 添加待办事项")
    with st.form("add_form", clear_on_submit=True):
        title = st.text_input("标题 *", placeholder="输入待办事项...")
        description = st.text_area("描述（可选）", placeholder="详细描述...")
        priority = st.selectbox("优先级", ["medium", "high", "low"], index=0,
                                format_func=lambda x: {"low": "低", "medium": "中", "high": "高"}[x])
        due_date = st.date_input("截止日期（可选）", value=None, min_value=date.today())
        submitted = st.form_submit_button("添加", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("标题不能为空！")
            else:
                dao.add(title.strip(), description.strip() or None, priority, due_date)
                st.success(f"已添加: {title.strip()}")
                st.rerun()

# ========== 主区域：筛选 + 列表 ==========
col1, col2, col3 = st.columns(3)
with col1:
    status_filter = st.selectbox(
        "状态筛选", ["全部", "待办", "已完成"],
        format_func=lambda x: x
    )
with col2:
    priority_filter = st.selectbox(
        "优先级筛选", ["全部", "高", "中", "低"],
        format_func=lambda x: x
    )
with col3:
    keyword = st.text_input("🔍 搜索关键词", placeholder="搜索标题...")

# 获取数据
status_map = {"待办": "pending", "已完成": "completed"}
priority_map = {"高": "high", "中": "medium", "低": "low"}

status_val = status_map.get(status_filter) if status_filter != "全部" else None
priority_val = priority_map.get(priority_filter) if priority_filter != "全部" else None

if keyword.strip():
    todos = dao.search(keyword.strip())
else:
    todos = dao.list_all(status_filter=status_val, priority_filter=priority_val)

# 统计
pending_count = sum(1 for t in todos if t.status == "pending")
completed_count = sum(1 for t in todos if t.status == "completed")

st.caption(f"共 {len(todos)} 条 | 待办 {pending_count} | 已完成 {completed_count}")

# 显示列表
if not todos:
    st.info("暂无待办事项，在侧边栏添加吧！")
else:
    for todo in todos:
        cols = st.columns([0.06, 0.5, 0.12, 0.12, 0.1, 0.1])

        # 完成/取消按钮
        with cols[0]:
            if todo.status == "pending":
                if st.button("✅", key=f"done_{todo.id}", help="标记完成"):
                    dao.complete(todo.id)
                    st.rerun()
            else:
                if st.button("🔄", key=f"undo_{todo.id}", help="恢复待办"):
                    dao.undo(todo.id)
                    st.rerun()

        # 标题和描述
        with cols[1]:
            title_style = "text-decoration: line-through; color: gray;" if todo.status == "completed" else ""
            st.markdown(f"<span style='{title_style}'>{todo.title}</span>", unsafe_allow_html=True)
            if todo.description:
                st.caption(todo.description[:50] + ("..." if len(todo.description) > 50 else ""))

        # 优先级
        with cols[2]:
            priority_colors = {"high": "red", "medium": "orange", "low": "green"}
            color = priority_colors.get(todo.priority, "gray")
            st.markdown(f":{color}[{'高' if todo.priority == 'high' else '中' if todo.priority == 'medium' else '低'}]")

        # 截止日期
        with cols[3]:
            if todo.due_date:
                due = todo.due_date
                if hasattr(due, 'strftime'):
                    st.text(str(due))
                else:
                    st.text(str(due))
            else:
                st.text("-")

        # 编辑按钮
        with cols[4]:
            if st.button("✏️", key=f"edit_{todo.id}", help="编辑"):
                st.session_state[f"editing_{todo.id}"] = True

        # 删除按钮
        with cols[5]:
            if st.button("🗑️", key=f"delete_{todo.id}", help="删除"):
                dao.delete(todo.id)
                st.rerun()

        # 展开编辑表单
        if st.session_state.get(f"editing_{todo.id}", False):
            with st.expander(f"编辑 #{todo.id} - {todo.title}", expanded=True):
                new_title = st.text_input("标题", value=todo.title, key=f"etitle_{todo.id}")
                new_desc = st.text_area("描述", value=todo.description or "", key=f"edesc_{todo.id}")
                new_priority = st.selectbox(
                    "优先级",
                    ["low", "medium", "high"],
                    index=["low", "medium", "high"].index(todo.priority),
                    format_func=lambda x: {"low": "低", "medium": "中", "high": "高"}[x],
                    key=f"epri_{todo.id}"
                )
                new_due = st.date_input(
                    "截止日期",
                    value=todo.due_date if todo.due_date else None,
                    key=f"edue_{todo.id}"
                )

                col_save, col_cancel = st.columns(2)
                with col_save:
                    if st.button("保存", key=f"save_{todo.id}", use_container_width=True):
                        dao.update(
                            todo.id,
                            title=new_title.strip(),
                            description=new_desc.strip() or None,
                            priority=new_priority,
                            due_date=new_due,
                        )
                        st.session_state[f"editing_{todo.id}"] = False
                        st.rerun()
                with col_cancel:
                    if st.button("取消", key=f"cancel_{todo.id}", use_container_width=True):
                        st.session_state[f"editing_{todo.id}"] = False
                        st.rerun()