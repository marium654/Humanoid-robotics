# Installation Guide

This guide will help you set up your environment to work with the concepts and examples in this book.

## Prerequisites

Before you begin, ensure you have the following installed on your system:

### System Requirements
- **Operating System**: Ubuntu 22.04 LTS (recommended) or Windows 10/11 with WSL2
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 50GB+ free space for simulations and tools
- **GPU**: For NVIDIA Isaac module, a modern NVIDIA GPU with CUDA support is required

### Software Requirements
1. **Git**: Version control system
2. **Python 3.10+**: For ROS 2 and Python examples
3. **C++ Compiler**: GCC 9+ or Clang 10+ for C++ examples
4. **Node.js**: Version 18+ for Docusaurus development
5. **npm**: Package manager (usually comes with Node.js)

## ROS 2 Installation

### Option 1: Ubuntu 22.04 (Recommended)

1. Set up your sources.list:
```bash
sudo apt update && sudo apt install -y curl gnupg lsb-release
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

2. Install ROS 2 Humble Hawksbill:
```bash
sudo apt update
sudo apt install ros-humble-desktop
```

3. Install ROS 2 Python tools:
```bash
sudo apt install python3-rosinstall python3-rosdep python3-vcstool
```

4. Source the ROS 2 environment:
```bash
source /opt/ros/humble/setup.bash
```

### Option 2: Windows with WSL2

1. Install WSL2 with Ubuntu 22.04
2. Follow the Ubuntu installation steps within WSL2

## Gazebo Installation

Gazebo Garden is recommended for compatibility with ROS 2 Humble:

```bash
sudo apt install gazebo
```

## Unity Installation (Optional for Module 2)

For the Unity portion of the Digital Twin module:

1. Download Unity Hub from the [Unity website](https://unity.com/download)
2. Install Unity Hub and use it to install Unity 2021.3 LTS
3. Install the Unity Robotics Hub package through Unity Package Manager

## NVIDIA Isaac Installation (Optional for Module 3)

For the NVIDIA Isaac module:

1. Install NVIDIA drivers (version 470+)
2. Install CUDA Toolkit (version 11.8+)
3. Install Isaac Sim from the NVIDIA Developer website
4. Install Isaac ROS packages:
```bash
sudo apt install ros-humble-isaac-ros-*
```

## Verification

After installation, verify your ROS 2 setup:

```bash
source /opt/ros/humble/setup.bash
ros2 --version
```

You should see the ROS 2 version information.

## Troubleshooting

- If you encounter permission errors, make sure you're following the ROS 2 installation guide carefully
- For WSL2 issues, ensure you're using the proper Ubuntu distribution
- If packages are not found, verify your sources.list configuration

## Next Steps

Once you've completed the installation, proceed to the [Prerequisites](prerequisites.md) guide to set up your development environment.