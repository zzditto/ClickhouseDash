"""
@Author: LWZ
@Datetime: 2021/6/25 15:29
@File: util_clickhouse.py
@Description: ClickHouse 客户端封装
"""
import clickhouse_connect


class ClickHouseClient:
    def __init__(self, client):
        self._client = client

    def execute(self, query, parameters=None):
        result = self._client.query(query, parameters=parameters)
        return result.result_rows, result.column_names

    def query(self, query, parameters=None):
        return self._client.query(query, parameters=parameters)

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


class UtilClickHouse:

    @classmethod
    def func_client(cls, host, port, user, password, database, send_receive_timeout=5):
        client = clickhouse_connect.get_client(
            host=host,
            port=port,
            username=user,
            password=password,
            database=database,
            connect_timeout=send_receive_timeout,
            send_receive_timeout=send_receive_timeout,
        )
        return ClickHouseClient(client)
