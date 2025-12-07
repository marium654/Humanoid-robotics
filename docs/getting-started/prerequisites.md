# Prerequisites

Before diving into the Physical AI & Humanoid Robotics book, ensure you have the necessary background and environment set up.

## Technical Background

### Programming Skills
- **Python**: Basic to intermediate level (functions, classes, modules)
- **C++**: Basic understanding (optional but helpful for some examples)
- **Linux Command Line**: Comfortable with basic commands and file navigation

### Robotics Concepts
- Basic understanding of robotics (forward/inverse kinematics, sensors, actuators)
- Knowledge of coordinate systems and transformations
- Understanding of basic control systems

### AI/ML Fundamentals
- Basic machine learning concepts (supervised/unsupervised learning)
- Neural networks fundamentals
- Understanding of perception and planning in robotics

## Development Environment Setup

### IDE/Editor
Choose one of the following:
- **VS Code** with ROS extension
- **PyCharm** for Python development
- **CLion** for C++ development
- **Qt Creator** for ROS development

### Version Control
- **Git**: Understanding of basic Git operations (clone, commit, push, pull, branch)

## Module-Specific Prerequisites

### Module 1 (ROS 2)
- Basic ROS 1 knowledge (optional but helpful)
- Understanding of topics, services, and actions
- Experience with launch files and parameters

### Module 2 (Digital Twin)
- Basic understanding of 3D graphics concepts
- Experience with simulation environments
- Knowledge of URDF/SDF formats (helpful but will be covered)

### Module 3 (NVIDIA Isaac)
- Basic understanding of CUDA and GPU computing
- Experience with Docker containers
- Familiarity with perception algorithms (CV/ML)

### Module 4 (VLA)
- Basic knowledge of large language models
- Understanding of multimodal systems
- Experience with API integration

## Recommended Learning Path

If you're missing some prerequisites:

1. **Programming**: Complete Python tutorials on functions, classes, and modules
2. **Robotics**: Review introductory robotics textbooks or online courses
3. **ROS**: Complete the ROS 2 tutorials before starting Module 1
4. **Mathematics**: Brush up on linear algebra and calculus for transformations

## System Configuration

### Environment Variables
After installing ROS 2, add the following to your `.bashrc` (Linux) or appropriate shell configuration:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash  # If you have a workspace
export GAZEBO_MODEL_PATH=$GAZEBO_MODEL_PATH:~/.gazebo/models
```

### Workspace Setup
Create a ROS 2 workspace for examples:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws
colcon build
source install/setup.bash
```

## Testing Your Setup

Verify your installation with these commands:

```bash
# Check ROS 2 installation
ros2 --version

# Test basic ROS 2 functionality
ros2 run demo_nodes_cpp talker &
ros2 run demo_nodes_py listener

# Check if Gazebo runs
gazebo --version
```

## Troubleshooting Common Issues

- **Package not found**: Ensure you've sourced the ROS 2 environment
- **Permission errors**: Check your user permissions and group memberships
- **Network issues**: Verify your internet connection for package downloads

## Next Steps

Once you've verified your prerequisites, you can proceed to the first module on ROS 2 fundamentals.