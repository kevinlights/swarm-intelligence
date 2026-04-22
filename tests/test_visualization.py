#!/usr/bin/env python3
# 测试可视化模块功能

import asyncio
import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from visualization.agent_visualizer import AgentVisualizer
from visualization.behavior_visualizer import BehaviorVisualizer
from visualization.decision_visualizer import DecisionVisualizer
from visualization.network_visualizer import NetworkVisualizer
from agents.agent import DefaultAgent
from communication.network import CommunicationNetwork

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestVisualization:
    """测试可视化模块功能"""
    
    def __init__(self):
        """初始化测试"""
        self.agent_visualizer = None
        self.behavior_visualizer = None
        self.decision_visualizer = None
        self.network_visualizer = None
        self.communication_network = CommunicationNetwork()
    
    async def test_agent_visualizer(self):
        """测试智能体可视化"""
        logger.info("测试智能体可视化...")
        
        try:
            # 创建智能体
            agent = DefaultAgent(
                name="TestAgent",
                specialty="general",
                expertise_level=1.0
            )
            agent.initialize(self.communication_network)
            
            # 为智能体添加技能
            agent.skills = ["analysis", "problem_solving"]
            
            # 创建智能体可视化器
            self.agent_visualizer = AgentVisualizer()
            
            # 测试添加智能体状态
            agent_state = agent.get_state()
            self.agent_visualizer.add_agent_state(agent_state)
            logger.info("添加智能体状态成功")
            
            # 测试可视化智能体历史
            fig = self.agent_visualizer.visualize_agent_history()
            logger.info("可视化智能体历史成功")
            assert fig is not None
            
            return True
        except Exception as e:
            logger.error(f"测试智能体可视化失败: {e}")
            return False
    
    async def test_behavior_visualizer(self):
        """测试行为可视化"""
        logger.info("测试行为可视化...")
        
        try:
            # 创建行为可视化器
            self.behavior_visualizer = BehaviorVisualizer()
            
            # 测试可视化任务分配
            test_task_allocations = {
                'agent1': ['task1', 'task2'],
                'agent2': ['task3', 'task4']
            }
            figs = self.behavior_visualizer.visualize_task_allocation(test_task_allocations)
            logger.info(f"可视化任务分配成功: {len(figs)} 个图表")
            assert isinstance(figs, tuple)
            assert len(figs) == 2
            
            # 测试可视化资源利用
            test_resource_data = {
                'cpu': {'current': 75, 'capacity': 100, 'efficiency': 0.8},
                'memory': {'current': 60, 'capacity': 100, 'efficiency': 0.9}
            }
            figs = self.behavior_visualizer.visualize_resource_utilization(test_resource_data)
            logger.info(f"可视化资源利用成功: {len(figs)} 个图表")
            assert isinstance(figs, tuple)
            assert len(figs) == 2
            
            return True
        except Exception as e:
            logger.error(f"测试行为可视化失败: {e}")
            return False
    
    async def test_decision_visualizer(self):
        """测试决策可视化"""
        logger.info("测试决策可视化...")
        
        try:
            # 创建决策可视化器
            self.decision_visualizer = DecisionVisualizer()
            
            # 测试可视化投票过程
            test_votes = {
                'agent1': 'option1',
                'agent2': 'option2',
                'agent3': 'option1'
            }
            test_options = ['option1', 'option2', 'option3']
            figs = self.decision_visualizer.visualize_voting_process(test_votes, test_options)
            logger.info(f"可视化投票过程成功: {len(figs)} 个图表")
            assert isinstance(figs, tuple)
            assert len(figs) == 3
            
            # 测试可视化共识形成
            test_consensus_data = {
                'rounds': [
                    {'support': {'option1': 2, 'option2': 1}, 'total_agents': 3},
                    {'support': {'option1': 3, 'option2': 0}, 'total_agents': 3}
                ]
            }
            fig = self.decision_visualizer.visualize_consensus_formation(test_consensus_data)
            logger.info("可视化共识形成成功")
            assert fig is not None
            
            return True
        except Exception as e:
            logger.error(f"测试决策可视化失败: {e}")
            return False
    
    async def test_network_visualizer(self):
        """测试网络可视化"""
        logger.info("测试网络可视化...")
        
        try:
            # 创建网络可视化器
            self.network_visualizer = NetworkVisualizer()
            
            # 启动通信网络
            await self.communication_network.start()
            
            # 测试可视化通信网络
            fig = self.network_visualizer.visualize_communication_network(self.communication_network)
            logger.info("可视化通信网络成功")
            assert fig is not None
            
            # 测试可视化网络性能
            test_network_metrics = {
                'latency': 100,
                'throughput': 1000,
                'packet_loss': 0.1
            }
            fig = self.network_visualizer.visualize_network_performance(test_network_metrics)
            logger.info("可视化网络性能成功")
            assert fig is not None
            
            # 停止通信网络
            await self.communication_network.stop()
            
            return True
        except Exception as e:
            logger.error(f"测试网络可视化失败: {e}")
            # 确保网络停止
            try:
                await self.communication_network.stop()
            except:
                pass
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行所有测试...")
        
        tests = [
            self.test_agent_visualizer,
            self.test_behavior_visualizer,
            self.test_decision_visualizer,
            self.test_network_visualizer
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
    test = TestVisualization()
    success = asyncio.run(test.run_all_tests())
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
