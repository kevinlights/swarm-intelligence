# 行为规划

import logging
import time
import sys
import os
from typing import Dict, Any, List, Optional

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import BEHAVIOR_CONFIG

class BehaviorPlanner:
    """行为规划器基类"""
    
    def __init__(self):
        """初始化行为规划器"""
        self.logger = logging.getLogger('behavior.planner')
        self.logger.setLevel(logging.INFO)
        self.max_tasks = BEHAVIOR_CONFIG['max_tasks']
        self.tasks = []
    
    def plan_behavior(self, agent_state: Dict[str, Any], environment_state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """规划行为"""
        raise NotImplementedError
    
    def add_task(self, task: Dict[str, Any]):
        """添加任务"""
        if len(self.tasks) >= self.max_tasks:
            self.logger.warning(f"Task limit reached. Maximum {self.max_tasks} tasks allowed.")
            return False
        
        # 添加任务ID和时间戳
        task['task_id'] = task.get('task_id', str(time.time()))
        task['created_at'] = time.time()
        task['status'] = task.get('status', 'pending')
        
        self.tasks.append(task)
        self.logger.info(f"Added task: {task.get('name', 'unnamed')}")
        return True
    
    def get_tasks(self) -> List[Dict[str, Any]]:
        """获取所有任务"""
        return self.tasks.copy()
    
    def get_pending_tasks(self) -> List[Dict[str, Any]]:
        """获取待处理任务"""
        return [task for task in self.tasks if task.get('status') == 'pending']
    
    def update_task_status(self, task_id: str, status: str):
        """更新任务状态"""
        for task in self.tasks:
            if task.get('task_id') == task_id:
                task['status'] = status
                task['updated_at'] = time.time()
                self.logger.info(f"Updated task {task_id} status to {status}")
                return True
        
        self.logger.warning(f"Task {task_id} not found")
        return False
    
    def reset(self):
        """重置任务"""
        self.tasks.clear()

class SimpleBehaviorPlanner(BehaviorPlanner):
    """简单行为规划器"""
    
    def plan_behavior(self, agent_state: Dict[str, Any], environment_state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """规划行为"""
        tasks = []
        
        # 基于智能体状态和环境状态生成任务
        if agent_state.get('state') == 'idle':
            # 如果智能体空闲，生成探索任务
            tasks.append({
                'name': 'explore_environment',
                'priority': 'medium',
                'description': 'Explore the environment to gather information',
                'estimated_duration': 30,
                'requirements': {
                    'energy': 50
                }
            })
        
        # 基于环境状态生成任务
        if environment_state.get('needs_exploration', False):
            tasks.append({
                'name': 'explore_specific_area',
                'priority': 'high',
                'description': 'Explore the specific area that needs attention',
                'estimated_duration': 60,
                'requirements': {
                    'energy': 75
                }
            })
        
        # 添加任务到规划器
        for task in tasks:
            self.add_task(task)
        
        self.logger.info(f"Planned {len(tasks)} tasks")
        return tasks

class GoalBasedBehaviorPlanner(BehaviorPlanner):
    """基于目标的行为规划器"""
    
    def __init__(self):
        """初始化基于目标的行为规划器"""
        super().__init__()
        self.goals = []
    
    def set_goal(self, goal: Dict[str, Any]):
        """设置目标"""
        goal['goal_id'] = goal.get('goal_id', str(time.time()))
        goal['created_at'] = time.time()
        goal['status'] = goal.get('status', 'active')
        self.goals.append(goal)
        self.logger.info(f"Set goal: {goal.get('name', 'unnamed')}")
    
    def plan_behavior(self, agent_state: Dict[str, Any], environment_state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """规划行为"""
        tasks = []
        
        # 基于目标生成任务
        for goal in self.goals:
            if goal.get('status') != 'active':
                continue
            
            goal_name = goal.get('name', 'unnamed')
            
            # 为每个目标生成子任务
            if goal_name == 'gather_information':
                tasks.extend([
                    {
                        'name': 'collect_data',
                        'priority': 'high',
                        'description': 'Collect data from the environment',
                        'estimated_duration': 45,
                        'goal_id': goal.get('goal_id')
                    },
                    {
                        'name': 'analyze_data',
                        'priority': 'medium',
                        'description': 'Analyze collected data',
                        'estimated_duration': 30,
                        'goal_id': goal.get('goal_id')
                    }
                ])
            elif goal_name == 'solve_problem':
                tasks.extend([
                    {
                        'name': 'identify_problem',
                        'priority': 'high',
                        'description': 'Identify the problem',
                        'estimated_duration': 20,
                        'goal_id': goal.get('goal_id')
                    },
                    {
                        'name': 'generate_solutions',
                        'priority': 'high',
                        'description': 'Generate possible solutions',
                        'estimated_duration': 30,
                        'goal_id': goal.get('goal_id')
                    },
                    {
                        'name': 'evaluate_solutions',
                        'priority': 'medium',
                        'description': 'Evaluate possible solutions',
                        'estimated_duration': 25,
                        'goal_id': goal.get('goal_id')
                    }
                ])
        
        # 添加任务到规划器
        for task in tasks:
            self.add_task(task)
        
        self.logger.info(f"Planned {len(tasks)} tasks based on {len(self.goals)} goals")
        return tasks
    
    def get_goals(self) -> List[Dict[str, Any]]:
        """获取所有目标"""
        return self.goals.copy()
    
    def update_goal_status(self, goal_id: str, status: str):
        """更新目标状态"""
        for goal in self.goals:
            if goal.get('goal_id') == goal_id:
                goal['status'] = status
                goal['updated_at'] = time.time()
                self.logger.info(f"Updated goal {goal_id} status to {status}")
                return True
        
        self.logger.warning(f"Goal {goal_id} not found")
        return False

class AdaptiveBehaviorPlanner(BehaviorPlanner):
    """自适应行为规划器"""
    
    def __init__(self):
        """初始化自适应行为规划器"""
        super().__init__()
        self.history = []
    
    def plan_behavior(self, agent_state: Dict[str, Any], environment_state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """规划行为"""
        tasks = []
        
        # 分析历史行为
        self._analyze_history()
        
        # 基于智能体状态生成任务
        agent_role = agent_state.get('role', 'general')
        agent_skills = agent_state.get('skills', [])
        
        if agent_role == 'explorer':
            tasks.append({
                'name': 'explore_new_areas',
                'priority': 'high',
                'description': 'Explore new areas of the environment',
                'estimated_duration': 60,
                'skills_required': ['navigation', 'observation']
            })
        elif agent_role == 'analyst':
            tasks.append({
                'name': 'analyze_information',
                'priority': 'high',
                'description': 'Analyze collected information',
                'estimated_duration': 45,
                'skills_required': ['analysis', 'reasoning']
            })
        elif agent_role == 'coordinator':
            tasks.append({
                'name': 'coordinate_agents',
                'priority': 'high',
                'description': 'Coordinate with other agents',
                'estimated_duration': 30,
                'skills_required': ['communication', 'leadership']
            })
        
        # 基于环境状态生成任务
        if environment_state.get('urgent_issue', False):
            tasks.insert(0, {
                'name': 'address_urgent_issue',
                'priority': 'critical',
                'description': 'Address the urgent issue in the environment',
                'estimated_duration': 30
            })
        
        # 基于智能体技能生成任务
        if 'navigation' in agent_skills:
            tasks.append({
                'name': 'map_environment',
                'priority': 'medium',
                'description': 'Create a map of the environment',
                'estimated_duration': 45,
                'skills_required': ['navigation']
            })
        
        if 'communication' in agent_skills:
            tasks.append({
                'name': 'share_information',
                'priority': 'medium',
                'description': 'Share information with other agents',
                'estimated_duration': 20,
                'skills_required': ['communication']
            })
        
        # 添加任务到规划器
        for task in tasks:
            self.add_task(task)
        
        # 记录本次规划
        self.history.append({
            'timestamp': time.time(),
            'agent_state': agent_state,
            'environment_state': environment_state,
            'planned_tasks': [task.get('name') for task in tasks]
        })
        
        self.logger.info(f"Planned {len(tasks)} tasks based on agent role and skills")
        return tasks
    
    def _analyze_history(self):
        """分析历史行为"""
        if not self.history:
            return
        
        # 分析最近的规划
        recent_history = self.history[-5:]  # 最近5次规划
        
        # 统计任务类型
        task_counts = {}
        for record in recent_history:
            for task_name in record.get('planned_tasks', []):
                if task_name in task_counts:
                    task_counts[task_name] += 1
                else:
                    task_counts[task_name] = 1
        
        # 打印分析结果
        self.logger.info(f"Task history analysis: {task_counts}")
    
    def get_history(self) -> List[Dict[str, Any]]:
        """获取历史规划"""
        return self.history.copy()

# 行为规划器工厂类
class BehaviorPlannerFactory:
    """行为规划器工厂，用于创建不同类型的行为规划器"""
    
    @staticmethod
    def create_planner(planner_type: str = 'simple') -> BehaviorPlanner:
        """创建行为规划器"""
        if planner_type == 'simple':
            return SimpleBehaviorPlanner()
        elif planner_type == 'goal_based':
            return GoalBasedBehaviorPlanner()
        elif planner_type == 'adaptive':
            return AdaptiveBehaviorPlanner()
        else:
            return SimpleBehaviorPlanner()
