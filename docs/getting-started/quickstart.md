# Quickstart Guide: Physical AI & Humanoid Robotics Book

## Overview

Welcome to the Physical AI & Humanoid Robotics Book - a comprehensive guide to building intelligent humanoid robots using modern robotics frameworks. This quickstart guide will help you navigate the complete book and get started with the core concepts and technologies.

## Book Structure

The book is organized into 4 comprehensive modules:

### Module 1: The Robotic Nervous System (ROS 2)
- **Core Focus**: ROS 2 fundamentals as the control backbone of humanoid robots
- **Key Topics**: Nodes, topics, services, URDF for humanoids, real-time control
- **Learning Outcome**: Build working ROS 2 nodes and understand humanoid control architecture

### Module 2: The Digital Twin (Gazebo & Unity)
- **Core Focus**: Simulation workflows using Gazebo and Unity
- **Key Topics**: Gazebo/Unity setup, SDF/URDF usage, sensor simulation, ROS integration
- **Learning Outcome**: Run Gazebo simulations connected to ROS 2 and visualize real-time motion in Unity

### Module 3: The AI-Robot Brain (NVIDIA Isaac)
- **Core Focus**: Perception, synthetic data, navigation, and reinforcement learning
- **Key Topics**: Isaac Sim, Isaac ROS, perception pipelines, Nav2, RL-based control
- **Learning Outcome**: Run Isaac Sim scenes with humanoids and configure perception/navigation pipelines

### Module 4: Vision-Language-Action (VLA)
- **Core Focus**: LLMs, Whisper, and multi-modal AI for natural interaction
- **Key Topics**: VLA foundations, voice-to-action, LLM-based planning, Capstone workflow
- **Learning Outcome**: Build voice-controlled robot interfaces and implement LLM task planners

## Getting Started

### Prerequisites

Before diving into the book, ensure you have:

- **ROS 2 Humble Hawksbill** installed and configured
- **Basic Python programming skills** (Python 3.8+ recommended)
- **Familiarity with Linux command line**
- **Git and GitHub account** for accessing examples
- **Sufficient system resources** for simulation environments (8GB+ RAM recommended)

### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/humanoid-robotics.git
   cd humanoid-robotics
   ```

2. **Install project dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm run start
   ```

4. **Access the book locally**:
   Open `http://localhost:3000` in your browser

### Recommended Learning Path

For optimal learning experience, follow this sequence:

1. **Begin with Module 1** - Get comfortable with ROS 2 fundamentals
2. **Progress to Module 2** - Learn simulation environments (Gazebo/Unity)
3. **Advance to Module 3** - Master AI perception and navigation
4. **Complete with Module 4** - Explore VLA and cognitive planning

### Validation Steps

To ensure your setup is working correctly:

1. **Verify Docusaurus build**:
   ```bash
   npm run build
   ```
   You should see: `[SUCCESS] Generated static files in "build".`

2. **Test PDF export**:
   ```bash
   node scripts/generate-pdf.js
   ```
   A `physical-ai-book.pdf` file should be created in the root directory.

3. **Run local server**:
   ```bash
   npm run serve
   ```
   Access the book at `http://localhost:3000`

## Code Examples Directory

All code examples are organized in the `static/files/` directory:

- **Module 1 Examples**: `static/files/module-1-ros2/`
- **Module 2 Examples**: `static/files/module-2-digital-twin/`
- **Module 3 Examples**: `static/files/module-3-ai-brain/`
- **Module 4 Examples**: `static/files/module-4-vla/`

Each module contains complete, working examples with detailed README files explaining how to run and adapt them.

## Troubleshooting

If you encounter issues:

- Check the [Troubleshooting Guide](../appendices/troubleshooting.md) for common problems
- Verify all prerequisites are properly installed
- Ensure you're using the correct ROS 2 distribution (Humble Hawksbill)
- Review the [Glossary](../appendices/glossary.md) for technical term definitions

## Next Steps

- Start with [Module 1: The Robotic Nervous System](../module-1-ros2/overview.md)
- Explore the complete [Book Introduction](../intro.md)
- Access additional resources in the [Appendices](../appendices/overview)