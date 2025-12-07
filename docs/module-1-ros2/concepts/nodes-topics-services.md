# Nodes, Topics, Services, and Actions

## Overview

This section covers the fundamental communication patterns in ROS 2: nodes, topics, services, and actions.

## Nodes

A node is a process that performs computation. In ROS 2:

- Each node runs in its own process
- Nodes can be written in different languages (C++, Python, etc.)
- Nodes communicate with each other through topics, services, and actions
- Nodes can have parameters that can be configured at runtime

### Creating a Node

Nodes are created by subclassing the Node class in your chosen client library:

```python
import rclpy
from rclpy.node import Node

class MyNode(Node):
    def __init__(self):
        super().__init__('my_node_name')
        # Node initialization code here
```

## Topics

Topics enable asynchronous, many-to-many communication between nodes using a publish-subscribe pattern:

- **Publishers**: Send messages to a topic
- **Subscribers**: Receive messages from a topic
- **Messages**: Data structures exchanged between nodes
- **Types**: Each topic has a specific message type

### Topic Communication

```python
# Publisher example
publisher = self.create_publisher(String, 'topic_name', 10)

# Subscriber example
subscription = self.create_subscription(
    String,
    'topic_name',
    self.listener_callback,
    10)
```

## Services

Services provide synchronous request-response communication:

- **Service Server**: Provides a service
- **Service Client**: Calls a service
- **Request**: Data sent to the service
- **Response**: Data returned from the service

### Service Communication

```python
# Service server
service = self.create_service(AddTwoInts, 'add_two_ints', self.add_two_ints_callback)

# Service client
client = self.create_client(AddTwoInts, 'add_two_ints')
```

## Actions

Actions provide asynchronous request-response communication with feedback:

- **Action Server**: Provides an action
- **Action Client**: Uses an action
- **Goal**: Request to start an action
- **Feedback**: Updates during action execution
- **Result**: Final outcome of the action

## Comparison

| Communication Type | Pattern | Use Case |
|-------------------|---------|----------|
| Topics | Publish-Subscribe | Continuous data streams (sensors, etc.) |
| Services | Request-Response | One-time computation (navigation planning) |
| Actions | Asynchronous Request-Response | Long-running tasks with feedback (navigation) |

## Communication Patterns Diagrams

### Topic Communication (Publish-Subscribe)
```
     Publisher Node A          Topic: /sensor_data          Subscriber Node B
    +----------------+          +-------------+              +------------------+
    |                | Publish  |             |  Subscribe   |                  |
    |  Publish Data  |--------->|  /sensor_   |------------->|  Process Data    |
    |  (e.g., IMU)   |          |   data      |              |  (e.g., filter)  |
    |                |          |             |              |                  |
    +----------------+          +-------------+              +------------------+
                                    |
                                    | Subscribe
                                    v
                              +------------------+
                              | Subscriber Node C|
                              |                  |
                              | Process Data     |
                              | (e.g., display)  |
                              |                  |
                              +------------------+
```

### Service Communication (Request-Response)
```
   Client Node                        Service Server Node
   +-------------+                    +------------------+
   |             |   Request          |                  |
   | Send Request|------------------->| Receive Request  |
   | (e.g.,     |   (e.g., add_two_  | and Process      |
   | nav goal)   |    ints)           | (e.g., calculate)|
   |             |                    |                  |
   |             |   Response         |                  |
   | Receive     |<-------------------| Send Response    |
   | Response    |   (e.g., result)   | (e.g., sum)      |
   | (e.g.,      |                    |                  |
   | success)    |                    |                  |
   +-------------+                    +------------------+
```

### Action Communication
```
   Client Node                        Action Server Node
   +-------------+                    +------------------+
   |             |   Goal             |                  |
   | Send Goal   |------------------->| Receive &        |
   | (e.g.,      |   (e.g., move_    | Start Execution  |
   | move_base)  |    to_goal)       |                  |
   |             |                    |                  |
   |             |   Feedback         |                  |
   | Receive     |<-------------------| Send Feedback    |
   | Feedback    |   (e.g., progress)| (e.g., position) |
   | (e.g.,      |                    |                  |
   | progress)   |                    |                  |
   |             |   Result           |                  |
   | Receive     |<-------------------| Send Result      |
   | Result      |   (e.g., final    | (e.g., success/  |
   | (e.g.,      |    status)         |  failure)        |
   | success)    |                    |                  |
   +-------------+                    +------------------+
```

## Navigation

- **Previous**: [Architecture](./architecture)
- **Next**: [URDF for Humanoids](./urdf-humanoids)
- [Introduction](/)