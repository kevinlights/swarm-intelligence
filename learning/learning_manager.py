# 学习与适应机制

import logging
import time
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

class Experience:
    """经验类，记录智能体的行为和结果"""
    
    def __init__(self, agent_id: str, action: str, context: Dict[str, Any], result: Dict[str, Any], feedback: Dict[str, Any] = None):
        """初始化经验"""
        self.experience_id = f"exp_{agent_id}_{time.time()}"
        self.agent_id = agent_id
        self.action = action
        self.context = context
        self.result = result
        self.feedback = feedback or {}
        self.timestamp = time.time()
        self.evaluated = False
        self.value = 0.0  # 经验价值
    
    def evaluate(self, evaluator) -> float:
        """评估经验价值"""
        self.value = evaluator.evaluate_experience(self)
        self.evaluated = True
        return self.value
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'experience_id': self.experience_id,
            'agent_id': self.agent_id,
            'action': self.action,
            'context': self.context,
            'result': self.result,
            'feedback': self.feedback,
            'timestamp': self.timestamp,
            'evaluated': self.evaluated,
            'value': self.value
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Experience':
        """从字典创建经验"""
        experience = cls(
            agent_id=data['agent_id'],
            action=data['action'],
            context=data['context'],
            result=data['result'],
            feedback=data.get('feedback', {})
        )
        
        experience.experience_id = data.get('experience_id', experience.experience_id)
        experience.timestamp = data.get('timestamp', experience.timestamp)
        experience.evaluated = data.get('evaluated', False)
        experience.value = data.get('value', 0.0)
        
        return experience

class ExperienceEvaluator:
    """经验评估器"""
    
    def evaluate_experience(self, experience: Experience) -> float:
        """评估经验价值"""
        value = 0.0
        
        # 基于结果评估
        success = experience.result.get('success', False)
        if success:
            value += 1.0
        else:
            value -= 0.5
        
        # 基于反馈评估
        feedback_score = experience.feedback.get('score', 0)
        value += feedback_score * 0.2
        
        # 基于任务复杂度评估
        complexity = experience.context.get('task_complexity', 'medium')
        complexity_bonus = {
            'low': 0.1,
            'medium': 0.3,
            'high': 0.5
        }
        value += complexity_bonus.get(complexity, 0.3)
        
        # 基于时间效率评估
        expected_time = experience.context.get('expected_duration', 60)
        actual_time = experience.result.get('actual_duration', expected_time)
        time_efficiency = expected_time / max(actual_time, 1)
        value += min(time_efficiency * 0.2, 0.5)
        
        return max(value, -1.0)  # 确保价值不会低于-1

