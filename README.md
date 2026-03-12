# 自营休息室屏显系统

## 项目概述

基于重庆地服部自营休息室屏显功能需求开发的完整系统解决方案。

## 项目结构

```
lounge-display-system/
├── docs/                      # 文档
│   ├── PRD.md                 # 产品需求文档
│   └── ARCHITECTURE.md        # 系统架构设计
├── src/                       # 源代码
│   ├── app.py                 # Flask后端API
│   └── static/
│       └── index.html         # 前端显示界面
├── tests/                     # 测试
│   └── test_api.py            # API单元测试
├── config/                    # 配置
│   └── nginx.conf             # Nginx配置
├── deploy/                    # 部署
│   └── deploy.sh              # 部署脚本
├── Dockerfile                 # Docker构建
├── docker-compose.yml         # Docker编排
├── requirements.txt           # Python依赖
└── PROJECT_PLAN.md            # 项目计划
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 本地运行
```bash
python src/app.py
```

### 3. Docker部署
```bash
./deploy/deploy.sh
```

## 系统功能

### 核心功能
- ✅ 11块显示屏同步显示
- ✅ 航班数据实时更新（30秒刷新）
- ✅ 支持CA/KY航班数据
- ✅ 延误/取消航班特殊标识
- ✅ 一键关停功能
- ✅ WebSocket实时推送

### 显示字段
- 航班号（CA/KY标识）
- 到达站
- 计划起飞时间
- 预计起飞时间（延误后更新）
- 登机口
- 航班状态

### 显示规则
- 当日00:00-次日02:00航班
- 延误/取消航班置顶显示
- 延误航班红色标识
- 取消航班灰色标识

## API接口

### 获取航班列表
```
GET /api/flights
```

### 获取系统状态
```
GET /api/system/status
```

### 显示控制（一键关停）
```
POST /api/display/control
Body: {"action": "emergency_stop"}
```

### 恢复显示
```
POST /api/display/control
Body: {"action": "resume"}
```

## 显示屏访问

```
http://localhost/?screen=1   # 1号屏
http://localhost/?screen=2   # 2号屏
...
http://localhost/?screen=11  # 11号屏
```

## 技术栈

- **后端**: Python Flask + Flask-SocketIO
- **前端**: HTML5 + CSS3 + JavaScript
- **实时通信**: WebSocket
- **数据库**: SQLite
- **部署**: Docker + Docker Compose
- **反向代理**: Nginx

## 后续优化

- [ ] 对接真实航班数据接口
- [ ] 添加用户认证
- [ ] 操作日志记录
- [ ] 系统监控告警
- [ ] 多语言支持

## 项目状态

| 阶段 | 状态 | 完成度 |
|------|------|--------|
| 需求分析 | ✅ 完成 | 100% |
| 系统设计 | ✅ 完成 | 100% |
| 开发实现 | ✅ 完成 | 100% |
| 测试验证 | 🔄 待执行 | 0% |
| 部署上线 | 🔄 待执行 | 0% |

**整体完成度: 60%**

## 团队

- 产品经理: 需求确认
- 架构师: 系统设计
- 后端开发: API开发
- 前端开发: 显示界面
- 测试工程师: 质量保证

---

**创建日期**: 2026-03-11  
**版本**: v1.0
