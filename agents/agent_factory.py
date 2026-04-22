# 智能体工厂

import logging
import sys
import os
from typing import Dict, List, Optional, Type, Any

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.agent import Agent
from config import AGENT_CONFIG

class AgentFactory:
    """智能体工厂类，用于创建智能体实例"""
    
    def __init__(self):
        """初始化智能体工厂"""
        self.logger = logging.getLogger('agent.factory')
        self.logger.setLevel(logging.INFO)
        self.agent_classes = {}
    
    def register_agent_type(self, agent_type: str, agent_class: Type[Agent]):
        """注册智能体类型"""
        self.agent_classes[agent_type] = agent_class
        self.logger.info(f"Registered agent type: {agent_type}")
    
    def create_agent(self, agent_type: str = 'general', **kwargs) -> Optional[Agent]:
        """创建单个智能体"""
        try:
            if agent_type not in self.agent_classes:
                # 如果未注册该类型，使用默认智能体类
                from .agent import DefaultAgent
                agent_class = DefaultAgent
            else:
                agent_class = self.agent_classes[agent_type]
            
            agent = agent_class(**kwargs)
            self.logger.info(f"Created agent: {agent.name} ({agent_type})")
            return agent
        except Exception as e:
            self.logger.error(f"Failed to create agent: {e}")
            return None
    
    def create_agent_batch(self, count: int, agent_type: str = 'general', **kwargs) -> List[Agent]:
        """批量创建智能体"""
        agents = []
        
        # 检查数量限制
        if count > AGENT_CONFIG['max_count']:
            self.logger.warning(f"Agent count {count} exceeds max limit {AGENT_CONFIG['max_count']}, using max limit")
            count = AGENT_CONFIG['max_count']
        
        for i in range(count):
            agent_kwargs = kwargs.copy()
            if 'name' not in agent_kwargs:
                agent_kwargs['name'] = f"{agent_type}_agent_{i+1}"
            
            agent = self.create_agent(agent_type, **agent_kwargs)
            if agent:
                agents.append(agent)
        
        self.logger.info(f"Created {len(agents)} agents of type {agent_type}")
        return agents
    
    def create_specialized_agents(self, specialization_configs: List[Dict[str, Any]]) -> List[Agent]:
        """创建专业化智能体"""
        agents = []
        
        for config in specialization_configs:
            agent_type = config.get('type', 'general')
            specialty = config.get('specialty', 'general')
            expertise_level = config.get('expertise_level', 1.0)
            agent_kwargs = config.get('kwargs', {})
            count = config.get('count', 1)
            
            for i in range(count):
                specialized_kwargs = agent_kwargs.copy()
                specialized_kwargs['specialty'] = specialty
                specialized_kwargs['expertise_level'] = expertise_level
                if 'name' not in specialized_kwargs:
                    specialized_kwargs['name'] = f"{specialty}_agent_{i+1}"
                
                agent = self.create_agent(agent_type, **specialized_kwargs)
                if agent:
                    agents.append(agent)
        
        self.logger.info(f"Created {len(agents)} specialized agents")
        return agents
    
    def get_available_agent_types(self) -> List[str]:
        """获取可用的智能体类型"""
        return list(self.agent_classes.keys())
    
    def create_agent_group(self, group_name: str, agent_specs: List[Dict[str, Any]]) -> Dict[str, List[Agent]]:
        """创建智能体组"""
        agents = {}
        
        for spec in agent_specs:
            agent_type = spec.get('type', 'general')
            count = spec.get('count', 1)
            role = spec.get('role', agent_type)
            
            agent_list = []
            for i in range(count):
                agent = self.create_agent(
                    agent_type,
                    name=f"{group_name}_{role}_{i+1}",
                    role=role,
                    **spec.get('kwargs', {})
                )
                if agent:
                    agent_list.append(agent)
            
            if agent_list:
                agents[role] = agent_list
        
        self.logger.info(f"Created agent group {group_name} with roles: {list(agents.keys())}")
        return agents