class LearningManager:
    """学习管理器，负责智能体的学习与适应"""
    
    def __init__(self, agent_id: str):
        """初始化学习管理器"""
        self.agent_id = agent_id
        self.logger = logging.getLogger(f'learning.manager.{agent_id}')
        self.logger.setLevel(logging.INFO)
        
        self.experiences = []
        self.evaluator = ExperienceEvaluator()
        self.learning_rate = 0.1
        self.exploration_rate = 0.3
        
        # 学习参数
        self.params = {
            'skill_levels': {},  # 技能水平
            'action_preferences': {},  # 动作偏好
            'context_weights': {},  # 上下文权重
            'feedback_history': []  # 反馈历史
        }
    
    def add_experience(self, action: str, context: Dict[str, Any], result: Dict[str, Any], feedback: Dict[str, Any] = None):
        """添加经验"""
        experience = Experience(self.agent_id, action, context, result, feedback)
        experience.evaluate(self.evaluator)
        
        self.experiences.append(experience)
        self.logger.info(f"Added experience: {action} with value {experience.value:.2f}")
        
        # 学习从经验中
        self.learn_from_experience(experience)
        
        return experience
    
    def learn_from_experience(self, experience: Experience):
        """从经验中学习"""
        # 更新技能水平
        self._update_skill_levels(experience)
        
        # 更新动作偏好
        self._update_action_preferences(experience)
        
        # 更新上下文权重
        self._update_context_weights(experience)
        
        # 处理反馈
        if experience.feedback:
            self._process_feedback(experience.feedback)
    
    def _update_skill_levels(self, experience: Experience):
        """更新技能水平"""
        task_type = experience.context.get('task_type', 'general')
        skill = experience.context.get('required_skill', task_type)
        
        current_level = self.params['skill_levels'].get(skill, 1.0)
        value = experience.value
        
        # 技能水平更新
        new_level = current_level + (value * self.learning_rate)
        new_level = max(0.1, min(new_level, 10.0))  # 限制在0.1到10之间
        
        self.params['skill_levels'][skill] = new_level
        
        if value > 0:
            self.logger.info(f"Improved {skill} skill to {new_level:.2f}")
        else:
            self.logger.info(f"{skill} skill needs improvement: {new_level:.2f}")
    
    def _update_action_preferences(self, experience: Experience):
        """更新动作偏好"""
        action = experience.action
        value = experience.value
        
        current_preference = self.params['action_preferences'].get(action, 0.0)
        new_preference = current_preference + (value * self.learning_rate)
        
        self.params['action_preferences'][action] = new_preference
    
    def _update_context_weights(self, experience: Experience):
        """更新上下文权重"""
        context = experience.context
        value = experience.value
        
        for key, _ in context.items():
            if key not in ['task_id', 'timestamp']:  # 排除无关键
                current_weight = self.params['context_weights'].get(key, 1.0)
                # 根据结果调整权重
                if value > 0:
                    # 成功时增加权重
                    new_weight = current_weight + (self.learning_rate * 0.1)
                else:
                    # 失败时减少权重
                    new_weight = current_weight - (self.learning_rate * 0.1)
                
                new_weight = max(0.1, new_weight)  # 确保权重不会低于0.1
                self.params['context_weights'][key] = new_weight
    
    def _process_feedback(self, feedback: Dict[str, Any]):
        """处理反馈"""
        self.params['feedback_history'].append({
            'timestamp': time.time(),
            'feedback': feedback
        })
        
        # 限制反馈历史长度
        if len(self.params['feedback_history']) > 100:
            self.params['feedback_history'] = self.params['feedback_history'][-100:]
    
    def get_skill_level(self, skill: str) -> float:
        """获取技能水平"""
        return self.params['skill_levels'].get(skill, 1.0)
    
    def get_action_preference(self, action: str) -> float:
        """获取动作偏好"""
        return self.params['action_preferences'].get(action, 0.0)
    
    def get_context_weight(self, context_key: str) -> float:
        """获取上下文权重"""
        return self.params['context_weights'].get(context_key, 1.0)
    
    def adapt_strategy(self, current_strategy: Dict[str, Any]) -> Dict[str, Any]:
        """适应策略"""
        adapted_strategy = current_strategy.copy()
        
        # 基于经验调整策略
        recent_experiences = self.get_recent_experiences(10)
        
        # 分析最近经验
        success_rate = sum(1 for exp in recent_experiences if exp.result.get('success', False)) / max(len(recent_experiences), 1)
        average_value = sum(exp.value for exp in recent_experiences) / max(len(recent_experiences), 1)
        
        # 调整探索率
        if success_rate < 0.5:
            # 增加探索率
            self.exploration_rate = min(self.exploration_rate + 0.1, 0.8)
        else:
            # 减少探索率
            self.exploration_rate = max(self.exploration_rate - 0.05, 0.1)
        
        # 调整学习率
        if average_value < 0:
            # 增加学习率以快速适应
            self.learning_rate = min(self.learning_rate + 0.05, 0.5)
        else:
            # 减少学习率以稳定
            self.learning_rate = max(self.learning_rate - 0.02, 0.05)
        
        # 更新策略参数
        adapted_strategy['exploration_rate'] = self.exploration_rate
        adapted_strategy['learning_rate'] = self.learning_rate
        
        # 基于技能水平调整策略
        adapted_strategy['skill_levels'] = self.params['skill_levels']
        
        self.logger.info(f"Adapted strategy: exploration_rate={self.exploration_rate:.2f}, learning_rate={self.learning_rate:.2f}")
        
        return adapted_strategy
    
    def get_recent_experiences(self, count: int) -> List[Experience]:
        """获取最近的经验"""
        return sorted(self.experiences, key=lambda x: x.timestamp, reverse=True)[:count]
    
    def get_experience_summary(self) -> Dict[str, Any]:
        """获取经验摘要"""
        total_experiences = len(self.experiences)
        successful_experiences = sum(1 for exp in self.experiences if exp.result.get('success', False))
        average_value = sum(exp.value for exp in self.experiences) / max(total_experiences, 1)
        
        return {
            'total_experiences': total_experiences,
            'successful_experiences': successful_experiences,
            'success_rate': successful_experiences / max(total_experiences, 1),
            'average_experience_value': average_value,
            'skill_levels': self.params['skill_levels'],
            'exploration_rate': self.exploration_rate,
            'learning_rate': self.learning_rate
        }
    
    def save_experiences(self, file_path: str):
        """保存经验"""
        data = {
            'agent_id': self.agent_id,
            'experiences': [exp.to_dict() for exp in self.experiences],
            'params': self.params,
            'learning_rate': self.learning_rate,
            'exploration_rate': self.exploration_rate,
            'saved_at': time.time()
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"Saved {len(self.experiences)} experiences to {file_path}")
    
    def load_experiences(self, file_path: str):
        """加载经验"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 加载经验
            self.experiences = [Experience.from_dict(exp_data) for exp_data in data.get('experiences', [])]
            
            # 加载参数
            if 'params' in data:
                self.params = data['params']
            
            # 加载学习参数
            if 'learning_rate' in data:
                self.learning_rate = data['learning_rate']
            
            if 'exploration_rate' in data:
                self.exploration_rate = data['exploration_rate']
            
            self.logger.info(f"Loaded {len(self.experiences)} experiences from {file_path}")
        except Exception as e:
            self.logger.error(f"Failed to load experiences: {e}")
    
    def get_recommendation(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """基于经验给出推荐"""
        recommendations = {
            'action': 'default',
            'confidence': 0.5,
            'reasoning': []
        }
        
        # 查找相似上下文的经验
        similar_experiences = self._find_similar_experiences(context, threshold=0.7)
        
        if similar_experiences:
            # 分析相似经验
            best_experience = max(similar_experiences, key=lambda x: x.value)
            
            recommendations['action'] = best_experience.action
            recommendations['confidence'] = min(best_experience.value / 2 + 0.5, 1.0)
            recommendations['reasoning'] = [
                f"Found similar experience with value {best_experience.value:.2f}",
                f"Action '{best_experience.action}' was successful: {best_experience.result.get('success', False)}"
            ]
        
        return recommendations
    
    def _find_similar_experiences(self, context: Dict[str, Any], threshold: float = 0.7) -> List[Experience]:
        """查找相似上下文的经验"""
        similar_experiences = []
        
        for experience in self.experiences:
            similarity = self._calculate_context_similarity(experience.context, context)
            if similarity >= threshold:
                similar_experiences.append(experience)
        
        return similar_experiences
    
    def _calculate_context_similarity(self, context1: Dict[str, Any], context2: Dict[str, Any]) -> float:
        """计算上下文相似度"""
        # 简单的相似度计算
        common_keys = set(context1.keys()) & set(context2.keys())
        total_keys = set(context1.keys()) | set(context2.keys())
        
        if not total_keys:
            return 0.0
        
        similarity = 0.0
        for key in common_keys:
            if context1[key] == context2[key]:
                weight = self.get_context_weight(key)
                similarity += weight
        
        return similarity / max(len(total_keys), 1)

class AdaptiveAgent:
    """自适应智能体基类"""
    
    def __init__(self, agent_id: str):
        """初始化自适应智能体"""
        self.agent_id = agent_id
        self.learning_manager = LearningManager(agent_id)
        self.current_strategy = {
            'exploration_rate': 0.3,
            'learning_rate': 0.1,
            'decision_threshold': 0.7,
            'risk_aversion': 0.5
        }
    
    def act(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行动作"""
        # 获取推荐
        recommendation = self.learning_manager.get_recommendation(context)
        
        # 决定是否遵循推荐或探索
        import random
        if random.random() < self.current_strategy['exploration_rate']:
            # 探索新动作
            action = self._explore_action(context)
        else:
            # 遵循推荐
            action = recommendation['action']
        
        return {
            'action': action,
            'recommendation': recommendation,
            'strategy': self.current_strategy.copy()
        }
    
    def _explore_action(self, context: Dict[str, Any]) -> str:
        """探索新动作"""
        # 基于上下文生成探索动作
        task_type = context.get('task_type', 'general')
        
        # 简单的动作生成
        actions = {
            'analysis': ['analyze_deeply', 'analyze_quickly', 'analyze_systematically'],
            'research': ['research_thoroughly', 'research_focused', 'research_broadly'],
            'execution': ['execute_carefully', 'execute_quickly', 'execute_precisely'],
            'communication': ['communicate_detailed', 'communicate_concise', 'communicate_persuasive']
        }
        
        possible_actions = actions.get(task_type, ['act_generally'])
        import random
        return random.choice(possible_actions)
    
    def learn(self, action: str, context: Dict[str, Any], result: Dict[str, Any], feedback: Dict[str, Any] = None):
        """学习"""
        self.learning_manager.add_experience(action, context, result, feedback)
        self.current_strategy = self.learning_manager.adapt_strategy(self.current_strategy)
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """获取学习摘要"""
        summary = self.learning_manager.get_experience_summary()
        summary['current_strategy'] = self.current_strategy
        return summary
    
    def save_learning(self, directory: str):
        """保存学习数据"""
        import os
        os.makedirs(directory, exist_ok=True)
        file_path = os.path.join(directory, f"{self.agent_id}_learning.json")
        self.learning_manager.save_experiences(file_path)
    
    def load_learning(self, directory: str):
        """加载学习数据"""
        import os
        file_path = os.path.join(directory, f"{self.agent_id}_learning.json")
        if os.path.exists(file_path):
            self.learning_manager.load_experiences(file_path)

