#!/usr/bin/env python3
# 测试智能体工厂功能

import asyncio
import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.agent_factory import AgentFactory
from agents.agent import DefaultAgent
from config import AGENT_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestAgentFactory:
    """测试智能体工厂功能"""
    
    def __init__(self):
        """初始化测试"""
        self.factory = AgentFactory()
    
    async def test_create_agent(self):
        """测试创建单个智能体"""
        logger.info("测试创建单个智能体...")
        
        try:
            # 创建默认智能体
            agent = self.factory.create_agent(
                name="TestAgent",
                specialty="general",
                expertise_level=1.0
            )
            
            logger.info(f"创建智能体成功: {agent.name}")
            assert agent is not None
            assert agent.name == "TestAgent"
            assert agent.specialty == "general"
            assert agent.expertise_level == 1.0
            
            return True
        except Exception as e:
            logger.error(f"测试创建智能体失败: {e}")
            return False
    
    async def test_create_agent_batch(self):
        """测试批量创建智能体"""
        logger.info("测试批量创建智能体...")
        
        try:
            # 批量创建智能体
            agents = self.factory.create_agent_batch(
                count=3,
                agent_type='general',
                specialty="general",
                expertise_level=1.0
            )
            
            logger.info(f"批量创建智能体成功: {len(agents)} 个")
            assert len(agents) == 3
            for i, agent in enumerate(agents):
                assert agent is not None
                assert agent.name == f"general_agent_{i+1}"
            
            return True
        except Exception as e:
            logger.error(f"测试批量创建智能体失败: {e}")
            return False
    
    async def test_create_specialized_agents(self):
        """测试创建专业化智能体"""
        logger.info("测试创建专业化智能体...")
        
        try:
            # 定义专业化配置
            specialization_configs = [
                {
                    'type': 'general',
                    'specialty': 'math',
                    'expertise_level': 2.0,
                    'count': 2,
                    'kwargs': {'role': 'mathematician'}
                },
                {
                    'type': 'general',
                    'specialty': 'programming',
                    'expertise_level': 1.5,
                    'count': 1,
                    'kwargs': {'role': 'programmer'}
                }
            ]
            
            # 创建专业化智能体
            agents = self.factory.create_specialized_agents(specialization_configs)
            
            logger.info(f"创建专业化智能体成功: {len(agents)} 个")
            assert len(agents) == 3
            
            # 检查专业化智能体属性
            math_agents = [a for a in agents if a.specialty == 'math']
            assert len(math_agents) == 2
            for agent in math_agents:
                assert agent.expertise_level == 2.0
                assert agent.role == 'mathematician'
            
            programming_agents = [a for a in agents if a.specialty == 'programming']
            assert len(programming_agents) == 1
            for agent in programming_agents:
                assert agent.expertise_level == 1.5
                assert agent.role == 'programmer'
            
            return True
        except Exception as e:
            logger.error(f"测试创建专业化智能体失败: {e}")
            return False
    
    async def test_create_agent_group(self):
        """测试创建智能体组"""
        logger.info("测试创建智能体组...")
        
        try:
            # 定义智能体组配置
            agent_specs = [
                {
                    'type': 'general',
                    'count': 2,
                    'role': 'analyst',
                    'kwargs': {'specialty': 'analysis'}
                },
                {
                    'type': 'general',
                    'count': 1,
                    'role': 'executor',
                    'kwargs': {'specialty': 'execution'}
                }
            ]
            
            # 创建智能体组
            agent_group = self.factory.create_agent_group(
                group_name="test_group",
                agent_specs=agent_specs
            )
            
            logger.info(f"创建智能体组成功: {list(agent_group.keys())} 个角色")
            assert 'analyst' in agent_group
            assert 'executor' in agent_group
            assert len(agent_group['analyst']) == 2
            assert len(agent_group['executor']) == 1
            
            # 检查智能体属性
            for agent in agent_group['analyst']:
                assert 'analyst' in agent.name
                assert agent.role == 'analyst'
                assert agent.specialty == 'analysis'
            
            for agent in agent_group['executor']:
                assert 'executor' in agent.name
                assert agent.role == 'executor'
                assert agent.specialty == 'execution'
            
            return True
        except Exception as e:
            logger.error(f"测试创建智能体组失败: {e}")
            return False
    
    async def test_get_available_agent_types(self):
        """测试获取可用的智能体类型"""
        logger.info("测试获取可用的智能体类型...")
        
        try:
            # 获取可用的智能体类型
            agent_types = self.factory.get_available_agent_types()
            logger.info(f"可用的智能体类型: {agent_types}")
            assert isinstance(agent_types, list)
            
            return True
        except Exception as e:
            logger.error(f"测试获取可用的智能体类型失败: {e}")
            return False
    
    async def test_register_agent_type(self):
        """测试注册智能体类型"""
        logger.info("测试注册智能体类型...")
        
        try:
            # 定义自定义智能体类，实现必要的抽象方法
            from agents.agent import Agent
            
            class CustomAgent(Agent):
                def __init__(self, **kwargs):
                    super().__init__(**kwargs)
                    self.custom_property = "custom_value"
                
                async def process_message(self, message):
                    # 实现必要的抽象方法
                    pass
                
                async def run(self):
                    # 实现必要的抽象方法
                    pass
            
            # 注册自定义智能体类型
            self.factory.register_agent_type('custom', CustomAgent)
            
            # 创建自定义智能体
            custom_agent = self.factory.create_agent(
                agent_type='custom',
                name="CustomAgent",
                specialty="custom"
            )
            
            logger.info(f"注册并创建自定义智能体成功: {custom_agent.name}")
            assert custom_agent is not None
            assert custom_agent.name == "CustomAgent"
            assert hasattr(custom_agent, 'custom_property')
            assert custom_agent.custom_property == "custom_value"
            
            return True
        except Exception as e:
            logger.error(f"测试注册智能体类型失败: {e}")
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行所有测试...")
        
        tests = [
            self.test_create_agent,
            self.test_create_agent_batch,
            self.test_create_specialized_agents,
            self.test_create_agent_group,
            self.test_get_available_agent_types,
            self.test_register_agent_type
        ]
        
        results = []
        for test in tests:
            try:
                result = await test()
                results.append((test.__name__, result))
                logger.info(f"测试 {test.__name__}: {'通过' if result else '失败'}")
            except Exception as e:
                results.append((test.__name__, False))
                logger.error(f"测试 {test.__name__} 异常: {e}")
        
        # 汇总结果
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        logger.info(f"\n测试结果汇总: {passed}/{total} 通过")
        
        for test_name, result in results:
            logger.info(f"{test_name}: {'通过' if result else '失败'}")
        
        return passed == total

if __name__ == "__main__":
    """运行测试"""
    test = TestAgentFactory()
    success = asyncio.run(test.run_all_tests())
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
