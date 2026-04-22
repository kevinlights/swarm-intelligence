# 行为执行

import logging
import time
import asyncio
import sys
import os
from typing import Dict, Any, List, Optional

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import BEHAVIOR_CONFIG

class BehaviorExecutor:
    """行为执行器基类"""
    
    def __init__(self):
        """初始化行为执行器"""
        self.logger = logging.getLogger('behavior.executor')
        self.logger.setLevel(logging.INFO)
        self.task_timeout = BEHAVIOR_CONFIG['task_timeout']
        self.running_tasks = {}
    
    async def execute_task(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """执行任务"""
        # 默认实现
        task_id = task.get('task_id', str(time.time()))
        task_name = task.get('name', 'unnamed')
        
        # 标记任务为运行中
        self.running_tasks[task_id] = {
            'task': task,
            'start_time': time.time()
        }
        
        self.logger.info(f"Starting task: {task_name}")
        
        try:
            # 执行任务
            await asyncio.sleep(2)
            
            # 更新任务状态
            task['status'] = 'completed'
            task['completed_at'] = time.time()
            task['result'] = {'status': 'completed'}
            
            self.logger.info(f"Completed task: {task_name}")
        except Exception as e:
            # 任务执行失败
            task['status'] = 'failed'
            task['failed_at'] = time.time()
            task['error'] = str(e)
            
            self.logger.error(f"Failed to execute task {task_name}: {e}")
        finally:
            # 移除运行中的任务
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
        
        return task
    
    async def execute_behavior(self, behavior: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """执行行为"""
        raise NotImplementedError
    
    def is_task_running(self, task_id: str) -> bool:
        """检查任务是否正在运行"""
        return task_id in self.running_tasks
    
    def get_running_tasks(self) -> Dict[str, Any]:
        """获取正在运行的任务"""
        return self.running_tasks.copy()
    
    def cancel_task(self, task_id: str):
        """取消任务"""
        if task_id in self.running_tasks:
            # 这里应该取消正在运行的任务
            del self.running_tasks[task_id]
            self.logger.info(f"Cancelled task: {task_id}")
            return True
        
        self.logger.warning(f"Task {task_id} not found")
        return False

class SimpleBehaviorExecutor(BehaviorExecutor):
    """简单行为执行器"""
    
    async def execute_task(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """执行任务"""
        task_id = task.get('task_id', str(time.time()))
        task_name = task.get('name', 'unnamed')
        
        # 标记任务为运行中
        self.running_tasks[task_id] = {
            'task': task,
            'start_time': time.time()
        }
        
        self.logger.info(f"Starting task: {task_name}")
        
        try:
            # 执行任务
            result = await self._execute_specific_task(task, agent_state)
            
            # 更新任务状态
            task['status'] = 'completed'
            task['completed_at'] = time.time()
            task['result'] = result
            
            self.logger.info(f"Completed task: {task_name}")
        except Exception as e:
            # 任务执行失败
            task['status'] = 'failed'
            task['failed_at'] = time.time()
            task['error'] = str(e)
            
            self.logger.error(f"Failed to execute task {task_name}: {e}")
        finally:
            # 移除运行中的任务
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
        
        return task
    
    async def _execute_specific_task(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """执行具体任务"""
        task_name = task.get('name', 'unnamed')
        
        # 尝试获取智能体实例（如果在agent_state中提供）
        agent = agent_state.get('agent', None)
        
        # 使用LM Studio进行任务推理（如果有智能体实例）
        if agent:
            try:
                # 构建推理提示
                prompt = f"任务: {task_name}\n描述: {task.get('description', '无')}\n请分析这个任务并提供执行方案。"
                
                # 调用智能体的think方法，使用LM Studio进行推理
                thought_result = await agent.think(prompt)
                self.logger.info(f"Agent thought result: {thought_result}")
                
                # 将推理结果添加到任务结果中
                task['thought'] = thought_result
            except Exception as e:
                self.logger.error(f"Error during task reasoning: {e}")
        
        # 根据任务类型执行不同的操作
        if task_name == 'explore_environment':
            return await self._explore_environment(task, agent_state)
        elif task_name == 'collect_data':
            return await self._collect_data(task, agent_state)
        elif task_name == 'analyze_data':
            return await self._analyze_data(task, agent_state)
        elif task_name == 'coordinate_agents':
            return await self._coordinate_agents(task, agent_state)
        elif task_name == 'address_urgent_issue':
            return await self._address_urgent_issue(task, agent_state)
        elif task_name == 'map_environment':
            return await self._map_environment(task, agent_state)
        elif task_name == 'share_information':
            return await self._share_information(task, agent_state)
        else:
            return await self._default_task(task, agent_state)
    
    async def _explore_environment(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """探索环境"""
        # 模拟探索环境
        await asyncio.sleep(5)
        
        return {
            'explored_areas': ['area1', 'area2', 'area3'],
            'discoveries': ['new path', 'resource location'],
            'duration': 5
        }
    
    async def _collect_data(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """收集数据"""
        # 模拟收集数据
        await asyncio.sleep(3)
        
        return {
            'data_points': 42,
            'data_types': ['sensor', 'visual', 'environmental'],
            'duration': 3
        }
    
    async def _analyze_data(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """分析数据"""
        # 模拟分析数据
        await asyncio.sleep(4)
        
        return {
            'insights': ['pattern detected', 'anomaly found'],
            'recommendations': ['investigate area 2', 'collect more data'],
            'duration': 4
        }
    
    async def _coordinate_agents(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """协调智能体"""
        # 模拟协调智能体
        await asyncio.sleep(2)
        
        return {
            'agents_coordinated': 3,
            'tasks_assigned': 5,
            'duration': 2
        }
    
    async def _address_urgent_issue(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """处理紧急问题"""
        # 模拟处理紧急问题
        await asyncio.sleep(3)
        
        return {
            'issue_resolved': True,
            'actions_taken': ['contained the issue', 'notified other agents'],
            'duration': 3
        }
    
    async def _map_environment(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """绘制环境地图"""
        # 模拟绘制环境地图
        await asyncio.sleep(6)
        
        return {
            'map_created': True,
            'map_size': '100x100',
            'landmarks': ['north gate', 'central hub', 'south exit'],
            'duration': 6
        }
    
    async def _share_information(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """共享信息"""
        # 模拟共享信息
        await asyncio.sleep(2)
        
        return {
            'agents_informed': 4,
            'information_shared': 'environmental data',
            'duration': 2
        }
    
    async def _default_task(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """默认任务处理"""
        # 模拟执行默认任务
        await asyncio.sleep(1)
        
        return {
            'status': 'completed',
            'message': f"Executed default task: {task.get('name', 'unnamed')}",
            'duration': 1
        }
    
    async def execute_behavior(self, behavior: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """执行行为"""
        behavior_name = behavior.get('name', 'unnamed')
        
        self.logger.info(f"Executing behavior: {behavior_name}")
        
        # 模拟执行行为
        await asyncio.sleep(2)
        
        return {
            'behavior': behavior_name,
            'status': 'completed',
            'duration': 2
        }

class AdaptiveBehaviorExecutor(BehaviorExecutor):
    """自适应行为执行器"""
    
    def __init__(self):
        """初始化自适应行为执行器"""
        super().__init__()
        self.task_history = []
    
    async def execute_task(self, task: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """执行任务"""
        start_time = time.time()
        
        # 执行任务
        result = await super().execute_task(task, agent_state)
        
        # 记录任务执行历史
        execution_time = time.time() - start_time
        self.task_history.append({
            'task_id': task.get('task_id'),
            'task_name': task.get('name'),
            'execution_time': execution_time,
            'status': result.get('status'),
            'timestamp': time.time()
        })
        
        # 分析任务执行历史
        self._analyze_task_history()
        
        return result
    
    def _analyze_task_history(self):
        """分析任务执行历史"""
        if len(self.task_history) < 5:
            return
        
        # 分析最近的任务执行
        recent_tasks = self.task_history[-10:]  # 最近10个任务
        
        # 统计任务类型和执行时间
        task_stats = {}
        for task_record in recent_tasks:
            task_name = task_record['task_name']
            if task_name not in task_stats:
                task_stats[task_name] = {
                    'count': 0,
                    'total_time': 0,
                    'success_count': 0
                }
            
            task_stats[task_name]['count'] += 1
            task_stats[task_name]['total_time'] += task_record['execution_time']
            if task_record['status'] == 'completed':
                task_stats[task_name]['success_count'] += 1
        
        # 计算平均执行时间和成功率
        for task_name, stats in task_stats.items():
            stats['average_time'] = stats['total_time'] / stats['count']
            stats['success_rate'] = stats['success_count'] / stats['count']
        
        self.logger.info(f"Task execution analysis: {task_stats}")
    
    async def execute_behavior(self, behavior: Dict[str, Any], agent_state: Dict[str, Any]) -> Dict[str, Any]:
        """执行行为"""
        behavior_name = behavior.get('name', 'unnamed')
        
        self.logger.info(f"Executing adaptive behavior: {behavior_name}")
        
        # 基于智能体状态调整行为执行
        if agent_state.get('energy', 100) < 30:
            # 如果智能体能量低，执行节能行为
            self.logger.info("Agent energy low, executing energy-efficient behavior")
            await asyncio.sleep(1)
            
            return {
                'behavior': behavior_name,
                'status': 'completed',
                'energy_consumed': 5,
                'duration': 1
            }
        else:
            # 正常执行行为
            await asyncio.sleep(3)
            
            return {
                'behavior': behavior_name,
                'status': 'completed',
                'energy_consumed': 15,
                'duration': 3
            }

# 行为执行器工厂类
class BehaviorExecutorFactory:
    """行为执行器工厂，用于创建不同类型的行为执行器"""
    
    @staticmethod
    def create_executor(executor_type: str = 'simple') -> BehaviorExecutor:
        """创建行为执行器"""
        if executor_type == 'simple':
            return SimpleBehaviorExecutor()
        elif executor_type == 'adaptive':
            return AdaptiveBehaviorExecutor()
        else:
            return SimpleBehaviorExecutor()
