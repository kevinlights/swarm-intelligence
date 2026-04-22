#!/usr/bin/env python3
# 测试决策模块

import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from decision.consensus import ConsensusAlgorithmFactory
from config import DECISION_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestDecision:
    """测试决策模块"""
    
    def __init__(self):
        """初始化测试"""
        self.consensus_algorithm = None
    
    def test_consensus_algorithm_creation(self):
        """测试共识算法创建"""
        logger.info("测试共识算法创建...")
        
        try:
            # 创建多数投票算法
            majority_vote = ConsensusAlgorithmFactory.create_algorithm('majority_vote')
            logger.info("创建多数投票算法成功")
            
            # 创建基于证据的共识算法
            evidence_based = ConsensusAlgorithmFactory.create_algorithm('evidence_based')
            logger.info("创建基于证据的共识算法成功")
            
            return True
        except Exception as e:
            logger.error(f"测试共识算法创建失败: {e}")
            return False
    
    def test_majority_vote(self):
        """测试多数投票算法"""
        logger.info("测试多数投票算法...")
        
        try:
            # 创建多数投票算法
            algorithm = ConsensusAlgorithmFactory.create_algorithm('majority_vote')
            
            # 测试参数
            topic = "test_topic"
            options = ["option1", "option2"]
            agents = ["agent1", "agent2", "agent3", "agent4"]
            
            # 添加投票
            algorithm.add_vote("agent1", "option1")
            algorithm.add_vote("agent2", "option1")
            algorithm.add_vote("agent3", "option2")
            algorithm.add_vote("agent4", "option1")
            
            # 执行共识
            import asyncio
            result = asyncio.run(algorithm.reach_consensus(topic, options, agents))
            logger.info(f"多数投票结果: {result}")
            
            return True
        except Exception as e:
            logger.error(f"测试多数投票算法失败: {e}")
            return False
    
    def test_evidence_based_consensus(self):
        """测试基于证据的共识算法"""
        logger.info("测试基于证据的共识算法...")
        
        try:
            # 创建基于证据的共识算法
            algorithm = ConsensusAlgorithmFactory.create_algorithm('evidence_based')
            
            # 设置智能体专业程度
            algorithm.set_agent_expertise({
                "agent1": 0.9,
                "agent2": 0.7,
                "agent3": 0.5,
                "agent4": 0.8
            })
            
            # 测试参数
            topic = "test_topic"
            options = ["option1", "option2"]
            agents = ["agent1", "agent2", "agent3", "agent4"]
            
            # 添加投票
            algorithm.add_vote("agent1", "option1")
            algorithm.add_vote("agent2", "option1")
            algorithm.add_vote("agent3", "option2")
            algorithm.add_vote("agent4", "option1")
            
            # 执行共识
            import asyncio
            result = asyncio.run(algorithm.reach_consensus(topic, options, agents))
            logger.info(f"基于证据的共识结果: {result}")
            
            return True
        except Exception as e:
            logger.error(f"测试基于证据的共识算法失败: {e}")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行决策模块测试...")
        
        tests = [
            self.test_consensus_algorithm_creation,
            self.test_majority_vote,
            self.test_evidence_based_consensus
        ]
        
        results = []
        for test in tests:
            try:
                result = test()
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
    test = TestDecision()
    success = test.run_all_tests()
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
