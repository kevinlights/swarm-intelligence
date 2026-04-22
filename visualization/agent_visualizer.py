# 智能体可视化

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Any

class AgentVisualizer:
    """智能体可视化器"""
    
    def __init__(self):
        """初始化智能体可视化器"""
        self.agent_history = []
    
    def add_agent_state(self, agent_state: Dict[str, Any]):
        """添加智能体状态"""
        self.agent_history.append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'agent_id': agent_state.get('agent_id'),
            'name': agent_state.get('name'),
            'state': agent_state.get('state'),
            'role': agent_state.get('role'),
            'skills': agent_state.get('skills', []),
            'memory_count': agent_state.get('memory_count', 0)
        })
    
    def visualize_agent_states(self, agents: List[Any]):
        """可视化智能体状态"""
        # 准备数据
        agent_data = []
        for agent in agents:
            state = agent.get_state()
            agent_data.append({
                'ID': agent.agent_id,
                'Name': agent.name,
                'Role': agent.role,
                'State': agent.state,
                'Skills': ', '.join(agent.skills),
                'Memory Count': len(agent.memory),
                'Last Activity': datetime.fromtimestamp(agent.last_activity).strftime("%H:%M:%S")
            })
        
        df = pd.DataFrame(agent_data)
        
        # 智能体状态分布饼图
        fig1 = px.pie(
            names=df['State'].value_counts().index,
            values=df['State'].value_counts().values,
            title="Agent States Distribution"
        )
        
        # 智能体角色分布饼图
        fig2 = px.pie(
            names=df['Role'].value_counts().index,
            values=df['Role'].value_counts().values,
            title="Agent Roles Distribution"
        )
        
        # 智能体技能雷达图
        skill_data = []
        for _, row in df.iterrows():
            skills = row['Skills'].split(', ')
            for skill in skills:
                if skill:
                    skill_data.append({
                        'Agent': row['Name'],
                        'Skill': skill,
                        'Value': 1
                    })
        
        fig3 = px.bar(
            skill_data,
            x='Skill',
            y='Value',
            color='Agent',
            title="Agent Skills Distribution",
            barmode='group'
        )
        
        return fig1, fig2, fig3
    
    def visualize_agent_history(self):
        """可视化智能体历史状态"""
        if not self.agent_history:
            return None
        
        df = pd.DataFrame(self.agent_history)
        
        # 智能体状态变化时间线
        fig = px.line(
            df,
            x='timestamp',
            y='state',
            color='name',
            title="Agent State Changes Over Time",
            hover_data=['state', 'role']
        )
        
        return fig
    
    def visualize_agent_skills(self, agents: List[Any]):
        """可视化智能体技能"""
        # 准备技能数据
        skill_matrix = []
        for agent in agents:
            skills = agent.skills
            agent_skills = {
                'Agent': agent.name,
                'Role': agent.role
            }
            # 收集所有技能
            for skill in skills:
                agent_skills[skill] = 1
            skill_matrix.append(agent_skills)
        
        df = pd.DataFrame(skill_matrix).fillna(0)
        
        # 技能热图
        skills = [col for col in df.columns if col not in ['Agent', 'Role']]
        skill_data = []
        for _, row in df.iterrows():
            for skill in skills:
                skill_data.append({
                    'Agent': row['Agent'],
                    'Skill': skill,
                    'Value': row[skill]
                })
        
        fig = px.imshow(
            df[skills].values,
            x=skills,
            y=df['Agent'],
            title="Agent Skills Matrix"
        )
        
        return fig
    
    def visualize_agent_performance(self, agent_performance: Dict[str, Any]):
        """可视化智能体性能"""
        # 准备数据
        performance_data = []
        for agent_id, metrics in agent_performance.items():
            performance_data.append({
                'Agent': agent_id,
                'Tasks Completed': metrics.get('tasks_completed', 0),
                'Average Task Time': metrics.get('average_task_time', 0),
                'Success Rate': metrics.get('success_rate', 0)
            })
        
        df = pd.DataFrame(performance_data)
        
        # 性能指标柱状图
        fig = px.bar(
            df,
            x='Agent',
            y=['Tasks Completed', 'Average Task Time', 'Success Rate'],
            title="Agent Performance Metrics",
            barmode='group'
        )
        
        return fig
