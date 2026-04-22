# 任务分解与分配

import logging
import time
from typing import Dict, Any, List, Optional, Tuple

class TaskDecomposer:
    """任务分解器，用于将复杂任务分解为子任务"""
    
    def __init__(self):
        """初始化任务分解器"""
        self.logger = logging.getLogger('behavior.task_decomposer')
        self.logger.setLevel(logging.INFO)
    
    def decompose_task(self, task: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分解任务为子任务"""
        task_type = task.get('type', 'general')
        complexity = task.get('complexity', 'medium')
        
        # 根据任务类型和复杂度分解
        if task_type == 'problem_solving':
            return self._decompose_problem_solving(task)
        elif task_type == 'research':
            return self._decompose_research(task)
        elif task_type == 'analysis':
            return self._decompose_analysis(task)
        elif task_type == 'planning':
            return self._decompose_planning(task)
        else:
            return self._decompose_general(task)
    
    def _decompose_problem_solving(self, task: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分解问题解决任务"""
        problem = task.get('problem', 'unknown problem')
        
        sub_tasks = [
            {
                'task_id': f"{task.get('task_id', '')}_analyze_{time.time()}",
                'name': 'analyze_problem',
                'description': f'Analyze the problem: {problem}',
                'type': 'analysis',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': [],
                'skills_required': ['analysis', 'critical_thinking'],
                'estimated_duration': 30
            },
            {
                'task_id': f"{task.get('task_id', '')}_generate_{time.time()}",
                'name': 'generate_solutions',
                'description': 'Generate possible solutions',
                'type': 'creative',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['analyze_problem'],
                'skills_required': ['creativity', 'problem_solving'],
                'estimated_duration': 45
            },
            {
                'task_id': f"{task.get('task_id', '')}_evaluate_{time.time()}",
                'name': 'evaluate_solutions',
                'description': 'Evaluate possible solutions',
                'type': 'analysis',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['generate_solutions'],
                'skills_required': ['analysis', 'evaluation'],
                'estimated_duration': 30
            },
            {
                'task_id': f"{task.get('task_id', '')}_select_{time.time()}",
                'name': 'select_best_solution',
                'description': 'Select the best solution',
                'type': 'decision',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['evaluate_solutions'],
                'skills_required': ['decision_making', 'judgment'],
                'estimated_duration': 20
            }
        ]
        
        return sub_tasks
    
    def _decompose_research(self, task: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分解研究任务"""
        topic = task.get('topic', 'unknown topic')
        
        sub_tasks = [
            {
                'task_id': f"{task.get('task_id', '')}_gather_{time.time()}",
                'name': 'gather_information',
                'description': f'Gather information about {topic}',
                'type': 'research',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': [],
                'skills_required': ['research', 'information_gathering'],
                'estimated_duration': 60
            },
            {
                'task_id': f"{task.get('task_id', '')}_organize_{time.time()}",
                'name': 'organize_information',
                'description': 'Organize gathered information',
                'type': 'organization',
                'priority': 'medium',
                'complexity': 'low',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['gather_information'],
                'skills_required': ['organization', 'data_management'],
                'estimated_duration': 30
            },
            {
                'task_id': f"{task.get('task_id', '')}_analyze_{time.time()}",
                'name': 'analyze_information',
                'description': 'Analyze gathered information',
                'type': 'analysis',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['organize_information'],
                'skills_required': ['analysis', 'critical_thinking'],
                'estimated_duration': 45
            },
            {
                'task_id': f"{task.get('task_id', '')}_synthesize_{time.time()}",
                'name': 'synthesize_findings',
                'description': 'Synthesize research findings',
                'type': 'synthesis',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['analyze_information'],
                'skills_required': ['synthesis', 'communication'],
                'estimated_duration': 30
            }
        ]
        
        return sub_tasks
    
    def _decompose_analysis(self, task: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分解分析任务"""
        subject = task.get('subject', 'unknown subject')
        
        sub_tasks = [
            {
                'task_id': f"{task.get('task_id', '')}_collect_{time.time()}",
                'name': 'collect_data',
                'description': f'Collect data for {subject}',
                'type': 'data_collection',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': [],
                'skills_required': ['data_collection', 'observation'],
                'estimated_duration': 45
            },
            {
                'task_id': f"{task.get('task_id', '')}_process_{time.time()}",
                'name': 'process_data',
                'description': 'Process collected data',
                'type': 'data_processing',
                'priority': 'medium',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['collect_data'],
                'skills_required': ['data_processing', 'technical'],
                'estimated_duration': 30
            },
            {
                'task_id': f"{task.get('task_id', '')}_analyze_{time.time()}",
                'name': 'perform_analysis',
                'description': f'Analyze {subject}',
                'type': 'analysis',
                'priority': 'high',
                'complexity': 'high',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['process_data'],
                'skills_required': ['analysis', 'critical_thinking'],
                'estimated_duration': 60
            },
            {
                'task_id': f"{task.get('task_id', '')}_report_{time.time()}",
                'name': 'create_report',
                'description': 'Create analysis report',
                'type': 'communication',
                'priority': 'medium',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['perform_analysis'],
                'skills_required': ['communication', 'report_writing'],
                'estimated_duration': 45
            }
        ]
        
        return sub_tasks
    
    def _decompose_planning(self, task: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分解规划任务"""
        goal = task.get('goal', 'unknown goal')
        
        sub_tasks = [
            {
                'task_id': f"{task.get('task_id', '')}_define_{time.time()}",
                'name': 'define_objectives',
                'description': f'Define objectives for {goal}',
                'type': 'planning',
                'priority': 'high',
                'complexity': 'low',
                'parent_task_id': task.get('task_id'),
                'dependencies': [],
                'skills_required': ['planning', 'goal_setting'],
                'estimated_duration': 20
            },
            {
                'task_id': f"{task.get('task_id', '')}_identify_{time.time()}",
                'name': 'identify_resources',
                'description': 'Identify required resources',
                'type': 'resource_management',
                'priority': 'medium',
                'complexity': 'low',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['define_objectives'],
                'skills_required': ['resource_management', 'planning'],
                'estimated_duration': 30
            },
            {
                'task_id': f"{task.get('task_id', '')}_develop_{time.time()}",
                'name': 'develop_plan',
                'description': f'Develop plan for {goal}',
                'type': 'planning',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['identify_resources'],
                'skills_required': ['planning', 'strategic_thinking'],
                'estimated_duration': 60
            },
            {
                'task_id': f"{task.get('task_id', '')}_validate_{time.time()}",
                'name': 'validate_plan',
                'description': 'Validate and refine the plan',
                'type': 'validation',
                'priority': 'medium',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['develop_plan'],
                'skills_required': ['validation', 'critical_thinking'],
                'estimated_duration': 30
            }
        ]
        
        return sub_tasks
    
    def _decompose_general(self, task: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分解一般任务"""
        description = task.get('description', 'unknown task')
        
        sub_tasks = [
            {
                'task_id': f"{task.get('task_id', '')}_prepare_{time.time()}",
                'name': 'prepare_task',
                'description': f'Prepare for: {description}',
                'type': 'preparation',
                'priority': 'medium',
                'complexity': 'low',
                'parent_task_id': task.get('task_id'),
                'dependencies': [],
                'skills_required': ['preparation', 'organization'],
                'estimated_duration': 15
            },
            {
                'task_id': f"{task.get('task_id', '')}_execute_{time.time()}",
                'name': 'execute_task',
                'description': f'Execute: {description}',
                'type': 'execution',
                'priority': 'high',
                'complexity': 'medium',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['prepare_task'],
                'skills_required': ['execution', 'problem_solving'],
                'estimated_duration': 45
            },
            {
                'task_id': f"{task.get('task_id', '')}_review_{time.time()}",
                'name': 'review_task',
                'description': f'Review results of: {description}',
                'type': 'review',
                'priority': 'medium',
                'complexity': 'low',
                'parent_task_id': task.get('task_id'),
                'dependencies': ['execute_task'],
                'skills_required': ['review', 'evaluation'],
                'estimated_duration': 20
            }
        ]
        
        return sub_tasks

class TaskAllocator:
    """任务分配器，用于智能分配任务给智能体"""
    
    def __init__(self):
        """初始化任务分配器"""
        self.logger = logging.getLogger('behavior.task_allocator')
        self.logger.setLevel(logging.INFO)
    
    def allocate_tasks(self, tasks: List[Dict[str, Any]], agents: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """分配任务给智能体"""
        allocations = {}
        
        # 为每个智能体初始化任务列表
        for agent in agents:
            agent_id = agent.get('agent_id', agent.get('id', 'unknown'))
            allocations[agent_id] = []
        
        # 分配任务
        for task in tasks:
            best_agent = self._find_best_agent(task, agents)
            if best_agent:
                agent_id = best_agent.get('agent_id', best_agent.get('id', 'unknown'))
                allocations[agent_id].append(task)
                self.logger.info(f"Allocated task {task.get('name')} to agent {agent_id}")
            else:
                self.logger.warning(f"No suitable agent found for task {task.get('name')}")
        
        return allocations
    
    def _find_best_agent(self, task: Dict[str, Any], agents: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """找到最适合执行任务的智能体"""
        best_agent = None
        best_score = -1
        
        for agent in agents:
            score = self._calculate_agent_suitability(agent, task)
            if score > best_score:
                best_score = score
                best_agent = agent
        
        return best_agent
    
    def _calculate_agent_suitability(self, agent: Dict[str, Any], task: Dict[str, Any]) -> float:
        """计算智能体对任务的适合度"""
        score = 0.0
        
        # 考虑专业领域
        agent_specialty = agent.get('specialty', 'general')
        task_type = task.get('type', 'general')
        
        # 专业领域匹配
        specialty_match = {
            'analysis': ['analyst', 'data_scientist', 'researcher'],
            'research': ['researcher', 'analyst', 'scientist'],
            'planning': ['planner', 'strategist', 'coordinator'],
            'execution': ['executor', 'implementer', 'specialist'],
            'communication': ['communicator', 'coordinator', 'leader'],
            'creative': ['creative', 'designer', 'innovator']
        }
        
        if task_type in specialty_match:
            if agent_specialty in specialty_match[task_type]:
                score += 3.0
        
        # 考虑专业水平
        expertise_level = agent.get('expertise_level', 1)
        score += expertise_level * 0.5
        
        # 考虑技能匹配
        required_skills = task.get('skills_required', [])
        agent_skills = agent.get('skills', [])
        
        for skill in required_skills:
            if skill in agent_skills:
                score += 1.0
        
        # 考虑工作负载
        current_tasks = len(agent.get('current_tasks', []))
        workload_factor = max(0, 1.0 - (current_tasks * 0.1))
        score *= workload_factor
        
        # 考虑优先级
        priority = task.get('priority', 'medium')
        priority_multiplier = {
            'critical': 1.5,
            'high': 1.2,
            'medium': 1.0,
            'low': 0.8
        }
        score *= priority_multiplier.get(priority, 1.0)
        
        return score
    
    def optimize_allocations(self, allocations: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
        """优化任务分配"""
        # 平衡工作负载
        optimized = {}
        all_tasks = []
        
        # 收集所有任务
        for agent_id, tasks in allocations.items():
            all_tasks.extend(tasks)
        
        # 按优先级排序任务
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        all_tasks.sort(key=lambda t: priority_order.get(t.get('priority', 'medium'), 2))
        
        # 重新分配任务以平衡工作负载
        agent_ids = list(allocations.keys())
        task_counts = {agent_id: 0 for agent_id in agent_ids}
        
        for task in all_tasks:
            # 找到任务最少的智能体
            least_busy_agent = min(agent_ids, key=lambda a: task_counts[a])
            if least_busy_agent not in optimized:
                optimized[least_busy_agent] = []
            optimized[least_busy_agent].append(task)
            task_counts[least_busy_agent] += 1
        
        return optimized

class TaskManagementSystem:
    """任务管理系统，集成分解和分配功能"""
    
    def __init__(self):
        """初始化任务管理系统"""
        self.decomposer = TaskDecomposer()
        self.allocator = TaskAllocator()
        self.logger = logging.getLogger('behavior.task_management')
        self.logger.setLevel(logging.INFO)
    
    def manage_task(self, task: Dict[str, Any], agents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """管理任务分解和分配"""
        # 分解任务
        sub_tasks = self.decomposer.decompose_task(task)
        self.logger.info(f"Decomposed task into {len(sub_tasks)} sub-tasks")
        
        # 分配任务
        allocations = self.allocator.allocate_tasks(sub_tasks, agents)
        
        # 优化分配
        optimized_allocations = self.allocator.optimize_allocations(allocations)
        
        return {
            'original_task': task,
            'sub_tasks': sub_tasks,
            'allocations': optimized_allocations,
            'task_count': len(sub_tasks),
            'allocated_agents': list(optimized_allocations.keys())
        }
    
    def get_task_dependencies(self, tasks: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """获取任务依赖关系"""
        dependencies = {}
        for task in tasks:
            dependencies[task.get('task_id')] = task.get('dependencies', [])
        return dependencies
    
    def create_task_schedule(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """创建任务调度计划"""
        # 拓扑排序任务
        sorted_tasks = self._topological_sort(tasks)
        
        # 计算开始时间
        schedule = []
        task_start_times = {}
        
        for task in sorted_tasks:
            # 计算依赖任务的完成时间
            max_dependency_end = 0
            for dep_task_id in task.get('dependencies', []):
                for dep_task in tasks:
                    if dep_task.get('task_id') == dep_task_id:
                        dep_end = task_start_times.get(dep_task_id, 0) + dep_task.get('estimated_duration', 0)
                        max_dependency_end = max(max_dependency_end, dep_end)
                        break
            
            # 设置任务开始时间
            start_time = max_dependency_end
            task_start_times[task.get('task_id')] = start_time
            
            # 添加到调度计划
            schedule.append({
                'task_id': task.get('task_id'),
                'name': task.get('name'),
                'start_time': start_time,
                'end_time': start_time + task.get('estimated_duration', 0),
                'duration': task.get('estimated_duration', 0),
                'dependencies': task.get('dependencies', [])
            })
        
        return schedule
    
    def _topological_sort(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """拓扑排序任务"""
        # 构建依赖图
        graph = {}
        in_degree = {}
        
        for task in tasks:
            task_id = task.get('task_id')
            graph[task_id] = task.get('dependencies', [])
            in_degree[task_id] = len(task.get('dependencies', []))
        
        # 拓扑排序
        queue = [task_id for task_id, degree in in_degree.items() if degree == 0]
        sorted_tasks = []
        
        while queue:
            task_id = queue.pop(0)
            # 找到对应的任务
            for task in tasks:
                if task.get('task_id') == task_id:
                    sorted_tasks.append(task)
                    break
            
            # 更新依赖
            for dependent_task in tasks:
                if task_id in dependent_task.get('dependencies', []):
                    dep_task_id = dependent_task.get('task_id')
                    in_degree[dep_task_id] -= 1
                    if in_degree[dep_task_id] == 0:
                        queue.append(dep_task_id)
        
        return sorted_tasks
