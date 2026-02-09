import sqlite3, json, time, threading

class QueueDB:
    def __init__(self, path='queue.db'):
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self._ensure_schema()

    def _ensure_schema(self):
        cur = self.conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT, payload TEXT, raw TEXT,
            status TEXT DEFAULT 'pending', attempts INTEGER DEFAULT 0,
            created_at INTEGER, last_try_at INTEGER
        )""")
        self.conn.commit()

    def push(self, device_id, payload, raw):
        with self._lock:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO queue(device_id,payload,raw,created_at) VALUES (?,?,?,?)",
                        (device_id, json.dumps(payload), raw, int(time.time())))
            self.conn.commit()

    def pop(self, limit=10):
        with self._lock:
            cur = self.conn.cursor()
            cur.execute("SELECT id, device_id, payload, raw, attempts FROM queue WHERE status='pending' ORDER BY created_at LIMIT ?", (limit,))
            rows = cur.fetchall()
            return [{'id':r[0],'device_id':r[1],'payload': json.loads(r[2]), 'raw': r[3], 'attempts': r[4]} for r in rows]

    def mark_success(self, id_):
        with self._lock:
            cur = self.conn.cursor()
            cur.execute("UPDATE queue SET status='done' WHERE id=?", (id_,))
            self.conn.commit()

    def increment_attempt(self, id_):
        with self._lock:
            cur = self.conn.cursor()
            cur.execute("UPDATE queue SET attempts = attempts + 1, last_try_at=? WHERE id=?", (int(time.time()), id_))
            self.conn.commit()