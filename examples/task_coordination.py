# 任务协调演示脚本

import asyncio
import logging
import time
from typing import Dict, Any, List

from ..agents import AgentManager
from ..communication import CommunicationNetwork
from ..behavior import BehaviorPlannerFactory, BehaviorExecutorFactory, FeedbackHandlerFactory
from ..config import EXAMPLE_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('examples.task_coordination')

class TaskAgent:
    """任务智能体"""
    
    def __init__(self, agent_id: str, name: str, role: str, skills: List[str]):
        """初始化任务智能体"""
        self.agent_id = agent_id
        self.name = name
        self.role = role
        self.skills = skills
        self.state = 'idle'
        self.current_task = None
        self.task_history = []
        self.logger = logging.getLogger(f'task_agent.{name}')
    
    async def run(self):
        """运行智能体"""
        self.logger.info(f"TaskAgent {self.name} started with role {self.role}")
        
        while True:
            # 模拟智能体行为
            await asyncio.sleep(3)
            
            if self.current_task:
                self.logger.info(f"Agent {self.name} is working on task: {self.current_task.get('name')}")
                # 模拟任务执行
                await self._execute_current_task()
            else:
                self.logger.debug(f"Agent {self.name} is {self.state}")
                # 随机改变状态
                import random
                states = ['idle', 'waiting', 'ready']
                self.state = random.choice(states)
    
    async def _execute_current_task(self):
        """执行当前任务"""
        if not self.current_task:
            return
        
        # 模拟任务执行
        estimated_duration = self.current_task.get('estimated_duration', 5)
        await asyncio.sleep(estimated_duration)
        
        # 标记任务为完成
        self.current_task['status'] = 'completed'
        self.current_task['completed_at'] = time.time()
        
        # 记录任务历史
        self.task_history.append(self.current_task.copy())
        
        self.logger.info(f"Agent {self.name} completed task: {self.current_task.get('name')}")
        
        # 清除当前任务
        self.current_task = None
        self.state = 'idle'
    
    def assign_task(self, task: Dict[str, Any]) -> bool:
        """分配任务"""
        if self.current_task:
            self.logger.warning(f"Agent {self.name} is already working on a task")
            return False
        
        self.current_task = task
        self.current_task['assigned_to'] = self.agent_id
        self.current_task['assigned_at'] = time.time()
        self.current_task['status'] = 'in_progress'
        self.state = 'working'
        
        self.logger.info(f"Agent {self.name} assigned task: {task.get('name')}")
        return True
    
    def get_state(self) -> Dict[str, Any]:
        """获取智能体状态"""
        return {
            'agent_id': self.agent_id,
            'name': self.name,
            'role': self.role,
            'state': self.state,
            'skills': self.skills,
            'current_task': self.current_task,
            'task_history_count': len(self.task_history),
            'timestamp': time.time()
        }
    
    def has_skill(self, skill: str) -> bool:
        """检查是否有指定技能"""
        return skill in self.skills

