# 投票系统

import logging
from typing import Dict, Any, List, Optional

class VotingSystem:
    """投票系统基类"""
    
    def __init__(self):
        """初始化投票系统"""
        self.logger = logging.getLogger('decision.voting')
        self.logger.setLevel(logging.INFO)
        self.votes = {}
        self.topic = None
        self.options = []
    
    def start_vote(self, topic: str, options: List[Any]):
        """开始投票"""
        self.topic = topic
        self.options = options
        self.votes.clear()
        self.logger.info(f"Started vote on topic: {topic}")
        self.logger.info(f"Options: {options}")
    
    def cast_vote(self, agent_id: str, vote: Any) -> bool:
        """投票"""
        if not self.topic:
            self.logger.error("No active vote")
            return False
        
        if vote not in self.options:
            self.logger.error(f"Invalid vote: {vote} not in options {self.options}")
            return False
        
        self.votes[agent_id] = vote
        self.logger.info(f"Agent {agent_id} voted for: {vote}")
        return True
    
    def get_votes(self) -> Dict[str, Any]:
        """获取所有投票"""
        return self.votes.copy()
    
    def get_vote_count(self) -> int:
        """获取投票数量"""
        return len(self.votes)
    
    def get_results(self) -> Dict[str, Any]:
        """获取投票结果"""
        raise NotImplementedError
    
    def is_vote_complete(self) -> bool:
        """检查投票是否完成"""
        raise NotImplementedError
    
    def end_vote(self) -> Dict[str, Any]:
        """结束投票"""
        results = self.get_results()
        self.logger.info(f"Vote ended. Results: {results}")
        return results

class SimpleVotingSystem(VotingSystem):
    """简单投票系统"""
    
    def __init__(self, required_votes: Optional[int] = None):
        """初始化简单投票系统"""
        super().__init__()
        self.required_votes = required_votes
    
    def get_results(self) -> Dict[str, Any]:
        """获取投票结果"""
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
        
        return {
            'topic': self.topic,
            'options': self.options,
            'votes': self.votes,
            'vote_counts': vote_counts,
            'winning_option': winning_option,
            'winning_votes': max_votes,
            'total_votes': len(self.votes)
        }
    
    def is_vote_complete(self) -> bool:
        """检查投票是否完成"""
        if self.required_votes is None:
            return False
        
        return len(self.votes) >= self.required_votes

class RankedChoiceVotingSystem(VotingSystem):
    """排序选择投票系统"""
    
    def get_results(self) -> Dict[str, Any]:
        """获取投票结果"""
        # 计算第一轮投票
        first_round_votes = {}
        for vote in self.votes.values():
            # 投票应该是排序的选项列表
            if isinstance(vote, list) and vote:
                first_choice = vote[0]
                if first_choice in first_round_votes:
                    first_round_votes[first_choice] += 1
                else:
                    first_round_votes[first_choice] = 1
        
        # 找出得票最多的选项
        max_votes = 0
        winning_option = None
        for option, count in first_round_votes.items():
            if count > max_votes:
                max_votes = count
                winning_option = option
        
        return {
            'topic': self.topic,
            'options': self.options,
            'votes': self.votes,
            'first_round_votes': first_round_votes,
            'winning_option': winning_option,
            'winning_votes': max_votes,
            'total_votes': len(self.votes)
        }
    
    def is_vote_complete(self) -> bool:
        """检查投票是否完成"""
        # 简单实现，实际应该根据具体规则判断
        return len(self.votes) > 0

class ApprovalVotingSystem(VotingSystem):
    """批准投票系统"""
    
    def get_results(self) -> Dict[str, Any]:
        """获取投票结果"""
        # 计算批准投票结果
        approval_counts = {}
        for vote in self.votes.values():
            # 投票应该是批准的选项列表
            if isinstance(vote, list):
                for approved_option in vote:
                    if approved_option in approval_counts:
                        approval_counts[approved_option] += 1
                    else:
                        approval_counts[approved_option] = 1
        
        # 找出获得最多批准的选项
        max_approvals = 0
        winning_option = None
        for option, count in approval_counts.items():
            if count > max_approvals:
                max_approvals = count
                winning_option = option
        
        return {
            'topic': self.topic,
            'options': self.options,
            'votes': self.votes,
            'approval_counts': approval_counts,
            'winning_option': winning_option,
            'winning_approvals': max_approvals,
            'total_votes': len(self.votes)
        }
    
    def is_vote_complete(self) -> bool:
        """检查投票是否完成"""
        # 简单实现
        return len(self.votes) > 0

# 投票系统工厂类
class VotingSystemFactory:
    """投票系统工厂，用于创建不同类型的投票系统"""
    
    @staticmethod
    def create_voting_system(voting_type: str = 'simple', **kwargs) -> VotingSystem:
        """创建投票系统"""
        if voting_type == 'simple':
            return SimpleVotingSystem(**kwargs)
        elif voting_type == 'ranked_choice':
            return RankedChoiceVotingSystem(**kwargs)
        elif voting_type == 'approval':
            return ApprovalVotingSystem(**kwargs)
        else:
            return SimpleVotingSystem(**kwargs)
