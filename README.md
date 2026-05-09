# 文件收集系统

一个基于 Flask 的文件收集系统，支持主题管理、附件上传、公告发布和导出。

## 功能

- 多主题文件收集
- 公告及公告附件管理
- 收集对象管理，支持 Excel 导入
- 主题附件和对象附件导出
- 管理员后台与普通用户上传页

## 技术栈

- Python 3.11
- Flask
- Flask-Login
- Flask-SQLAlchemy
- SQLite

## 本地启动

```bash
pip install -r requirements.txt
python app.py
```

服务默认监听 `http://localhost:5000`。

## 安全配置

- 必须通过环境变量设置 `SECRET_KEY`。
- 如需在首次启动时自动创建管理员，请同时设置 `DEFAULT_ADMIN_USERNAME` 和 `DEFAULT_ADMIN_PASSWORD`。
- `DEFAULT_ADMIN_PASSWORD` 至少需要 12 个字符。
- 不再内置固定默认管理员账号或固定默认密码。

示例：

```bash
set SECRET_KEY=replace-with-a-random-secret
set DEFAULT_ADMIN_USERNAME=admin
set DEFAULT_ADMIN_PASSWORD=replace-with-a-strong-password
python app.py
```

## 目录

- `app.py`：应用入口
- `config.py`：配置
- `models.py`：数据模型
- `routes.py`：路由和业务逻辑
- `utils.py`：工具函数
- `app/templates/`：模板
- `static/`：静态资源
- `uploads/`：上传文件目录
- `instance/file_collection.db`：SQLite 数据库