# 全局学习管理器
class GlobalLearningManager:
    """全局学习管理器"""
    
    def __init__(self):
        """初始化全局学习管理器"""
        self.agent_learning_managers = {}
        self.shared_experiences = []
        self.logger = logging.getLogger('learning.global_manager')
        self.logger.setLevel(logging.INFO)
    
    def get_learning_manager(self, agent_id: str) -> LearningManager:
        """获取智能体的学习管理器"""
        if agent_id not in self.agent_learning_managers:
            self.agent_learning_managers[agent_id] = LearningManager(agent_id)
        return self.agent_learning_managers[agent_id]
    
    def share_experience(self, experience: Experience):
        """共享经验"""
        self.shared_experiences.append(experience)
        self.logger.info(f"Shared experience from agent {experience.agent_id}")
    
    def get_shared_experiences(self, limit: int = 50) -> List[Experience]:
        """获取共享经验"""
        return sorted(self.shared_experiences, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def transfer_learning(self, source_agent_id: str, target_agent_id: str):
        """转移学习"""
        if source_agent_id not in self.agent_learning_managers:
            self.logger.warning(f"Source agent {source_agent_id} not found")
            return
        
        source_manager = self.agent_learning_managers[source_agent_id]
        target_manager = self.get_learning_manager(target_agent_id)
        
        # 转移经验
        source_experiences = source_manager.get_recent_experiences(20)
        for experience in source_experiences:
            # 创建转移的经验
            transferred_experience = Experience(
                agent_id=target_agent_id,
                action=experience.action,
                context=experience.context,
                result=experience.result,
                feedback=experience.feedback
            )
            transferred_experience.value = experience.value * 0.8  # 转移经验的价值稍微降低
            
            target_manager.experiences.append(transferred_experience)
        
        # 转移参数
        for skill, level in source_manager.params['skill_levels'].items():
            if skill not in target_manager.params['skill_levels'] or level > target_manager.params['skill_levels'][skill]:
                target_manager.params['skill_levels'][skill] = level * 0.9  # 稍微降低转移的技能水平
        
        self.logger.info(f"Transferred learning from {source_agent_id} to {target_agent_id}")
    
    def get_global_summary(self) -> Dict[str, Any]:
        """获取全局学习摘要"""
        agent_summaries = {}
        for agent_id, manager in self.agent_learning_managers.items():
            agent_summaries[agent_id] = manager.get_experience_summary()
        
        return {
            'total_agents': len(self.agent_learning_managers),
            'total_shared_experiences': len(self.shared_experiences),
            'agent_summaries': agent_summaries
        }

# 全局学习管理器实例
global_learning_manager = GlobalLearningManager()