async def run_task_coordination():
    """运行任务协调演示"""
    logger.info("Starting task coordination demo")
    
    # 1. 初始化通信网络
    logger.info("Initializing communication network")
    communication_network = CommunicationNetwork()
    await communication_network.start()
    
    # 2. 初始化智能体管理器
    logger.info("Initializing agent manager")
    agent_manager = AgentManager()
    agent_manager.set_communication_network(communication_network)
    
    # 3. 创建专业化智能体
    logger.info("Creating specialized task agents")
    
    # 定义智能体配置
    agent_configs = [
        {
            'agent_id': 'agent_explorer',
            'name': 'ExplorerAgent',
            'role': 'explorer',
            'skills': ['navigation', 'observation', 'exploration']
        },
        {
            'agent_id': 'agent_analyst',
            'name': 'AnalystAgent',
            'role': 'analyst',
            'skills': ['analysis', 'reasoning', 'data_processing']
        },
        {
            'agent_id': 'agent_coordinator',
            'name': 'CoordinatorAgent',
            'role': 'coordinator',
            'skills': ['communication', 'leadership', 'task_management']
        },
        {
            'agent_id': 'agent_executor',
            'name': 'ExecutorAgent',
            'role': 'executor',
            'skills': ['execution', 'problem_solving', 'adaptability']
        }
    ]
    
    # 创建并添加智能体
    agents = []
    for config in agent_configs:
        agent = TaskAgent(**config)
        agents.append(agent)
        agent_manager.add_agent(agent)
    
    # 4. 启动智能体
    logger.info("Starting task agents")
    agent_tasks = []
    for agent in agents:
        task = asyncio.create_task(agent.run())
        agent_tasks.append(task)
    
    # 5. 初始化行为规划器、执行器和反馈处理器
    logger.info("Initializing behavior components")
    behavior_planner = BehaviorPlannerFactory.create_planner('goal_based')
    behavior_executor = BehaviorExecutorFactory.create_executor('adaptive')
    feedback_handler = FeedbackHandlerFactory.create_handler('learning')
    
    # 6. 设置目标
    logger.info("Setting coordination goals")
    behavior_planner.set_goal({
        'name': 'complete_demo_tasks',
        'description': 'Complete all demo tasks efficiently',
        'priority': 'high'
    })
    
    # 7. 创建任务
    logger.info("Creating coordination tasks")
    tasks = [
        {
            'name': 'explore_environment',
            'priority': 'high',
            'description': 'Explore the coordination demo environment',
            'estimated_duration': 10,
            'skills_required': ['navigation', 'exploration']
        },
        {
            'name': 'collect_demo_data',
            'priority': 'medium',
            'description': 'Collect demo data from the environment',
            'estimated_duration': 8,
            'skills_required': ['observation', 'data_processing']
        },
        {
            'name': 'analyze_demo_data',
            'priority': 'medium',
            'description': 'Analyze collected demo data',
            'estimated_duration': 12,
            'skills_required': ['analysis', 'reasoning']
        },
        {
            'name': 'coordinate_agents',
            'priority': 'high',
            'description': 'Coordinate with other agents',
            'estimated_duration': 5,
            'skills_required': ['communication', 'leadership']
        },
        {
            'name': 'execute_demo_task',
            'priority': 'medium',
            'description': 'Execute a demo task',
            'estimated_duration': 6,
            'skills_required': ['execution', 'problem_solving']
        }
    ]
    
    # 8. 任务分配
    logger.info("=== Task Assignment Phase ===")
    await assign_tasks_to_agents(agents, tasks)
    
    # 9. 监控任务执行
    logger.info("=== Task Monitoring Phase ===")
    await monitor_task_execution(agents)
    
    # 10. 处理反馈
    logger.info("=== Feedback Processing Phase ===")
    await process_feedback(agents, feedback_handler)
    
    # 11. 生成报告
    logger.info("=== Generating Report ===")
    generate_task_coordination_report(agents, tasks)
    
    # 12. 清理资源
    logger.info("Cleaning up resources")
    
    # 取消智能体任务
    for task in agent_tasks:
        task.cancel()
    
    # 停止通信网络
    await communication_network.stop()
    
    logger.info("Task coordination demo completed")

async def assign_tasks_to_agents(agents: List[TaskAgent], tasks: List[Dict[str, Any]]):
    """分配任务给智能体"""
    logger.info("Assigning tasks to agents based on skills and roles")
    
    for task in tasks:
        # 找到最合适的智能体
        best_agent = find_best_agent_for_task(agents, task)
        
        if best_agent:
            # 分配任务
            task['task_id'] = task.get('task_id', str(time.time()))
            task['created_at'] = time.time()
            task['status'] = 'pending'
            
            success = best_agent.assign_task(task)
            if success:
                logger.info(f"Assigned task {task['name']} to {best_agent.name}")
            else:
                logger.warning(f"Failed to assign task {task['name']}")
        else:
            logger.warning(f"No suitable agent found for task {task['name']}")
        
        await asyncio.sleep(1)

def find_best_agent_for_task(agents: List[TaskAgent], task: Dict[str, Any]) -> Optional[TaskAgent]:
    """找到最适合任务的智能体"""
    required_skills = task.get('skills_required', [])
    best_agent = None
    best_score = -1
    
    for agent in agents:
        # 检查智能体是否空闲
        if agent.state != 'idle' and agent.state != 'ready':
            continue
        
        # 计算技能匹配分数
        score = 0
        for skill in required_skills:
            if agent.has_skill(skill):
                score += 1
        
        # 考虑角色匹配
        task_name = task.get('name', '')
        agent_role = agent.role
        
        if 'explore' in task_name and agent_role == 'explorer':
            score += 2
        elif 'analyze' in task_name and agent_role == 'analyst':
            score += 2
        elif 'coordinate' in task_name and agent_role == 'coordinator':
            score += 2
        elif 'execute' in task_name and agent_role == 'executor':
            score += 2
        
        # 更新最佳智能体
        if score > best_score:
            best_score = score
            best_agent = agent
    
    return best_agent

