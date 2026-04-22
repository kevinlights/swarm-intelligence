# 智能体基类

import uuid
import time
import logging
import sys
import os
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from communication.message import Message
from communication.network import CommunicationNetwork
from utils.lm_studio import LMStudioClient
from utils.nanobot import NanobotClient
from config import AGENT_CONFIG, LM_STUDIO_CONFIG, NANOBOT_CONFIG

class Agent(ABC):
    """智能体基类"""
    
    def __init__(self, agent_id: Optional[str] = None, **kwargs):
        """初始化智能体"""
        self.agent_id = agent_id or str(uuid.uuid4())
        self.name = kwargs.get('name', f'Agent_{self.agent_id[:8]}')
        self.role = kwargs.get('role', 'general')
        self.specialty = kwargs.get('specialty', 'general')  # 添加专业领域
        self.expertise_level = kwargs.get('expertise_level', 1.0)  # 专业程度（0-1）
        self.memory = []
        self.memory_size = kwargs.get('memory_size', AGENT_CONFIG['memory_size'])
        self.communication_network = None
        self.lm_studio_client = None
        self.nanobot_client = None
        self.state = 'idle'  # idle, thinking, communicating, executing
        self.created_at = time.time()
        self.last_activity = time.time()
        self.skills = kwargs.get('skills', [])
        self.capabilities = kwargs.get('capabilities', {
            'reasoning': True,
            'communication': True,
            'learning': True,
            'decision_making': True
        })
        
        # 初始化日志
        self.logger = logging.getLogger(f'agent.{self.name}')
        self.logger.setLevel(logging.INFO)
        
    def initialize(self, communication_network: CommunicationNetwork):
        """初始化智能体"""
        self.communication_network = communication_network
        
        # 初始化LM Studio客户端（即使没有API密钥也初始化，因为本地运行时可能不需要）
        self.lm_studio_client = LMStudioClient(
            host=LM_STUDIO_CONFIG['host'],
            port=LM_STUDIO_CONFIG['port'],
            api_key=LM_STUDIO_CONFIG['api_key']
        )
        
        # 初始化Nanobot客户端
        if NANOBOT_CONFIG['enabled']:
            self.nanobot_client = NanobotClient(
                api_url=NANOBOT_CONFIG['api_url'],
                api_key=NANOBOT_CONFIG['api_key']
            )
        
        self.logger.info(f"Agent {self.name} initialized")
    
    def add_memory(self, content: Dict[str, Any]):
        """添加记忆"""
        self.memory.append({
            'timestamp': time.time(),
            'content': content
        })
        
        # 限制记忆大小
        if len(self.memory) > self.memory_size:
            self.memory = self.memory[-self.memory_size:]
    
    async def send_message(self, recipient: str, content: Dict[str, Any], message_type: str = 'info'):
        """发送消息"""
        if not self.communication_network:
            self.logger.error("Communication network not initialized")
            return False
        
        message = Message(
            sender=self.agent_id,
            recipient=recipient,
            content=content,
            message_type=message_type
        )
        
        try:
            await self.communication_network.send_message(message)
            self.last_activity = time.time()
            self.state = 'communicating'
            return True
        except Exception as e:
            self.logger.error(f"Failed to send message: {e}")
            return False
    
    async def receive_message(self, message: Message):
        """接收消息"""
        self.logger.info(f"Received message from {message.sender}: {message.content}")
        self.add_memory({
            'type': 'message_received',
            'sender': message.sender,
            'content': message.content
        })
        
        # 处理消息
        await self.process_message(message)
        
        self.last_activity = time.time()
    
    @abstractmethod
    async def process_message(self, message: Message):
        """处理消息（子类实现）"""
        pass
    
    async def think(self, prompt: str, **kwargs):
        """思考（使用思维链推理）"""
        self.state = 'thinking'
        self.last_activity = time.time()
        
        # 构建思维链提示
        cot_prompt = f"""
        请按照以下步骤分析并回答问题：
        1. 理解问题：明确问题的核心需求和约束条件
        2. 分解问题：将复杂问题拆分为多个子问题
        3. 分析子问题：逐一分析每个子问题，提供详细推理
        4. 综合结论：基于子问题的分析，得出最终结论
        5. 验证结论：检查结论是否符合问题要求，是否存在逻辑漏洞
        
        问题：{prompt}
        """
        
        # 记录思考过程
        thought_record = {
            'timestamp': time.time(),
            'prompt': cot_prompt,
            'response': None,
            'status': 'started'
        }
        
        try:
            if self.lm_studio_client:
                response = await self.lm_studio_client.generate(
                    prompt=cot_prompt,
                    model=LM_STUDIO_CONFIG['model_name'],
                    max_tokens=2000,  # 增加 tokens 以容纳更长的推理
                    **kwargs
                )
                thought_record['response'] = response
                thought_record['status'] = 'completed'
                return response
            else:
                # 简单的模拟思考
                time.sleep(AGENT_CONFIG['thinking_time'] * 3)  # 增加思考时间
                response = f"Thought about: {prompt} (with chain-of-thought)"
                thought_record['response'] = response
                thought_record['status'] = 'completed'
                return response
        except Exception as e:
            error_msg = f"Error thinking: {e}"
            thought_record['response'] = error_msg
            thought_record['status'] = 'failed'
            self.logger.error(f"Thinking failed: {e}")
            return error_msg
        finally:
            self.state = 'idle'
            # 存储思考记录（如果智能体管理器存在）
            if hasattr(self, 'agent_manager') and self.agent_manager:
                if not hasattr(self.agent_manager, 'thought_records'):
                    self.agent_manager.thought_records = {}
                if self.agent_id not in self.agent_manager.thought_records:
                    self.agent_manager.thought_records[self.agent_id] = []
                self.agent_manager.thought_records[self.agent_id].append(thought_record)
    
    async def execute_action(self, action: str, **kwargs):
        """执行动作"""
        self.state = 'executing'
        self.last_activity = time.time()
        
        try:
            if self.nanobot_client and NANOBOT_CONFIG['enabled']:
                result = await self.nanobot_client.execute(action, **kwargs)
                return result
            else:
                # 模拟执行
                self.logger.info(f"Executing action: {action} with kwargs: {kwargs}")
                time.sleep(1)
                return f"Executed: {action}"
        except Exception as e:
            self.logger.error(f"Execution failed: {e}")
            return f"Error executing: {e}"
        finally:
            self.state = 'idle'
    
    def get_state(self) -> Dict[str, Any]:
        """获取智能体状态"""
        return {
            'agent_id': self.agent_id,
            'name': self.name,
            'role': self.role,
            'specialty': self.specialty,
            'expertise_level': self.expertise_level,
            'state': self.state,
            'created_at': self.created_at,
            'last_activity': self.last_activity,
            'memory_count': len(self.memory),
            'skills': self.skills,
            'capabilities': self.capabilities
        }
    
    def is_active(self) -> bool:
        """检查智能体是否活跃"""
        return time.time() - self.last_activity < 300  # 5分钟无活动视为不活跃
    
    async def shutdown(self):
        """关闭智能体"""
        self.logger.info(f"Agent {self.name} shutting down")
        self.state = 'shutdown'
        
        # 清理资源
        if self.lm_studio_client:
            await self.lm_studio_client.close()
        
        if self.nanobot_client:
            await self.nanobot_client.close()
    
    @abstractmethod
    async def run(self):
        """智能体主循环（子类实现）"""
        pass


