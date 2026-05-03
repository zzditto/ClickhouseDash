# ClickHouse 数据可视化

一个基于 Python Dash 的 ClickHouse 数据可视化练习项目。

## 快速开始

### 环境要求

- Python >= 3.9
- [uv](https://docs.astral.sh/uv/)（推荐的 Python 包管理工具）

### 安装与启动

```bash
# 克隆项目
git clone https://gitee.com/zzditto/clickhouse_dash.git
cd clickhouse_dash

# 安装依赖
uv sync

# 启动服务
uv run clickhousedash
```

启动后浏览器访问：http://127.0.0.1:8050/

### 其他启动方式

```bash
# 使用启动脚本
./run.sh

# 传统方式
uv run python index.py
```

## 配置说明

在 `conf/clickhouse_dash.ini` 中配置 ClickHouse 连接信息：

```ini
[CLICKHOUSE]
host = localhost
port = 8123
user = your_user
password = your_password
database = your_database
send_receive_timeout = 5
```

## 技术栈

- Python
- [Dash](https://dash.plotly.com/)
- [uv](https://docs.astral.sh/uv/)