async def monitor_task_execution(agents: List[TaskAgent]):
    """监控任务执行"""
    logger.info("Monitoring task execution")
    
    # 监控时间
    monitor_duration = 30
    start_time = time.time()
    
    while time.time() - start_time < monitor_duration:
        # 打印智能体状态
        logger.info("Agent status update:")
        for agent in agents:
            state = agent.get_state()
            current_task = state.get('current_task', {})
            task_name = current_task.get('name', 'None')
            logger.info(f"  - {agent.name} ({agent.role}): {agent.state} - Task: {task_name}")
        
        # 检查是否所有任务都已完成
        all_completed = all(not agent.current_task for agent in agents)
        if all_completed:
            logger.info("All tasks completed")
            break
        
        await asyncio.sleep(5)

async def process_feedback(agents: List[TaskAgent], feedback_handler: Any):
    """处理反馈"""
    logger.info("Processing feedback from agents")
    
    for agent in agents:
        # 为每个智能体的任务历史创建反馈
        for task in agent.task_history:
            feedback = {
                'type': 'task_completed',
                'agent_id': agent.agent_id,
                'agent_name': agent.name,
                'task_id': task.get('task_id'),
                'task_name': task.get('name'),
                'status': task.get('status'),
                'duration': task.get('completed_at', time.time()) - task.get('assigned_at', time.time()),
                'timestamp': time.time()
            }
            
            # 处理反馈
            result = feedback_handler.process_feedback(feedback)
            feedback_handler.add_feedback(feedback)
            
            logger.info(f"Processed feedback for task {task.get('name')} from {agent.name}")
        
        await asyncio.sleep(1)
    
    # 获取改进建议
    improvements = feedback_handler.get_prioritized_improvements()
    if improvements:
        logger.info("Identified improvements:")
        for improvement in improvements[:3]:  # 只显示前3个改进建议
            logger.info(f"  - {improvement.get('description')} (Priority: {improvement.get('priority')})")
            logger.info(f"    Suggestion: {improvement.get('suggestion')}")

def generate_task_coordination_report(agents: List[TaskAgent], tasks: List[Dict[str, Any]]):
    """生成任务协调报告"""
    logger.info("Generating task coordination report")
    
    # 统计信息
    total_tasks = len(tasks)
    completed_tasks = 0
    total_duration = 0
    agent_stats = {}
    
    for agent in agents:
        agent_tasks = len(agent.task_history)
        agent_duration = sum(
            task.get('completed_at', time.time()) - task.get('assigned_at', time.time())
            for task in agent.task_history
        )
        
        agent_stats[agent.name] = {
            'tasks_completed': agent_tasks,
            'total_duration': agent_duration,
            'average_duration': agent_duration / agent_tasks if agent_tasks > 0 else 0
        }
        
        completed_tasks += agent_tasks
        total_duration += agent_duration
    
    # 打印报告
    logger.info("=== Task Coordination Report ===")
    logger.info(f"Total tasks: {total_tasks}")
    logger.info(f"Completed tasks: {completed_tasks}")
    logger.info(f"Completion rate: {completed_tasks / total_tasks * 100:.2f}%")
    logger.info(f"Total execution time: {total_duration:.2f} seconds")
    logger.info(f"Average task duration: {total_duration / completed_tasks:.2f} seconds" if completed_tasks > 0 else "No tasks completed")
    
    logger.info("\nAgent Performance:")
    for agent_name, stats in agent_stats.items():
        logger.info(f"  - {agent_name}:")
        logger.info(f"    Tasks completed: {stats['tasks_completed']}")
        logger.info(f"    Total duration: {stats['total_duration']:.2f} seconds")
        logger.info(f"    Average duration: {stats['average_duration']:.2f} seconds" if stats['tasks_completed'] > 0 else "    No tasks completed")

if __name__ == "__main__":
    asyncio.run(run_task_coordination())
