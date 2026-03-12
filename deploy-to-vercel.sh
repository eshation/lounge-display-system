#!/bin/bash
# 一键部署到 Vercel 脚本

echo "=== Lounge Display System Vercel 部署 ==="
echo ""

# 检查 vercel CLI
if ! command -v vercel > /dev/null 2>&1; then
    echo "安装 Vercel CLI..."
    npm i -g vercel
fi

# 登录 Vercel（如果需要）
echo "检查 Vercel 登录状态..."
vercel whoami > /dev/null 2>&1 || vercel login

# 部署
echo ""
echo "开始部署..."
vercel --prod

echo ""
echo "部署完成！访问上述 URL 查看您的应用"
