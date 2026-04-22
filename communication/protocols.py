# 通信协议

import logging
from typing import Dict, Any, Optional, List

from .message import Message

class CommunicationProtocol:
    """通信协议基类"""
    
    def __init__(self):
        """初始化通信协议"""
        self.logger = logging.getLogger('communication.protocol')
        self.logger.setLevel(logging.INFO)
    
    def validate_message(self, message: Message) -> bool:
        """验证消息"""
        if not message.sender or not message.recipient:
            self.logger.error("Message must have sender and recipient")
            return False
        
        if not message.content:
            self.logger.error("Message must have content")
            return False
        
        return True
    
    def format_message(self, message: Message) -> Dict[str, Any]:
        """格式化消息"""
        return message.to_dict()
    
    def parse_message(self, data: Dict[str, Any]) -> Optional[Message]:
        """解析消息"""
        try:
            return Message.from_dict(data)
        except Exception as e:
            self.logger.error(f"Failed to parse message: {e}")
            return None
    
    def should_accept_message(self, message: Message, agent_id: str) -> bool:
        """检查是否应该接受消息"""
        # 广播消息
        if message.is_broadcast():
            return True
        
        # 直接消息
        return message.recipient == agent_id
    
    def get_message_priority(self, message: Message) -> int:
        """获取消息优先级"""
        priority_map = {
            'error': 0,
            'alert': 1,
            'task': 2,
            'request': 3,
            'response': 4,
            'vote': 5,
            'decision': 6,
            'data': 7,
            'info': 8,
            'notification': 9
        }
        
        return priority_map.get(message.message_type, 8)

class SwarmCommunicationProtocol(CommunicationProtocol):
    """群体智能通信协议"""
    
    def __init__(self):
        """初始化群体智能通信协议"""
        super().__init__()
        self.max_message_size = 1024 * 1024  # 1MB
        self.message_rate_limit = 100  # 每秒最大消息数
        self.agent_message_history = {}
    
    def validate_message(self, message: Message) -> bool:
        """验证消息"""
        # 基础验证
        if not super().validate_message(message):
            return False
        
        # 验证消息大小
        import json
        message_size = len(json.dumps(message.to_dict()))
        if message_size > self.max_message_size:
            self.logger.error(f"Message too large: {message_size} bytes")
            return False
        
        # 验证消息频率
        if message.sender in self.agent_message_history:
            import time
            current_time = time.time()
            recent_messages = [t for t in self.agent_message_history[message.sender] if current_time - t < 1]
            
            if len(recent_messages) >= self.message_rate_limit:
                self.logger.error(f"Message rate limit exceeded for agent {message.sender}")
                return False
            
            recent_messages.append(current_time)
            self.agent_message_history[message.sender] = recent_messages
        else:
            import time
            self.agent_message_history[message.sender] = [time.time()]
        
        return True
    
    def format_message(self, message: Message) -> Dict[str, Any]:
        """格式化消息"""
        formatted = super().format_message(message)
        
        # 添加协议版本
        formatted['protocol_version'] = '1.0'
        
        # 添加消息签名（可选）
        # formatted['signature'] = self._sign_message(message)
        
        return formatted
    
    def parse_message(self, data: Dict[str, Any]) -> Optional[Message]:
        """解析消息"""
        # 检查协议版本
        if 'protocol_version' in data and data['protocol_version'] != '1.0':
            self.logger.warning(f"Unsupported protocol version: {data['protocol_version']}")
        
        return super().parse_message(data)
    
    def should_accept_message(self, message: Message, agent_id: str) -> bool:
        """检查是否应该接受消息"""
        # 基础检查
        if not super().should_accept_message(message, agent_id):
            return False
        
        # 检查消息年龄
        import time
        if message.get_age() > 3600:  # 1小时
            self.logger.warning(f"Message too old: {message.get_age()} seconds")
            return False
        
        return True
    
    def get_message_priority(self, message: Message) -> int:
        """获取消息优先级"""
        priority = super().get_message_priority(message)
        
        # 根据消息内容调整优先级
        content_type = message.content.get('type', '')
        if content_type == 'emergency':
            priority = 0
        elif content_type == 'critical':
            priority = 1
        
        return priority
    
    def _sign_message(self, message: Message) -> str:
        """签名消息（示例实现）"""
        # 实际实现中应该使用加密签名
        import hashlib
        import json
        
        message_data = message.to_dict()
        message_str = json.dumps(message_data, sort_keys=True)
        signature = hashlib.sha256(message_str.encode()).hexdigest()
        
        return signature

class TaskCoordinationProtocol(CommunicationProtocol):
    """任务协调协议"""
    
    def validate_message(self, message: Message) -> bool:
        """验证消息"""
        if not super().validate_message(message):
            return False
        
        # 验证任务消息
        if message.message_type == 'task':
            task = message.content.get('task', {})
            if not task.get('id') or not task.get('name'):
                self.logger.error("Task message must have id and name")
                return False
        
        return True
    
    def format_message(self, message: Message) -> Dict[str, Any]:
        """格式化消息"""
        formatted = super().format_message(message)
        
        # 添加任务相关元数据
        if message.message_type == 'task':
            task = message.content.get('task', {})
            formatted['metadata']['task_id'] = task.get('id')
            formatted['metadata']['task_priority'] = task.get('priority', 'medium')
        
        return formatted

class DecisionMakingProtocol(CommunicationProtocol):
    """决策制定协议"""
    
    def validate_message(self, message: Message) -> bool:
        """验证消息"""
        if not super().validate_message(message):
            return False
        
        # 验证投票消息
        if message.message_type == 'vote':
            vote_topic = message.content.get('topic')
            if not vote_topic:
                self.logger.error("Vote message must have topic")
                return False
        
        # 验证决策消息
        if message.message_type == 'decision':
            decision = message.content.get('decision', {})
            if not decision.get('topic') or not decision.get('result'):
                self.logger.error("Decision message must have topic and result")
                return False
        
        return True

# 协议工厂类
class ProtocolFactory:
    """协议工厂，用于创建不同类型的通信协议"""
    
    @staticmethod
    def create_protocol(protocol_type: str = 'swarm') -> CommunicationProtocol:
        """创建通信协议"""
        if protocol_type == 'swarm':
            return SwarmCommunicationProtocol()
        elif protocol_type == 'task':
            return TaskCoordinationProtocol()
        elif protocol_type == 'decision':
            return DecisionMakingProtocol()
        else:
            return CommunicationProtocol()
