# 智能体管理器

import asyncio
import logging
import sys
import os
import time
from typing import Dict, List, Optional, Any

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.agent import Agent
from agents.agent_factory import AgentFactory
from communication.network import CommunicationNetwork
from config import AGENT_CONFIG, SYSTEM_CONFIG

class AgentManager:
    """智能体管理器，负责管理智能体群体"""
    
    def __init__(self):
        """初始化智能体管理器"""
        self.logger = logging.getLogger('agent.manager')
        self.logger.setLevel(logging.INFO)
        self.agent_factory = AgentFactory()
        self.agents = {}  # agent_id -> Agent
        self.communication_network = None
        self.running = False
        self.agent_tasks = {}  # agent_id -> task
        self.thought_records = {}  # agent_id -> list of thought records
        self.vote_records = {}  # task_id -> list of vote records
        self.task_results = {}  # task_id -> task result
    
    def set_communication_network(self, network: CommunicationNetwork):
        """设置通信网络"""
        self.communication_network = network
    
    def add_agent(self, agent: Agent):
        """添加智能体"""
        if agent.agent_id in self.agents:
            self.logger.warning(f"Agent {agent.agent_id} already exists")
            return False
        
        # 初始化智能体
        agent.initialize(self.communication_network)
        self.agents[agent.agent_id] = agent
        self.logger.info(f"Added agent: {agent.name}")
        return True
    
    def remove_agent(self, agent_id: str):
        """移除智能体"""
        if agent_id not in self.agents:
            self.logger.warning(f"Agent {agent_id} not found")
            return False
        
        agent = self.agents.pop(agent_id)
        asyncio.create_task(agent.shutdown())
        
        # 取消智能体任务
        if agent_id in self.agent_tasks:
            task = self.agent_tasks.pop(agent_id)
            task.cancel()
        
        self.logger.info(f"Removed agent: {agent.name}")
        return True
    
    def create_and_add_agents(self, count: int, agent_type: str = 'general', **kwargs) -> List[Agent]:
        """创建并添加智能体"""
        agents = self.agent_factory.create_agent_batch(count, agent_type, **kwargs)
        
        for agent in agents:
            self.add_agent(agent)
        
        return agents
    
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """获取智能体"""
        return self.agents.get(agent_id)
    
    def get_all_agents(self) -> List[Agent]:
        """获取所有智能体"""
        return list(self.agents.values())
    
    def get_agents_by_role(self, role: str) -> List[Agent]:
        """按角色获取智能体"""
        return [agent for agent in self.agents.values() if agent.role == role]
    
    def get_agent_count(self) -> int:
        """获取智能体数量"""
        return len(self.agents)
    
    async def start_all_agents(self):
        """启动所有智能体"""
        if self.running:
            self.logger.warning("Agents are already running")
            return
        
        self.running = True
        self.logger.info(f"Starting {len(self.agents)} agents")
        
        for agent_id, agent in self.agents.items():
            task = asyncio.create_task(agent.run())
            self.agent_tasks[agent_id] = task
    
    async def stop_all_agents(self):
        """停止所有智能体"""
        if not self.running:
            self.logger.warning("Agents are not running")
            return
        
        self.running = False
        self.logger.info(f"Stopping {len(self.agents)} agents")
        
        # 取消所有智能体任务
        for agent_id, task in self.agent_tasks.items():
            task.cancel()
        
        # 等待任务完成
        try:
            await asyncio.gather(*self.agent_tasks.values(), return_exceptions=True)
        except Exception as e:
            self.logger.error(f"Error stopping agents: {e}")
        
        self.agent_tasks.clear()
    
    async def shutdown(self):
        """关闭管理器"""
        await self.stop_all_agents()
        
        # 关闭所有智能体
        for agent_id, agent in self.agents.items():
            await agent.shutdown()
        
        self.agents.clear()
        self.logger.info("Agent manager shutdown")
    
    def get_agent_states(self) -> Dict[str, Dict[str, Any]]:
        """获取所有智能体状态"""
        states = {}
        for agent_id, agent in self.agents.items():
            states[agent_id] = agent.get_state()
        return states
    
    def monitor_agents(self) -> Dict[str, Any]:
        """监控智能体状态"""
        active_count = sum(1 for agent in self.agents.values() if agent.is_active())
        total_count = len(self.agents)
        
        states = {}
        for agent in self.agents.values():
            state = agent.get_state()
            if state['state'] not in states:
                states[state['state']] = 0
            states[state['state']] += 1
        
        return {
            'total_agents': total_count,
            'active_agents': active_count,
            'states': states,
            'average_uptime': sum(time.time() - agent.created_at for agent in self.agents.values()) / total_count if total_count > 0 else 0
        }
    
    async def broadcast_message(self, content: Dict[str, Any], message_type: str = 'info'):
        """广播消息给所有智能体"""
        if not self.communication_network:
            self.logger.error("Communication network not initialized")
            return False
        
        for agent_id in self.agents:
            try:
                await self.agents[agent_id].send_message('broadcast', content, message_type)
            except Exception as e:
                self.logger.error(f"Failed to send broadcast message to {agent_id}: {e}")
        
        return True
    
    async def coordinate_agents(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """协调智能体执行任务"""
        # 这里实现协调逻辑
        # 1. 分析任务需求
        # 2. 选择合适的智能体
        # 3. 分配子任务
        # 4. 监控执行进度
        # 5. 汇总结果
        
        task_name = task.get('name', 'unnamed')
        task_id = task.get('task_id', str(time.time()))
        
        self.logger.info(f"Coordinating agents for task: {task_name}")
        
        # 初始化任务结果
        self.task_results[task_id] = {
            'task': task,
            'status': 'in_progress',
            'agent_responses': {},
            'votes': {},
            'final_decision': None,
            'start_time': time.time()
        }
        
        # 1. 向所有智能体发送任务
        results = {}
        for agent_id, agent in self.agents.items():
            try:
                # 向每个智能体发送任务
                await agent.send_message(agent_id, {
                    'type': 'task',
                    'task': task
                })
                results[agent_id] = {'status': 'sent'}
                
                # 记录智能体响应
                self.task_results[task_id]['agent_responses'][agent_id] = {
                    'status': 'sent',
                    'timestamp': time.time()
                }
            except Exception as e:
                self.logger.error(f"Failed to send task to {agent_id}: {e}")
                results[agent_id] = {'status': 'failed', 'error': str(e)}
                self.task_results[task_id]['agent_responses'][agent_id] = {
                    'status': 'failed',
                    'error': str(e),
                    'timestamp': time.time()
                }
        
        # 2. 模拟投票过程（用于演示）
        await self._simulate_voting(task_id, task)
        
        return results
    
    async def iterative_decision(self, task: Dict[str, Any], rounds: int = 3) -> Dict[str, Any]:
        """多轮迭代决策"""
        task_id = task.get('task_id', str(time.time()))
        self.logger.info(f"Starting iterative decision for task: {task.get('name')}")
        
        # 初始化任务结果
        self.task_results[task_id] = {
            'task': task,
            'status': 'in_progress',
            'rounds': [],
            'final_decision': None,
            'start_time': time.time()
        }
        
        # 多轮迭代
        for round_num in range(rounds):
            self.logger.info(f"Decision round {round_num + 1}")
            
            # 1. 向智能体发送任务，收集初始推理
            round_results = await self._collect_agent_reasoning(task_id, task, round_num)
            
            # 2. 共享推理结果，让智能体基于他人的推理调整自己的观点
            await self._share_reasoning(task_id, round_results)
            
            # 3. 收集最终投票
            round_votes = await self._collect_agent_votes(task_id, task, round_num)
            
            # 记录本轮结果
            self.task_results[task_id]['rounds'].append({
                'round': round_num + 1,
                'results': round_results,
                'votes': round_votes
            })
        
        # 4. 基于多轮结果做出最终决策
        final_decision = self._compute_final_decision(task_id)
        self.task_results[task_id]['final_decision'] = final_decision
        self.task_results[task_id]['status'] = 'completed'
        
        return self.task_results[task_id]
    
    async def _collect_agent_reasoning(self, task_id: str, task: Dict[str, Any], round_num: int):
        """收集智能体推理"""
        results = {}
        for agent_id, agent in self.agents.items():
            try:
                # 构建推理提示
                prompt = f"""
                Round {round_num + 1}: Analyze the following task in detail.
                Task: {task.get('name')}
                Description: {task.get('description')}
                Please provide your reasoning process and conclusion.
                """
                # 调用智能体思考
                reasoning = await agent.think(prompt)
                results[agent_id] = {
                    'reasoning': reasoning,
                    'timestamp': time.time()
                }
            except Exception as e:
                self.logger.error(f"Error collecting reasoning from {agent_id}: {e}")
                results[agent_id] = {
                    'reasoning': f"Error: {e}",
                    'timestamp': time.time()
                }
        return results
    
    async def _share_reasoning(self, task_id: str, round_results: Dict[str, Dict]):
        """共享推理结果"""
        # 构建共享信息
        shared_info = "Past experience:\n"
        for agent_id, result in round_results.items():
            shared_info += f"- Agent {agent_id}: {result.get('reasoning', '')}\n"
        
        # 向所有智能体发送共享信息
        for agent_id, agent in self.agents.items():
            try:
                await agent.send_message(agent_id, {
                    'type': 'info',
                    'content': shared_info
                })
            except Exception as e:
                self.logger.error(f"Error sharing reasoning with {agent_id}: {e}")
    
    async def _collect_agent_votes(self, task_id: str, task: Dict[str, Any], round_num: int):
        """收集智能体投票"""
        votes = {}
        for agent_id, agent in self.agents.items():
            try:
                # 基于推理结果投票
                vote = await agent.think(f"Based on the reasoning, vote for the best solution to: {task.get('name')}")
                votes[agent_id] = vote
            except Exception as e:
                self.logger.error(f"Error collecting vote from {agent_id}: {e}")
                votes[agent_id] = "Error"
        return votes
    
    def _compute_final_decision(self, task_id: str):
        """计算最终决策"""
        # 基于多轮结果计算最终决策
        # 这里可以实现更复杂的聚合逻辑，比如多数投票、加权投票等
        rounds = self.task_results[task_id].get('rounds', [])
        if not rounds:
            return {'decision': 'No decision', 'reason': 'No rounds completed'}
        
        # 简单示例：使用最后一轮的投票结果
        final_round = rounds[-1]
        votes = final_round.get('votes', {})
        
        # 计算投票结果
        vote_counts = {}
        for vote in votes.values():
            vote_str = str(vote)
            vote_counts[vote_str] = vote_counts.get(vote_str, 0) + 1
        
        # 确定最终决策
        if vote_counts:
            winning_vote = max(vote_counts, key=vote_counts.get)
            return {
                'decision': winning_vote,
                'vote_counts': vote_counts,
                'rounds_completed': len(rounds)
            }
        else:
            return {'decision': 'No decision', 'reason': 'No votes collected'}
    
    async def _simulate_voting(self, task_id: str, task: Dict[str, Any]):
        """模拟投票过程"""
        # 初始化投票记录
        self.vote_records[task_id] = []
        
        # 模拟每个智能体投票
        for agent_id, agent in self.agents.items():
            # 生成模拟投票
            import random
            options = ['yes', 'no', 'maybe']
            vote = random.choice(options)
            
            # 记录投票
            vote_record = {
                'agent_id': agent_id,
                'agent_name': agent.name,
                'vote': vote,
                'timestamp': time.time(),
                'reason': f"Agent {agent.name} voted {vote} for task {task.get('name')}"
            }
            
            self.vote_records[task_id].append(vote_record)
            self.task_results[task_id]['votes'][agent_id] = vote
            
            # 模拟投票延迟
            await asyncio.sleep(0.5)
        
        # 计算投票结果
        vote_counts = {}
        for record in self.vote_records[task_id]:
            vote = record['vote']
            vote_counts[vote] = vote_counts.get(vote, 0) + 1
        
        # 确定最终决策
        if vote_counts.get('yes', 0) > len(self.agents) / 2:
            final_decision = 'approve'
        else:
            final_decision = 'reject'
        
        # 更新任务结果
        self.task_results[task_id]['final_decision'] = {
            'decision': final_decision,
            'vote_counts': vote_counts,
            'timestamp': time.time()
        }
        
        self.logger.info(f"Voting completed for task {task.get('name')}: {final_decision}")
