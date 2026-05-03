#!/bin/bash

# ClickHouse Dash 启动脚本

show_help() {
    echo "ClickHouse Dash - ClickHouse 数据可视化工具"
    echo ""
    echo "用法: ./run.sh [选项]"
    echo ""
    echo "选项:"
    echo "  -h, --help     显示帮助信息"
    echo "  -d, --debug    以调试模式启动"
    echo "  -b, --browser  启动后自动打开浏览器"
    echo ""
    echo "示例:"
    echo "  ./run.sh              # 启动服务"
    echo "  ./run.sh -d           # 调试模式启动"
    echo "  ./run.sh -b           # 启动并自动打开浏览器"
    echo ""
}

# 默认参数
DEBUG_MODE="false"
OPEN_BROWSER="false"

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -d|--debug)
            DEBUG_MODE="true"
            shift
            ;;
        -b|--browser)
            OPEN_BROWSER="true"
            shift
            ;;
        *)
            echo "未知选项: $1"
            show_help
            exit 1
            ;;
    esac
done

# 检查 uv 是否安装
if ! command -v uv &> /dev/null; then
    echo "错误: 未找到 uv 命令"
    echo "请先安装 uv: https://docs.astral.sh/uv/"
    exit 1
fi

# 检查依赖是否安装
if [ ! -d ".venv" ]; then
    echo "首次运行，正在安装依赖..."
    uv sync
fi

# 启动服务
echo "正在启动 ClickHouse Dash..."
echo "访问地址: http://127.0.0.1:8050/"
echo "按 Ctrl+C 停止服务"
echo ""

# 自动打开浏览器（仅 macOS）
if [ "$OPEN_BROWSER" = "true" ]; then
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sleep 2
        open http://127.0.0.1:8050/ &
    fi
fi

# 运行应用
if [ "$DEBUG_MODE" = "true" ]; then
    uv run clickhousedash
else
    uv run clickhousedash
fi