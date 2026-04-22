# 知识图谱实现

import networkx as nx
import json
from typing import Dict, Any, List, Optional, Set
from datetime import datetime

class KnowledgeGraph:
    """知识图谱类，用于表示和管理领域知识"""
    
    def __init__(self, name: str = "default"):
        """初始化知识图谱"""
        self.name = name
        self.graph = nx.DiGraph()
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def add_node(self, node_id: str, node_type: str, properties: Dict[str, Any] = None):
        """添加节点"""
        if properties is None:
            properties = {}
        
        properties['type'] = node_type
        properties['created_at'] = datetime.now().isoformat()
        
        self.graph.add_node(node_id, **properties)
        self.updated_at = datetime.now()
    
    def add_edge(self, source_id: str, target_id: str, relationship_type: str, properties: Dict[str, Any] = None):
        """添加边（关系）"""
        if not self.graph.has_node(source_id):
            raise ValueError(f"Source node {source_id} does not exist")
        if not self.graph.has_node(target_id):
            raise ValueError(f"Target node {target_id} does not exist")
        
        if properties is None:
            properties = {}
        
        properties['type'] = relationship_type
        properties['created_at'] = datetime.now().isoformat()
        
        edge_id = f"{source_id}->{target_id}::{relationship_type}"
        self.graph.add_edge(source_id, target_id, key=edge_id, **properties)
        self.updated_at = datetime.now()
    
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """获取节点信息"""
        if self.graph.has_node(node_id):
            return dict(self.graph.nodes[node_id])
        return None
    
    def get_nodes_by_type(self, node_type: str) -> List[str]:
        """根据类型获取节点"""
        return [node for node, data in self.graph.nodes(data=True) if data.get('type') == node_type]
    
    def get_edges(self, source_id: str = None, target_id: str = None, relationship_type: str = None) -> List[Dict[str, Any]]:
        """获取边信息"""
        edges = []
        
        if source_id and target_id:
            # 获取特定源和目标之间的边
            for key, data in self.graph[source_id].get(target_id, {}).items():
                if not relationship_type or data.get('type') == relationship_type:
                    edges.append({
                        'source': source_id,
                        'target': target_id,
                        'relationship': data.get('type'),
                        'properties': {k: v for k, v in data.items() if k != 'type'}
                    })
        elif source_id:
            # 获取特定源的所有边
            for target, edges_dict in self.graph[source_id].items():
                for key, data in edges_dict.items():
                    if not relationship_type or data.get('type') == relationship_type:
                        edges.append({
                            'source': source_id,
                            'target': target,
                            'relationship': data.get('type'),
                            'properties': {k: v for k, v in data.items() if k != 'type'}
                        })
        elif target_id:
            # 获取指向特定目标的所有边
            for source, edges_dict in self.graph.pred[target_id].items():
                for key, data in edges_dict.items():
                    if not relationship_type or data.get('type') == relationship_type:
                        edges.append({
                            'source': source,
                            'target': target_id,
                            'relationship': data.get('type'),
                            'properties': {k: v for k, v in data.items() if k != 'type'}
                        })
        else:
            # 获取所有边
            for source, target, data in self.graph.edges(data=True):
                if not relationship_type or data.get('type') == relationship_type:
                    edges.append({
                        'source': source,
                        'target': target,
                        'relationship': data.get('type'),
                        'properties': {k: v for k, v in data.items() if k != 'type'}
                    })
        
        return edges
    
    def update_node(self, node_id: str, properties: Dict[str, Any]):
        """更新节点属性"""
        if not self.graph.has_node(node_id):
            raise ValueError(f"Node {node_id} does not exist")
        
        for key, value in properties.items():
            self.graph.nodes[node_id][key] = value
        
        self.graph.nodes[node_id]['updated_at'] = datetime.now().isoformat()
        self.updated_at = datetime.now()
    
    def update_edge(self, source_id: str, target_id: str, relationship_type: str, properties: Dict[str, Any]):
        """更新边属性"""
        edge_id = f"{source_id}->{target_id}::{relationship_type}"
        if not self.graph.has_edge(source_id, target_id, edge_id):
            raise ValueError(f"Edge {edge_id} does not exist")
        
        for key, value in properties.items():
            self.graph[source_id][target_id][edge_id][key] = value
        
        self.graph[source_id][target_id][edge_id]['updated_at'] = datetime.now().isoformat()
        self.updated_at = datetime.now()
    
    def remove_node(self, node_id: str):
        """删除节点"""
        if self.graph.has_node(node_id):
            self.graph.remove_node(node_id)
            self.updated_at = datetime.now()
    
    def remove_edge(self, source_id: str, target_id: str, relationship_type: str):
        """删除边"""
        edge_id = f"{source_id}->{target_id}::{relationship_type}"
        if self.graph.has_edge(source_id, target_id, edge_id):
            self.graph.remove_edge(source_id, target_id, edge_id)
            self.updated_at = datetime.now()
    
    def get_neighbors(self, node_id: str, relationship_type: str = None) -> List[str]:
        """获取节点的邻居"""
        neighbors = []
        if self.graph.has_node(node_id):
            for neighbor in self.graph.neighbors(node_id):
                if not relationship_type:
                    neighbors.append(neighbor)
                else:
                    # 检查是否有特定类型的边
                    for key, data in self.graph[node_id][neighbor].items():
                        if data.get('type') == relationship_type:
                            neighbors.append(neighbor)
                            break
        return neighbors
    
    def get_shortest_path(self, source_id: str, target_id: str) -> List[str]:
        """获取最短路径"""
        try:
            return nx.shortest_path(self.graph, source_id, target_id)
        except nx.NetworkXNoPath:
            return []
    
    def get_subgraph(self, nodes: List[str]) -> 'KnowledgeGraph':
        """获取子图"""
        subgraph = KnowledgeGraph(f"subgraph_{self.name}")
        subgraph.graph = self.graph.subgraph(nodes)
        return subgraph
    
    def merge(self, other: 'KnowledgeGraph'):
        """合并知识图谱"""
        self.graph = nx.compose(self.graph, other.graph)
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典表示"""
        nodes = {}
        for node, data in self.graph.nodes(data=True):
            nodes[node] = data
        
        edges = []
        for source, target, data in self.graph.edges(data=True):
            edges.append({
                'source': source,
                'target': target,
                'data': data
            })
        
        return {
            'name': self.name,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'nodes': nodes,
            'edges': edges
        }
    
    def from_dict(self, data: Dict[str, Any]):
        """从字典加载"""
        self.name = data.get('name', self.name)
        
        # 加载节点
        for node_id, node_data in data.get('nodes', {}).items():
            self.graph.add_node(node_id, **node_data)
        
        # 加载边
        for edge in data.get('edges', []):
            source = edge.get('source')
            target = edge.get('target')
            edge_data = edge.get('data', {})
            self.graph.add_edge(source, target, **edge_data)
        
        self.updated_at = datetime.now()
    
    def to_json(self, file_path: str):
        """保存为JSON文件"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
    
    @classmethod
    def from_json(cls, file_path: str) -> 'KnowledgeGraph':
        """从JSON文件加载"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        graph = cls(data.get('name', 'loaded_graph'))
        graph.from_dict(data)
        return graph
    
    def size(self) -> Dict[str, int]:
        """获取图谱大小"""
        return {
            'nodes': self.graph.number_of_nodes(),
            'edges': self.graph.number_of_edges()
        }
    
    def __str__(self) -> str:
        """字符串表示"""
        size = self.size()
        return f"KnowledgeGraph(name={self.name}, nodes={size['nodes']}, edges={size['edges']})"
    
    def __repr__(self) -> str:
        """repr表示"""
        return self.__str__()

# 知识图谱管理器
class KnowledgeGraphManager:
    """知识图谱管理器，用于管理多个知识图谱"""
    
    def __init__(self):
        """初始化知识图谱管理器"""
        self.graphs = {}
    
    def create_graph(self, name: str) -> KnowledgeGraph:
        """创建新的知识图谱"""
        graph = KnowledgeGraph(name)
        self.graphs[name] = graph
        return graph
    
    def get_graph(self, name: str) -> Optional[KnowledgeGraph]:
        """获取知识图谱"""
        return self.graphs.get(name)
    
    def remove_graph(self, name: str):
        """删除知识图谱"""
        if name in self.graphs:
            del self.graphs[name]
    
    def list_graphs(self) -> List[str]:
        """列出所有知识图谱"""
        return list(self.graphs.keys())
    
    def merge_graphs(self, target_name: str, source_names: List[str]) -> KnowledgeGraph:
        """合并多个知识图谱"""
        if target_name not in self.graphs:
            self.graphs[target_name] = KnowledgeGraph(target_name)
        
        target_graph = self.graphs[target_name]
        
        for source_name in source_names:
            if source_name in self.graphs:
                target_graph.merge(self.graphs[source_name])
        
        return target_graph
    
    def save_all(self, directory: str):
        """保存所有知识图谱"""
        import os
        os.makedirs(directory, exist_ok=True)
        
        for name, graph in self.graphs.items():
            file_path = os.path.join(directory, f"{name}.json")
            graph.to_json(file_path)
    
    def load_all(self, directory: str):
        """加载所有知识图谱"""
        import os
        if not os.path.exists(directory):
            return
        
        for file_name in os.listdir(directory):
            if file_name.endswith('.json'):
                graph_name = file_name[:-5]  # 移除.json后缀
                file_path = os.path.join(directory, file_name)
                try:
                    self.graphs[graph_name] = KnowledgeGraph.from_json(file_path)
                except Exception as e:
                    print(f"Failed to load graph {graph_name}: {e}")
    
    def __str__(self) -> str:
        """字符串表示"""
        return f"KnowledgeGraphManager(graphs={list(self.graphs.keys())})"

# 全局知识图谱管理器实例
global_knowledge_manager = KnowledgeGraphManager()
