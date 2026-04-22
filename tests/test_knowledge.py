#!/usr/bin/env python3
# 测试知识模块

import logging
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from knowledge.knowledge_graph import KnowledgeGraph, KnowledgeGraphManager
from knowledge.knowledge_interface import KnowledgeInterface, KnowledgeGraphTools

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TestKnowledge:
    """测试知识模块"""
    
    def __init__(self):
        """初始化测试"""
        self.graph = None
        self.manager = None
        self.tools = None
    
    def test_knowledge_graph_creation(self):
        """测试知识图谱创建"""
        logger.info("测试知识图谱创建...")
        
        try:
            # 创建知识图谱
            self.graph = KnowledgeGraph("test_graph")
            logger.info("创建知识图谱成功")
            
            # 创建知识图谱管理器
            self.manager = KnowledgeGraphManager()
            logger.info("创建知识图谱管理器成功")
            
            return True
        except Exception as e:
            logger.error(f"测试知识图谱创建失败: {e}")
            return False
    
    def test_knowledge_graph_operations(self):
        """测试知识图谱操作"""
        logger.info("测试知识图谱操作...")
        
        try:
            # 创建知识图谱
            self.graph = KnowledgeGraph("test_graph")
            
            # 添加节点（注意参数顺序：node_id, node_type, properties）
            self.graph.add_node("Python", "entity", {"type": "programming_language"})
            self.graph.add_node("JavaScript", "entity", {"type": "programming_language"})
            self.graph.add_node("Machine Learning", "entity", {"type": "field"})
            self.graph.add_node("Web Development", "entity", {"type": "field"})
            logger.info("添加节点成功")
            
            # 添加边
            self.graph.add_edge("Python", "Machine Learning", "used_in")
            self.graph.add_edge("JavaScript", "Web Development", "used_in")
            logger.info("添加边成功")
            
            # 获取节点
            python_node = self.graph.get_node("Python")
            logger.info(f"获取节点: {python_node}")
            
            # 获取边
            edges = self.graph.get_edges()
            logger.info(f"获取边: {edges}")
            
            # 获取节点类型
            entities = self.graph.get_nodes_by_type("entity")
            logger.info(f"获取实体节点: {entities}")
            
            # 获取图大小
            size = self.graph.size()
            logger.info(f"获取图大小: {size}")
            
            return True
        except Exception as e:
            logger.error(f"测试知识图谱操作失败: {e}")
            return False
    
    def test_knowledge_graph_manager(self):
        """测试知识图谱管理器"""
        logger.info("测试知识图谱管理器...")
        
        try:
            # 创建知识图谱管理器
            self.manager = KnowledgeGraphManager()
            
            # 创建知识图谱
            self.manager.create_graph("graph1")
            self.manager.create_graph("graph2")
            logger.info("创建知识图谱成功")
            
            # 获取知识图谱
            graph1 = self.manager.get_graph("graph1")
            logger.info(f"获取知识图谱: {graph1}")
            
            # 列出所有知识图谱
            graphs = self.manager.list_graphs()
            logger.info(f"列出知识图谱: {graphs}")
            
            # 删除知识图谱
            self.manager.remove_graph("graph2")
            logger.info("删除知识图谱成功")
            
            # 再次列出知识图谱
            graphs_after_delete = self.manager.list_graphs()
            logger.info(f"删除后列出知识图谱: {graphs_after_delete}")
            
            return True
        except Exception as e:
            logger.error(f"测试知识图谱管理器失败: {e}")
            return False
    
    def test_knowledge_interface(self):
        """测试知识接口"""
        logger.info("测试知识接口...")
        
        try:
            # 创建知识接口（添加agent_id参数）
            interface = KnowledgeInterface(agent_id="test_agent")
            
            # 构建查询
            query = "Python used in Machine Learning"
            logger.info(f"构建查询: {query}")
            
            # 这里只是测试接口初始化，实际查询需要知识图谱
            logger.info("知识接口测试成功")
            
            return True
        except Exception as e:
            logger.error(f"测试知识接口失败: {e}")
            return False
    
    def test_knowledge_graph_tools(self):
        """测试知识图谱工具"""
        logger.info("测试知识图谱工具...")
        
        try:
            # 创建知识图谱工具
            self.tools = KnowledgeGraphTools()
            
            # 创建默认知识图谱
            self.tools.create_graph("default")
            logger.info("创建默认知识图谱成功")
            
            # 列出知识图谱
            graphs = self.tools.list_graphs()
            logger.info(f"列出知识图谱: {graphs}")
            
            # 获取知识图谱
            default_graph = self.tools.get_graph("default")
            logger.info(f"获取默认知识图谱: {default_graph}")
            
            return True
        except Exception as e:
            logger.error(f"测试知识图谱工具失败: {e}")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        logger.info("开始运行知识模块测试...")
        
        tests = [
            self.test_knowledge_graph_creation,
            self.test_knowledge_graph_operations,
            self.test_knowledge_graph_manager,
            self.test_knowledge_interface,
            self.test_knowledge_graph_tools
        ]
        
        results = []
        for test in tests:
            try:
                result = test()
                results.append((test.__name__, result))
                logger.info(f"测试 {test.__name__}: {'通过' if result else '失败'}")
            except Exception as e:
                results.append((test.__name__, False))
                logger.error(f"测试 {test.__name__} 异常: {e}")
        
        # 汇总结果
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        logger.info(f"\n测试结果汇总: {passed}/{total} 通过")
        
        for test_name, result in results:
            logger.info(f"{test_name}: {'通过' if result else '失败'}")
        
        return passed == total

if __name__ == "__main__":
    """运行测试"""
    test = TestKnowledge()
    success = test.run_all_tests()
    
    if success:
        logger.info("所有测试通过！")
        sys.exit(0)
    else:
        logger.error("测试失败！")
        sys.exit(1)
