from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import os
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

# 内存数据存储（Vercel无服务器环境不使用SQLite）
MOCK_FLIGHTS = [
    {'id': 1, 'flight_no': 'CA1234', 'airline_code': 'CA', 'destination': '北京首都', 
     'scheduled_time': '2026-03-12 14:30:00', 'estimated_time': '2026-03-12 14:30:00', 
     'gate': 'A01', 'status': '计划', 'delay_minutes': 0, 'is_cancelled': False},
    {'id': 2, 'flight_no': 'KY5678', 'airline_code': 'KY', 'destination': '昆明', 
     'scheduled_time': '2026-03-12 13:00:00', 'estimated_time': '2026-03-12 14:30:00', 
     'gate': 'B03', 'status': '延误', 'delay_minutes': 90, 'is_cancelled': False},
    {'id': 3, 'flight_no': 'CA9012', 'airline_code': 'CA', 'destination': '上海浦东', 
     'scheduled_time': '2026-03-12 15:00:00', 'estimated_time': None, 
     'gate': 'C05', 'status': '取消', 'delay_minutes': 0, 'is_cancelled': True},
    {'id': 4, 'flight_no': 'CA3456', 'airline_code': 'CA', 'destination': '广州', 
     'scheduled_time': '2026-03-12 16:30:00', 'estimated_time': '2026-03-12 16:30:00', 
     'gate': 'A02', 'status': '计划', 'delay_minutes': 0, 'is_cancelled': False},
    {'id': 5, 'flight_no': 'KY7890', 'airline_code': 'KY', 'destination': '西双版纳', 
     'scheduled_time': '2026-03-12 17:00:00', 'estimated_time': '2026-03-12 17:00:00', 
     'gate': 'B05', 'status': '计划', 'delay_minutes': 0, 'is_cancelled': False},
    {'id': 6, 'flight_no': 'CA1111', 'airline_code': 'CA', 'destination': '深圳', 
     'scheduled_time': '2026-03-12 18:30:00', 'estimated_time': '2026-03-12 18:30:00', 
     'gate': 'A03', 'status': '计划', 'delay_minutes': 0, 'is_cancelled': False},
    {'id': 7, 'flight_no': 'KY2222', 'airline_code': 'KY', 'destination': '丽江', 
     'scheduled_time': '2026-03-12 12:00:00', 'estimated_time': '2026-03-12 13:30:00', 
     'gate': 'B02', 'status': '延误', 'delay_minutes': 90, 'is_cancelled': False},
]

SYSTEM_STATUS = {
    'emergency_stop': False,
    'last_update': None
}

@app.route('/api/flights', methods=['GET'])
def get_flights():
    if SYSTEM_STATUS['emergency_stop']:
        return jsonify({'error': 'Emergency stop mode'}), 503
    
    # 排序：取消/延误优先
    sorted_flights = sorted(MOCK_FLIGHTS, key=lambda x: (
        0 if x['is_cancelled'] else (1 if x['delay_minutes'] > 0 else 2),
        x['scheduled_time']
    ))
    
    return jsonify({
        'flights': sorted_flights,
        'count': len(sorted_flights),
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
    data = request.get_json() or {}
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
    return jsonify({
        'message': 'Lounge Display System API',
        'version': '1.0',
        'endpoints': [
            '/api/flights',
            '/api/system/status',
            '/api/display/control'
        ]
    })

# Vercel 处理函数
def handler(request):
    """Vercel 无服务器函数入口"""
    with app.request_context(request.environ):
        return app(request.environ, lambda status, headers: None)

if __name__ == '__main__':
    app.run(debug=True)
