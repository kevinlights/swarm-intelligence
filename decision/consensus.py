# 共识算法

import logging
import asyncio
import sys
import os
from typing import Dict, Any, List, Optional

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import DECISION_CONFIG

class ConsensusAlgorithm:
    """共识算法基类"""
    
    def __init__(self):
        """初始化共识算法"""
        self.logger = logging.getLogger('decision.consensus')
        self.logger.setLevel(logging.INFO)
        self.votes = {}
        self.decision_timeout = DECISION_CONFIG['decision_timeout']
        self.max_rounds = DECISION_CONFIG['max_rounds']
    
    async def reach_consensus(self, topic: str, options: List[Any], agents: List[str]) -> Optional[Dict[str, Any]]:
        """达成共识"""
        raise NotImplementedError
    
    def add_vote(self, agent_id: str, vote: Any):
        """添加投票"""
        self.votes[agent_id] = vote
    
    def get_votes(self) -> Dict[str, Any]:
        """获取所有投票"""
        return self.votes.copy()
    
    def reset(self):
        """重置投票"""
        self.votes.clear()

class MajorityVoteConsensus(ConsensusAlgorithm):
    """多数投票共识算法"""
    
    def __init__(self):
        """初始化多数投票共识算法"""
        super().__init__()
        self.voting_threshold = DECISION_CONFIG['voting_threshold']
    
    async def reach_consensus(self, topic: str, options: List[Any], agents: List[str]) -> Optional[Dict[str, Any]]:
        """达成共识"""
        self.logger.info(f"Starting majority vote consensus on topic: {topic}")
        self.logger.info(f"Options: {options}")
        self.logger.info(f"Agents: {agents}")
        
        start_time = asyncio.get_event_loop().time()
        rounds = 0
        
        while asyncio.get_event_loop().time() - start_time < self.decision_timeout and rounds < self.max_rounds:
            rounds += 1
            self.logger.info(f"Consensus round {rounds}")
            
            # 检查是否有足够的投票
            if len(self.votes) < len(agents):
                self.logger.info(f"Waiting for more votes. Got {len(self.votes)} of {len(agents)}")
                await asyncio.sleep(1)
                continue
            
            # 计算投票结果
            vote_counts = {}
            for vote in self.votes.values():
                if vote in vote_counts:
                    vote_counts[vote] += 1
                else:
                    vote_counts[vote] = 1

            # 找出得票最多的选项
            max_votes = 0
            winning_option = None
            for option, count in vote_counts.items():
                if count > max_votes:
                    max_votes = count
                    winning_option = option
            
            # 检查是否达到阈值
            vote_ratio = max_votes / len(self.votes)
            self.logger.info(f"Vote results: {vote_counts}")
            self.logger.info(f"Winning option: {winning_option} with {vote_ratio:.2f} ratio")
            
            if vote_ratio >= self.voting_threshold:
                decision = {
                    'topic': topic,
                    'result': winning_option,
                    'votes': self.votes,
                    'vote_counts': vote_counts,
                    'vote_ratio': vote_ratio,
                    'rounds': rounds,
                    'consensus_algorithm': 'majority_vote'
                }
                
                self.logger.info(f"Consensus reached: {decision}")
                return decision
            
            # 重置投票，开始新一轮
            self.reset()
            await asyncio.sleep(2)
        
        self.logger.warning(f"Consensus not reached within timeout or max rounds")
        return None

class UnanimousConsensus(ConsensusAlgorithm):
    """ unanimity共识算法"""
    
    async def reach_consensus(self, topic: str, options: List[Any], agents: List[str]) -> Optional[Dict[str, Any]]:
        """达成共识"""
        self.logger.info(f"Starting unanimous consensus on topic: {topic}")
        
        start_time = asyncio.get_event_loop().time()
        rounds = 0
        
        while asyncio.get_event_loop().time() - start_time < self.decision_timeout and rounds < self.max_rounds:
            rounds += 1
            
            # 检查是否有足够的投票
            if len(self.votes) < len(agents):
                await asyncio.sleep(1)
                continue
            
            # 检查是否所有投票都相同
            votes_values = list(self.votes.values())
            if len(set(votes_values)) == 1:
                winning_option = votes_values[0]
                
                decision = {
                    'topic': topic,
                    'result': winning_option,
                    'votes': self.votes,
                    'rounds': rounds,
                    'consensus_algorithm': 'unanimous'
                }
                
                self.logger.info(f"Unanimous consensus reached: {decision}")
                return decision
            
            # 重置投票，开始新一轮
            self.reset()
            await asyncio.sleep(2)
        
        self.logger.warning(f"Unanimous consensus not reached")
        return None

