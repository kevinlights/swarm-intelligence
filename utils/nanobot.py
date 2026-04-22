# Nanobot客户端

import logging
import asyncio
import aiohttp
from typing import Dict, Any, Optional

class NanobotClient:
    """Nanobot客户端"""
    
    def __init__(self, api_url: str = 'http://localhost:5000', api_key: str = ''):
        """初始化Nanobot客户端"""
        self.api_url = api_url.rstrip('/')
        self.api_key = api_key
        self.session = None
        self.logger = logging.getLogger('utils.nanobot')
        self.logger.setLevel(logging.INFO)
    
    async def initialize(self):
        """初始化客户端"""
        if self.session is None:
            self.session = aiohttp.ClientSession(
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {self.api_key}' if self.api_key else ''
                }
            )
    
    async def close(self):
        """关闭客户端"""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        """执行操作"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/execute"
        
        payload = {
            'action': action,
            'parameters': kwargs
        }
        
        try:
            async with self.session.post(endpoint, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Executed action: {action}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error executing action: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception executing action: {e}")
            return {'error': str(e)}
    
    async def get_agents(self) -> Dict[str, Any]:
        """获取智能体列表"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/agents"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info("Retrieved agent list")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error getting agents: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception getting agents: {e}")
            return {'error': str(e)}
    
    async def get_agent_info(self, agent_id: str) -> Dict[str, Any]:
        """获取智能体信息"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/agents/{agent_id}"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Retrieved agent info for {agent_id}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error getting agent info: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception getting agent info: {e}")
            return {'error': str(e)}
    
    async def create_agent(self, agent_config: Dict[str, Any]) -> Dict[str, Any]:
        """创建智能体"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/agents"
        
        try:
            async with self.session.post(endpoint, json=agent_config) as response:
                if response.status == 201:
                    result = await response.json()
                    self.logger.info(f"Created agent: {result.get('agent_id')}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error creating agent: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception creating agent: {e}")
            return {'error': str(e)}
    
    async def delete_agent(self, agent_id: str) -> Dict[str, Any]:
        """删除智能体"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/agents/{agent_id}"
        
        try:
            async with self.session.delete(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Deleted agent: {agent_id}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error deleting agent: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception deleting agent: {e}")
            return {'error': str(e)}
    
    async def update_agent(self, agent_id: str, agent_config: Dict[str, Any]) -> Dict[str, Any]:
        """更新智能体"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/agents/{agent_id}"
        
        try:
            async with self.session.put(endpoint, json=agent_config) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Updated agent: {agent_id}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error updating agent: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception updating agent: {e}")
            return {'error': str(e)}
    
    async def get_tasks(self) -> Dict[str, Any]:
        """获取任务列表"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/tasks"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info("Retrieved task list")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error getting tasks: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception getting tasks: {e}")
            return {'error': str(e)}
    
    async def create_task(self, task_config: Dict[str, Any]) -> Dict[str, Any]:
        """创建任务"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/tasks"
        
        try:
            async with self.session.post(endpoint, json=task_config) as response:
                if response.status == 201:
                    result = await response.json()
                    self.logger.info(f"Created task: {result.get('task_id')}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error creating task: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception creating task: {e}")
            return {'error': str(e)}
    
    async def get_task_info(self, task_id: str) -> Dict[str, Any]:
        """获取任务信息"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/tasks/{task_id}"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Retrieved task info for {task_id}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error getting task info: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception getting task info: {e}")
            return {'error': str(e)}
    
    async def cancel_task(self, task_id: str) -> Dict[str, Any]:
        """取消任务"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/tasks/{task_id}/cancel"
        
        try:
            async with self.session.post(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Cancelled task: {task_id}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error cancelling task: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception cancelling task: {e}")
            return {'error': str(e)}
    
    async def health_check(self) -> bool:
        """健康检查"""
        await self.initialize()
        
        endpoint = f"{self.api_url}/api/v1/health"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    self.logger.info("Nanobot service is healthy")
                    return True
                else:
                    self.logger.warning(f"Nanobot service health check failed: {response.status}")
                    return False
        except Exception as e:
            self.logger.error(f"Exception in health check: {e}")
            return False
    
    # 上下文管理器
    async def __aenter__(self):
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
