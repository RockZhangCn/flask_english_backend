from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime

import psycopg2


def insert_favorite(conn, email, english, chinese, count, score):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO favorite (email, english, chinese, count, score, create_date)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (email, english) DO NOTHING
            RETURNING id;
        """, (email, english, chinese, count, score, datetime.utcnow()))

        conn.commit()
        res = cur.fetchone()
        conn.commit()

        if res is not None:
            favorite_id = res[0]
        else:
            favorite_id = None  # 没插入，可能是重复数据

        return favorite_id

DB_FILE = 'selected_texts.db'


conn = sqlite3.connect(DB_FILE)
c = conn.cursor()


c.execute("SELECT id, content FROM texts")
rows = c.fetchall()

conn.close()

conn = psycopg2.connect(
    dbname="english",
    user="rock",
    password="wxfmgjaa",   # 注意这里反斜杠转义
    host="localhost",         # 默认本地，改成你的地址
    port=5432                 # 默认端口，改成你的端口
)

for row in rows:
    print(row[1])
    db_id = insert_favorite(conn, "rock.zhang.cn@gmail.com", row[1], "", 0, 0)
    if db_id:
        print("Insert success")
    else:
        print("Insert failed")

conn.close()

