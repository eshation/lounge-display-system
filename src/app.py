from flask import Flask, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime, timedelta
import threading
import time
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# 数据库路径
DB_PATH = '/app/data/flights.db'

# 全局状态
SYSTEM_STATUS = {
    'emergency_stop': False,
    'last_update': None,
    'connected_screens': 0
}

def init_db():
    """初始化数据库"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 航班表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_no TEXT NOT NULL,
            airline_code TEXT,
            destination TEXT,
            scheduled_time TEXT,
            estimated_time TEXT,
            gate TEXT,
            status TEXT,
            delay_minutes INTEGER DEFAULT 0,
            is_cancelled BOOLEAN DEFAULT 0,
            updated_at TEXT
        )
    ''')
    
    # 显示配置表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS display_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            screen_id INTEGER UNIQUE,
            refresh_interval INTEGER DEFAULT 30,
            is_active BOOLEAN DEFAULT 1,
            emergency_stop BOOLEAN DEFAULT 0
        )
    ''')
    
    # 初始化11块屏幕配置
    for i in range(1, 12):
        cursor.execute('''
            INSERT OR IGNORE INTO display_config (screen_id, refresh_interval, is_active)
            VALUES (?, 30, 1)
        ''', (i,))
    
    conn.commit()
    conn.close()
    logger.info("Database initialized")

def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/flights', methods=['GET'])
def get_flights():
    """获取航班列表"""
    if SYSTEM_STATUS['emergency_stop']:
        return jsonify({'error': 'System in emergency stop mode'}), 503
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取当日航班（00:00 - 次日02:00）
    today = datetime.now().strftime('%Y-%m-%d')
    tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    
    cursor.execute('''
        SELECT * FROM flights
        WHERE scheduled_time >= ? AND scheduled_time < ? || ' 02:00:00'
        AND airline_code IN ('CA', 'KY')
        ORDER BY 
            CASE 
                WHEN is_cancelled = 1 THEN 0
                WHEN delay_minutes > 0 THEN 1
                ELSE 2
            END,
            scheduled_time
    ''', (today + ' 00:00:00', tomorrow))
    
    flights = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify({
        'flights': flights,
        'count': len(flights),
        'updated_at': datetime.now().isoformat()
    })

@app.route('/api/flights/<flight_no>', methods=['GET'])
def get_flight(flight_no):
    """获取单个航班信息"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM flights WHERE flight_no = ?', (flight_no,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return jsonify(dict(row))
    return jsonify({'error': 'Flight not found'}), 404

@app.route('/api/display/control', methods=['POST'])
def control_display():
    """显示控制（一键关停）"""
    global SYSTEM_STATUS
    data = request.get_json()
    
    action = data.get('action')
    if action == 'emergency_stop':
        SYSTEM_STATUS['emergency_stop'] = True
        # 广播关停指令到所有显示屏
        socketio.emit('display.control', {'action': 'stop'})
        logger.warning("Emergency stop activated")
        return jsonify({'status': 'emergency_stop_activated'})
    
    elif action == 'resume':
        SYSTEM_STATUS['emergency_stop'] = False
        socketio.emit('display.control', {'action': 'resume'})
        logger.info("System resumed")
        return jsonify({'status': 'resumed'})
    
    return jsonify({'error': 'Invalid action'}), 400

@app.route('/api/system/status', methods=['GET'])
def get_system_status():
    """获取系统状态"""
    return jsonify({
        'emergency_stop': SYSTEM_STATUS['emergency_stop'],
        'last_update': SYSTEM_STATUS['last_update'],
        'connected_screens': SYSTEM_STATUS['connected_screens'],
        'timestamp': datetime.now().isoformat()
    })

@socketio.on('connect')
def handle_connect():
    """客户端连接"""
    SYSTEM_STATUS['connected_screens'] += 1
    logger.info(f"Screen connected. Total: {SYSTEM_STATUS['connected_screens']}")
    emit('system.status', SYSTEM_STATUS)

@socketio.on('disconnect')
def handle_disconnect():
    """客户端断开"""
    SYSTEM_STATUS['connected_screens'] = max(0, SYSTEM_STATUS['connected_screens'] - 1)
    logger.info(f"Screen disconnected. Total: {SYSTEM_STATUS['connected_screens']}")

def mock_data_sync():
    """模拟数据同步（实际项目替换为真实数据接口）"""
    while True:
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # 模拟生成航班数据
            mock_flights = [
                {
                    'flight_no': 'CA1234',
                    'airline_code': 'CA',
                    'destination': '北京首都',
                    'scheduled_time': (datetime.now() + timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
                    'estimated_time': (datetime.now() + timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
                    'gate': 'A01',
                    'status': '计划',
                    'delay_minutes': 0,
                    'is_cancelled': 0
                },
                {
                    'flight_no': 'KY5678',
                    'airline_code': 'KY',
                    'destination': '昆明',
                    'scheduled_time': (datetime.now() + timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S'),
                    'estimated_time': (datetime.now() + timedelta(hours=2, minutes=30)).strftime('%Y-%m-%d %H:%M:%S'),
                    'gate': 'B03',
                    'status': '延误',
                    'delay_minutes': 90,
                    'is_cancelled': 0
                },
                {
                    'flight_no': 'CA9012',
                    'airline_code': 'CA',
                    'destination': '上海浦东',
                    'scheduled_time': (datetime.now() + timedelta(hours=3)).strftime('%Y-%m-%d %H:%M:%S'),
                    'estimated_time': None,
                    'gate': 'C05',
                    'status': '取消',
                    'delay_minutes': 0,
                    'is_cancelled': 1
                }
            ]
            
            # 清空旧数据，插入新数据
            cursor.execute('DELETE FROM flights')
            for flight in mock_flights:
                cursor.execute('''
                    INSERT INTO flights (flight_no, airline_code, destination, 
                        scheduled_time, estimated_time, gate, status, 
                        delay_minutes, is_cancelled, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    flight['flight_no'],
                    flight['airline_code'],
                    flight['destination'],
                    flight['scheduled_time'],
                    flight['estimated_time'],
                    flight['gate'],
                    flight['status'],
                    flight['delay_minutes'],
                    flight['is_cancelled'],
                    datetime.now().isoformat()
                ))
            
            conn.commit()
            conn.close()
            
            SYSTEM_STATUS['last_update'] = datetime.now().isoformat()
            
            # 广播更新到所有客户端
            if not SYSTEM_STATUS['emergency_stop']:
                socketio.emit('flights.update', {'timestamp': SYSTEM_STATUS['last_update']})
            
            logger.info("Data synced and broadcasted")
            
        except Exception as e:
            logger.error(f"Data sync error: {e}")
        
        time.sleep(30)  # 30秒刷新一次

if __name__ == '__main__':
    import os
    os.makedirs('/app/data', exist_ok=True)
    
    init_db()
    
    # 启动数据同步线程
    sync_thread = threading.Thread(target=mock_data_sync, daemon=True)
    sync_thread.start()
    
    logger.info("Starting Lounge Display System API...")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
