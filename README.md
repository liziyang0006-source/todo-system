# Todo - 待办事项管理系统

基于 Python + MySQL 的待办事项管理系统，支持命令行（CLI）和 Web 界面（Streamlit）。

## 功能

- 添加、编辑、删除待办事项
- 标记完成 / 取消完成
- 优先级（低 / 中 / 高）
- 截止日期
- 按标题搜索
- 按状态 / 优先级筛选
- 命令行 + Web 双界面

## 技术栈

| 层 | 技术 |
|---|---|
| 语言 | Python 3 |
| 数据库 | MySQL 8.0 |
| 数据库驱动 | PyMySQL |
| CLI | 原生 Python（交互式命令） |
| Web | Streamlit（纯 Python） |
| 配置管理 | python-dotenv（.env 文件） |

## 项目结构

```
├── main.py                 # CLI 入口
├── requirements.txt
├── schema.sql              # 数据库建表脚本
├── .env.example            # 环境变量模板
├── db/
│   ├── config.py           # 数据库配置
│   └── connection.py       # 连接管理 + 自动建库建表
├── models/
│   └── todo.py             # Todo 数据模型 + CRUD
├── cli/
│   └── main.py             # 命令行交互界面
└── web/
    └── app.py              # Streamlit Web 界面
```

## 快速开始

### 1. 环境要求

- Python 3.14+（实际开发使用 3.14.3）
- MySQL 8.0+（需提前启动服务）

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填入你的 MySQL 配置：

```
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=你的密码
MYSQL_DATABASE=todo_db
```

### 4. 启动

**命令行模式：**

```bash
python main.py
```

**Web 模式：**

```bash
streamlit run web/app.py
```

浏览器打开 `http://localhost:8501`

## CLI 命令

| 命令 | 说明 |
|---|---|
| `add` | 添加待办事项 |
| `list` / `ls` | 列出所有 |
| `done <id>` | 标记完成 |
| `undo <id>` | 取消完成 |
| `edit <id>` | 编辑 |
| `delete <id>` / `rm <id>` | 删除 |
| `search <关键词>` | 按标题搜索 |
| `filter status <值>` | 按状态筛选 |
| `filter priority <值>` | 按优先级筛选 |
| `help` | 帮助 |
| `exit` / `quit` | 退出 |

## 数据库

首次运行自动创建 `todo_db` 数据库和 `todos` 表，无需手动执行 SQL。

## 许可证

[MIT License](LICENSE)