# 部署脚本
#!/bin/bash

set -e

echo "=== 自营休息室屏显系统部署 ==="

# 创建数据目录
mkdir -p data

# 构建并启动服务
echo "Building and starting services..."
docker-compose down 2>/dev/null || true
docker-compose up --build -d

echo ""
echo "=== 部署完成 ==="
echo ""
echo "访问地址:"
echo "  - 显示屏: http://localhost/?screen=1"
echo "  - API文档: http://localhost/api/system/status"
echo ""
echo "管理命令:"
echo "  - 查看日志: docker-compose logs -f"
echo "  - 停止服务: docker-compose down"
echo "  - 重启服务: docker-compose restart"
echo ""
echo "一键关停:"
echo "  curl -X POST http://localhost/api/display/control \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"action\": \"emergency_stop\"}'"
echo ""
echo "恢复显示:"
echo "  curl -X POST http://localhost/api/display/control \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"action\": \"resume\"}'"
