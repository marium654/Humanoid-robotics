# ROS 2 Architecture

## Overview

This section explores the architectural design of ROS 2, including its underlying communication patterns and system design principles.

## DDS-Based Communication

ROS 2 uses DDS (Data Distribution Service) as its underlying communication middleware. DDS provides:

- **Publisher-Subscriber Pattern**: Asynchronous message passing between nodes
- **Request-Reply Pattern**: Synchronous communication for services
- **Discovery**: Automatic discovery of nodes and topics
- **Quality of Service (QoS)**: Configurable reliability and performance settings

## Client Libraries

ROS 2 supports multiple client libraries:

- **rclcpp**: C++ client library
- **rclpy**: Python client library
- **rcl**: Common client library layer
- **rmw**: ROS Middleware Interface

## Quality of Service (QoS) Settings

QoS settings allow you to configure communication behavior:

- **Reliability**: Best effort or reliable delivery
- **Durability**: Volatile or transient local
- **History**: Keep last N messages or keep all
- **Deadline**: Time constraints for message delivery
- **Liveliness**: How to determine if a publisher is alive

## Node Architecture

In ROS 2, nodes are designed to be:

- **Lightweight**: Minimal overhead for node creation
- **Isolated**: Each node runs in its own process
- **Communicative**: Nodes communicate via topics, services, and actions

## Launch System

The launch system in ROS 2 provides:

- **Declarative launch files**: YAML-based configuration
- **Python launch files**: More complex launch logic
- **Composable nodes**: Multiple nodes in a single process

## Navigation

- **Previous**: [Fundamentals](./fundamentals)
- **Next**: [Nodes, Topics, Services](./nodes-topics-services)
- [Introduction](/)