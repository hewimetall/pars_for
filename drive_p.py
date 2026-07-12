"""PostgreSQL helper for loading generated VK name data."""

from __future__ import annotations

import logging
import os

import psycopg2 as ps

from vk_pars import genTable

logger = logging.getLogger("drive_p:")


class driveBase(genTable):
    """Database driver that inserts generated student/teacher rows into PostgreSQL."""

    user = "python_worker"
    passwd = "123123123"
    database = "test_work"
    ISOLEVEL = 0
    conn = None
    host = "127.0.0.1"
    port = "5432"

    def __init__(self):
        super().__init__()
        self.create()

    def _db_config(self):
        return {
            "database": os.getenv("POSTGRES_DB", self.database),
            "user": os.getenv("POSTGRES_USER", self.user),
            "password": os.getenv("POSTGRES_PASSWORD", self.passwd),
            "host": os.getenv("POSTGRES_HOST", self.host),
            "port": os.getenv("POSTGRES_PORT", self.port),
        }

    def create(self):
        try:
            self.conn = ps.connect(**self._db_config())
            self.conn.set_isolation_level(self.ISOLEVEL)
        except ps.DatabaseError as err:
            logger.warning("error creating database: %s", err)

    def insertDate(self, strs, arg):
        try:
            cursor = self.conn.cursor()
            cursor.execute(strs, arg)
        except ps.DatabaseError as err:
            logger.warning("error insert database: %s", err)
        else:
            self.conn.commit()

    def selectDate(self, sql_statement):
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql_statement)
            return cursor.fetchall()
        except ps.DatabaseError as err:
            logger.warning("Error selectDate: %s", err)
            return None

    def __del__(self):
        if self.conn is not None:
            self.conn.close()


if __name__ == "__main__":
    dB = driveBase()
    # Example inserts (enable after filling genTable.vk_autch and DB credentials):
    # for i in dB.createStudent():
    #     dB.insertDate(
    #         """ INSERT INTO db.stydent (
    #               bookcheck, firstname, secondname, endname, kafedra
    #            ) VALUES (%s,%s,%s,%s,%s);""",
    #         i,
    #     )
