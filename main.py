# -*- coding: utf-8 -*-
"""待办事项系统入口"""

import sys
from db.connection import init_db
from cli.main import run_cli


def main():
    """主函数"""
    print("正在初始化数据库...")
    try:
        init_db()
        print("数据库初始化成功！")
    except Exception as e:
        print(f"数据库初始化失败: {e}")
        print("请确保 MySQL 服务已启动，并检查 db/config.py 中的配置。")
        sys.exit(1)

    run_cli()


if __name__ == "__main__":
    main()