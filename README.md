# Badminton Club API

一个面向羽毛球球友的约球和场地管理后端 API。

## 技术栈
- Python 3
- FastAPI
- Uvicorn

## 如何运行
1. 激活虚拟环境：
   ```bash
   source ~/projects/venv/bin/activate
   ## 技术栈
- Python 3
- FastAPI
- Uvicorn
- SQLite (sqlite3)

## 当前进度
- [x] 项目初始化
- [x] /health 接口
- [x] 活动列表、详情、创建接口
- [x] 接入 SQLite 数据库，数据可持久化
- [ ] 用户注册
- [ ] 用户登录
- [ ] 报名/取消报名
## 接口
- `GET /health` 健康检查
- `GET /activities` 获取活动列表
- `GET /activities/{activity_id}` 获取单个活动
- `POST /activities` 创建新活动
- `POST /register` 用户注册
- `POST /login` 用户登录

## 当前进度
- [x] 项目初始化
- [x] /health 接口
- [x] 活动列表、详情、创建接口
- [x] 接入 SQLite 数据库，数据可持久化
- [x] 用户注册/登录（加盐哈希存密码）
- [ ] 活动绑定创建者
- [ ] 报名/取消报名