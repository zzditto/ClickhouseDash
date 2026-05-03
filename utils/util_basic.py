"""
@Author: LWZ
@Datetime: 2021/6/25 15:03
@File: util_basic.py
@Description: 基础工具函数
"""
import logging
import logging.handlers as lh
from configparser import ConfigParser
from pathlib import PurePath

from utils.constant import CLICKHOUSE_DASH, CONF, LOG


def get_project_path():
    """获取项目根路径"""
    return PurePath(__file__).parent.parent


def get_conf(name_config):
    """获取配置文件对象"""
    path_conf_file = get_project_path().joinpath(CONF, name_config + ".ini")
    obj_config = ConfigParser()
    obj_config.read(str(path_conf_file), encoding='utf-8')
    return obj_config


def get_logger(name):
    """获取日志对象，带控制台和文件轮换处理器"""
    path_project = get_project_path()
    file_log = path_project.joinpath(LOG).joinpath(CLICKHOUSE_DASH + ".log")
    logger = logging.getLogger(name=name)
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s - [%(module)s] - %(levelname)-5s: %(message)s")
    if not logger.hasHandlers():
        sh = logging.StreamHandler()
        sh.setFormatter(formatter)
        logger.addHandler(sh)

        fh = lh.RotatingFileHandler(
            filename=str(file_log), mode="a",
            maxBytes=1048576, backupCount=3, encoding='utf-8'
        )
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    return logger