class WeightedVoteConsensus(ConsensusAlgorithm):
    """加权投票共识算法"""
    
    def __init__(self):
        """初始化加权投票共识算法"""
        super().__init__()
        self.agent_weights = {}
    
    def set_agent_weights(self, weights: Dict[str, float]):
        """设置智能体权重"""
        self.agent_weights = weights
    
    async def reach_consensus(self, topic: str, options: List[Any], agents: List[str]) -> Optional[Dict[str, Any]]:
        """达成共识"""
        self.logger.info(f"Starting weighted vote consensus on topic: {topic}")
        
        start_time = asyncio.get_event_loop().time()
        rounds = 0
        
        while asyncio.get_event_loop().time() - start_time < self.decision_timeout and rounds < self.max_rounds:
            rounds += 1
            
            # 检查是否有足够的投票
            if len(self.votes) < len(agents):
                await asyncio.sleep(1)
                continue
            
            # 计算加权投票结果
            weighted_counts = {}
            total_weight = 0
            
            for agent_id, vote in self.votes.items():
                weight = self.agent_weights.get(agent_id, 1.0)
                total_weight += weight
                
                if vote in weighted_counts:
                    weighted_counts[vote] += weight
                else:
                    weighted_counts[vote] = weight
            
            # 找出加权得票最多的选项
            max_weight = 0
            winning_option = None
            for option, weight in weighted_counts.items():
                if weight > max_weight:
                    max_weight = weight
                    winning_option = option
            
            # 检查是否达到阈值
            weight_ratio = max_weight / total_weight if total_weight > 0 else 0
            
            if weight_ratio >= self.voting_threshold:
                decision = {
                    'topic': topic,
                    'result': winning_option,
                    'votes': self.votes,
                    'weighted_counts': weighted_counts,
                    'weight_ratio': weight_ratio,
                    'rounds': rounds,
                    'consensus_algorithm': 'weighted_vote'
                }
                
                self.logger.info(f"Weighted consensus reached: {decision}")
                return decision
            
            # 重置投票，开始新一轮
            self.reset()
            await asyncio.sleep(2)
        
        self.logger.warning(f"Weighted consensus not reached")
        return None

class EvidenceBasedConsensus(ConsensusAlgorithm):
    """基于证据的共识算法"""
    
    def __init__(self):
        super().__init__()
        self.agent_expertise = {}  # 智能体专业程度
        self.evidence_weights = {}  # 证据权重
        self.voting_threshold = DECISION_CONFIG['voting_threshold']
    
    def set_agent_expertise(self, expertise: Dict[str, float]):
        """设置智能体专业程度"""
        self.agent_expertise = expertise
    
    async def reach_consensus(self, topic: str, options: List[Any], agents: List[str]) -> Optional[Dict[str, Any]]:
        """达成共识（基于证据）"""
        self.logger.info(f"Starting evidence-based consensus on topic: {topic}")
        
        start_time = asyncio.get_event_loop().time()
        rounds = 0
        
        while asyncio.get_event_loop().time() - start_time < self.decision_timeout and rounds < self.max_rounds:
            rounds += 1
            self.logger.info(f"Consensus round {rounds}")
            
            # 检查是否有足够的投票
            if len(self.votes) < len(agents):
                self.logger.info(f"Waiting for more votes. Got {len(self.votes)} of {len(agents)}")
                await asyncio.sleep(1)
                continue
            
            # 计算加权投票结果（考虑专业程度）
            weighted_counts = {}
            total_weight = 0
            
            for agent_id, vote in self.votes.items():
                # 获取智能体专业程度（默认为1.0）
                expertise = self.agent_expertise.get(agent_id, 1.0)
                weight = expertise
                
                # 累加权重
                total_weight += weight
                
                if vote in weighted_counts:
                    weighted_counts[vote] += weight
                else:
                    weighted_counts[vote] = weight
            
            # 找出加权得票最多的选项
            max_weight = 0
            winning_option = None
            for option, weight in weighted_counts.items():
                if weight > max_weight:
                    max_weight = weight
                    winning_option = option
            
            # 检查是否达到阈值
            weight_ratio = max_weight / total_weight if total_weight > 0 else 0
            
            if weight_ratio >= self.voting_threshold:
                decision = {
                    'topic': topic,
                    'result': winning_option,
                    'votes': self.votes,
                    'weighted_counts': weighted_counts,
                    'weight_ratio': weight_ratio,
                    'rounds': rounds,
                    'consensus_algorithm': 'evidence_based'
                }
                self.logger.info(f"Evidence-based consensus reached: {decision}")
                return decision
            
            # 重置投票，开始新一轮
            self.reset()
            await asyncio.sleep(2)
        
        self.logger.warning("Evidence-based consensus not reached")
        return None

# 共识算法工厂类
class ConsensusAlgorithmFactory:
    """共识算法工厂，用于创建不同类型的共识算法"""
    
    @staticmethod
    def create_algorithm(algorithm_type: str = 'majority_vote') -> ConsensusAlgorithm:
        """创建共识算法"""
        if algorithm_type == 'majority_vote':
            return MajorityVoteConsensus()
        elif algorithm_type == 'unanimous':
            return UnanimousConsensus()
        elif algorithm_type == 'weighted_vote':
            return WeightedVoteConsensus()
        elif algorithm_type == 'evidence_based':
            return EvidenceBasedConsensus()
        else:
            return MajorityVoteConsensus()
