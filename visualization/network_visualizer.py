# 网络可视化

import plotly.graph_objects as go
import networkx as nx
import pandas as pd
import numpy as np
from typing import Dict, List, Any

class NetworkVisualizer:
    """网络可视化器"""
    
    def __init__(self):
        """初始化网络可视化器"""
        self.network_history = []
    
    def visualize_communication_network(self, communication_network: Any):
        """可视化通信网络"""
        # 创建网络图形
        G = nx.Graph()
        
        # 添加节点
        connected_agents = communication_network.get_connected_agents()
        for agent_id in connected_agents:
            G.add_node(agent_id, name=agent_id)
        
        # 添加边（模拟通信连接）
        for i, node1 in enumerate(G.nodes()):
            for node2 in list(G.nodes())[i+1:]:
                G.add_edge(node1, node2, weight=np.random.rand())
        
        # 绘制网络图
        pos = nx.spring_layout(G)
        
        # 边数据
        edge_x = []
        edge_y = []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.append(x0)
            edge_x.append(x1)
            edge_x.append(None)
            edge_y.append(y0)
            edge_y.append(y1)
            edge_y.append(None)
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        # 节点数据
        node_x = []
        node_y = []
        node_text = []
        node_color = []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(G.nodes[node]['name'])
            node_color.append(np.random.rand())
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=node_text,
            marker=dict(
                showscale=True,
                colorscale='YlGnBu',
                size=15,
                color=node_color,
                colorbar=dict(
                    thickness=15,
                    title='Node Activity',
                    xanchor='left',
                    titleside='right'
                )
            )
        )
        
        # 创建图表
        fig = go.Figure(data=[edge_trace, node_trace],
                     layout=go.Layout(
                        title='Communication Network Topology',
                        titlefont_size=16,
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20,l=5,r=5,t=40),
                        annotations=[ dict(
                            text="",
                            showarrow=False,
                            xref="paper", yref="paper"
                        ) ],
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                    )
        
        return fig
    
    def visualize_message_flow(self, messages: List[Any]):
        """可视化消息流"""
        if not messages:
            return None
        
        # 准备消息数据
        message_data = []
        for message in messages:
            message_data.append({
                'timestamp': message.timestamp,
                'sender': message.sender,
                'recipient': message.recipient,
                'type': message.message_type,
                'status': message.status
            })
        
        df = pd.DataFrame(message_data)
        
        # 消息类型分布
        fig1 = go.Figure(data=[go.Bar(
            x=df['type'].value_counts().index,
            y=df['type'].value_counts().values
        )])
        fig1.update_layout(title="Message Type Distribution")
        
        # 消息状态分布
        fig2 = go.Figure(data=[go.Pie(
            labels=df['status'].value_counts().index,
            values=df['status'].value_counts().values
        )])
        fig2.update_layout(title="Message Status Distribution")
        
        # 消息时间序列
        df['time'] = pd.to_datetime(df['timestamp'], unit='s')
        df = df.sort_values('time')
        
        fig3 = go.Figure(data=[go.Scatter(
            x=df['time'],
            y=df.index,
            mode='markers',
            marker=dict(
                size=10,
                color=df['type'].astype('category').cat.codes,
                colorscale='Viridis',
                showscale=True
            ),
            text=df['type']
        )])
        fig3.update_layout(title="Message Flow Over Time")
        
        return fig1, fig2, fig3
    
    def visualize_network_performance(self, network_metrics: Dict[str, Any]):
        """可视化网络性能"""
        # 准备数据
        performance_data = []
        for metric, value in network_metrics.items():
            performance_data.append({
                'Metric': metric,
                'Value': value
            })
        
        df = pd.DataFrame(performance_data)
        
        fig = go.Figure(data=[go.Bar(
            x=df['Metric'],
            y=df['Value'],
            marker_color='skyblue'
        )])
        fig.update_layout(title="Network Performance Metrics")
        
        return fig
    
    def visualize_network_topology_3d(self, communication_network: Any):
        """3D可视化网络拓扑"""
        # 创建网络图形
        G = nx.Graph()
        
        # 添加节点
        connected_agents = communication_network.get_connected_agents()
        for agent_id in connected_agents:
            G.add_node(agent_id, name=agent_id)
        
        # 添加边
        for i, node1 in enumerate(G.nodes()):
            for node2 in list(G.nodes())[i+1:]:
                G.add_edge(node1, node2, weight=np.random.rand())
        
        # 3D布局
        pos = nx.spring_layout(G, dim=3, seed=42)
        
        # 边数据
        edge_x = []
        edge_y = []
        edge_z = []
        for edge in G.edges():
            x0, y0, z0 = pos[edge[0]]
            x1, y1, z1 = pos[edge[1]]
            edge_x.append(x0)
            edge_x.append(x1)
            edge_x.append(None)
            edge_y.append(y0)
            edge_y.append(y1)
            edge_y.append(None)
            edge_z.append(z0)
            edge_z.append(z1)
            edge_z.append(None)
        
        edge_trace = go.Scatter3d(
            x=edge_x, y=edge_y, z=edge_z,
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        # 节点数据
        node_x = []
        node_y = []
        node_z = []
        node_text = []
        
        for node in G.nodes():
            x, y, z = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_z.append(z)
            node_text.append(G.nodes[node]['name'])
        
        node_trace = go.Scatter3d(
            x=node_x, y=node_y, z=node_z,
            mode='markers+text',
            hoverinfo='text',
            text=node_text,
            marker=dict(
                size=10,
                color=range(len(G.nodes())),
                colorscale='Viridis',
                showscale=True
            )
        )
        
        # 创建图表
        fig = go.Figure(data=[edge_trace, node_trace])
        fig.update_layout(
            title='3D Communication Network Topology',
            scene=dict(
                xaxis=dict(title='X'),
                yaxis=dict(title='Y'),
                zaxis=dict(title='Z')
            )
        )
        
        return fig
