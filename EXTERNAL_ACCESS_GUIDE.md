# Lounge Display System - 外网访问配置指南

## 当前状态
- ✅ 服务已部署：http://localhost:80 (Nginx) + http://localhost:5000 (Python)
- ❌ 外网访问：需要配置内网穿透
- 📍 服务器：Kimi Claw 云端环境

---

## 推荐方案：ngrok 内网穿透

### 步骤1：获取 ngrok Token
1. 访问 https://dashboard.ngrok.com/get-started/your-authtoken
2. 用 GitHub/Google 账号注册/登录
3. 复制你的 authtoken（格式：ngrok auth token）

### 步骤2：在服务器上配置
```bash
# 1. 安装 ngrok
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | \
  sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null && \
  echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | \
  sudo tee /etc/apt/sources.list.d/ngrok.list >/dev/null && \
  sudo apt-get update && sudo apt-get install ngrok

# 2. 配置 authtoken（替换 YOUR_TOKEN）
ngrok config add-authtoken YOUR_TOKEN

# 3. 启动隧道（暴露80端口）
ngrok http 80
```

### 步骤3：获取公网地址
启动后会显示类似：
```
Forwarding  https://abc123.ngrok-free.app -> http://localhost:80
```

**访问地址：** https://abc123.ngrok-free.app

---

## 其他方案

### 方案A：Cloudflare Tunnel（无需注册）
```bash
# 安装
npm install -g cloudflared

# 启动隧道
cloudflared tunnel --url http://localhost:80
```

### 方案B：部署到 Vercel（推荐生产环境）
1. 导出项目代码
2. 推送到 GitHub
3. 在 Vercel 导入项目
4. 自动部署获得 https 域名

---

## 当前文件下载

项目已打包，可通过以下方式获取：

```bash
# 在 Kimi Claw 终端执行
wget http://101.126.40.132:8888/lounge-display-system-v1.0.zip
```

文件位置：`/tmp/lounge-display-release/lounge-display-system-v1.0.zip`

---

## 下一步操作

1. 访问 ngrok 官网获取 token
2. 在 Kimi Claw 终端执行上述配置命令
3. 获得公网 URL 后即可外网访问

需要帮助获取 token 或执行配置吗？
