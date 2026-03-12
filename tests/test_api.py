import unittest
import json
import sys
import os

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from app import app, init_db, SYSTEM_STATUS

class TestLoungeDisplayAPI(unittest.TestCase):
    
    def setUp(self):
        """测试前准备"""
        self.app = app
        self.client = self.app.test_client()
        self.app.testing = True
        
        # 初始化测试数据库
        with self.app.app_context():
            init_db()
    
    def test_get_flights(self):
        """测试获取航班列表"""
        response = self.client.get('/api/flights')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('flights', data)
        self.assertIn('count', data)
        self.assertIn('updated_at', data)
    
    def test_get_system_status(self):
        """测试获取系统状态"""
        response = self.client.get('/api/system/status')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('emergency_stop', data)
        self.assertIn('last_update', data)
        self.assertIn('connected_screens', data)
    
    def test_emergency_stop(self):
        """测试一键关停功能"""
        # 激活关停
        response = self.client.post('/api/display/control',
                                    data=json.dumps({'action': 'emergency_stop'}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'emergency_stop_activated')
        
        # 验证关停状态
        response = self.client.get('/api/system/status')
        data = json.loads(response.data)
        self.assertTrue(data['emergency_stop'])
        
        # 恢复系统
        response = self.client.post('/api/display/control',
                                    data=json.dumps({'action': 'resume'}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200)
        
        # 验证恢复状态
        response = self.client.get('/api/system/status')
        data = json.loads(response.data)
        self.assertFalse(data['emergency_stop'])
    
    def test_flight_data_structure(self):
        """测试航班数据结构"""
        response = self.client.get('/api/flights')
        data = json.loads(response.data)
        
        for flight in data['flights']:
            self.assertIn('flight_no', flight)
            self.assertIn('airline_code', flight)
            self.assertIn('destination', flight)
            self.assertIn('scheduled_time', flight)
            self.assertIn('status', flight)
    
    def test_airline_filter(self):
        """测试航司过滤"""
        response = self.client.get('/api/flights')
        data = json.loads(response.data)
        
        for flight in data['flights']:
            # 只返回CA和KY航班
            self.assertIn(flight['airline_code'], ['CA', 'KY'])

class TestDisplayFeatures(unittest.TestCase):
    """显示功能测试"""
    
    def test_delay_highlighting(self):
        """测试延误航班高亮"""
        # 延误航班应该在数据中有delay_minutes > 0
        pass  # 需要在有数据后验证
    
    def test_cancelled_flight_style(self):
        """测试取消航班样式"""
        pass  # 需要在有数据后验证
    
    def test_data_refresh(self):
        """测试数据刷新"""
        # 验证30秒内数据更新
        pass

if __name__ == '__main__':
    unittest.main(verbosity=2)
