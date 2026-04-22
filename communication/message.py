# 消息定义

import time
import uuid
from typing import Dict, Any, Optional, List

class Message:
    """消息类，定义智能体间通信的消息格式"""
    
    def __init__(self, sender: str, recipient: str, content: Dict[str, Any], message_type: str = 'info'):
        """初始化消息"""
        self.message_id = str(uuid.uuid4())
        self.sender = sender
        self.recipient = recipient
        self.content = content
        self.message_type = message_type
        self.timestamp = time.time()
        self.status = 'created'  # created, sent, delivered, read, processed
        self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'message_id': self.message_id,
            'sender': self.sender,
            'recipient': self.recipient,
            'content': self.content,
            'message_type': self.message_type,
            'timestamp': self.timestamp,
            'status': self.status,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """从字典创建消息"""
        message = cls(
            sender=data['sender'],
            recipient=data['recipient'],
            content=data['content'],
            message_type=data.get('message_type', 'info')
        )
        
        if 'message_id' in data:
            message.message_id = data['message_id']
        
        if 'timestamp' in data:
            message.timestamp = data['timestamp']
        
        if 'status' in data:
            message.status = data['status']
        
        if 'metadata' in data:
            message.metadata = data['metadata']
        
        return message
    
    def update_status(self, status: str):
        """更新状态"""
        self.status = status
    
    def add_metadata(self, key: str, value: Any):
        """添加元数据"""
        self.metadata[key] = value
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """获取元数据"""
        return self.metadata.get(key, default)
    
    def is_broadcast(self) -> bool:
        """检查是否为广播消息"""
        return self.recipient == 'broadcast'
    
    def is_direct(self) -> bool:
        """检查是否为直接消息"""
        return not self.is_broadcast()
    
    def get_age(self) -> float:
        """获取消息年龄（秒）"""
        return time.time() - self.timestamp
    
    def __str__(self) -> str:
        """字符串表示"""
        return f"Message({self.message_id}) from {self.sender} to {self.recipient} [{self.message_type}]"
    
    def __repr__(self) -> str:
        """repr表示"""
        return self.__str__()

# 结构化消息类
class StructuredMessage(Message):
    """结构化消息类，支持复杂的推理和证据共享"""
    
    def __init__(self, sender: str, recipient: str, content: Dict[str, Any], message_type: str = 'structured'):
        """初始化结构化消息"""
        super().__init__(sender, recipient, content, message_type)
    
    def add_reasoning(self, reasoning_steps: List[Dict[str, Any]]):
        """添加推理步骤"""
        self.content['reasoning'] = reasoning_steps
    
    def add_evidence(self, evidence: List[Dict[str, Any]]):
        """添加证据"""
        self.content['evidence'] = evidence
    
    def add_context(self, context: Dict[str, Any]):
        """添加上下文信息"""
        self.content['context'] = context
    
    def add_feedback(self, feedback: Dict[str, Any]):
        """添加反馈信息"""
        self.content['feedback'] = feedback
    
    def get_reasoning(self) -> List[Dict[str, Any]]:
        """获取推理步骤"""
        return self.content.get('reasoning', [])
    
    def get_evidence(self) -> List[Dict[str, Any]]:
        """获取证据"""
        return self.content.get('evidence', [])
    
    def get_context(self) -> Dict[str, Any]:
        """获取上下文信息"""
        return self.content.get('context', {})
    
    def get_feedback(self) -> Dict[str, Any]:
        """获取反馈信息"""
        return self.content.get('feedback', {})
    
    def has_reasoning(self) -> bool:
        """检查是否包含推理步骤"""
        return 'reasoning' in self.content and len(self.content['reasoning']) > 0
    
    def has_evidence(self) -> bool:
        """检查是否包含证据"""
        return 'evidence' in self.content and len(self.content['evidence']) > 0

# 消息类型常量
MESSAGE_TYPES = {
    'INFO': 'info',
    'TASK': 'task',
    'RESPONSE': 'response',
    'VOTE': 'vote',
    'DECISION': 'decision',
    'ALERT': 'alert',
    'ERROR': 'error',
    'REQUEST': 'request',
    'NOTIFICATION': 'notification',
    'DATA': 'data',
    'STRUCTURED': 'structured',
    'REASONING': 'reasoning',
    'EVIDENCE': 'evidence',
    'FEEDBACK': 'feedback'
}

# 消息状态常量
MESSAGE_STATUS = {
    'CREATED': 'created',
    'SENT': 'sent',
    'DELIVERED': 'delivered',
    'READ': 'read',
    'PROCESSED': 'processed',
    'FAILED': 'failed'
}

