from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import datetime, timedelta
import os

app = Flask(__name__)
CORS(app)

DB_PATH = '/tmp/flights.db'

SYSTEM_STATUS = {
    'emergency_stop': False,
    'last_update': None
}

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_no TEXT,
            airline_code TEXT,
            destination TEXT,
            scheduled_time TEXT,
            estimated_time TEXT,
            gate TEXT,
            status TEXT,
            delay_minutes INTEGER DEFAULT 0,
            is_cancelled BOOLEAN DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_mock_data():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM flights')
    
    mock_flights = [
        ('CA1234', 'CA', '北京首都', '2026-03-11 14:30:00', '2026-03-11 14:30:00', 'A01', '计划', 0, 0),
        ('KY5678', 'KY', '昆明', '2026-03-11 13:00:00', '2026-03-11 14:30:00', 'B03', '延误', 90, 0),
        ('CA9012', 'CA', '上海浦东', '2026-03-11 15:00:00', None, 'C05', '取消', 0, 1),
        ('CA3456', 'CA', '广州', '2026-03-11 16:30:00', '2026-03-11 16:30:00', 'A02', '计划', 0, 0),
        ('KY7890', 'KY', '西双版纳', '2026-03-11 17:00:00', '2026-03-11 17:00:00', 'B05', '计划', 0, 0),
    ]
    
    for f in mock_flights:
        cursor.execute('''
            INSERT INTO flights (flight_no, airline_code, destination, scheduled_time, 
                estimated_time, gate, status, delay_minutes, is_cancelled)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', f)
    
    conn.commit()
    conn.close()

@app.route('/api/flights', methods=['GET'])
def get_flights():
    if SYSTEM_STATUS['emergency_stop']:
        return jsonify({'error': 'Emergency stop mode'}), 503
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM flights 
        WHERE airline_code IN ('CA', 'KY')
        ORDER BY 
            CASE WHEN is_cancelled = 1 THEN 0 
                 WHEN delay_minutes > 0 THEN 1 
                 ELSE 2 END,
            scheduled_time
    ''')
    flights = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify({
        'flights': flights,
        'count': len(flights),
        'updated_at': datetime.now().isoformat()
    })

@app.route('/api/system/status', methods=['GET'])
def get_status():
    return jsonify({
        'emergency_stop': SYSTEM_STATUS['emergency_stop'],
        'last_update': SYSTEM_STATUS['last_update'],
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/display/control', methods=['POST'])
def control_display():
    data = request.get_json()
    action = data.get('action')
    
    if action == 'emergency_stop':
        SYSTEM_STATUS['emergency_stop'] = True
        return jsonify({'status': 'emergency_stop_activated'})
    elif action == 'resume':
        SYSTEM_STATUS['emergency_stop'] = False
        return jsonify({'status': 'resumed'})
    
    return jsonify({'error': 'Invalid action'}), 400

@app.route('/')
def index():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    init_db()
    init_mock_data()
    print("✅ 休息室屏显系统已启动!")
    print("📍 API地址: http://localhost:5000")
    print("📍 显示屏: http://localhost:5000/?screen=1")
    app.run(host='0.0.0.0', port=5000, debug=False)
