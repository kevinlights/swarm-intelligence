# LM Studio客户端

import logging
import asyncio
import aiohttp
from typing import Dict, Any, Optional, List

class LMStudioClient:
    """LM Studio客户端"""
    
    def __init__(self, host: str = 'localhost', port: int = 1234, api_key: str = ''):
        """初始化LM Studio客户端"""
        self.host = host
        self.port = port
        self.api_key = api_key
        self.base_url = f"http://{host}:{port}"
        self.session = None
        self.logger = logging.getLogger('utils.lm_studio')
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
    
    async def generate(self, prompt: str, model: str, **kwargs) -> Dict[str, Any]:
        """生成文本"""
        await self.initialize()
        
        endpoint = f"{self.base_url}/v1/completions"
        
        payload = {
            'model': model,
            'prompt': prompt,
            'max_tokens': kwargs.get('max_tokens', 1000),
            'temperature': kwargs.get('temperature', 0.7),
            'top_p': kwargs.get('top_p', 0.9),
            'n': kwargs.get('n', 1),
            'stream': kwargs.get('stream', False),
            'stop': kwargs.get('stop', None),
            'presence_penalty': kwargs.get('presence_penalty', 0),
            'frequency_penalty': kwargs.get('frequency_penalty', 0)
        }
        
        try:
            async with self.session.post(endpoint, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Generated text for model {model}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error generating text: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception generating text: {e}")
            return {'error': str(e)}
    
    async def chat_completion(self, messages: List[Dict[str, str]], model: str, **kwargs) -> Dict[str, Any]:
        """聊天完成"""
        await self.initialize()
        
        endpoint = f"{self.base_url}/v1/chat/completions"
        
        payload = {
            'model': model,
            'messages': messages,
            'max_tokens': kwargs.get('max_tokens', 1000),
            'temperature': kwargs.get('temperature', 0.7),
            'top_p': kwargs.get('top_p', 0.9),
            'n': kwargs.get('n', 1),
            'stream': kwargs.get('stream', False),
            'stop': kwargs.get('stop', None),
            'presence_penalty': kwargs.get('presence_penalty', 0),
            'frequency_penalty': kwargs.get('frequency_penalty', 0)
        }
        
        try:
            async with self.session.post(endpoint, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Chat completion for model {model}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error in chat completion: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception in chat completion: {e}")
            return {'error': str(e)}
    
    async def list_models(self) -> Dict[str, Any]:
        """列出可用模型"""
        await self.initialize()
        
        endpoint = f"{self.base_url}/v1/models"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info("Listed available models")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error listing models: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception listing models: {e}")
            return {'error': str(e)}
    
    async def model_info(self, model: str) -> Dict[str, Any]:
        """获取模型信息"""
        await self.initialize()
        
        endpoint = f"{self.base_url}/v1/models/{model}"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Retrieved model info for {model}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error getting model info: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception getting model info: {e}")
            return {'error': str(e)}
    
    async def health_check(self) -> bool:
        """健康检查"""
        await self.initialize()
        
        endpoint = f"{self.base_url}/v1/health"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    self.logger.info("LM Studio service is healthy")
                    return True
                else:
                    self.logger.warning(f"LM Studio service health check failed: {response.status}")
                    return False
        except Exception as e:
            self.logger.error(f"Exception in health check: {e}")
            return False
    
    async def get_model_status(self, model: str) -> Dict[str, Any]:
        """获取模型状态"""
        await self.initialize()
        
        endpoint = f"{self.base_url}/v1/models/{model}/status"
        
        try:
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Retrieved model status for {model}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error getting model status: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception getting model status: {e}")
            return {'error': str(e)}
    
    async def embeddings(self, input: str, model: str) -> Dict[str, Any]:
        """获取嵌入"""
        await self.initialize()
        
        endpoint = f"{self.base_url}/v1/embeddings"
        
        payload = {
            'model': model,
            'input': input
        }
        
        try:
            async with self.session.post(endpoint, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    self.logger.info(f"Retrieved embeddings for model {model}")
                    return result
                else:
                    error_text = await response.text()
                    self.logger.error(f"Error getting embeddings: {response.status} - {error_text}")
                    return {'error': error_text, 'status_code': response.status}
        except Exception as e:
            self.logger.error(f"Exception getting embeddings: {e}")
            return {'error': str(e)}
    
    # 上下文管理器
    async def __aenter__(self):
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
