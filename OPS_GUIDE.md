# 休息室屏显系统 - 运维配置指南

## 系统信息

| 项目 | 详情 |
|------|------|
| **服务路径** | `/root/.openclaw/workspace/projects/lounge-display-system/` |
| **启动命令** | `python3 src/app_simple.py` |
| **监听端口** | 5000 |
| **服务状态** | 已运行，监听 localhost:5000 |

## 配置目标

让外网可以访问休息室屏显系统界面。

---

## 方案一：Nginx反向代理（推荐）

### 优点
- 使用标准80端口，无需修改安全组
- 支持负载均衡、SSL
- 生产环境标准做法

### 配置步骤

1. **安装Nginx**
```bash
apt-get update
apt-get install -y nginx
```

2. **创建配置文件**
```bash
cat > /etc/nginx/sites-available/lounge-display << 'EOF'
server {
    listen 80;
    server_name _;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # WebSocket支持
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
EOF
```

3. **启用配置**
```bash
ln -sf /etc/nginx/sites-available/lounge-display /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx
```

4. **验证**
```bash
curl http://localhost/api/system/status
```

---

## 方案二：开放安全组5000端口

### 适用场景
- 不想安装Nginx
- 快速临时访问

### 配置步骤

1. **云服务器控制台**
   - 登录云服务器管理控制台
   - 找到安全组设置
   - 添加 inbound 规则：
     - 端口：5000
     - 协议：TCP
     - 来源：0.0.0.0/0

2. **防火墙配置**
```bash
# Ubuntu/Debian
ufw allow 5000/tcp

# 或 iptables
iptables -I INPUT -p tcp --dport 5000 -j ACCEPT
```

---

## 方案三：使用80端口运行服务

### 配置步骤

1. **修改代码端口**
```bash
cd /root/.openclaw/workspace/projects/lounge-display-system
sed -i 's/port=5000/port=80/' src/app_simple.py
```

2. **以root启动**
```bash
python3 src/app_simple.py
```

---

## 服务管理

### 启动服务
```bash
cd /root/.openclaw/workspace/projects/lounge-display-system
python3 src/app_simple.py
```

### 后台运行
```bash
nohup python3 src/app_simple.py > /tmp/app.log 2>&1 &
echo $! > /tmp/app.pid
```

### 使用systemd管理（推荐）
```bash
cat > /etc/systemd/system/lounge-display.service << 'EOF'
[Unit]
Description=Lounge Display System
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/.openclaw/workspace/projects/lounge-display-system
ExecStart=/usr/bin/python3 src/app_simple.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable lounge-display
systemctl start lounge-display
systemctl status lounge-display
```

---

## 验证清单

- [ ] 外网可以访问 http://服务器IP/
- [ ] 航班数据正常显示
- [ ] 延误/取消航班样式正确
- [ ] 一键关停功能可用
- [ ] 页面刷新正常

---

## 问题排查

### 服务无法启动
```bash
# 检查端口占用
lsof -i :5000

# 查看日志
cat /tmp/app.log
```

### 外网无法访问
```bash
# 检查防火墙
ufw status
iptables -L -n | grep 5000

# 检查云服务器安全组
# 在控制台查看入站规则
```

### Nginx配置错误
```bash
nginx -t
systemctl status nginx
```

---

## 联系方式

如有问题，请联系数智管理部。

---

**配置日期**: 2026-03-11
**系统版本**: v1.0
