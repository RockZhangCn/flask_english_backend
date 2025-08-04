from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
#CORS(app)

DB_FILE = 'selected_texts.db'

def init_db():
    if not os.path.exists(DB_FILE):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE texts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

init_db()

@app.route('/id/<int:text_id>', methods=['DELETE'])
def delete_text(text_id):
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        # 执行删除操作
        c.execute("DELETE FROM texts WHERE id = ?", (text_id,))
        conn.commit()
        deleted_count = c.rowcount

        if deleted_count == 0:
            return jsonify({"status": "error", "message": f"No entry found with id {text_id}"}), 404
        else:
            c.execute("SELECT id, content FROM texts") # Assuming your table has 'id' and 'content' columns
            all_texts = c.fetchall()
            conn.close()

            # Format the results as a list of dictionaries for JSON output
            texts_list = []
            for text_id, content in all_texts:
                texts_list.append({"id": text_id, "content": content})

            print(f"Returning all texts: {texts_list}")

            return jsonify({"status": "ok", "texts": texts_list}), 200

    except Exception as e:
        print(f"Error deleting text with id {text_id}: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/count', methods=['GET'])
def get_texts_count():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM texts")
    count = c.fetchone()[0]
    conn.close()
    print("总记录数:", count)
    return jsonify({"status": "ok", "count": count}), 200

@app.route('/texts', methods=['GET'])
def get_texts_page():
    start = request.args.get('start', type=int)
    end = request.args.get('end', type=int)

    if start is None or end is None or start < 0 or end <= start:
        return jsonify({"status": "error", "message": "Invalid 'start' or 'end' parameters"}), 400

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    limit = end - start
    offset = start

    c.execute("SELECT id, content FROM texts LIMIT ? OFFSET ?", (limit, offset))
    rows = c.fetchall()

    conn.close()

    data = [{"id": row[0], "content": row[1]} for row in rows]

    return jsonify({"status": "ok", "texts": data}), 200

@app.route('/count', methods=['GET'])
def get_page_content():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM texts")
    count = c.fetchone()[0]
    conn.close()
    print("总记录数:", count)
    return jsonify({"status": "ok", "count": count}), 200
    
@app.route('/', methods=['GET'])
def get_all_text():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, content FROM texts") # Assuming your table has 'id' and 'content' columns
    all_texts = c.fetchall()
    conn.close()

    # Format the results as a list of dictionaries for JSON output
    texts_list = []
    for text_id, content in all_texts:
        texts_list.append({"id": text_id, "content": content})

    print(f"Returning all texts: {texts_list}")

    return jsonify({"status": "ok", "texts": texts_list}), 200

@app.route('/', methods=['POST'])
def receive_text():
    data = request.get_json()
    selected_text = data.get('text', '').strip()

    if not selected_text:
        return jsonify({"status": "error", "message": "Text is empty"}), 400

    # 写入数据库
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO texts (content) VALUES (?)", (selected_text,))
    conn.commit()
    conn.close()
    print(f"Received text: {selected_text}")

    return jsonify({"status": "ok", "saved": selected_text}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9000, debug=True)
