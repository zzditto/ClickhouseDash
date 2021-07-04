"""
@Author: LWZ
@Datetime: 2021/6/25 15:03
@File: util_basic.py
@Description: 基础工具类
1. config
2. logging
"""
import logging
import logging.handlers as lh
import platform
import socket
from pathlib import PurePath, PureWindowsPath, PurePosixPath, Path
from configparser import ConfigParser
from utils.constant import Constant


class UtilBasic(object):
    obj_const = Constant()

    @classmethod
    def func_project_path(cls):
        """
        获取project路径
        注： 如需使用azkaban或其他调度工具运行任务时，最好是填写绝对路径。
        :return:
        """
        return PurePath(__file__).parent.parent

    @classmethod
    def func_conf(cls, name_config):
        """
        获取 clickhouse_dash模块配置文件
        :return:
        """
        path_conf_file = cls.func_project_path().joinpath(cls.obj_const.CONF, name_config + ".ini")
        obj_config = ConfigParser()
        obj_config.read(path_conf_file.__str__(), encoding='utf-8')
        return obj_config

    @classmethod
    def func_logging(cls, name):
        """
        获取日志对象
        :param name:
        :return:
        """
        path_project = cls.func_project_path()
        file_log = path_project.joinpath(cls.obj_const.LOG).joinpath(cls.obj_const.CLICKHOUSE_DASH + ".log")
        logger = logging.getLogger(name=name)
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s - [%(module)s] - %(levelname)-5s: %(message)s")
        sh = logging.StreamHandler()
        sh.setFormatter(formatter)
        if not logger.hasHandlers():
            logger.addHandler(sh)

            # 日志文件轮换
            fh = lh.RotatingFileHandler(filename=file_log.__str__(), mode="a", maxBytes=1048576, backupCount=3, encoding='utf-8')
            fh.setFormatter(formatter)
            logger.addHandler(fh)
        return logger
