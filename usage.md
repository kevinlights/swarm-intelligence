# 群体智能系统使用手册

## 1. 项目简介

群体智能系统是一个基于本地模型（LM Studio）和 Nanobot 工具的智能体协作框架，使用 liquid/lfm2.5-1.2b 模型实现智能决策和行为协调。本系统旨在通过多个智能体的协同工作，实现复杂任务的高效执行。

### 主要功能

- **智能体管理**：批量创建、生命周期管理、资源分配和监控
- **通信系统**：消息传递、信息共享、网络拓扑管理
- **群体决策**：共识算法、集体偏好聚合、决策质量评估
- **行为协调**：行为规划和调度、任务分配和执行、反馈机制
- **可视化界面**：实时监控、交互式控制面板、多维度数据可视化

## 2. 设计架构

### 2.1 系统架构图

```mermaid
flowchart TD
    subgraph 用户层
        UI[Web界面
Streamlit] --> Dashboard[控制面板
Dashboard]
    end
    
    subgraph 核心层
        Dashboard --> AgentManager[智能体管理器
AgentManager]
        Dashboard --> Communication[通信网络
CommunicationNetwork]
        Dashboard --> Decision[决策系统
ConsensusAlgorithm]
        Dashboard --> Behavior[行为系统
BehaviorPlanner]
        
        AgentManager --> Agents[智能体集合
Agent]
        Communication --> Messages[消息传递
Message]
        Decision --> Voting[投票系统
VotingSystem]
        Behavior --> Tasks[任务管理
Task]
    end
    
    subgraph 工具层
        Agents --> LMStudio[LM Studio
Client]
        Agents --> Nanobot[Nanobot
Client]
    end
    
    subgraph 基础设施层
        LMStudio --> Model[本地模型
liquid/lfm2.5-1.2b]
        Communication --> Protocol[通信协议
WebSocket/RabbitMQ]
    end
```

### 2.2 模块说明

| 模块 | 职责 | 核心组件 |
|------|------|----------|
| 智能体管理 | 管理智能体生命周期 | AgentManager, AgentFactory, Agent |
| 通信系统 | 实现智能体间通信 | CommunicationNetwork, Message |
| 决策系统 | 实现群体决策 | ConsensusAlgorithm, VotingSystem |
| 行为系统 | 实现行为协调 | BehaviorPlanner, BehaviorExecutor |
| 可视化模块 | 提供用户界面 | Dashboard, AgentVisualizer, NetworkVisualizer, DecisionVisualizer, BehaviorVisualizer |

## 3. 技术细节

### 3.1 技术栈

- **编程语言**：Python 3.9+
- **核心框架**：
  - Streamlit (Web 界面)
  - Plotly (数据可视化)
  - NetworkX (网络分析)
  - AsyncIO (异步编程)
- **通信协议**：WebSocket, RabbitMQ
- **本地模型**：LM Studio (liquid/lfm2.5-1.2b)
- **工具集成**：Nanobot

### 3.2 核心组件

#### 智能体 (Agent)

智能体是系统的基本执行单元，具有以下特性：
- 唯一标识符和名称
- 角色和技能
- 状态管理（idle, thinking, communicating, executing）
- 内存管理
- 消息处理能力
- 思考和执行能力

#### 通信网络 (CommunicationNetwork)

通信网络负责智能体间的消息传递：
- 支持 WebSocket 和 RabbitMQ 协议
- 消息路由和分发
- 网络拓扑管理
- 连接状态监控

#### 决策系统 (ConsensusAlgorithm)

决策系统实现群体智能的核心功能：
- 多数投票算法
- 一致同意算法
- 加权投票算法
- 决策质量评估

#### 行为系统 (BehaviorPlanner)

行为系统负责任务规划和执行：
- 简单行为规划器
- 基于目标的行为规划器
- 自适应行为规划器
- 行为执行器

### 3.3 配置参数

系统通过 `config.py` 提供丰富的配置选项：

| 配置类别 | 关键参数 | 默认值 | 说明 |
|---------|---------|--------|------|
| 智能体配置 | default_count | 5 | 默认智能体数量 |
| | max_count | 50 | 最大智能体数量 |
| | memory_size | 1000 | 智能体内存大小 |
| 通信配置 | protocol | websocket | 通信协议（websocket/rabbitmq） |
| | port | 8765 | 通信端口 |
| 决策配置 | consensus_algorithm | majority_vote | 共识算法 |
| | voting_threshold | 0.6 | 投票阈值 |
| 行为配置 | max_tasks | 10 | 最大任务数量 |
| | task_timeout | 300 | 任务超时时间（秒） |

## 4. 使用手册

### 4.1 环境准备

1. **安装依赖**：
   ```bash
   pip install -r requirements.txt
   ```

2. **配置 LM Studio**：
   - 安装并启动 LM Studio
   - 下载并加载 liquid/lfm2.5-1.2b 模型

3. **配置 Nanobot**（可选）：
   - 安装 Nanobot 服务
   - 配置 API 地址和密钥

### 4.2 启动系统

#### 4.2.1 启动可视化仪表盘

```bash
cd /Volumes/Data/projects/runbooks/swarm-intelligence && PYTHONPATH=/Volumes/Data/projects/runbooks/swarm-intelligence streamlit run visualization/dashboard.py
```

然后在浏览器中访问 http://localhost:8501

#### 4.2.2 运行示例

```bash
cd /Volumes/Data/projects/runbooks/swarm-intelligence && python examples/swarm_demo.py
```

