# 系统架构设计文档

## 1. 架构概述

### 1.1 技术选型
| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | React + WebSocket | 实时更新显示 |
| 后端 | Python Flask | REST API + WebSocket |
| 数据库 | SQLite/Redis | 航班数据缓存 |
| 部署 | Docker | 容器化部署 |

### 1.2 系统架构图
```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   数据源接口     │────▶│   后端服务       │────▶│   显示终端      │
│  (航班信息系统)  │     │  (Flask API)    │     │  (11块显示屏)   │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │      数据缓存层          │
                    │    (SQLite/Redis)       │
                    └─────────────────────────┘
```

## 2. 数据流设计

### 2.1 数据同步流程
```
航班信息系统 ──▶ 数据抓取服务 ──▶ 数据处理 ──▶ 缓存 ──▶ WebSocket推送 ──▶ 显示屏
     │               │               │            │              │
   30秒轮询      数据清洗        规则计算      内存缓存      实时更新
```

### 2.2 实时推送机制
- WebSocket连接保持
- 数据变化时主动推送
- 断线自动重连

## 3. 模块设计

### 3.1 数据抓取模块
- 定时从航班信息系统拉取数据
- 支持CA/KY航班筛选
- 错误重试机制

### 3.2 数据处理模块
- 航班状态计算
- 延误时间计算
- 排序规则应用

### 3.3 显示管理模块
- 11块屏统一管理
- 一键关停控制
- 显示内容分发

### 3.4 WebSocket服务
- 客户端连接管理
- 实时数据广播
- 心跳检测

## 4. API设计

### 4.1 REST API
```
GET /api/flights           # 获取航班列表
GET /api/flights/:id       # 获取单个航班
POST /api/display/control  # 显示控制（关停）
```

### 4.2 WebSocket事件
```
flights.update    # 航班数据更新
display.control   # 显示控制指令
system.status     # 系统状态
```

## 5. 数据库设计

### 5.1 航班表 (flights)
```sql
CREATE TABLE flights (
    id INTEGER PRIMARY KEY,
    flight_no TEXT NOT NULL,        -- 航班号
    airline_code TEXT,              -- 航司代码 CA/KY
    destination TEXT,               -- 到达站
    scheduled_time DATETIME,        -- 计划起飞时间
    estimated_time DATETIME,        -- 预计起飞时间
    gate TEXT,                      -- 登机口
    status TEXT,                    -- 状态
    delay_minutes INTEGER,          -- 延误分钟
    is_cancelled BOOLEAN,           -- 是否取消
    updated_at DATETIME
);
```

### 5.2 显示配置表 (display_config)
```sql
CREATE TABLE display_config (
    id INTEGER PRIMARY KEY,
    screen_id INTEGER,              -- 屏幕编号 1-11
    refresh_interval INTEGER,       -- 刷新间隔(秒)
    is_active BOOLEAN,              -- 是否启用
    emergency_stop BOOLEAN          -- 紧急关停
);
```

## 6. 部署架构

### 6.1 Docker容器
- web: 前端应用
- api: 后端服务
- nginx: 反向代理 + WebSocket支持

### 6.2 网络配置
- 内网访问：与航班信息系统同网段
- 显示屏连接：本地网络

## 7. 安全设计
- API接口认证
- 操作日志记录
- 一键关停权限控制
