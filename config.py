# 系统配置文件

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# LM Studio 配置
LM_STUDIO_CONFIG = {
    'host': os.getenv('LM_STUDIO_HOST', 'localhost'),
    'port': int(os.getenv('LM_STUDIO_PORT', '1234')),
    'api_key': os.getenv('LM_STUDIO_API_KEY', ''),
    'model_name': os.getenv('LM_STUDIO_MODEL', 'liquid/lfm2.5-1.2b'),
    'timeout': int(os.getenv('LM_STUDIO_TIMEOUT', '30')),
}

# Nanobot 配置
NANOBOT_CONFIG = {
    'enabled': bool(os.getenv('NANOBOT_ENABLED', 'True')),
    'api_url': os.getenv('NANOBOT_API_URL', 'http://localhost:5000'),
    'api_key': os.getenv('NANOBOT_API_KEY', ''),
    'timeout': int(os.getenv('NANOBOT_TIMEOUT', '10')),
}

# 智能体配置
AGENT_CONFIG = {
    'default_count': int(os.getenv('AGENT_DEFAULT_COUNT', '5')),
    'max_count': int(os.getenv('AGENT_MAX_COUNT', '50')),
    'memory_size': int(os.getenv('AGENT_MEMORY_SIZE', '1000')),
    'thinking_time': float(os.getenv('AGENT_THINKING_TIME', '0.1')),
}

# 通信配置
COMMUNICATION_CONFIG = {
    'protocol': os.getenv('COMMUNICATION_PROTOCOL', 'websocket'),  # websocket or rabbitmq
    'host': os.getenv('COMMUNICATION_HOST', 'localhost'),
    'port': int(os.getenv('COMMUNICATION_PORT', '8766')),
    'exchange_name': os.getenv('COMMUNICATION_EXCHANGE', 'swarm_exchange'),
    'queue_name': os.getenv('COMMUNICATION_QUEUE', 'swarm_queue'),
    'routing_key': os.getenv('COMMUNICATION_ROUTING_KEY', 'swarm.messages'),
}

# 决策配置
DECISION_CONFIG = {
    'consensus_algorithm': os.getenv('DECISION_CONSENSUS_ALGORITHM', 'majority_vote'),
    'voting_threshold': float(os.getenv('DECISION_VOTING_THRESHOLD', '0.6')),
    'decision_timeout': int(os.getenv('DECISION_TIMEOUT', '60')),
    'max_rounds': int(os.getenv('DECISION_MAX_ROUNDS', '10')),
}

# 行为配置
BEHAVIOR_CONFIG = {
    'max_tasks': int(os.getenv('BEHAVIOR_MAX_TASKS', '10')),
    'task_timeout': int(os.getenv('BEHAVIOR_TASK_TIMEOUT', '300')),
    'feedback_interval': int(os.getenv('BEHAVIOR_FEEDBACK_INTERVAL', '5')),
}

# 系统配置
SYSTEM_CONFIG = {
    'debug': bool(os.getenv('SYSTEM_DEBUG', 'False')),
    'log_level': os.getenv('SYSTEM_LOG_LEVEL', 'INFO'),
    'log_file': os.getenv('SYSTEM_LOG_FILE', 'swarm_intelligence.log'),
    'max_workers': int(os.getenv('SYSTEM_MAX_WORKERS', '10')),
}

# 示例配置
EXAMPLE_CONFIG = {
    'demo_agent_count': int(os.getenv('EXAMPLE_DEMO_AGENT_COUNT', '3')),
    'demo_task_complexity': os.getenv('EXAMPLE_DEMO_TASK_COMPLEXITY', 'medium'),  # simple, medium, complex
    'demo_duration': int(os.getenv('EXAMPLE_DEMO_DURATION', '300')),  # seconds
}

# 验证配置有效性
def validate_config():
    """验证配置的有效性"""
    # 验证智能体数量
    if AGENT_CONFIG['default_count'] < 1:
        AGENT_CONFIG['default_count'] = 1
    if AGENT_CONFIG['max_count'] < AGENT_CONFIG['default_count']:
        AGENT_CONFIG['max_count'] = AGENT_CONFIG['default_count']
    
    # 验证决策阈值
    if DECISION_CONFIG['voting_threshold'] < 0.5:
        DECISION_CONFIG['voting_threshold'] = 0.5
    if DECISION_CONFIG['voting_threshold'] > 1.0:
        DECISION_CONFIG['voting_threshold'] = 1.0
    
    return True

# 初始化配置
validate_config()
