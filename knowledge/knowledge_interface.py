# 知识图谱接口

from typing import Dict, Any, List, Optional
from .knowledge_graph import KnowledgeGraph, global_knowledge_manager

class KnowledgeInterface:
    """知识图谱接口，用于智能体与知识图谱交互"""
    
    def __init__(self, agent_id: str, graph_name: str = "default"):
        """初始化知识接口"""
        self.agent_id = agent_id
        self.graph_name = graph_name
        
        # 确保知识图谱存在
        if not global_knowledge_manager.get_graph(graph_name):
            global_knowledge_manager.create_graph(graph_name)
        
        self.graph = global_knowledge_manager.get_graph(graph_name)
    
    def add_knowledge(self, subject: str, predicate: str, object_: str, properties: Dict[str, Any] = None):
        """添加知识三元组"""
        # 确保主体和客体节点存在
        if not self.graph.get_node(subject):
            self.graph.add_node(subject, "entity")
        
        if not self.graph.get_node(object_):
            self.graph.add_node(object_, "entity")
        
        # 添加关系边
        self.graph.add_edge(subject, object_, predicate, properties)
    
    def get_related_knowledge(self, entity: str, relationship_type: str = None) -> List[Dict[str, Any]]:
        """获取与实体相关的知识"""
        return self.graph.get_edges(source_id=entity, relationship_type=relationship_type)
    
    def search_knowledge(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """搜索知识"""
        results = []
        
        # 支持多种搜索方式
        if 'subject' in query:
            # 搜索特定主体的所有关系
            results.extend(self.graph.get_edges(source_id=query['subject']))
        
        if 'object' in query:
            # 搜索特定客体的所有关系
            results.extend(self.graph.get_edges(target_id=query['object']))
        
        if 'relationship' in query:
            # 搜索特定类型的关系
            filtered_results = []
            for result in results:
                if result['relationship'] == query['relationship']:
                    filtered_results.append(result)
            results = filtered_results
        
        return results
    
    def update_knowledge(self, subject: str, predicate: str, object_: str, properties: Dict[str, Any]):
        """更新知识"""
        self.graph.update_edge(subject, object_, predicate, properties)
    
    def remove_knowledge(self, subject: str, predicate: str, object_: str):
        """移除知识"""
        self.graph.remove_edge(subject, object_, predicate)
    
    def add_entity(self, entity_id: str, entity_type: str, properties: Dict[str, Any] = None):
        """添加实体"""
        self.graph.add_node(entity_id, entity_type, properties)
    
    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """获取实体信息"""
        return self.graph.get_node(entity_id)
    
    def update_entity(self, entity_id: str, properties: Dict[str, Any]):
        """更新实体信息"""
        self.graph.update_node(entity_id, properties)
    
    def remove_entity(self, entity_id: str):
        """移除实体"""
        self.graph.remove_node(entity_id)
    
    def get_path(self, start_entity: str, end_entity: str) -> List[str]:
        """获取两个实体之间的路径"""
        return self.graph.get_shortest_path(start_entity, end_entity)
    
    def get_entities_by_type(self, entity_type: str) -> List[str]:
        """根据类型获取实体"""
        return self.graph.get_nodes_by_type(entity_type)
    
    def merge_knowledge(self, other_interface: 'KnowledgeInterface'):
        """合并知识"""
        self.graph.merge(other_interface.graph)
    
    def export_knowledge(self) -> Dict[str, Any]:
        """导出知识"""
        return self.graph.to_dict()
    
    def import_knowledge(self, knowledge_data: Dict[str, Any]):
        """导入知识"""
        # 创建临时图谱并合并
        temp_graph = KnowledgeGraph("temp")
        temp_graph.from_dict(knowledge_data)
        self.graph.merge(temp_graph)
    
    def get_knowledge_summary(self) -> Dict[str, Any]:
        """获取知识图谱摘要"""
        size = self.graph.size()
        return {
            'graph_name': self.graph_name,
            'node_count': size['nodes'],
            'edge_count': size['edges'],
            'updated_at': self.graph.updated_at.isoformat()
        }

# 知识图谱工具类
class KnowledgeGraphTools:
    """知识图谱工具集合"""
    
    @staticmethod
    def create_interface(agent_id: str, graph_name: str = "default") -> KnowledgeInterface:
        """创建知识接口"""
        return KnowledgeInterface(agent_id, graph_name)
    
    @staticmethod
    def get_global_manager():
        """获取全局知识图谱管理器"""
        return global_knowledge_manager
    
    @staticmethod
    def create_graph(graph_name: str) -> KnowledgeGraph:
        """创建知识图谱"""
        return global_knowledge_manager.create_graph(graph_name)
    
    @staticmethod
    def get_graph(graph_name: str) -> Optional[KnowledgeGraph]:
        """获取知识图谱"""
        return global_knowledge_manager.get_graph(graph_name)
    
    @staticmethod
    def list_graphs() -> List[str]:
        """列出所有知识图谱"""
        return global_knowledge_manager.list_graphs()
    
    @staticmethod
    def save_all_graphs(directory: str):
        """保存所有知识图谱"""
        global_knowledge_manager.save_all(directory)
    
    @staticmethod
    def load_all_graphs(directory: str):
        """加载所有知识图谱"""
        global_knowledge_manager.load_all(directory)
