#!/usr/bin/env python3
# 测试行为模块

import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from behavior.planner import BehaviorPlannerFactory
from behavior.task_decomposer import TaskDecomposer, TaskAllocator, TaskManagementSystem
from config import BEHAVIOR_CONFIG

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestBehavior:
    """测试行为模块"""
    
    def __init__(self):
        """初始化测试"""
        self.behavior_planner = None
    
    def test_behavior_planner_creation(self):
        """测试行为规划器创建"""
        logger.info("测试行为规划器创建...")
        
        try:
            # 创建自适应行为规划器
            self.behavior_planner = BehaviorPlannerFactory.create_planner('adaptive')
            logger.info("创建自适应行为规划器成功")
            
            return True
        except Exception as e:
            logger.error(f"测试行为规划器创建失败: {e}")
            return False
    
    def test_task_management(self):
        """测试任务管理"""
        logger.info("测试任务管理...")
        
        try:
            # 创建行为规划器
            self.behavior_planner = BehaviorPlannerFactory.create_planner('adaptive')
            
            # 创建测试任务
            test_task = {
                'task_id': 'test_task_1',
                'name': 'test_task',
                'description': 'Test task description',
                'type': 'general',
                'complexity': 'medium',
                'priority': 'medium',
                'estimated_duration': 30
            }
            
            # 添加任务
            self.behavior_planner.add_task(test_task)
            logger.info("添加任务成功")
            
            # 获取任务列表
            tasks = self.behavior_planner.get_tasks()
            logger.info(f"获取任务列表: {tasks}")
            
            # 获取待处理任务
            pending_tasks = self.behavior_planner.get_pending_tasks()
            logger.info(f"获取待处理任务: {pending_tasks}")
            
            # 更新任务状态
            self.behavior_planner.update_task_status('test_task_1', 'completed')
            logger.info("更新任务状态成功")
            
            return True
        except Exception as e:
            logger.error(f"测试任务管理失败: {e}")
            return False
    
    def test_task_decomposition(self):
        """测试任务分解"""
        logger.info("测试任务分解...")
        
        try:
            # 创建任务分解器
            decomposer = TaskDecomposer()
            
            # 创建复杂任务
            complex_task = {
                'task_id': 'complex_task_1',
                'name': 'develop_software',
                'description': 'Develop a complete software application',
                'type': 'complex',
                'complexity': 'high',
                'priority': 'high',
                'estimated_duration': 120
            }
            
            # 分解任务
            sub_tasks = decomposer.decompose_task(complex_task)
            logger.info(f"分解任务结果: {sub_tasks}")
            
            return True
        except Exception as e:
            logger.error(f"测试任务分解失败: {e}")
            return False
    
    def test_task_allocation(self):
        """测试任务分配"""
        logger.info("测试任务分配...")
        
        try:
            # 创建任务分配器
            allocator = TaskAllocator()
            
            # 创建测试任务
            test_tasks = [
                {
                    'task_id': 'task_1',
                    'name': 'code_review',
                    'description': 'Review code changes',
                    'type': 'analysis',
                    'complexity': 'medium',
                    'priority': 'high'
                },
                {
                    'task_id': 'task_2',
                    'name': 'bug_fix',
                    'description': 'Fix critical bug',
                    'type': 'problem_solving',
                    'complexity': 'high',
                    'priority': 'urgent'
                }
            ]
            
            # 创建测试智能体信息
            agent_infos = [
                {
                    'agent_id': 'agent1',
                    'name': 'Agent 1',
                    'specialty': 'code_review',
                    'expertise_level': 0.9,
                    'skills': ['coding', 'review'],
                    'current_tasks': []
                },
                {
                    'agent_id': 'agent2',
                    'name': 'Agent 2',
                    'specialty': 'bug_fix',
                    'expertise_level': 0.8,
                    'skills': ['debugging', 'problem_solving'],
                    'current_tasks': []
                }
            ]
            
            # 分配任务
            allocations = allocator.allocate_tasks(test_tasks, agent_infos)
            logger.info(f"任务分配结果: {allocations}")
            
            return True
        except Exception as e:
            logger.error(f"测试任务分配失败: {e}")
            return False
    
    def test_task_management_system(self):
        """测试任务管理系统"""
        logger.info("测试任务管理系统...")
        
        try:
            # 创建任务管理系统
            tms = TaskManagementSystem()
            
            # 创建复杂任务
            complex_task = {
                'task_id': 'complex_task_1',
                'name': 'develop_software',
                'description': 'Develop a complete software application',
                'type': 'complex',
                'complexity': 'high',
                'priority': 'high',
                'estimated_duration': 120
            }
            
            # 创建测试智能体信息
            agent_infos = [
                {
                    'agent_id': 'agent1',
                    'name': 'Agent 1',
                    'specialty': 'coding',
                    'expertise_level': 0.9,
                    'skills': ['coding', 'design'],
                    'current_tasks': []
                },
                {
                    'agent_id': 'agent2',
                    'name': 'Agent 2',
                    'specialty': 'testing',
                    'expertise_level': 0.8,
                    'skills': ['testing', 'quality_assurance'],
                    'current_tasks': []
                }
            ]
            
            # 管理任务
            result = tms.manage_task(complex_task, agent_infos)
            logger.info(f"任务管理结果: {result}")
            
            # 创建任务调度计划
            schedule = tms.create_task_schedule(result['sub_tasks'])
            logger.info(f"任务调度计划: {schedule}")
            
            return True
        except Exception as e:
            logger.error(f"测试任务管理系统失败: {e}")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行行为模块测试...")
        
        tests = [
            self.test_behavior_planner_creation,
            self.test_task_management,
            self.test_task_decomposition,
            self.test_task_allocation,
            self.test_task_management_system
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
    test = TestBehavior()
    success = test.run_all_tests()
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
