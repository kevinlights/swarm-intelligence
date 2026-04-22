#!/usr/bin/env python3
# 测试 agent 与 LM Studio 交互

import asyncio
import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.agent import DefaultAgent
from utils.lm_studio import LMStudioClient
from config import LM_STUDIO_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestAgentLMStudio:
    """测试 agent 与 LM Studio 交互"""
    
    def __init__(self):
        """初始化测试"""
        self.lm_studio_client = LMStudioClient(
            host=LM_STUDIO_CONFIG['host'],
            port=LM_STUDIO_CONFIG['port'],
            api_key=LM_STUDIO_CONFIG['api_key']
        )
        self.agent = None
    
    async def test_lm_studio_connection(self):
        """测试 LM Studio 连接"""
        logger.info("测试 LM Studio 连接...")
        
        try:
            # 测试健康检查
            health_status = await self.lm_studio_client.health_check()
            logger.info(f"LM Studio 健康检查: {health_status}")
            
            if not health_status:
                logger.warning("LM Studio 服务可能未运行")
                return False
            
            # 测试列出模型
            models = await self.lm_studio_client.list_models()
            logger.info(f"可用模型: {models}")
            
            return True
        except Exception as e:
            logger.error(f"测试 LM Studio 连接失败: {e}")
            return False
    
    async def test_lm_studio_generate(self):
        """测试 LM Studio 生成文本"""
        logger.info("测试 LM Studio 生成文本...")
        
        try:
            prompt = "请解释什么是群体智能？"
            result = await self.lm_studio_client.generate(
                prompt=prompt,
                model=LM_STUDIO_CONFIG['model_name'],
                max_tokens=500,
                temperature=0.7
            )
            
            logger.info(f"生成结果: {result}")
            
            if 'error' in result:
                logger.error(f"生成文本失败: {result['error']}")
                return False
            
            return True
        except Exception as e:
            logger.error(f"测试生成文本失败: {e}")
            return False
    
    async def test_lm_studio_chat(self):
        """测试 LM Studio 聊天完成"""
        logger.info("测试 LM Studio 聊天完成...")
        
        try:
            messages = [
                {"role": "system", "content": "你是一个人工智能助手，回答问题要简洁明了。"},
                {"role": "user", "content": "什么是群体智能？"}
            ]
            
            result = await self.lm_studio_client.chat_completion(
                messages=messages,
                model=LM_STUDIO_CONFIG['model_name'],
                max_tokens=500,
                temperature=0.7
            )
            
            logger.info(f"聊天结果: {result}")
            
            if 'error' in result:
                logger.error(f"聊天完成失败: {result['error']}")
                return False
            
            return True
        except Exception as e:
            logger.error(f"测试聊天完成失败: {e}")
            return False
    
    async def test_agent_thinking(self):
        """测试 agent 思考功能"""
        logger.info("测试 agent 思考功能...")
        
        try:
            # 创建 agent
            self.agent = DefaultAgent(name="TestAgent")
            
            # 测试思考
            prompt = "请分析以下问题：如何提高团队的协作效率？"
            result = await self.agent.think(prompt)
            
            logger.info(f"Agent 思考结果: {result}")
            
            if "Error thinking" in result:
                logger.error(f"Agent 思考失败: {result}")
                return False
            
            return True
        except Exception as e:
            logger.error(f"测试 agent 思考失败: {e}")
            return False
    
    async def test_agent_task_processing(self):
        """测试 agent 处理任务"""
        logger.info("测试 agent 处理任务...")
        
        try:
            if not self.agent:
                self.agent = DefaultAgent(name="TestAgent")
            
            # 创建测试任务
            task = {
                'task_id': 'test_task_1',
                'name': 'analyze_problem',
                'description': '分析如何提高团队协作效率的问题',
                'type': 'problem_solving',
                'complexity': 'medium'
            }
            
            # 测试任务处理
            await self.agent._process_task(task)
            
            logger.info("Agent 任务处理完成")
            return True
        except Exception as e:
            logger.error(f"测试 agent 任务处理失败: {e}")
            return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行所有测试...")
        
        tests = [
            self.test_lm_studio_connection,
            self.test_lm_studio_generate,
            self.test_lm_studio_chat,
            self.test_agent_thinking,
            self.test_agent_task_processing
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
        
        # 关闭客户端
        await self.lm_studio_client.close()
        
        # 汇总结果
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        logger.info(f"\n测试结果汇总: {passed}/{total} 通过")
        
        for test_name, result in results:
            logger.info(f"{test_name}: {'通过' if result else '失败'}")
        
        return passed == total

if __name__ == "__main__":
    """运行测试"""
    test = TestAgentLMStudio()
    success = asyncio.run(test.run_all_tests())
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
