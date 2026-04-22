# 群体智能演示脚本

import asyncio
import logging
import time
import sys
import os
from typing import Dict, Any

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents import AgentManager
from communication import CommunicationNetwork
from decision import ConsensusAlgorithmFactory
from behavior import BehaviorPlannerFactory, BehaviorExecutorFactory
from config import EXAMPLE_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('examples.swarm_demo')

class DemoAgent:
    """演示智能体"""
    
    def __init__(self, agent_id: str, name: str):
        """初始化演示智能体"""
        self.agent_id = agent_id
        self.name = name
        self.state = 'idle'
        self.skills = ['communication', 'reasoning', 'decision_making']
        self.logger = logging.getLogger(f'demo.agent.{name}')
        self.communication_network = None
    
    def initialize(self, communication_network):
        """初始化智能体"""
        self.communication_network = communication_network
        self.logger.info(f"DemoAgent {self.name} initialized with communication network")
    
    async def run(self):
        """运行智能体"""
        self.logger.info(f"Agent {self.name} started")
        
        while True:
            # 模拟智能体行为
            await asyncio.sleep(2)
            self.logger.debug(f"Agent {self.name} is {self.state}")
            
            # 随机改变状态
            import random
            states = ['idle', 'thinking', 'communicating', 'executing']
            self.state = random.choice(states)
    
    def get_state(self) -> Dict[str, Any]:
        """获取智能体状态"""
        return {
            'agent_id': self.agent_id,
            'name': self.name,
            'state': self.state,
            'skills': self.skills,
            'timestamp': time.time()
        }

async def run_swarm_demo():
    """运行群体智能演示"""
    logger.info("Starting swarm intelligence demo")
    
    # 1. 初始化通信网络
    logger.info("Initializing communication network")
    communication_network = CommunicationNetwork()
    await communication_network.start()
    
    # 2. 初始化智能体管理器
    logger.info("Initializing agent manager")
    agent_manager = AgentManager()
    agent_manager.set_communication_network(communication_network)
    
    # 3. 创建智能体
    agent_count = EXAMPLE_CONFIG['demo_agent_count']
    logger.info(f"Creating {agent_count} demo agents")
    
    agents = []
    for i in range(agent_count):
        agent_id = f"agent_{i+1}"
        agent_name = f"DemoAgent_{i+1}"
        agent = DemoAgent(agent_id, agent_name)
        agents.append(agent)
        agent_manager.add_agent(agent)
    
    # 4. 启动智能体
    logger.info("Starting demo agents")
    agent_tasks = []
    for agent in agents:
        task = asyncio.create_task(agent.run())
        agent_tasks.append(task)
    
    # 5. 初始化共识算法
    logger.info("Initializing consensus algorithm")
    consensus_algorithm = ConsensusAlgorithmFactory.create_algorithm('majority_vote')
    
    # 6. 初始化行为规划器和执行器
    logger.info("Initializing behavior planner and executor")
    behavior_planner = BehaviorPlannerFactory.create_planner('adaptive')
    behavior_executor = BehaviorExecutorFactory.create_executor('adaptive')
    
    # 7. 运行演示场景
    logger.info("Running demo scenarios")
    
    # 场景1: 群体决策
    logger.info("=== Scenario 1: Collective Decision Making ===")
    await run_collective_decision_scenario(agent_manager, consensus_algorithm)
    
    # 场景2: 协同任务执行
    logger.info("=== Scenario 2: Cooperative Task Execution ===")
    await run_cooperative_task_scenario(agent_manager, behavior_planner, behavior_executor)
    
    # 场景3: 信息共享
    logger.info("=== Scenario 3: Information Sharing ===")
    await run_information_sharing_scenario(agent_manager, communication_network)
    
    # 8. 等待演示结束
    demo_duration = EXAMPLE_CONFIG['demo_duration']
    logger.info(f"Demo running for {demo_duration} seconds")
    
    await asyncio.sleep(demo_duration)
    
    # 9. 清理资源
    logger.info("Cleaning up resources")
    
    # 取消智能体任务
    for task in agent_tasks:
        task.cancel()
    
    # 停止通信网络
    await communication_network.stop()
    
    logger.info("Swarm intelligence demo completed")

