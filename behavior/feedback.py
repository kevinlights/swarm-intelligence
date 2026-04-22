# 反馈处理

import logging
import time
import sys
import os
from typing import Dict, List, Optional, Any

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import BEHAVIOR_CONFIG

class FeedbackHandler:
    """反馈处理器基类"""
    
    def __init__(self):
        """初始化反馈处理器"""
        self.logger = logging.getLogger('behavior.feedback')
        self.logger.setLevel(logging.INFO)
        self.feedback_interval = BEHAVIOR_CONFIG['feedback_interval']
        self.feedback_history = []
    
    def process_feedback(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理反馈"""
        raise NotImplementedError
    
    def add_feedback(self, feedback: Dict[str, Any]):
        """添加反馈"""
        # 添加时间戳
        feedback['timestamp'] = feedback.get('timestamp', time.time())
        
        self.feedback_history.append(feedback)
        self.logger.info(f"Added feedback: {feedback.get('type', 'unknown')}")
    
    def get_feedback_history(self) -> List[Dict[str, Any]]:
        """获取反馈历史"""
        return self.feedback_history.copy()
    
    def get_recent_feedback(self, hours: int = 1) -> List[Dict[str, Any]]:
        """获取最近的反馈"""
        cutoff_time = time.time() - (hours * 3600)
        return [feedback for feedback in self.feedback_history if feedback.get('timestamp') > cutoff_time]
    
    def reset(self):
        """重置反馈"""
        self.feedback_history.clear()

class SimpleFeedbackHandler(FeedbackHandler):
    """简单反馈处理器"""
    
    def process_feedback(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理反馈"""
        feedback_type = feedback.get('type', 'unknown')
        
        self.logger.info(f"Processing feedback: {feedback_type}")
        
        # 根据反馈类型处理
        if feedback_type == 'task_completed':
            return self._process_task_completed(feedback)
        elif feedback_type == 'task_failed':
            return self._process_task_failed(feedback)
        elif feedback_type == 'environment_change':
            return self._process_environment_change(feedback)
        elif feedback_type == 'agent_status':
            return self._process_agent_status(feedback)
        else:
            return self._process_default_feedback(feedback)
    
    def _process_task_completed(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理任务完成反馈"""
        task_id = feedback.get('task_id')
        task_name = feedback.get('task_name')
        
        self.logger.info(f"Task completed: {task_name} (ID: {task_id})")
        
        return {
            'status': 'processed',
            'message': f'Task {task_name} completed successfully',
            'action': 'update_task_status',
            'task_id': task_id,
            'new_status': 'completed'
        }
    
    def _process_task_failed(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理任务失败反馈"""
        task_id = feedback.get('task_id')
        task_name = feedback.get('task_name')
        error = feedback.get('error', 'Unknown error')
        
        self.logger.error(f"Task failed: {task_name} (ID: {task_id}). Error: {error}")
        
        return {
            'status': 'processed',
            'message': f'Task {task_name} failed: {error}',
            'action': 'update_task_status',
            'task_id': task_id,
            'new_status': 'failed',
            'error': error
        }
    
    def _process_environment_change(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理环境变化反馈"""
        change_type = feedback.get('change_type')
        details = feedback.get('details', {})
        
        self.logger.info(f"Environment changed: {change_type}. Details: {details}")
        
        return {
            'status': 'processed',
            'message': f'Environment changed: {change_type}',
            'action': 'update_environment_state',
            'change_type': change_type,
            'details': details
        }
    
    def _process_agent_status(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理智能体状态反馈"""
        agent_id = feedback.get('agent_id')
        status = feedback.get('status')
        details = feedback.get('details', {})
        
        self.logger.info(f"Agent status updated: {agent_id} is now {status}")
        
        return {
            'status': 'processed',
            'message': f'Agent {agent_id} status updated to {status}',
            'action': 'update_agent_status',
            'agent_id': agent_id,
            'new_status': status,
            'details': details
        }
    
    def _process_default_feedback(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理默认反馈"""
        feedback_type = feedback.get('type', 'unknown')
        
        self.logger.info(f"Processing default feedback: {feedback_type}")
        
        return {
            'status': 'processed',
            'message': f'Feedback processed: {feedback_type}',
            'action': 'none'
        }

class AdaptiveFeedbackHandler(FeedbackHandler):
    """自适应反馈处理器"""
    
    def __init__(self):
        """初始化自适应反馈处理器"""
        super().__init__()
        self.feedback_patterns = {}
    
    def process_feedback(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理反馈"""
        # 处理反馈
        result = super().process_feedback(feedback)
        
        # 分析反馈模式
        self._analyze_feedback_patterns(feedback)
        
        return result
    
    def _analyze_feedback_patterns(self, feedback: Dict[str, Any]):
        """分析反馈模式"""
        feedback_type = feedback.get('type', 'unknown')
        
        # 统计反馈类型
        if feedback_type not in self.feedback_patterns:
            self.feedback_patterns[feedback_type] = {
                'count': 0,
                'last_seen': time.time(),
                'details': {}
            }
        
        self.feedback_patterns[feedback_type]['count'] += 1
        self.feedback_patterns[feedback_type]['last_seen'] = time.time()
        
        # 分析反馈详情
        if 'details' in feedback:
            details = feedback['details']
            for key, value in details.items():
                if key not in self.feedback_patterns[feedback_type]['details']:
                    self.feedback_patterns[feedback_type]['details'][key] = {}
                
                if value not in self.feedback_patterns[feedback_type]['details'][key]:
                    self.feedback_patterns[feedback_type]['details'][key][value] = 0
                
                self.feedback_patterns[feedback_type]['details'][key][value] += 1
        
        # 打印反馈模式分析
        if self.feedback_patterns[feedback_type]['count'] % 5 == 0:  # 每5次打印一次
            self.logger.info(f"Feedback pattern analysis for {feedback_type}: {self.feedback_patterns[feedback_type]}")
    
    def get_feedback_patterns(self) -> Dict[str, Any]:
        """获取反馈模式"""
        return self.feedback_patterns.copy()
    
    def detect_anomalies(self) -> List[Dict[str, Any]]:
        """检测异常反馈"""
        anomalies = []
        
        # 分析反馈模式
        for feedback_type, pattern in self.feedback_patterns.items():
            # 检查反馈频率
            if pattern['count'] > 10 and pattern['last_seen'] - (pattern['count'] * 60) < time.time() - 3600:
                # 反馈频率异常
                anomalies.append({
                    'type': 'feedback_frequency_anomaly',
                    'feedback_type': feedback_type,
                    'count': pattern['count'],
                    'last_seen': pattern['last_seen'],
                    'message': f'High frequency of {feedback_type} feedback'
                })
        
        return anomalies

class LearningFeedbackHandler(FeedbackHandler):
    """学习型反馈处理器"""
    
    def __init__(self):
        """初始化学习型反馈处理器"""
        super().__init__()
        self.learning_history = []
        self.improvements = []
    
    def process_feedback(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """处理反馈"""
        # 处理反馈
        result = super().process_feedback(feedback)
        
        # 学习反馈
        self._learn_from_feedback(feedback, result)
        
        return result
    
    def _learn_from_feedback(self, feedback: Dict[str, Any], result: Dict[str, Any]):
        """从反馈中学习"""
        # 记录学习历史
        self.learning_history.append({
            'feedback': feedback,
            'result': result,
            'timestamp': time.time()
        })
        
        # 分析反馈和结果，寻找改进机会
        improvement = self._identify_improvement(feedback, result)
        if improvement:
            self.improvements.append(improvement)
            self.logger.info(f"Identified improvement: {improvement.get('description')}")
    
    def _identify_improvement(self, feedback: Dict[str, Any], result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """识别改进机会"""
        feedback_type = feedback.get('type')
        
        # 基于反馈类型识别改进机会
        if feedback_type == 'task_failed':
            error = feedback.get('error', '')
            task_name = feedback.get('task_name', '')
            
            # 识别常见错误模式
            if 'timeout' in error.lower():
                return {
                    'type': 'task_timeout_improvement',
                    'description': f'Improve timeout handling for task {task_name}',
                    'suggestion': 'Increase task timeout or optimize task execution',
                    'priority': 'medium',
                    'timestamp': time.time()
                }
            elif 'resource' in error.lower():
                return {
                    'type': 'resource_improvement',
                    'description': f'Improve resource management for task {task_name}',
                    'suggestion': 'Optimize resource usage or increase resource allocation',
                    'priority': 'high',
                    'timestamp': time.time()
                }
        
        elif feedback_type == 'environment_change':
            change_type = feedback.get('change_type', '')
            
            if change_type == 'resource_depleted':
                return {
                    'type': 'resource_management_improvement',
                    'description': 'Improve resource monitoring and management',
                    'suggestion': 'Implement proactive resource monitoring',
                    'priority': 'high',
                    'timestamp': time.time()
                }
        
        return None
    
    def get_improvements(self) -> List[Dict[str, Any]]:
        """获取改进建议"""
        return self.improvements.copy()
    
    def get_prioritized_improvements(self) -> List[Dict[str, Any]]:
        """获取按优先级排序的改进建议"""
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        
        return sorted(
            self.improvements,
            key=lambda x: priority_order.get(x.get('priority', 'low'), 2)
        )

# 反馈处理器工厂类
class FeedbackHandlerFactory:
    """反馈处理器工厂，用于创建不同类型的反馈处理器"""
    
    @staticmethod
    def create_handler(handler_type: str = 'simple') -> FeedbackHandler:
        """创建反馈处理器"""
        if handler_type == 'simple':
            return SimpleFeedbackHandler()
        elif handler_type == 'adaptive':
            return AdaptiveFeedbackHandler()
        elif handler_type == 'learning':
            return LearningFeedbackHandler()
        else:
            return SimpleFeedbackHandler()
