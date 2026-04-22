# 主控制面板

import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
from datetime import datetime
import asyncio
import time
from typing import Dict, List, Any

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents import AgentManager
from communication import CommunicationNetwork
from decision import ConsensusAlgorithmFactory
from behavior import BehaviorPlannerFactory, TaskManagementSystem
from knowledge import KnowledgeGraphTools
from learning import global_learning_manager
from config import AGENT_CONFIG, COMMUNICATION_CONFIG, DECISION_CONFIG

class Dashboard:
    """主控制面板"""
    
    def __init__(self):
        """初始化控制面板"""
        # 使用 Streamlit 会话状态来存储系统状态
        if 'agent_manager' not in st.session_state:
            st.session_state.agent_manager = None
        if 'communication_network' not in st.session_state:
            st.session_state.communication_network = None
        if 'consensus_algorithm' not in st.session_state:
            st.session_state.consensus_algorithm = None
        if 'behavior_planner' not in st.session_state:
            st.session_state.behavior_planner = None
        if 'data_store' not in st.session_state:
            st.session_state.data_store = {
                'agent_states': [],
                'messages': [],
                'decisions': [],
                'tasks': [],
                'network_data': []
            }
        
        # 引用会话状态中的对象
        self.agent_manager = st.session_state.agent_manager
        self.communication_network = st.session_state.communication_network
        self.consensus_algorithm = st.session_state.consensus_algorithm
        self.behavior_planner = st.session_state.behavior_planner
        self.data_store = st.session_state.data_store
    
    def setup(self):
        """设置控制面板"""
        st.set_page_config(
            page_title="Swarm Intelligence Dashboard",
            page_icon="🐝",
            layout="wide",
            initial_sidebar_state="collapsed"  # 折叠侧边栏，使用左右布局
        )
        
        # 页面标题
        st.title("🐝 Swarm Intelligence")
        st.markdown("---")
    
    async def start_system(self):
        """启动系统"""
        # 初始化通信网络
        communication_network = CommunicationNetwork()
        await communication_network.start()
        
        # 初始化智能体管理器
        agent_manager = AgentManager()
        agent_manager.set_communication_network(communication_network)
        
        # 初始化共识算法
        consensus_algorithm = ConsensusAlgorithmFactory.create_algorithm(
            DECISION_CONFIG['consensus_algorithm']
        )
        
        # 初始化行为规划器
        behavior_planner = BehaviorPlannerFactory.create_planner('adaptive')
        
        # 更新会话状态
        st.session_state.communication_network = communication_network
        st.session_state.agent_manager = agent_manager
        st.session_state.consensus_algorithm = consensus_algorithm
        st.session_state.behavior_planner = behavior_planner
        
        # 更新实例变量
        self.communication_network = communication_network
        self.agent_manager = agent_manager
        self.consensus_algorithm = consensus_algorithm
        self.behavior_planner = behavior_planner
        
        st.success("System started successfully!")
    
    async def stop_system(self):
        """停止系统"""
        try:
            if self.communication_network:
                await self.communication_network.stop()
        except RuntimeError as e:
            if "Event loop is closed" in str(e):
                # 事件循环已关闭，忽略此错误
                pass
            else:
                # 其他运行时错误，重新抛出
                raise
        except Exception as e:
            # 其他异常，记录但继续执行
            st.error(f"Error stopping communication network: {e}")
        
        # 重置会话状态
        st.session_state.communication_network = None
        st.session_state.agent_manager = None
        st.session_state.consensus_algorithm = None
        st.session_state.behavior_planner = None
        
        # 重置实例变量
        self.communication_network = None
        self.agent_manager = None
        self.consensus_algorithm = None
        self.behavior_planner = None
        
        st.success("System stopped successfully!")
    
    def show_system_status(self):
        """显示系统状态"""
        if self.agent_manager:
            agent_count = len(self.agent_manager.get_all_agents())
            st.metric("Agents", agent_count)
        else:
            st.metric("Agents", 0)
        
        if self.communication_network:
            connection_count = self.communication_network.get_connection_count()
            st.metric("Connections", connection_count)
        else:
            st.metric("Connections", 0)
        
        st.metric("System Time", datetime.now().strftime("%H:%M:%S"))
    
    def show_configuration(self):
        """显示配置"""
        st.write("Agent Count:", AGENT_CONFIG['default_count'])
        st.write("Communication Protocol:", COMMUNICATION_CONFIG['protocol'])
        st.write("Consensus Algorithm:", DECISION_CONFIG['consensus_algorithm'])
    
    def show_agent_dashboard(self):
        """显示智能体面板"""
        st.subheader("Agent Status")
        
        if not self.agent_manager:
            st.info("System not started yet")
            return
        
        agents = self.agent_manager.get_all_agents()
        
        if not agents:
                st.info("No agents created yet")
                
                # 创建智能体按钮
                agent_count = st.slider("Number of Agents", 1, 20, 5, key="dashboard_agent_slider")
                if st.button("Create Agents", key="dashboard_create_agents"):
                    self.agent_manager.create_and_add_agents(agent_count)
                    st.success(f"Created {agent_count} agents")
        else:
            # 显示智能体状态
            agent_data = []
            for agent in agents:
                state = agent.get_state()
                agent_data.append({
                    'ID': agent.agent_id,
                    'Name': agent.name,
                    'Role': agent.role,
                    'Specialty': getattr(agent, 'specialty', 'general'),
                    'Expertise Level': getattr(agent, 'expertise_level', 1),
                    'State': agent.state,
                    'Skills': ', '.join(agent.skills),
                    'Last Activity': datetime.fromtimestamp(agent.last_activity).strftime("%H:%M:%S")
                })
            
            df = pd.DataFrame(agent_data)
            st.dataframe(df, use_container_width=True)
            
            # 智能体状态可视化
            state_counts = df['State'].value_counts()
            fig = px.pie(
                names=state_counts.index,
                values=state_counts.values,
                title="Agent States Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # 智能体专业领域分布
            if 'Specialty' in df.columns:
                specialty_counts = df['Specialty'].value_counts()
                fig = px.bar(
                    x=specialty_counts.index,
                    y=specialty_counts.values,
                    title="Agent Specialty Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # 智能体专业水平分布
            if 'Expertise Level' in df.columns:
                expertise_counts = df['Expertise Level'].value_counts().sort_index()
                fig = px.bar(
                    x=expertise_counts.index,
                    y=expertise_counts.values,
                    title="Agent Expertise Level Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    def show_network_dashboard(self):
        """显示网络面板"""
        st.subheader("Communication Network")
        
        if not self.communication_network:
            st.info("System not started yet")
            return
        
        # 网络拓扑可视化
        G = nx.Graph()
        
        # 添加节点
        if self.agent_manager:
            agents = self.agent_manager.get_all_agents()
            for agent in agents:
                G.add_node(agent.agent_id, name=agent.name, role=agent.role)
        
        # 添加边（模拟通信）
        for i, node1 in enumerate(G.nodes()):
            for node2 in list(G.nodes())[i+1:]:
                G.add_edge(node1, node2, weight=np.random.rand())
        
        # 绘制网络图
        pos = nx.spring_layout(G)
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
        
        node_x = []
        node_y = []
        node_text = []
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(G.nodes[node]['name'])
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=node_text,
            marker=dict(
                showscale=True,
                colorscale='YlGnBu',
                size=10,
                colorbar=dict(
                    thickness=15,
                    title='Agent Activity',
                    xanchor='left',
                    titleside='right'
                )
            )
        )
        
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
        
        st.plotly_chart(fig, use_container_width=True)
    
    def show_decision_dashboard(self):
        """显示决策面板"""
        st.subheader("Decision Making")
        
        # 决策历史
        if self.data_store['decisions']:
            df = pd.DataFrame(self.data_store['decisions'])
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No decisions made yet")
        
        # 模拟决策过程
        st.subheader("Decision Simulation")
        
        # 决策主题
        topic = st.text_input("Decision Topic", "Best approach for task allocation")
        
        # 选项
        options = st.text_area("Options (comma-separated)", "Round-robin, Skill-based, Priority-based, Random")
        options_list = [opt.strip() for opt in options.split(',')]
        
        if st.button("Run Decision Simulation"):
            # 模拟投票
            votes = {}
            for i in range(10):
                votes[f'agent_{i}'] = np.random.choice(options_list)
            
            # 计算结果
            vote_counts = {}
            for vote in votes.values():
                vote_counts[vote] = vote_counts.get(vote, 0) + 1
            
            # 显示结果
            fig = px.bar(
                x=list(vote_counts.keys()),
                y=list(vote_counts.values()),
                title="Vote Results"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # 记录决策
            self.data_store['decisions'].append({
                'topic': topic,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'winner': max(vote_counts, key=vote_counts.get),
                'votes': vote_counts
            })
    
    def show_behavior_dashboard(self):
        """显示行为面板"""
        st.subheader("Task Management")
        
        # 任务列表
        if self.behavior_planner:
            tasks = self.behavior_planner.get_tasks()
            if tasks:
                df = pd.DataFrame(tasks)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No tasks created yet")
        else:
            st.info("System not started yet")
        
        # 创建任务
        st.subheader("Create Task")
        task_name = st.text_input("Task Name", "explore_environment")
        task_description = st.text_area("Task Description", "Explore the environment to gather information")
        task_type = st.selectbox("Task Type", ["general", "problem_solving", "research", "analysis", "planning"])
        task_complexity = st.selectbox("Task Complexity", ["low", "medium", "high"])
        
        if st.button("Create Task"):
            if self.behavior_planner:
                task = {
                    'task_id': str(time.time()),
                    'name': task_name,
                    'description': task_description,
                    'type': task_type,
                    'complexity': task_complexity,
                    'priority': 'medium',
                    'estimated_duration': 30
                }
                self.behavior_planner.add_task(task)
                st.success(f"Task '{task_name}' created successfully!")
        
        # 任务分解与分配
        st.subheader("Task Decomposition & Allocation")
        if self.agent_manager:
            agents = self.agent_manager.get_all_agents()
            if agents:
                # 获取待处理任务
                if self.behavior_planner:
                    pending_tasks = self.behavior_planner.get_pending_tasks()
                    if pending_tasks:
                        task_options = [f"{task['name']} (ID: {task.get('task_id', 'N/A')})" for task in pending_tasks]
                        selected_task_idx = st.selectbox("Select Task for Decomposition", range(len(task_options)), format_func=lambda x: task_options[x])
                        selected_task = pending_tasks[selected_task_idx]
                        
                        if st.button("Decompose & Allocate Task"):
                            # 创建任务管理系统
                            tms = TaskManagementSystem()
                            
                            # 准备智能体信息
                            agent_infos = []
                            for agent in agents:
                                agent_infos.append({
                                    'agent_id': agent.agent_id,
                                    'name': agent.name,
                                    'specialty': getattr(agent, 'specialty', 'general'),
                                    'expertise_level': getattr(agent, 'expertise_level', 1),
                                    'skills': agent.skills,
                                    'current_tasks': []
                                })
                            
                            # 分解和分配任务
                            result = tms.manage_task(selected_task, agent_infos)
                            
                            # 显示结果
                            st.success("Task decomposed and allocated successfully!")
                            
                            # 显示子任务
                            st.write("\n**Sub-tasks:**")
                            for sub_task in result['sub_tasks']:
                                st.write(f"- **{sub_task['name']}**: {sub_task['description']} (Priority: {sub_task['priority']})")
                            
                            # 显示分配结果
                            st.write("\n**Task Allocation:**")
                            for agent_id, tasks in result['allocations'].items():
                                if tasks:
                                    agent_name = next((a['name'] for a in agent_infos if a['agent_id'] == agent_id), agent_id)
                                    st.write(f"**{agent_name}:**")
                                    for task in tasks:
                                        st.write(f"  - {task['name']}")
                            
                            # 显示任务调度计划
                            schedule = tms.create_task_schedule(result['sub_tasks'])
                            st.write("\n**Task Schedule:**")
                            for item in schedule:
                                st.write(f"- **{item['name']}**: Start at {item['start_time']}, Duration: {item['duration']}s")
        
        # 执行任务
        st.subheader("Execute Task")
        if self.behavior_planner and self.agent_manager:
            tasks = self.behavior_planner.get_pending_tasks()
            agents = self.agent_manager.get_all_agents()
            
            if tasks and agents:
                task_options = [f"{task['name']} (ID: {task.get('task_id', 'N/A')})" for task in tasks]
                selected_task_idx = st.selectbox("Select Task", range(len(task_options)), format_func=lambda x: task_options[x])
                selected_task = tasks[selected_task_idx]
                
                # 单个智能体执行
                st.subheader("Single Agent Execution")
                agent_options = [agent.name for agent in agents]
                selected_agent_idx = st.selectbox("Select Agent", range(len(agent_options)), format_func=lambda x: agent_options[x])
                selected_agent = agents[selected_agent_idx]
                
                if st.button("Execute Task"):
                    # 创建行为执行器
                    from behavior import BehaviorExecutorFactory
                    executor = BehaviorExecutorFactory.create_executor('simple')
                    
                    # 准备智能体状态，包含智能体实例
                    agent_state = {
                        'agent': selected_agent,
                        'agent_id': selected_agent.agent_id,
                        'name': selected_agent.name,
                        'state': selected_agent.state,
                        'skills': selected_agent.skills
                    }
                    
                    # 执行任务
                    import asyncio
                    result = asyncio.run(executor.execute_task(selected_task, agent_state))
                    
                    # 更新任务状态
                    self.behavior_planner.update_task_status(selected_task.get('task_id'), result.get('status', 'completed'))
                    
                    # 显示执行结果
                    st.success(f"Task executed successfully!")
                    st.json(result)
            
            # 群体智能执行
            st.subheader("Swarm Intelligence Execution")
            if tasks:
                swarm_task_options = [f"{task['name']} (ID: {task.get('task_id', 'N/A')})" for task in tasks]
                selected_swarm_task_idx = st.selectbox("Select Task for Swarm", range(len(swarm_task_options)), format_func=lambda x: swarm_task_options[x])
                selected_swarm_task = tasks[selected_swarm_task_idx]
                
                if st.button("Execute with Swarm Intelligence"):
                    # 使用智能体管理器协调所有智能体执行任务
                    import asyncio
                    coordination_result = asyncio.run(self.agent_manager.coordinate_agents(selected_swarm_task))
                    
                    # 显示协调结果
                    st.success("Swarm intelligence coordination started!")
                    st.json(coordination_result)
                    
                    # 更新任务状态
                    self.behavior_planner.update_task_status(selected_swarm_task.get('task_id'), 'in_progress')
                    
                    # 显示群体智能执行信息
                    st.info(f"All {len(agents)} agents are now working on the task. Check the agent status to see their progress.")
        
        # 任务处理结果和对话
        st.subheader("Task Results & Conversation")
        if self.agent_manager and hasattr(self.agent_manager, 'task_results') and self.agent_manager.task_results:
            # 选择任务
            task_ids = list(self.agent_manager.task_results.keys())
            if task_ids:
                selected_task_id = st.selectbox("Select Task Result", task_ids)
                
                # 显示任务结果
                task_result = self.agent_manager.task_results.get(selected_task_id, {})
                if task_result:
                    # 显示任务信息
                    st.write(f"**Task:** {task_result['task'].get('name')}")
                    st.write(f"**Description:** {task_result['task'].get('description')}")
                    st.write(f"**Status:** {task_result['status']}")
                    
                    # 显示智能体响应
                    st.write("\n**Agent Responses:**")
                    for agent_id, response in task_result.get('agent_responses', {}).items():
                        st.write(f"- **Agent {agent_id}**: {response.get('status')}")
                    
                    # 显示投票结果
                    if task_result.get('votes'):
                        st.write("\n**Voting Results:**")
                        for agent_id, vote in task_result.get('votes', {}).items():
                            st.write(f"- **Agent {agent_id}**: {vote}")
                    
                    # 显示最终决策
                    if task_result.get('final_decision'):
                        decision = task_result['final_decision']
                        st.write("\n**Final Decision:**")
                        st.write(f"- **Decision:** {decision.get('decision')}")
                        st.write(f"- **Vote Counts:** {decision.get('vote_counts')}")
                    
                    # 以对话形式显示最终结果
                    st.write("\n**Conversation:**")
                    with st.chat_message("user"):
                        st.write(f"Task: {task_result['task'].get('name')}")
                        st.write(f"Description: {task_result['task'].get('description')}")
                    
                    # 模拟智能体对话
                    agents = self.agent_manager.get_all_agents()
                    for i, agent in enumerate(agents):
                        with st.chat_message("assistant"):
                            st.write(f"**Agent {i+1}:** I'm working on the task: {task_result['task'].get('name')}")
                            st.write(f"**Vote:** {task_result.get('votes', {}).get(agent.agent_id, 'N/A')}")
                    
                    with st.chat_message("assistant"):
                        st.write(f"**Swarm:** Final decision: {task_result['final_decision'].get('decision')}")
                        st.write(f"**Vote counts:** {task_result['final_decision'].get('vote_counts')}")
                        st.write("The swarm has reached a consensus on the task.")
            else:
                st.info("No task results yet")
        else:
            st.info("No task results yet")
    
    def show_knowledge_dashboard(self):
        """显示知识图谱面板"""
        st.subheader("Knowledge Graph")
        
        # 获取知识图谱工具
        kg_tools = KnowledgeGraphTools()
        
        # 显示知识图谱列表
        graphs = kg_tools.list_graphs()
        if graphs:
            selected_graph = st.selectbox("Select Knowledge Graph", graphs)
            graph = kg_tools.get_graph(selected_graph)
            
            if graph:
                # 显示知识图谱摘要
                summary = {
                    'nodes': graph.size()['nodes'],
                    'edges': graph.size()['edges'],
                    'name': graph.name
                }
                st.write("**Knowledge Graph Summary:**")
                st.json(summary)
                
                # 显示节点和边
                st.write("**Nodes:**")
                nodes = graph.get_nodes_by_type("entity")
                for node in nodes[:10]:  # 只显示前10个
                    st.write(f"- {node}")
                
                st.write("**Edges:**")
                edges = graph.get_edges()[:10]  # 只显示前10个
                for edge in edges:
                    st.write(f"- {edge['source']} → {edge['target']} ({edge['relationship']})")
        else:
            st.info("No knowledge graphs created yet")
            
            # 创建知识图谱按钮
            if st.button("Create Default Knowledge Graph"):
                kg_tools.create_graph("default")
                st.success("Created default knowledge graph")
    
    def show_learning_dashboard(self):
        """显示学习与适应面板"""
        st.subheader("Learning & Adaptation")
        
        # 获取全局学习管理器
        global_manager = global_learning_manager
        
        # 显示学习摘要
        summary = global_manager.get_global_summary()
        st.write("**Learning Summary:**")
        st.json(summary)
        
        # 显示共享经验
        shared_experiences = global_manager.get_shared_experiences(10)
        if shared_experiences:
            st.write("**Shared Experiences:**")
            for exp in shared_experiences[:5]:  # 只显示前5个
                st.write(f"- **Agent {exp.agent_id}**: {exp.action} (Value: {exp.value:.2f})")
        else:
            st.info("No shared experiences yet")
        
        # 学习转移
        if len(summary.get('agent_summaries', {})) > 1:
            agent_ids = list(summary.get('agent_summaries', {}).keys())
            if agent_ids:
                source_agent = st.selectbox("Source Agent", agent_ids)
                target_agent = st.selectbox("Target Agent", agent_ids)
                
                if source_agent != target_agent:
                    if st.button("Transfer Learning"):
                        global_manager.transfer_learning(source_agent, target_agent)
                        st.success(f"Learning transferred from {source_agent} to {target_agent}")
    
    def show_chat_interface(self):
        """显示聊天界面"""
        st.subheader("Chat Interface")
        
        # 聊天历史
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        # 显示聊天历史
        for message in st.session_state.chat_history:
            with st.chat_message(message['role']):
                st.write(message['content'])
        
        # 聊天输入
        user_input = st.chat_input("Enter your message here...")
        if user_input:
            # 添加用户消息
            st.session_state.chat_history.append({
                'role': 'user',
                'content': user_input
            })
            
            # 处理用户输入
            response = self.handle_chat_input(user_input)
            
            # 添加系统响应
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': response
            })
            
            # 限制聊天历史长度
            if len(st.session_state.chat_history) > 50:
                st.session_state.chat_history = st.session_state.chat_history[-50:]
    
    def show_additional_panels(self):
        """显示其他组件"""
        # 使用标签页来组织其他组件
        tabs = st.tabs(["Agent Dashboard", "Network Dashboard", "Decision Dashboard", "Knowledge Graph", "Learning Dashboard"])
        
        with tabs[0]:
            self.show_agent_dashboard()
        
        with tabs[1]:
            self.show_network_dashboard()
        
        with tabs[2]:
            self.show_decision_dashboard()
        
        with tabs[3]:
            self.show_knowledge_dashboard()
        
        with tabs[4]:
            self.show_learning_dashboard()
    
    def handle_chat_input(self, user_input: str) -> str:
        """处理聊天输入"""
        # 简单的聊天处理逻辑
        if "start" in user_input.lower():
            asyncio.run(self.start_system())
            return "System started successfully!"
        elif "stop" in user_input.lower():
            asyncio.run(self.stop_system())
            return "System stopped successfully!"
        elif "create agents" in user_input.lower():
            if self.agent_manager:
                self.agent_manager.create_and_add_agents(5)
                asyncio.run(self.agent_manager.start_all_agents())
                return "Created 5 agents successfully!"
            else:
                return "System not started yet. Please start the system first."
        elif "tasks" in user_input.lower():
            if self.behavior_planner:
                tasks = self.behavior_planner.get_tasks()
                if tasks:
                    task_list = "\n".join([f"- {task['name']}" for task in tasks])
                    return f"Pending tasks:\n{task_list}"
                else:
                    return "No tasks created yet."
            else:
                return "System not started yet. Please start the system first."
        elif "status" in user_input.lower():
            status = {}
            if self.agent_manager:
                status['agents'] = len(self.agent_manager.get_all_agents())
            else:
                status['agents'] = 0
            if self.communication_network:
                status['connections'] = self.communication_network.get_connection_count()
            else:
                status['connections'] = 0
            status['time'] = datetime.now().strftime("%H:%M:%S")
            return f"System status:\nAgents: {status['agents']}\nConnections: {status['connections']}\nTime: {status['time']}"
        else:
            # 处理用户输入的任务
            if self.agent_manager and self.behavior_planner:
                # 检查是否有智能体
                agents = self.agent_manager.get_all_agents()
                if not agents:
                    return "No agents created yet. Please create agents first."
                
                # 创建任务
                task = {
                    'task_id': str(time.time()),
                    'name': 'user_task',
                    'description': user_input,
                    'type': 'problem_solving',
                    'complexity': 'medium',
                    'priority': 'medium',
                    'estimated_duration': 30
                }
                
                # 添加任务到行为规划器
                self.behavior_planner.add_task(task)
                
                # 使用群体智能执行任务
                import asyncio
                coordination_result = asyncio.run(self.agent_manager.coordinate_agents(task))
                
                return f"Task created and assigned to agents.\nTask: {user_input}\nStatus: In progress"
            else:
                return "System not started yet or no agents created. Please start the system and create agents first."
    
    def show_settings_panel(self):
        """显示设置面板"""
        st.subheader("System Settings")
        
        # 启动/停止按钮
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Start System"):
                asyncio.run(self.start_system())
        with col2:
            if st.button("Stop System"):
                asyncio.run(self.stop_system())
        
        # 系统状态
        st.subheader("System Status")
        self.show_system_status()
        
        # 智能体管理
        st.subheader("Agent Management")
        if self.agent_manager:
            agents = self.agent_manager.get_all_agents()
            st.write(f"Current Agents: {len(agents)}")
            
            # 创建智能体按钮
            agent_count = st.slider("Number of Agents", 1, 20, 5, key="settings_agent_slider")
            if st.button("Create Agents", key="settings_create_agents"):
                self.agent_manager.create_and_add_agents(agent_count)
                st.success(f"Created {agent_count} agents")
                # 启动智能体
                asyncio.run(self.agent_manager.start_all_agents())
        else:
            st.info("System not started yet. Please start the system first.")
        
        # 配置
        st.subheader("Configuration")
        self.show_configuration()
    
    def show_process_panel(self):
        """显示过程面板"""
        st.subheader("Process Display")
        
        # 智能体思考和决策过程
        st.subheader("Agent Thoughts & Decisions")
        self.show_agent_thoughts()
        
        # 投票过程
        st.subheader("Voting Process")
        self.show_voting_process()
    
    def show_task_results(self):
        """显示任务结果"""
        st.subheader("Task Results")
        
        # 任务处理结果
        if self.agent_manager and hasattr(self.agent_manager, 'task_results') and self.agent_manager.task_results:
            # 选择任务
            task_ids = list(self.agent_manager.task_results.keys())
            if task_ids:
                selected_task_id = st.selectbox("Select Task Result", task_ids)
                
                # 显示任务结果
                task_result = self.agent_manager.task_results.get(selected_task_id, {})
                if task_result:
                    # 显示任务信息
                    st.write(f"**Task:** {task_result['task'].get('name')}")
                    st.write(f"**Description:** {task_result['task'].get('description')}")
                    st.write(f"**Status:** {task_result['status']}")
                    
                    # 显示智能体响应
                    st.write("\n**Agent Responses:**")
                    for agent_id, response in task_result.get('agent_responses', {}).items():
                        st.write(f"- **Agent {agent_id}**: {response.get('status')}")
                    
                    # 显示投票结果
                    if task_result.get('votes'):
                        st.write("\n**Voting Results:**")
                        for agent_id, vote in task_result.get('votes', {}).items():
                            st.write(f"- **Agent {agent_id}**: {vote}")
                    
                    # 显示最终决策
                    if task_result.get('final_decision'):
                        decision = task_result['final_decision']
                        st.write("\n**Final Decision:**")
                        st.write(f"- **Decision:** {decision.get('decision')}")
                        st.write(f"- **Vote Counts:** {decision.get('vote_counts')}")
        else:
            st.info("No task results yet")
    
    def run(self):
        """运行控制面板"""
        self.setup()
        
        # 主内容：左右结构布局
        left_col, right_col = st.columns([2, 1])  # 左边占2份，右边占1份
        
        with left_col:
            # 左边：聊天框、任务结果和其他组件
            self.show_chat_interface()
            self.show_task_results()
            
            # 显示其他组件
            st.markdown("---")
            self.show_additional_panels()
        
        with right_col:
            # 右边：设置和过程展示
            self.show_settings_panel()
            self.show_process_panel()
        


    def show_agent_thoughts(self):
        """显示智能体思考和决策过程"""
        if not self.agent_manager:
            st.info("System not started yet")
            return
        
        # 检查是否有思考记录
        if hasattr(self.agent_manager, 'thought_records') and self.agent_manager.thought_records:
            # 选择智能体
            agent_ids = list(self.agent_manager.thought_records.keys())
            if agent_ids:
                selected_agent_id = st.selectbox("Select Agent", agent_ids, format_func=lambda x: f"Agent {x}")
                
                # 显示该智能体的思考记录
                thoughts = self.agent_manager.thought_records.get(selected_agent_id, [])
                if thoughts:
                    # 按时间倒序排列
                    thoughts.reverse()
                    
                    for thought in thoughts[:5]:  # 只显示最近5条
                        with st.expander(f"Thought at {datetime.fromtimestamp(thought['timestamp']).strftime('%H:%M:%S')}"):
                            st.write(f"**Prompt:** {thought['prompt']}")
                            st.write(f"**Response:** {thought['response']}")
                            st.write(f"**Status:** {thought['status']}")
                else:
                    st.info("No thoughts recorded yet")
            else:
                st.info("No agent thoughts recorded yet")
        else:
            st.info("No agent thoughts recorded yet")
    
    def show_voting_process(self):
        """显示投票过程"""
        if not self.agent_manager:
            st.info("System not started yet")
            return
        
        # 检查是否有投票记录
        if hasattr(self.agent_manager, 'vote_records') and self.agent_manager.vote_records:
            # 选择任务
            task_ids = list(self.agent_manager.vote_records.keys())
            if task_ids:
                selected_task_id = st.selectbox("Select Task", task_ids)
                
                # 显示该任务的投票记录
                votes = self.agent_manager.vote_records.get(selected_task_id, [])
                if votes:
                    st.write(f"**Voting Results for Task {selected_task_id}:**")
                    
                    # 显示每个智能体的投票
                    for vote in votes:
                        st.write(f"- **{vote['agent_name']}**: {vote['vote']} - {vote['reason']}")
                    
                    # 显示投票统计
                    vote_counts = {}
                    for vote in votes:
                        vote_val = vote['vote']
                        vote_counts[vote_val] = vote_counts.get(vote_val, 0) + 1
                    
                    st.write("\n**Vote Counts:**")
                    for vote_val, count in vote_counts.items():
                        st.write(f"- {vote_val}: {count}")
                else:
                    st.info("No votes recorded for this task")
            else:
                st.info("No voting records yet")
        else:
            st.info("No voting records yet")

def run_dashboard():
    """运行控制面板"""
    dashboard = Dashboard()
    dashboard.run()

if __name__ == "__main__":
    run_dashboard()
