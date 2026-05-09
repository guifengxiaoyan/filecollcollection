# Docker 部署说明

## 启动

```bash
docker-compose up -d --build
docker-compose logs -f
```

启动后访问 `http://localhost:5000`。

## 必要环境变量

- `SECRET_KEY`：必须设置为高强度随机字符串。
- `DEFAULT_ADMIN_USERNAME`：可选，首次启动时自动创建管理员用户名。
- `DEFAULT_ADMIN_PASSWORD`：可选，首次启动时自动创建管理员密码，至少 12 位。

如果未设置 `DEFAULT_ADMIN_USERNAME` 和 `DEFAULT_ADMIN_PASSWORD`，系统不会自动创建管理员账号。

## 数据持久化

- 上传文件：`./uploads`
- 数据库：`./instance/file_collection.db`

## 常用命令

```bash
docker-compose down
docker-compose up -d --build
docker exec -it file-collection bash
```