class DefaultAgent(Agent):
    """默认智能体实现"""
    
    async def process_message(self, message: Message):
        """处理消息"""
        self.logger.info(f"Processing message from {message.sender}: {message.content}")
        # 简单的消息处理逻辑
        if message.message_type == 'task':
            task = message.content.get('task', {})
            task_name = task.get('name')
            self.logger.info(f"Received task: {task_name}")
            
            # 处理任务
            await self._process_task(task)
        elif message.message_type == 'info':
            self.logger.info(f"Received info: {message.content}")
    
    async def _process_task(self, task: Dict[str, Any]):
        """处理任务"""
        task_name = task.get('name')
        self.logger.info(f"Starting to process task: {task_name}")
        
        # 1. 分析任务
        analysis_prompt = f"任务: {task_name}\n描述: {task.get('description', '无')}\n请分析这个任务并提供执行方案。"
        analysis_result = await self.think(analysis_prompt)
        self.logger.info(f"Task analysis result: {analysis_result}")
        
        # 2. 执行任务（根据任务类型）
        if task_name == 'explore_environment':
            await self._explore_environment(task)
        elif task_name == 'collect_data':
            await self._collect_data(task)
        elif task_name == 'analyze_data':
            await self._analyze_data(task)
        elif task_name == 'coordinate_agents':
            await self._coordinate_agents(task)
        elif task_name == 'address_urgent_issue':
            await self._address_urgent_issue(task)
        elif task_name == 'map_environment':
            await self._map_environment(task)
        elif task_name == 'share_information':
            await self._share_information(task)
        else:
            await self._default_task(task)
        
        self.logger.info(f"Completed processing task: {task_name}")
    
    async def _explore_environment(self, task: Dict[str, Any]):
        """探索环境"""
        self.state = 'executing'
        await asyncio.sleep(3)
        self.state = 'idle'
    
    async def _collect_data(self, task: Dict[str, Any]):
        """收集数据"""
        self.state = 'executing'
        await asyncio.sleep(2)
        self.state = 'idle'
    
    async def _analyze_data(self, task: Dict[str, Any]):
        """分析数据"""
        self.state = 'thinking'
        await asyncio.sleep(4)
        self.state = 'idle'
    
    async def _coordinate_agents(self, task: Dict[str, Any]):
        """协调智能体"""
        self.state = 'communicating'
        await asyncio.sleep(2)
        self.state = 'idle'
    
    async def _address_urgent_issue(self, task: Dict[str, Any]):
        """处理紧急问题"""
        self.state = 'executing'
        await asyncio.sleep(3)
        self.state = 'idle'
    
    async def _map_environment(self, task: Dict[str, Any]):
        """绘制环境地图"""
        self.state = 'executing'
        await asyncio.sleep(5)
        self.state = 'idle'
    
    async def _share_information(self, task: Dict[str, Any]):
        """共享信息"""
        self.state = 'communicating'
        await asyncio.sleep(2)
        self.state = 'idle'
    
    async def _default_task(self, task: Dict[str, Any]):
        """默认任务处理"""
        self.state = 'executing'
        await asyncio.sleep(1)
        self.state = 'idle'
    
    async def run(self):
        """智能体主循环"""
        self.logger.info(f"Agent {self.name} started running")
        
        while True:
            try:
                # 模拟智能体行为
                await asyncio.sleep(5)
                self.last_activity = time.time()
                
                # 随机改变状态
                import random
                states = ['idle', 'thinking', 'communicating', 'executing']
                self.state = random.choice(states)
                
            except asyncio.CancelledError:
                self.logger.info(f"Agent {self.name} task cancelled")
                break
            except Exception as e:
                self.logger.error(f"Error in agent run loop: {e}")
                await asyncio.sleep(1)