async def run_collective_decision_scenario(agent_manager: AgentManager, consensus_algorithm: Any):
    """运行集体决策场景"""
    logger.info("Running collective decision scenario")
    
    # 模拟决策主题和选项
    topic = "Best approach for task allocation"
    options = ["Round-robin", "Skill-based", "Priority-based", "Random"]
    
    # 获取所有智能体
    agents = agent_manager.get_all_agents()
    agent_ids = [agent.agent_id for agent in agents]
    
    # 模拟智能体投票
    logger.info(f"Starting decision on: {topic}")
    logger.info(f"Options: {options}")
    
    # 为每个智能体添加投票
    import random
    for agent in agents:
        vote = random.choice(options)
        consensus_algorithm.add_vote(agent.agent_id, vote)
        logger.info(f"Agent {agent.name} voted for: {vote}")
    
    # 达成共识
    logger.info("Reaching consensus...")
    decision = await consensus_algorithm.reach_consensus(topic, options, agent_ids)
    
    if decision:
        logger.info(f"Consensus reached: {decision}")
    else:
        logger.warning("Consensus not reached")
    
    # 重置共识算法
    consensus_algorithm.reset()
    
    await asyncio.sleep(5)

async def run_cooperative_task_scenario(agent_manager: AgentManager, behavior_planner: Any, behavior_executor: Any):
    """运行协同任务执行场景"""
    logger.info("Running cooperative task execution scenario")
    
    # 创建任务
    tasks = [
        {
            'name': 'explore_environment',
            'priority': 'high',
            'description': 'Explore the demo environment',
            'estimated_duration': 10
        },
        {
            'name': 'collect_data',
            'priority': 'medium',
            'description': 'Collect demo data',
            'estimated_duration': 5
        },
        {
            'name': 'analyze_data',
            'priority': 'medium',
            'description': 'Analyze collected data',
            'estimated_duration': 8
        }
    ]
    
    # 添加任务到规划器
    for task in tasks:
        behavior_planner.add_task(task)
    
    # 获取待处理任务
    pending_tasks = behavior_planner.get_pending_tasks()
    logger.info(f"Pending tasks: {[task['name'] for task in pending_tasks]}")
    
    # 执行任务
    for task in pending_tasks:
        logger.info(f"Executing task: {task['name']}")
        
        # 模拟智能体状态
        agent_state = {
            'agent_id': 'demo_agent',
            'name': 'DemoAgent',
            'state': 'idle',
            'skills': ['communication', 'execution']
        }
        
        # 执行任务
        result = await behavior_executor.execute_task(task, agent_state)
        logger.info(f"Task {task['name']} executed: {result.get('status')}")
        
        # 更新任务状态
        behavior_planner.update_task_status(task['task_id'], result.get('status', 'completed'))
        
        await asyncio.sleep(2)
    
    # 获取任务执行结果
    all_tasks = behavior_planner.get_tasks()
    logger.info(f"All tasks: {[(task['name'], task['status']) for task in all_tasks]}")
    
    await asyncio.sleep(5)

async def run_information_sharing_scenario(agent_manager: AgentManager, communication_network: CommunicationNetwork):
    """运行信息共享场景"""
    logger.info("Running information sharing scenario")
    
    # 模拟信息共享
    information = {
        'type': 'environment_data',
        'content': {
            'temperature': 25.5,
            'humidity': 60,
            'pressure': 1013.25,
            'timestamp': time.time()
        }
    }
    
    # 广播信息
    logger.info("Broadcasting information to all agents")
    
    # 模拟广播消息
    from communication.message import Message
    broadcast_message = Message(
        sender='system',
        recipient='broadcast',
        content=information,
        message_type='data'
    )
    
    await communication_network.send_message(broadcast_message)
    logger.info("Information broadcast completed")
    
    # 模拟智能体接收信息
    agents = agent_manager.get_all_agents()
    for agent in agents:
        logger.info(f"Agent {agent.name} received information")
    
    await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(run_swarm_demo())