### 4.3 系统操作

#### 4.3.1 智能体管理

1. **创建智能体**：
   - 在可视化界面的 "Agent Status" 部分，设置智能体数量
   - 点击 "Create Agents" 按钮

2. **查看智能体状态**：
   - 在 "Agent Status" 部分查看智能体状态分布
   - 在 "Agent Details" 部分查看每个智能体的详细信息

3. **监控智能体性能**：
   - 在 "Agent Performance" 部分查看智能体性能指标

#### 4.3.2 网络管理

1. **查看网络拓扑**：
   - 在 "Network Topology" 部分查看通信网络拓扑图

2. **监控消息流**：
   - 在 "Message Flow" 部分查看消息传递情况

#### 4.3.3 决策管理

1. **运行决策模拟**：
   - 在 "Decision Simulation" 部分，设置决策参数
   - 点击 "Run Simulation" 按钮

2. **查看决策结果**：
   - 在 "Decision Results" 部分查看决策历史和结果分布

#### 4.3.4 任务管理

1. **创建任务**：
   - 在 "Task Management" 部分，输入任务名称、优先级和描述
   - 点击 "Create Task" 按钮

2. **查看任务进度**：
   - 在 "Task Progress" 部分查看任务执行进度

### 4.4 系统配置

系统配置可以通过以下方式修改：

1. **环境变量**：设置相应的环境变量，如 `AGENT_DEFAULT_COUNT`、`COMMUNICATION_PROTOCOL` 等

2. **配置文件**：直接修改 `config.py` 文件中的配置参数

## 5. 示例应用

### 5.1 群体智能决策演示

**功能说明**：展示多个智能体如何通过投票和共识算法做出集体决策

**运行方式**：
```bash
python examples/swarm_demo.py
```

**演示流程**：
1. 初始化通信网络
2. 创建多个智能体
3. 运行集体决策场景
4. 运行协同任务执行场景
5. 运行信息共享场景

### 5.2 任务协调示例

**功能说明**：演示智能体群体如何分配和执行复杂任务

**运行方式**：
```bash
python examples/task_coordination.py
```

## 6. 常见问题

### 6.1 智能体创建失败

**问题**：`Failed to create agent: Can't instantiate abstract class Agent with abstract methods process_message, run`

**解决方案**：系统已默认使用 `DefaultAgent` 类，该类实现了必要的抽象方法。如果需要自定义智能体，需确保实现所有抽象方法。

### 6.2 通信网络启动失败

**问题**：WebSocket 服务器启动失败

**解决方案**：检查 `COMMUNICATION_CONFIG` 中的端口是否被占用，尝试修改端口号。

### 6.3 可视化界面无法访问

**问题**：浏览器无法访问 http://localhost:8501

**解决方案**：检查 Streamlit 服务是否正常运行，尝试重启服务。

### 6.4 决策无法达成共识

**问题**：`Consensus not reached within timeout or max rounds`

**解决方案**：调整 `DECISION_CONFIG` 中的 `voting_threshold` 和 `decision_timeout` 参数，或增加智能体数量。

## 7. 性能优化

### 7.1 智能体数量优化

- 根据硬件资源合理设置智能体数量
- 对于复杂任务，建议使用 5-10 个智能体
- 对于简单任务，建议使用 3-5 个智能体

### 7.2 通信协议选择

- 小规模系统（< 20 个智能体）建议使用 WebSocket
- 大规模系统（≥ 20 个智能体）建议使用 RabbitMQ

### 7.3 决策算法选择

- 对于需要快速决策的场景，建议使用多数投票算法
- 对于需要高一致性的场景，建议使用一致同意算法
- 对于需要考虑智能体专业程度的场景，建议使用加权投票算法

## 8. 扩展指南

### 8.1 添加新的智能体类型

1. 创建继承自 `Agent` 的新类
2. 实现 `process_message` 和 `run` 方法
3. 在 `AgentFactory` 中注册新的智能体类型

### 8.2 添加新的共识算法

1. 创建继承自 `ConsensusAlgorithm` 的新类
2. 实现 `reach_consensus` 方法
3. 在 `ConsensusAlgorithmFactory` 中注册新的算法

### 8.3 添加新的行为规划器

1. 创建继承自 `BehaviorPlanner` 的新类
2. 实现 `plan_behavior` 方法
3. 在 `BehaviorPlannerFactory` 中注册新的规划器

## 9. 技术支持

### 9.1 日志管理

系统日志默认保存在 `swarm_intelligence.log` 文件中，可以通过 `SYSTEM_CONFIG` 中的 `log_file` 参数修改。

### 9.2 调试模式

设置 `SYSTEM_CONFIG` 中的 `debug` 参数为 `True` 可以启用调试模式，获取更详细的日志信息。

### 9.3 性能监控

- 在可视化界面的 "System Metrics" 部分查看系统性能指标
- 使用系统日志分析系统运行状态

## 10. 总结

群体智能系统是一个功能强大的智能体协作框架，通过多个智能体的协同工作，实现复杂任务的高效执行。系统提供了丰富的功能和灵活的配置选项，可以根据不同的应用场景进行调整和扩展。

通过可视化界面，用户可以直观地监控系统状态、管理智能体、运行决策模拟和分配任务，大大降低了系统使用的门槛。

未来，系统可以通过添加更多类型的本地模型、增加环境感知和适应能力、实现更复杂的群体行为模式等方式进行扩展和优化。