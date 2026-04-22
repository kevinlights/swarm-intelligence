# 决策评估

import logging
import time
from typing import Dict, Any, List, Optional

class DecisionEvaluation:
    """决策评估基类"""
    
    def __init__(self):
        """初始化决策评估"""
        self.logger = logging.getLogger('decision.evaluation')
        self.logger.setLevel(logging.INFO)
        self.decisions = []
    
    def evaluate_decision(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """评估决策"""
        raise NotImplementedError
    
    def add_decision(self, decision: Dict[str, Any]):
        """添加决策"""
        self.decisions.append(decision)
    
    def get_decisions(self) -> List[Dict[str, Any]]:
        """获取所有决策"""
        return self.decisions.copy()
    
    def reset(self):
        """重置决策"""
        self.decisions.clear()

class BasicDecisionEvaluation(DecisionEvaluation):
    """基本决策评估"""
    
    def evaluate_decision(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """评估决策"""
        evaluation = {
            'decision_id': decision.get('decision_id', str(time.time())),
            'topic': decision.get('topic'),
            'result': decision.get('result'),
            'evaluation_time': time.time(),
            'metrics': {}
        }
        
        # 评估决策质量
        evaluation['metrics']['vote_ratio'] = decision.get('vote_ratio', 0)
        evaluation['metrics']['rounds'] = decision.get('rounds', 0)
        evaluation['metrics']['consensus_algorithm'] = decision.get('consensus_algorithm', 'unknown')
        
        # 评估决策速度
        if 'start_time' in decision and 'end_time' in decision:
            evaluation['metrics']['decision_time'] = decision['end_time'] - decision['start_time']
        
        # 评估决策一致性
        vote_counts = decision.get('vote_counts', {})
        if vote_counts:
            max_votes = max(vote_counts.values())
            total_votes = sum(vote_counts.values())
            evaluation['metrics']['consistency'] = max_votes / total_votes if total_votes > 0 else 0
        
        # 评估决策完整性
        if 'options' in decision and 'result' in decision:
            evaluation['metrics']['valid_result'] = decision['result'] in decision['options']
        
        self.logger.info(f"Decision evaluated: {evaluation}")
        return evaluation

class AdvancedDecisionEvaluation(DecisionEvaluation):
    """高级决策评估"""
    
    def __init__(self):
        """初始化高级决策评估"""
        super().__init__()
        self.historical_decisions = []
    
    def evaluate_decision(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """评估决策"""
        # 基础评估
        evaluation = BasicDecisionEvaluation().evaluate_decision(decision)
        
        # 高级评估指标
        advanced_metrics = {
            'diversity': self._calculate_diversity(decision),
            'robustness': self._calculate_robustness(decision),
            'quality_score': self._calculate_quality_score(evaluation['metrics'])
        }
        
        evaluation['metrics'].update(advanced_metrics)
        
        # 与历史决策比较
        if self.historical_decisions:
            evaluation['metrics']['historical_comparison'] = self._compare_with_history(decision)
        
        # 添加到历史决策
        self.historical_decisions.append(decision)
        
        self.logger.info(f"Advanced decision evaluation: {evaluation}")
        return evaluation
    
    def _calculate_diversity(self, decision: Dict[str, Any]) -> float:
        """计算决策多样性"""
        vote_counts = decision.get('vote_counts', {})
        if not vote_counts:
            return 0
        
        # 计算香农熵
        import math
        total_votes = sum(vote_counts.values())
        entropy = 0
        
        for count in vote_counts.values():
            probability = count / total_votes
            entropy -= probability * math.log2(probability)
        
        # 归一化
        max_entropy = math.log2(len(vote_counts))
        return entropy / max_entropy if max_entropy > 0 else 0
    
    def _calculate_robustness(self, decision: Dict[str, Any]) -> float:
        """计算决策稳健性"""
        # 基于投票比例和轮数计算稳健性
        vote_ratio = decision.get('vote_ratio', 0)
        rounds = decision.get('rounds', 1)
        
        # 稳健性得分 = 投票比例 * (1 / 轮数)
        robustness = vote_ratio * (1 / rounds)
        return min(robustness, 1.0)
    
    def _calculate_quality_score(self, metrics: Dict[str, Any]) -> float:
        """计算决策质量得分"""
        # 加权计算质量得分
        weights = {
            'vote_ratio': 0.4,
            'consistency': 0.3,
            'robustness': 0.2,
            'diversity': 0.1
        }
        
        score = 0
        total_weight = 0
        
        for metric, weight in weights.items():
            if metric in metrics:
                score += metrics[metric] * weight
                total_weight += weight
        
        return score / total_weight if total_weight > 0 else 0
    
    def _compare_with_history(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """与历史决策比较"""
        topic = decision.get('topic')
        historical_decisions = [d for d in self.historical_decisions if d.get('topic') == topic]
        
        if not historical_decisions:
            return {'has_history': False}
        
        # 计算历史平均投票比例
        avg_vote_ratio = sum(d.get('vote_ratio', 0) for d in historical_decisions) / len(historical_decisions)
        current_vote_ratio = decision.get('vote_ratio', 0)
        
        # 计算历史平均决策时间
        avg_decision_time = 0
        count = 0
        for d in historical_decisions:
            if 'start_time' in d and 'end_time' in d:
                avg_decision_time += d['end_time'] - d['start_time']
                count += 1
        
        if count > 0:
            avg_decision_time /= count
        
        return {
            'has_history': True,
            'historical_count': len(historical_decisions),
            'avg_historical_vote_ratio': avg_vote_ratio,
            'current_vote_ratio': current_vote_ratio,
            'vote_ratio_change': current_vote_ratio - avg_vote_ratio,
            'avg_historical_decision_time': avg_decision_time
        }

class TaskPerformanceEvaluation(DecisionEvaluation):
    """任务性能评估"""
    
    def evaluate_decision(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """评估决策"""
        evaluation = BasicDecisionEvaluation().evaluate_decision(decision)
        
        # 任务相关评估指标
        task_metrics = {
            'task_completion': 0,
            'task_quality': 0,
            'resource_usage': 0
        }
        
        # 评估任务完成情况
        if 'task_results' in decision:
            task_results = decision['task_results']
            completed_tasks = sum(1 for result in task_results if result.get('status') == 'completed')
            total_tasks = len(task_results)
            task_metrics['task_completion'] = completed_tasks / total_tasks if total_tasks > 0 else 0
        
        # 评估任务质量
        if 'task_quality_scores' in decision:
            quality_scores = decision['task_quality_scores']
            task_metrics['task_quality'] = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        # 评估资源使用
        if 'resource_usage' in decision:
            task_metrics['resource_usage'] = decision['resource_usage']
        
        evaluation['metrics'].update(task_metrics)
        
        self.logger.info(f"Task performance evaluation: {evaluation}")
        return evaluation

# 评估工厂类
class EvaluationFactory:
    """评估工厂，用于创建不同类型的评估器"""
    
    @staticmethod
    def create_evaluator(evaluation_type: str = 'basic') -> DecisionEvaluation:
        """创建评估器"""
        if evaluation_type == 'basic':
            return BasicDecisionEvaluation()
        elif evaluation_type == 'advanced':
            return AdvancedDecisionEvaluation()
        elif evaluation_type == 'task':
            return TaskPerformanceEvaluation()
        else:
            return BasicDecisionEvaluation()
