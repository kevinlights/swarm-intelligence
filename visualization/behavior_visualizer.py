# 行为协调可视化

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Any

class BehaviorVisualizer:
    """行为可视化器"""
    
    def __init__(self):
        """初始化行为可视化器"""
        self.task_history = []
    
    def visualize_task_management(self, tasks: List[Any]):
        """可视化任务管理"""
        if not tasks:
            return None
        
        # 准备任务数据
        task_data = []
        for task in tasks:
            task_data.append({
                'task_id': task.task_id,
                'name': task.name,
                'priority': task.priority,
                'status': task.status,
                'assigned_agent': task.assigned_agent,
                'created_at': task.created_at,
                'estimated_duration': task.estimated_duration,
                'actual_duration': task.actual_duration if hasattr(task, 'actual_duration') else None
            })
        
        df = pd.DataFrame(task_data)
        
        # 任务状态分布
        fig1 = px.pie(
            names=df['status'].value_counts().index,
            values=df['status'].value_counts().values,
            title="Task Status Distribution"
        )
        
        # 任务优先级分布
        fig2 = px.bar(
            x=df['priority'].value_counts().index,
            y=df['priority'].value_counts().values,
            title="Task Priority Distribution"
        )
        
        # 任务时间线
        fig3 = px.timeline(
            df,
            x_start='created_at',
            x_end=df['created_at'] + pd.to_timedelta(df['estimated_duration'], unit='m'),
            y='name',
            color='status',
            title="Task Timeline",
            hover_data=['priority', 'assigned_agent', 'estimated_duration']
        )
        
        return fig1, fig2, fig3
    
    def visualize_task_allocation(self, task_allocations: Dict[str, List[str]]):
        """可视化任务分配"""
        # 准备分配数据
        allocation_data = []
        for agent, tasks in task_allocations.items():
            for task in tasks:
                allocation_data.append({
                    'Agent': agent,
                    'Task': task
                })
        
        df = pd.DataFrame(allocation_data)
        
        # 任务分配热力图
        fig1 = px.sunburst(
            df,
            path=['Agent', 'Task'],
            title="Task Allocation Hierarchy"
        )
        
        # 每个智能体的任务数量
        fig2 = px.bar(
            df.groupby('Agent').size().reset_index(name='Task Count'),
            x='Agent',
            y='Task Count',
            title="Tasks per Agent",
            color='Task Count',
            color_continuous_scale='Viridis'
        )
        
        return fig1, fig2
    
    def visualize_task_progress(self, tasks: List[Any]):
        """可视化任务执行进度"""
        if not tasks:
            return None
        
        # 准备进度数据
        progress_data = []
        for task in tasks:
            # 计算进度（假设已完成的任务进度为100%）
            if task.status == 'completed':
                progress = 100
            elif hasattr(task, 'progress'):
                progress = task.progress
            else:
                progress = 0
            
            progress_data.append({
                'Task': task.name,
                'Agent': task.assigned_agent,
                'Status': task.status,
                'Progress': progress,
                'Priority': task.priority
            })
        
        df = pd.DataFrame(progress_data)
        
        # 任务进度条
        fig1 = px.bar(
            df,
            x='Task',
            y='Progress',
            color='Status',
            title="Task Progress",
            hover_data=['Agent', 'Priority']
        )
        
        # 任务进度雷达图
        fig2 = px.line_polar(
            df,
            r='Progress',
            theta='Task',
            color='Agent',
            line_close=True,
            title="Task Progress by Agent"
        )
        
        return fig1, fig2
    
    def visualize_behavior_coordination(self, behavior_data: Dict[str, Any]):
        """可视化行为协调"""
        # 准备行为数据
        coordination_data = []
        for agent, behaviors in behavior_data.items():
            for behavior in behaviors:
                coordination_data.append({
                    'Agent': agent,
                    'Behavior': behavior['type'],
                    'Duration': behavior['duration'],
                    'Success': behavior['success'],
                    'Timestamp': behavior['timestamp']
                })
        
        df = pd.DataFrame(coordination_data)
        
        # 行为类型分布
        fig1 = px.pie(
            names=df['Behavior'].value_counts().index,
            values=df['Behavior'].value_counts().values,
            title="Behavior Type Distribution"
        )
        
        # 行为成功率
        success_rate = df.groupby('Behavior')['Success'].mean().reset_index()
        fig2 = px.bar(
            success_rate,
            x='Behavior',
            y='Success',
            title="Behavior Success Rate",
            color='Success',
            color_continuous_scale='Greens'
        )
        
        # 行为时间序列
        fig3 = px.line(
            df,
            x='Timestamp',
            y='Duration',
            color='Agent',
            line_group='Behavior',
            title="Behavior Duration Over Time",
            hover_data=['Behavior', 'Success']
        )
        
        return fig1, fig2, fig3
    
    def visualize_team_performance(self, team_metrics: Dict[str, Any]):
        """可视化团队性能"""
        # 准备团队数据
        performance_data = []
        for metric, value in team_metrics.items():
            performance_data.append({
                'Metric': metric,
                'Value': value
            })
        
        df = pd.DataFrame(performance_data)
        
        # 团队性能仪表盘
        fig1 = px.bar(
            df,
            x='Metric',
            y='Value',
            title="Team Performance Metrics",
            color='Value',
            color_continuous_scale='Plasma'
        )
        
        # 团队性能雷达图
        fig2 = px.line_polar(
            df,
            r='Value',
            theta='Metric',
            line_close=True,
            title="Team Performance Radar"
        )
        
        return fig1, fig2
    
    def visualize_resource_utilization(self, resource_data: Dict[str, Any]):
        """可视化资源利用"""
        # 准备资源数据
        utilization_data = []
        for resource, utilization in resource_data.items():
            utilization_data.append({
                'Resource': resource,
                'Utilization': utilization['current'],
                'Capacity': utilization['capacity'],
                'Efficiency': utilization['efficiency']
            })
        
        df = pd.DataFrame(utilization_data)
        
        # 资源利用率
        fig1 = px.bar(
            df,
            x='Resource',
            y='Utilization',
            title="Resource Utilization",
            color='Utilization',
            color_continuous_scale='YlOrRd'
        )
        
        # 资源效率
        fig2 = px.bar(
            df,
            x='Resource',
            y='Efficiency',
            title="Resource Efficiency",
            color='Efficiency',
            color_continuous_scale='YlGnBu'
        )
        
        return fig1, fig2