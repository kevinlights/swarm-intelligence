# 通信网络

import asyncio
import logging
import json
import sys
import os
from typing import Dict, List, Optional, Set

import websockets
import pika

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from communication.message import Message
from config import COMMUNICATION_CONFIG

class CommunicationNetwork:
    """通信网络，负责智能体间的消息传递"""
    
    def __init__(self):
        """初始化通信网络"""
        self.logger = logging.getLogger('communication.network')
        self.logger.setLevel(logging.INFO)
        self.protocol = COMMUNICATION_CONFIG['protocol']
        self.host = COMMUNICATION_CONFIG['host']
        self.port = COMMUNICATION_CONFIG['port']
        self.connected_agents = set()  # 存储连接的智能体ID
        self.message_handlers = {}
        self.running = False
        self.server = None
        self.connections = {}  # agent_id -> connection
        self.exchange_name = COMMUNICATION_CONFIG['exchange_name']
        self.queue_name = COMMUNICATION_CONFIG['queue_name']
        self.routing_key = COMMUNICATION_CONFIG['routing_key']
        self.rabbitmq_channel = None
        self.rabbitmq_connection = None
    
    async def start(self):
        """启动通信网络"""
        if self.running:
            self.logger.warning("Communication network already running")
            return
        
        self.running = True
        
        if self.protocol == 'websocket':
            await self.start_websocket_server()
        elif self.protocol == 'rabbitmq':
            await self.start_rabbitmq_connection()
        else:
            self.logger.error(f"Unsupported protocol: {self.protocol}")
            self.running = False
    
    async def stop(self):
        """停止通信网络"""
        if not self.running:
            self.logger.warning("Communication network not running")
            return
        
        self.running = False
        
        if self.protocol == 'websocket' and self.server:
            self.server.close()
            await self.server.wait_closed()
        elif self.protocol == 'rabbitmq' and self.rabbitmq_connection:
            self.rabbitmq_channel.close()
            self.rabbitmq_connection.close()
        
        self.connected_agents.clear()
        self.connections.clear()
        self.logger.info("Communication network stopped")
    
    async def start_websocket_server(self):
        """启动WebSocket服务器"""
        try:
            self.server = await websockets.serve(
                self.handle_websocket_connection,
                self.host,
                self.port
            )
            self.logger.info(f"WebSocket server started on ws://{self.host}:{self.port}")
        except Exception as e:
            self.logger.error(f"Failed to start WebSocket server: {e}")
            self.running = False
    
    async def handle_websocket_connection(self, websocket, path):
        """处理WebSocket连接"""
        agent_id = None
        
        try:
            # 等待智能体标识
            message = await websocket.recv()
            data = json.loads(message)
            
            if data.get('type') == 'register' and 'agent_id' in data:
                agent_id = data['agent_id']
                self.connections[agent_id] = websocket
                self.connected_agents.add(agent_id)
                self.logger.info(f"Agent {agent_id} connected")
                
                # 发送确认消息
                await websocket.send(json.dumps({
                    'type': 'register_ack',
                    'status': 'ok'
                }))
            else:
                self.logger.error("Invalid registration message")
                return
            
            # 处理消息
            while self.running:
                message = await websocket.recv()
                data = json.loads(message)
                
                if 'message' in data:
                    message_obj = Message.from_dict(data['message'])
                    await self.handle_message(message_obj)
        except Exception as e:
            self.logger.error(f"Error in websocket connection: {e}")
        finally:
            if agent_id:
                if agent_id in self.connections:
                    del self.connections[agent_id]
                if agent_id in self.connected_agents:
                    self.connected_agents.remove(agent_id)
                self.logger.info(f"Agent {agent_id} disconnected")
    
    async def start_rabbitmq_connection(self):
        """启动RabbitMQ连接"""
        try:
            self.rabbitmq_connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=self.host)
            )
            self.rabbitmq_channel = self.rabbitmq_connection.channel()
            
            # 声明交换机
            self.rabbitmq_channel.exchange_declare(
                exchange=self.exchange_name,
                exchange_type='topic'
            )
            
            # 声明队列
            result = self.rabbitmq_channel.queue_declare(
                queue=self.queue_name,
                durable=True
            )
            
            # 绑定队列到交换机
            self.rabbitmq_channel.queue_bind(
                exchange=self.exchange_name,
                queue=self.queue_name,
                routing_key=self.routing_key
            )
            
            # 开始消费
            self.rabbitmq_channel.basic_consume(
                queue=self.queue_name,
                on_message_callback=self.handle_rabbitmq_message,
                auto_ack=True
            )
            
            self.logger.info(f"RabbitMQ connection established to {self.host}")
            
            # 启动消费线程
            import threading
            consumer_thread = threading.Thread(target=self.rabbitmq_channel.start_consuming)
            consumer_thread.daemon = True
            consumer_thread.start()
        except Exception as e:
            self.logger.error(f"Failed to connect to RabbitMQ: {e}")
            self.running = False
    
    def handle_rabbitmq_message(self, ch, method, properties, body):
        """处理RabbitMQ消息"""
        try:
            data = json.loads(body)
            if 'message' in data:
                message_obj = Message.from_dict(data['message'])
                asyncio.run_coroutine_threadsafe(
                    self.handle_message(message_obj),
                    asyncio.get_event_loop()
                )
        except Exception as e:
            self.logger.error(f"Error handling RabbitMQ message: {e}")
    
    async def handle_message(self, message: Message):
        """处理消息"""
        message.update_status('delivered')
        
        # 如果是广播消息，发送给所有智能体
        if message.is_broadcast():
            for agent_id in self.connected_agents:
                if agent_id != message.sender:
                    await self.send_to_agent(agent_id, message)
        else:
            # 发送给指定智能体
            await self.send_to_agent(message.recipient, message)
    
    async def send_to_agent(self, agent_id: str, message: Message):
        """发送消息给智能体"""
        if not self.running:
            self.logger.error("Communication network not running")
            return False
        
        try:
            if self.protocol == 'websocket':
                if agent_id in self.connections:
                    websocket = self.connections[agent_id]
                    await websocket.send(json.dumps({
                        'type': 'message',
                        'message': message.to_dict()
                    }))
                    message.update_status('sent')
                    return True
                else:
                    self.logger.warning(f"Agent {agent_id} not connected")
                    return False
            elif self.protocol == 'rabbitmq':
                if self.rabbitmq_channel:
                    self.rabbitmq_channel.basic_publish(
                        exchange=self.exchange_name,
                        routing_key=self.routing_key,
                        body=json.dumps({
                            'message': message.to_dict()
                        }),
                        properties=pika.BasicProperties(
                            delivery_mode=2,  # 持久化
                        )
                    )
                    message.update_status('sent')
                    return True
                else:
                    self.logger.error("RabbitMQ channel not initialized")
                    return False
            else:
                self.logger.error(f"Unsupported protocol: {self.protocol}")
                return False
        except Exception as e:
            self.logger.error(f"Failed to send message to agent {agent_id}: {e}")
            return False
    
    async def send_message(self, message: Message):
        """发送消息"""
        return await self.handle_message(message)
    
    def register_message_handler(self, message_type: str, handler):
        """注册消息处理器"""
        self.message_handlers[message_type] = handler
    
    def get_connected_agents(self) -> Set[str]:
        """获取连接的智能体"""
        return self.connected_agents.copy()
    
    def get_connection_count(self) -> int:
        """获取连接数量"""
        return len(self.connected_agents)
    
    def is_agent_connected(self, agent_id: str) -> bool:
        """检查智能体是否连接"""
        return agent_id in self.connected_agents

# 通信网络工厂类
class CommunicationNetworkFactory:
    """通信网络工厂，用于创建不同类型的通信网络"""
    
    @staticmethod
    def create_network(protocol: str = None) -> CommunicationNetwork:
        """创建通信网络"""
        network = CommunicationNetwork()
        
        if protocol:
            # 覆盖配置中的协议
            network.protocol = protocol
        
        return network
