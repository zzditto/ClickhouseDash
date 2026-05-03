# ClickHouse 数据可视化

## 前言

[官方推荐可视化工具介绍文档](https://clickhouse.tech/docs/en/interfaces/third-party/gui/)

官方文档中提供了很多有关 ClickHouse 可视化的工具，测试了其中几款，各有好坏。总结一下，有以下一些问题：

1. 部分工具存在长时间未更新的情况，时至今日已经无法使用。
2. 部分工具使用方便，但功能也很简便，仅支持简单查数使用。
3. 部分工具是专业数据可视化工具，支持多方数据源。好用，很好用，但对于非程序员来说，使用却不是那么方便。

ClickHouse 有如下特点：
1. 速度快
2. 性能强

这些显著的优点都是在 ClickHouse 之中展现的，将数据拿出来进行处理就是弃掉了其优点。

那么设想一下 ClickHouse 的理想应用场景：
- ClickHouse 之中存储着多个数据表结合的一张大宽表，或多张表
- 我们在可视化工具中使用 SQL 进行语句查询
- 对于非程序员来说，可以通过选择参数、设置条件的方式查询
- 同时，应对于多种不同的需求，可将对应的需求 SQL 语句封装好，可通过设置参数之后直接调用来获取结果

> 注：此 ClickHouse 可视化工具便是以此为基本需求而开发，功能尚且简单，但也能满足基本使用，Dash 对构建强大的 web 来说还是有些吃力。

## 可视化工具介绍

- 语言：Python
- 主模块：Dash
- 包管理：[uv](https://docs.astral.sh/uv/)

使用展示：
![操作示例](操作示例.gif)

## 快速开始

### 环境要求

- Python >= 3.9
- [uv](https://docs.astral.sh/uv/)（推荐的 Python 包管理工具）

### 安装与启动

```bash
# 1. 克隆项目
git clone https://gitee.com/zzditto/clickhouse_dash.git
cd clickhouse_dash

# 2. 安装依赖（uv 会自动创建虚拟环境并安装）
uv sync

# 3. 启动服务（选择以下任一方式）
```

#### 启动方式

**方式一：直接使用 uv 命令（推荐）**

```bash
uv run clickhousedash
```

**方式二：使用启动脚本**

```bash
# 启动服务
./run.sh

# 调试模式启动
./run.sh -d

# 启动并自动打开浏览器（仅 macOS）
./run.sh -b

# 查看帮助
./run.sh -h
```

**方式三：传统方式**

```bash
uv run python index.py
```

启动后浏览器访问：http://127.0.0.1:8050/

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

## 项目结构

```
ClickhouseDash/
├── index.py          # 应用入口
├── app.py            # Dash 应用初始化
├── apps/             # 页面模块
├── assets/           # 静态资源
├── conf/             # 配置文件
├── utils/            # 工具函数
├── run.sh            # 启动脚本
├── pyproject.toml    # 项目配置
└── readme.md         # 项目文档
```