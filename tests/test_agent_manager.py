#!/usr/bin/env python3
# 测试智能体管理器功能

import asyncio
import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.agent_manager import AgentManager
from agents.agent import DefaultAgent
from communication.network import CommunicationNetwork
from config import AGENT_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestAgentManager:
    """测试智能体管理器功能"""
    
    def __init__(self):
        """初始化测试"""
        self.manager = AgentManager()
        self.communication_network = CommunicationNetwork()
        self.manager.set_communication_network(self.communication_network)
    
    async def test_add_agent(self):
        """测试添加智能体"""
        logger.info("测试添加智能体...")
        
        try:
            # 创建智能体
            agent = DefaultAgent(
                name="TestAgent",
                specialty="general",
                expertise_level=1.0
            )
            
            # 添加智能体
            result = self.manager.add_agent(agent)
            logger.info(f"添加智能体结果: {result}")
            assert result is True
            assert agent.agent_id in self.manager.agents
            
            # 测试添加重复智能体
            result = self.manager.add_agent(agent)
            logger.info(f"添加重复智能体结果: {result}")
            assert result is False
            
            return True
        except Exception as e:
            logger.error(f"测试添加智能体失败: {e}")
            return False
    
    async def test_remove_agent(self):
        """测试移除智能体"""
        logger.info("测试移除智能体...")
        
        try:
            # 创建智能体
            agent = DefaultAgent(
                name="TestAgent",
                specialty="general",
                expertise_level=1.0
            )
            
            # 添加智能体
            self.manager.add_agent(agent)
            agent_id = agent.agent_id
            
            # 测试移除不存在的智能体
            result = self.manager.remove_agent("non_existent_agent")
            logger.info(f"移除不存在的智能体结果: {result}")
            assert result is False
            
            # 移除智能体
            result = self.manager.remove_agent(agent_id)
            logger.info(f"移除智能体结果: {result}")
            assert result is True
            assert agent_id not in self.manager.agents
            
            return True
        except Exception as e:
            logger.error(f"测试移除智能体失败: {e}")
            return False
    
    async def test_create_and_add_agents(self):
        """测试创建并添加智能体"""
        logger.info("测试创建并添加智能体...")
        
        try:
            # 创建并添加智能体
            agents = self.manager.create_and_add_agents(
                count=2,
                agent_type='general',
                specialty="general",
                expertise_level=1.0
            )
            
            logger.info(f"创建并添加智能体成功: {len(agents)} 个")
            assert len(agents) == 2
            for agent in agents:
                assert agent.agent_id in self.manager.agents
            
            return True
        except Exception as e:
            logger.error(f"测试创建并添加智能体失败: {e}")
            return False
    
    async def test_get_agent_methods(self):
        """测试获取智能体的方法"""
        logger.info("测试获取智能体的方法...")
        
        try:
            # 创建并添加智能体
            agents = self.manager.create_and_add_agents(
                count=3,
                agent_type='general',
                specialty="general",
                expertise_level=1.0,
                role="test_role"
            )
            
            # 测试获取单个智能体
            agent_id = agents[0].agent_id
            agent = self.manager.get_agent(agent_id)
            assert agent is not None
            assert agent.agent_id == agent_id
            
            # 测试获取所有智能体
            all_agents = self.manager.get_all_agents()
            assert len(all_agents) == 3
            
            # 测试获取智能体数量
            agent_count = self.manager.get_agent_count()
            assert agent_count == 3
            
            # 测试按角色获取智能体
            role_agents = self.manager.get_agents_by_role("test_role")
            assert len(role_agents) == 3
            
            return True
        except Exception as e:
            logger.error(f"测试获取智能体的方法失败: {e}")
            return False
    
    async def test_agent_states(self):
        """测试智能体状态管理"""
        logger.info("测试智能体状态管理...")
        
        try:
            # 创建并添加智能体
            agents = self.manager.create_and_add_agents(
                count=2,
                agent_type='general',
                specialty="general",
                expertise_level=1.0
            )
            
            # 测试获取智能体状态
            agent_states = self.manager.get_agent_states()
            logger.info(f"智能体状态: {len(agent_states)} 个")
            assert len(agent_states) == 2
            for agent_id in agent_states:
                assert agent_id in self.manager.agents
                assert isinstance(agent_states[agent_id], dict)
            
            # 测试监控智能体
            monitor_data = self.manager.monitor_agents()
            logger.info(f"监控数据: {monitor_data}")
            assert 'total_agents' in monitor_data
            assert 'active_agents' in monitor_data
            assert 'states' in monitor_data
            
            return True
        except Exception as e:
            logger.error(f"测试智能体状态管理失败: {e}")
            return False
    
    async def test_coordinate_agents(self):
        """测试协调智能体执行任务"""
        logger.info("测试协调智能体执行任务...")
        
        try:
            # 创建并添加智能体
            agents = self.manager.create_and_add_agents(
                count=2,
                agent_type='general',
                specialty="general",
                expertise_level=1.0
            )
            
            # 创建测试任务
            test_task = {
                'task_id': 'test_task_1',
                'name': 'analyze_problem',
                'description': '分析如何提高团队协作效率的问题',
                'type': 'problem_solving',
                'complexity': 'medium'
            }
            
            # 协调智能体执行任务
            results = await self.manager.coordinate_agents(test_task)
            logger.info(f"协调智能体执行任务结果: {results}")
            assert isinstance(results, dict)
            assert len(results) == 2
            
            # 检查任务结果记录
            assert 'test_task_1' in self.manager.task_results
            
            return True
        except Exception as e:
            logger.error(f"测试协调智能体执行任务失败: {e}")
            return False
    
    async def test_iterative_decision(self):
        """测试多轮迭代决策"""
        logger.info("测试多轮迭代决策...")
        
        try:
            # 创建并添加智能体
            agents = self.manager.create_and_add_agents(
                count=2,
                agent_type='general',
                specialty="general",
                expertise_level=1.0
            )
            
            # 创建测试任务
            test_task = {
                'task_id': 'test_task_2',
                'name': 'make_decision',
                'description': '决定是否采用新的工作方法',
                'type': 'decision_making',
                'complexity': 'medium'
            }
            
            # 执行多轮迭代决策
            decision_result = await self.manager.iterative_decision(test_task, rounds=2)
            logger.info(f"多轮迭代决策结果: {decision_result}")
            assert isinstance(decision_result, dict)
            assert 'rounds' in decision_result
            assert len(decision_result['rounds']) == 2
            assert 'final_decision' in decision_result
            
            return True
        except Exception as e:
            logger.error(f"测试多轮迭代决策失败: {e}")
            return False
    
    async def test_agent_lifecycle(self):
        """测试智能体生命周期"""
        logger.info("测试智能体生命周期...")
        
        try:
            # 创建并添加智能体
            agents = self.manager.create_and_add_agents(
                count=2,
                agent_type='general',
                specialty="general",
                expertise_level=1.0
            )
            
            # 启动所有智能体
            await self.manager.start_all_agents()
            logger.info("启动所有智能体成功")
            
            # 等待一段时间
            await asyncio.sleep(1)
            
            # 停止所有智能体
            await self.manager.stop_all_agents()
            logger.info("停止所有智能体成功")
            
            # 关闭管理器
            await self.manager.shutdown()
            logger.info("关闭管理器成功")
            
            return True
        except Exception as e:
            logger.error(f"测试智能体生命周期失败: {e}")
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行所有测试...")
        
        tests = [
            self.test_add_agent,
            self.test_remove_agent,
            self.test_create_and_add_agents,
            self.test_get_agent_methods,
            self.test_agent_states,
            self.test_coordinate_agents,
            self.test_iterative_decision,
            self.test_agent_lifecycle
        ]
        
        results = []
        for test in tests:
            try:
                # 每次测试前清空智能体列表
                self.manager.agents.clear()
                
                result = await test()
                results.append((test.__name__, result))
                logger.info(f"测试 {test.__name__}: {'通过' if result else '失败'}")
            except Exception as e:
                results.append((test.__name__, False))
                logger.error(f"测试 {test.__name__} 异常: {e}")
        
        # 关闭通信网络
        await self.communication_network.stop()
        
        # 汇总结果
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        logger.info(f"\n测试结果汇总: {passed}/{total} 通过")
        
        for test_name, result in results:
            logger.info(f"{test_name}: {'通过' if result else '失败'}")
        
        return passed == total

if __name__ == "__main__":
    """运行测试"""
    test = TestAgentManager()
    success = asyncio.run(test.run_all_tests())
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
