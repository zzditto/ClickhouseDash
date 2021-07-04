# clickhouse数据可视化

## 前言

[官方推荐可视化工具介绍文档](https://clickhouse.tech/docs/en/interfaces/third-party/gui/)

官方文档中提供了很多有关clickhouse可视化的工具, 测试了其中几款, 各有好坏。总结一下，有以下一些问题。   
1. 部分工具存在长时间未更新的情况，时至今日已经无法使用。
2. 部分工具使用方便，但功能也很简便，仅支持简单查数使用。
3. 部分工具是专业数据可视化工具，支持多方数据源。好用，很好用，但对于非程序员来说，使用却不是那么方便。

clickhouse有如下特点：
1. 速度快
2. 性能多

这些显著的优点都是在clickhouse之中展现的，将数据拿出来进行处理就是弃掉了其优点。

那么设想一下clickhouse的理想应用场景。    
clickhouse之中存储着多个数据表结合的一张大宽表，或多张表；  
我们在可视化工具中使用sql进行语句查询；   
对于非程序员来说，可以通过选择参数，设置条件的方式查询；    
同时，应对于多种不同的需求，可将对应的需求sql语句封装好，可通过设置参数之后直接调用来获取结果。   

此clickhouse可视化工具便是以此为基本需求而开发，功能尚且简单，但也能满足基本使用，Dash对构建强大的web来说还是有些吃力。    

## 可视化工具介绍

语言：python   
主模块：Dash    
使用展示：   

## 使用教程

1. `git clone https://gitee.com/zzditto/clickhouse_dash.git`
2. `pipenv install`
3. `pipenv shell`
4. 修改
5. `python index.py`
6. web访问：`http://127.0.0.1:8050/`