# 消息工厂类
class MessageFactory:
    """消息工厂，用于创建不同类型的消息"""
    
    @staticmethod
    def create_info_message(sender: str, recipient: str, content: Dict[str, Any]) -> Message:
        """创建信息消息"""
        return Message(sender, recipient, content, MESSAGE_TYPES['INFO'])
    
    @staticmethod
    def create_task_message(sender: str, recipient: str, task: Dict[str, Any]) -> Message:
        """创建任务消息"""
        content = {
            'type': 'task',
            'task': task
        }
        return Message(sender, recipient, content, MESSAGE_TYPES['TASK'])
    
    @staticmethod
    def create_response_message(sender: str, recipient: str, original_message_id: str, response: Dict[str, Any]) -> Message:
        """创建响应消息"""
        content = {
            'type': 'response',
            'original_message_id': original_message_id,
            'response': response
        }
        message = Message(sender, recipient, content, MESSAGE_TYPES['RESPONSE'])
        message.add_metadata('original_message_id', original_message_id)
        return message
    
    @staticmethod
    def create_vote_message(sender: str, recipient: str, vote_topic: str, vote: Any) -> Message:
        """创建投票消息"""
        content = {
            'type': 'vote',
            'topic': vote_topic,
            'vote': vote
        }
        message = Message(sender, recipient, content, MESSAGE_TYPES['VOTE'])
        message.add_metadata('vote_topic', vote_topic)
        return message
    
    @staticmethod
    def create_decision_message(sender: str, recipient: str, decision: Dict[str, Any]) -> Message:
        """创建决策消息"""
        content = {
            'type': 'decision',
            'decision': decision
        }
        return Message(sender, recipient, content, MESSAGE_TYPES['DECISION'])
    
    @staticmethod
    def create_alert_message(sender: str, recipient: str, alert: Dict[str, Any]) -> Message:
        """创建警报消息"""
        content = {
            'type': 'alert',
            'alert': alert
        }
        return Message(sender, recipient, content, MESSAGE_TYPES['ALERT'])
    
    @staticmethod
    def create_error_message(sender: str, recipient: str, error: Dict[str, Any]) -> Message:
        """创建错误消息"""
        content = {
            'type': 'error',
            'error': error
        }
        return Message(sender, recipient, content, MESSAGE_TYPES['ERROR'])
    
    @staticmethod
    def create_request_message(sender: str, recipient: str, request: Dict[str, Any]) -> Message:
        """创建请求消息"""
        content = {
            'type': 'request',
            'request': request
        }
        return Message(sender, recipient, content, MESSAGE_TYPES['REQUEST'])
    
    @staticmethod
    def create_notification_message(sender: str, recipient: str, notification: Dict[str, Any]) -> Message:
        """创建通知消息"""
        content = {
            'type': 'notification',
            'notification': notification
        }
        return Message(sender, recipient, content, MESSAGE_TYPES['NOTIFICATION'])
    
    @staticmethod
    def create_data_message(sender: str, recipient: str, data: Dict[str, Any]) -> Message:
        """创建数据消息"""
        content = {
            'type': 'data',
            'data': data
        }
        return Message(sender, recipient, content, MESSAGE_TYPES['DATA'])
    
    @staticmethod
    def create_structured_message(sender: str, recipient: str, content: Dict[str, Any]) -> StructuredMessage:
        """创建结构化消息"""
        return StructuredMessage(sender, recipient, content, MESSAGE_TYPES['STRUCTURED'])
    
    @staticmethod
    def create_reasoning_message(sender: str, recipient: str, topic: str, reasoning_steps: List[Dict[str, Any]], evidence: List[Dict[str, Any]] = None) -> StructuredMessage:
        """创建推理消息"""
        content = {
            'type': 'reasoning',
            'topic': topic,
            'reasoning': reasoning_steps
        }
        if evidence:
            content['evidence'] = evidence
        message = StructuredMessage(sender, recipient, content, MESSAGE_TYPES['REASONING'])
        message.add_metadata('reasoning_topic', topic)
        return message
    
    @staticmethod
    def create_evidence_message(sender: str, recipient: str, topic: str, evidence: List[Dict[str, Any]]) -> StructuredMessage:
        """创建证据消息"""
        content = {
            'type': 'evidence',
            'topic': topic,
            'evidence': evidence
        }
        message = StructuredMessage(sender, recipient, content, MESSAGE_TYPES['EVIDENCE'])
        message.add_metadata('evidence_topic', topic)
        return message
    
    @staticmethod
    def create_feedback_message(sender: str, recipient: str, target_message_id: str, feedback: Dict[str, Any]) -> StructuredMessage:
        """创建反馈消息"""
        content = {
            'type': 'feedback',
            'target_message_id': target_message_id,
            'feedback': feedback
        }
        message = StructuredMessage(sender, recipient, content, MESSAGE_TYPES['FEEDBACK'])
        message.add_metadata('target_message_id', target_message_id)
        return message
