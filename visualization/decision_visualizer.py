# 决策过程可视化

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Any

class DecisionVisualizer:
    """决策可视化器"""
    
    def __init__(self):
        """初始化决策可视化器"""
        self.decision_history = []
    
    def visualize_decision_history(self, decisions: List[Any]):
        """可视化决策历史"""
        if not decisions:
            return None
        
        # 准备决策数据
        decision_data = []
        for decision in decisions:
            decision_data.append({
                'timestamp': decision.timestamp,
                'topic': decision.topic,
                'algorithm': decision.algorithm,
                'winner': decision.winner,
                'votes': sum(decision.votes.values()),
                'confidence': decision.confidence
            })
        
        df = pd.DataFrame(decision_data)
        
        # 决策时间序列
        fig1 = px.line(
            df,
            x='timestamp',
            y='votes',
            color='algorithm',
            title="Decision Votes Over Time",
            hover_data=['topic', 'winner', 'confidence']
        )
        
        # 决策结果分布
        fig2 = px.pie(
            names=df['winner'].value_counts().index,
            values=df['winner'].value_counts().values,
            title="Decision Results Distribution"
        )
        
        # 决策算法使用情况
        fig3 = px.bar(
            x=df['algorithm'].value_counts().index,
            y=df['algorithm'].value_counts().values,
            title="Decision Algorithm Usage"
        )
        
        return fig1, fig2, fig3
    
    def visualize_voting_process(self, votes: Dict[str, str], options: List[str]):
        """可视化投票过程"""
        # 准备投票数据
        vote_data = []
        for agent, vote in votes.items():
            vote_data.append({
                'Agent': agent,
                'Vote': vote
            })
        
        df = pd.DataFrame(vote_data)
        
        # 投票结果柱状图
        fig1 = px.bar(
            df,
            x='Vote',
            y='Agent',
            color='Vote',
            title="Voting Results",
            barmode='group'
        )
        
        # 投票分布饼图
        vote_counts = df['Vote'].value_counts()
        fig2 = px.pie(
            names=vote_counts.index,
            values=vote_counts.values,
            title="Vote Distribution"
        )
        
        # 投票热图
        vote_matrix = []
        for agent in df['Agent'].unique():
            agent_votes = {'Agent': agent}
            for option in options:
                agent_votes[option] = 1 if option in df[df['Agent'] == agent]['Vote'].values else 0
            vote_matrix.append(agent_votes)
        
        df_matrix = pd.DataFrame(vote_matrix)
        
        fig3 = px.imshow(
            df_matrix.drop('Agent', axis=1).values,
            x=options,
            y=df_matrix['Agent'],
            title="Voting Matrix"
        )
        
        return fig1, fig2, fig3
    
    def visualize_consensus_formation(self, consensus_data: Dict[str, Any]):
        """可视化共识形成过程"""
        # 准备共识数据
        rounds = consensus_data.get('rounds', [])
        
        if not rounds:
            return None
        
        # 准备数据
        round_data = []
        for i, round_info in enumerate(rounds):
            for option, support in round_info['support'].items():
                round_data.append({
                    'Round': i + 1,
                    'Option': option,
                    'Support': support,
                    'Total Agents': round_info['total_agents']
                })
        
        df = pd.DataFrame(round_data)
        
        # 共识形成过程折线图
        fig = px.line(
            df,
            x='Round',
            y='Support',
            color='Option',
            title="Consensus Formation Process",
            hover_data=['Total Agents']
        )
        
        # 添加支持率阈值线
        fig.add_hline(
            y=df['Total Agents'].max() * 0.6,
            line_dash="dash",
            line_color="red",
            annotation_text="Consensus Threshold (60%)"
        )
        
        return fig
    
    def visualize_decision_quality(self, quality_metrics: Dict[str, Any]):
        """可视化决策质量评估"""
        # 准备质量数据
        quality_data = []
        for metric, value in quality_metrics.items():
            quality_data.append({
                'Metric': metric,
                'Value': value
            })
        
        df = pd.DataFrame(quality_data)
        
        # 决策质量雷达图
        fig1 = px.line_polar(
            df,
            r='Value',
            theta='Metric',
            line_close=True,
            title="Decision Quality Metrics"
        )
        
        # 决策质量柱状图
        fig2 = px.bar(
            df,
            x='Metric',
            y='Value',
            title="Decision Quality Assessment",
            color='Value',
            color_continuous_scale='Viridis'
        )
        
        return fig1, fig2
    
    def visualize_decision_comparison(self, decisions: List[Any], algorithms: List[str]):
        """可视化不同算法的决策比较"""
        if not decisions:
            return None
        
        # 准备比较数据
        comparison_data = []
        for decision in decisions:
            if decision.algorithm in algorithms:
                comparison_data.append({
                    'Algorithm': decision.algorithm,
                    'Topic': decision.topic,
                    'Confidence': decision.confidence,
                    'Votes': sum(decision.votes.values()),
                    'Time': decision.timestamp
                })
        
        df = pd.DataFrame(comparison_data)
        
        # 算法性能比较
        fig = px.box(
            df,
            x='Algorithm',
            y='Confidence',
            title="Decision Algorithm Performance Comparison",
            points="all"
        )
        
        return fig