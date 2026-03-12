# Lounge Display System - Vercel 部署指南

## 快速部署步骤

### 1. 推送到 GitHub
```bash
# 在项目目录执行
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/lounge-display-system.git
git push -u origin main
```

### 2. 在 Vercel 部署
1. 访问 https://vercel.com/new
2. 导入 GitHub 仓库
3. 选择框架：Other
4. 构建命令：留空
5. 输出目录：留空
6. 点击 Deploy

### 3. 获取公网地址
部署完成后，Vercel 会提供类似：
```
https://lounge-display-system.vercel.app
```

## API 端点

- `GET /api/flights` - 获取航班列表
- `GET /api/system/status` - 系统状态
- `POST /api/display/control` - 控制显示

## 本地测试

```bash
pip install -r requirements-vercel.txt
python api/index.py
```

访问 http://localhost:5000
