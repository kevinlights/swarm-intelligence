#!/usr/bin/env python3
# 测试通信模块

import asyncio
import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from communication.network import CommunicationNetwork
from communication.message import Message
from config import COMMUNICATION_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestCommunication:
    """测试通信模块"""
    
    def __init__(self):
        """初始化测试"""
        self.network = None
    
    async def test_network_start_stop(self):
        """测试网络启动和停止"""
        logger.info("测试网络启动和停止...")
        
        try:
            # 创建并启动网络
            self.network = CommunicationNetwork()
            await self.network.start()
            logger.info("网络启动成功")
            
            # 停止网络
            await self.network.stop()
            logger.info("网络停止成功")
            
            return True
        except Exception as e:
            logger.error(f"测试网络启动停止失败: {e}")
            return False
    
    async def test_message_sending(self):
        """测试消息发送"""
        logger.info("测试消息发送...")
        
        try:
            # 创建并启动网络
            self.network = CommunicationNetwork()
            await self.network.start()
            
            # 创建测试消息
            message = Message(
                sender="test_sender",
                recipient="test_recipient",
                content={"test": "message"},
                message_type="info"
            )
            
            # 发送消息
            result = await self.network.send_message(message)
            logger.info(f"消息发送结果: {result}")
            
            # 停止网络
            await self.network.stop()
            
            return True
        except Exception as e:
            logger.error(f"测试消息发送失败: {e}")
            return False
    
    async def test_connection_count(self):
        """测试连接计数"""
        logger.info("测试连接计数...")
        
        try:
            # 创建并启动网络
            self.network = CommunicationNetwork()
            await self.network.start()
            
            # 获取连接计数
            connection_count = self.network.get_connection_count()
            logger.info(f"连接计数: {connection_count}")
            
            # 停止网络
            await self.network.stop()
            
            return True
        except Exception as e:
            logger.error(f"测试连接计数失败: {e}")
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行通信模块测试...")
        
        tests = [
            self.test_network_start_stop,
            self.test_message_sending,
            self.test_connection_count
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
    test = TestCommunication()
    success = asyncio.run(test.run_all_tests())
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
