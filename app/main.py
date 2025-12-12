import os
import sys
import time
import signal
import json
import logging
from logging import StreamHandler, FileHandler
from getpass import getpass
import psycopg

interval = int(os.getenv("PING_INTERVAL_SECONDS", "300"))
db_user = os.getenv("DB_USER")
db_pass = os.getenv("DB_PASS")
db_host = os.getenv("DB_HOST", "lab2_db")
db_port = int(os.getenv("DB_PORT", "5432"))
db_name = os.getenv("DB_NAME", "lab1")
connect_timeout = int(os.getenv("DB_CONNECT_TIMEOUT", "10"))
log_dup_path = os.getenv("LOG_DUP_PATH", "")


if log_dup_path:
    os.makedirs(os.path.dirname(log_dup_path), exist_ok=True)
    fh = logging.FileHandler(log_dup_path, mode="a", encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    logger.addHandler(fh)

if not db_user:
    db_user = input("user: ")
if not db_pass:
    db_pass = getpass("password: ")

logger = logging.getLogger("pinger")
logger.setLevel(logging.INFO)

class StdoutFilter(logging.Filter):
    def filter(self, rec):
        return rec.levelno <= logging.INFO

h_out = StreamHandler(sys.stdout)
h_out.setLevel(logging.INFO)
h_out.addFilter(StdoutFilter())

h_err = StreamHandler(sys.stderr)
h_err.setLevel(logging.WARNING)

logger.addHandler(h_out)
logger.addHandler(h_err)

if log_dup_path:
    fh = FileHandler(log_dup_path, mode="a", encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    logger.addHandler(fh)

running = True
def handle(sig, frame):
    global running
    running = False
signal.signal(signal.SIGINT, handle)
signal.signal(signal.SIGTERM, handle)

dsn = {
    "host": db_host,
    "port": db_port,
    "dbname": db_name,
    "user": db_user,
    "password": db_pass,
    "connect_timeout": connect_timeout,
    "application_name": "sdl_lab1_pinger"
}

def check_once():
    try:
        with psycopg.connect(**dsn) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT version()")
                ver = cur.fetchone()[0]
                logger.info(ver)
                cur.execute("""
                    SELECT datcollate, datctype
                    FROM pg_database
                    WHERE datname = current_database()
                """)
                c = cur.fetchone()
                if c:
                    logger.info("lc_collate: %s", c[0])
                    logger.info("lc_ctype: %s", c[1])
                for p in ["lc_messages", "lc_numeric", "lc_time"]:
                    cur.execute("SELECT current_setting(%s, true)", (p,))
                    val = cur.fetchone()[0]
                    logger.info("%s: %s", p, val)
        logger.info("connection: success")
    except psycopg.OperationalError as e:
        logger.error("connection: failure: %s", e)
    except Exception as e:
        logger.info("unexpected response: %s", e)

while running:
    start = time.time()
    check_once()
    if not running:
        break
    elapsed = time.time() - start
    to_sleep = interval - elapsed
    if to_sleep > 0:
        for _ in range(int(to_sleep)):
            if not running:
                break
            time.sleep(1)
    else:
        time.sleep(1)
