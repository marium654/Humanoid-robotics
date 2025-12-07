# Unity Scene Descriptions for Humanoid Robotics

## Overview

This section provides text-based descriptions of Unity scenes for humanoid robotics applications. These descriptions help developers understand and recreate complex Unity scenes for humanoid robot simulation and visualization.

## Basic Humanoid Robot Scene

### Scene: Simple Humanoid Arena

**Description**: A basic scene with a humanoid robot in a simple environment for testing basic movements and controls.

**Hierarchy**:
```
- Scene Root
  - Directional Light (sun-like lighting)
  - Main Camera (positioned for robot overview)
  - Robot (humanoid model with joint configuration)
    - Torso
    - Head
    - Left Arm
      - Shoulder
      - Upper Arm
      - Lower Arm
    - Right Arm
      - Shoulder
      - Upper Arm
      - Lower Arm
    - Left Leg
      - Hip
      - Thigh
      - Shin
      - Foot
    - Right Leg
      - Hip
      - Thigh
      - Shin
      - Foot
  - Ground Plane (with realistic material)
  - Spawn Point (robot starting position)
```

**Components**:
- **Robot Controller**: Manages joint movements and receives commands
- **Physics Materials**: Realistic friction and bounciness settings
- **Lighting**: Directional light with shadows
- **Camera**: Follows robot with smooth tracking

**Settings**:
- Time scale: 1.0 (real-time)
- Fixed timestep: 0.01 (100 Hz for control)
- Gravity: Standard Earth gravity (-9.81 Y)

## Advanced Humanoid Environment Scene

### Scene: Indoor Navigation Course

**Description**: A complex indoor environment with obstacles, furniture, and navigation challenges for humanoid robot testing.

**Hierarchy**:
```
- Scene Root
  - Lighting System
    - Directional Light (main illumination)
    - Point Light (room lighting)
  - Main Camera Rig
    - Main Camera
    - Camera Controller
  - Environment
    - Floor (plane with tile material)
    - Walls (cuboids with wall material)
    - Doorways (passages between rooms)
    - Furniture
      - Table (obstacle for navigation)
      - Chair (movable object)
      - Shelf (static obstacle)
  - Humanoid Robot
    - Robot Root
      - All robot links and joints
      - Robot Controller
      - ROS Connection
  - Navigation Markers
    - Waypoint 1 (start point)
    - Waypoint 2 (intermediate goal)
    - Waypoint 3 (final destination)
  - Obstacles
    - Moving Obstacle (simple animated object)
    - Static Obstacle (fixed barrier)
```

**Components**:
- **Navigation Mesh**: For pathfinding algorithms
- **Robot Controller**: Advanced movement and manipulation
- **Sensor Systems**: Camera, IMU, and proximity sensors
- **Interactive Elements**: Movable furniture, doors

**Settings**:
- Physics: Optimized for real-time humanoid simulation
- Rendering: Quality settings balanced for performance
- Audio: Environmental sounds for realism

## Unity Perception Scene

### Scene: Synthetic Data Generation

**Description**: A scene configured for generating synthetic sensor data for machine learning applications.

**Hierarchy**:
```
- Scene Root
  - Perception Camera Rig
    - RGB Camera
    - Depth Camera
    - Semantic Segmentation Camera
    - Camera Controller (random movement)
  - Lighting System
    - Multiple Directional Lights
    - Randomized Intensity Script
  - Humanoid Robot (varied poses)
    - Robot Model
    - Pose Controller
    - Animation System
  - Background Environment
    - Randomized Objects
    - Procedural Placement
    - Material Randomization
  - Annotation System
    - Bounding Box Generator
    - Pose Estimator
    - Data Logger
  - Perception Scripts
    - Synthetic Data Generator
    - Label Processor
    - Dataset Exporter
```

**Components**:
- **Perception Tools**: RGB, depth, and semantic cameras
- **Randomization System**: Varies lighting, objects, and poses
- **Annotation Tools**: Generates ground truth data
- **Dataset Export**: Saves data in ML-compatible formats

**Settings**:
- Render Pipeline: Optimized for fast synthetic data generation
- Quality: Lower settings for faster rendering
- Update Rate: Maximum for data generation speed

## ROS Integration Scene

### Scene: ROS-Unity Bridge Test

**Description**: A scene designed to test ROS integration with Unity, including command and control functionality.

**Hierarchy**:
```
- Scene Root
  - ROS Connection Manager
    - ROS TCP Connector
    - Message Handler
    - Topic Manager
  - Main Camera
  - Humanoid Robot
    - Robot Model
    - Joint Controllers (for each actuator)
    - Sensor Emulators
    - State Publisher
  - Control Interface
    - Command Receiver
    - Behavior Trees
    - Animation Controller
  - Debug Visualization
    - TF Frames Display
    - Sensor Data Overlay
    - Performance Monitor
```

**Components**:
- **ROS Connection**: TCP/IP communication with ROS nodes
- **Joint Control**: Receives commands and updates robot pose
- **Sensor Simulation**: Emulates ROS sensor messages
- **State Publishing**: Sends robot state back to ROS

**Settings**:
- Network: Configured for ROS communication
- Timing: Synchronized with ROS clock
- Error Handling: Robust connection management

## Scene Configuration Best Practices

### 1. Performance Optimization
- Use object pooling for frequently instantiated objects
- Implement level-of-detail (LOD) systems
- Optimize mesh complexity for real-time simulation
- Use occlusion culling for large environments

### 2. Physics Configuration
- Set appropriate fixed timestep (typically 0.01 for robotics)
- Configure solver settings for humanoid stability
- Use proper mass and inertia values for robot links
- Implement joint safety limits

### 3. Visualization Settings
- Configure camera parameters to match real sensors
- Set appropriate field of view and resolution
- Implement realistic lighting conditions
- Use materials that match real-world properties

### 4. Integration Considerations
- Plan coordinate system conversions between Unity and ROS
- Implement proper timestamp synchronization
- Design modular scene architecture for reusability
- Include debugging and visualization tools

## Example Scene Setup Script

```csharp
// SceneSetup.cs - Example script for configuring a humanoid scene
using UnityEngine;

public class SceneSetup : MonoBehaviour
{
    [Header("Robot Configuration")]
    public GameObject humanoidRobot;
    public float simulationSpeed = 1.0f;
    public bool enablePhysics = true;

    [Header("Environment")]
    public GameObject[] obstacles;
    public Material[] environmentMaterials;

    [Header("Camera Settings")]
    public Camera mainCamera;
    public float followDistance = 5.0f;
    public float followHeight = 2.0f;

    void Start()
    {
        ConfigureRobot();
        SetupEnvironment();
        ConfigureCamera();
        InitializeSimulation();
    }

    void ConfigureRobot()
    {
        if (humanoidRobot != null)
        {
            // Configure robot-specific settings
            var robotController = humanoidRobot.GetComponent<HumanoidController>();
            if (robotController != null)
            {
                robotController.simulationSpeed = simulationSpeed;
            }

            // Enable/disable physics as needed
            Rigidbody[] robotBodies = humanoidRobot.GetComponentsInChildren<Rigidbody>();
            foreach (Rigidbody rb in robotBodies)
            {
                rb.isKinematic = !enablePhysics;
            }
        }
    }

    void SetupEnvironment()
    {
        // Configure environment materials
        foreach (Material mat in environmentMaterials)
        {
            if (mat != null)
            {
                // Apply any special properties needed for simulation
                mat.SetFloat("_Metallic", 0.1f);
                mat.SetFloat("_Smoothness", 0.5f);
            }
        }

        // Position obstacles
        foreach (GameObject obstacle in obstacles)
        {
            if (obstacle != null)
            {
                // Apply any randomization or specific positioning
                obstacle.layer = LayerMask.NameToLayer("Obstacle");
            }
        }
    }

    void ConfigureCamera()
    {
        if (mainCamera != null && humanoidRobot != null)
        {
            // Set up camera to follow robot
            Vector3 offset = new Vector3(0, followHeight, -followDistance);
            mainCamera.transform.position = humanoidRobot.transform.position + offset;
            mainCamera.transform.LookAt(humanoidRobot.transform);
        }
    }

    void InitializeSimulation()
    {
        // Set up any simulation-specific configurations
        Time.timeScale = simulationSpeed;

        // Initialize ROS connection if needed
        #if ROS2_FOUND
        InitializeROSConnection();
        #endif
    }

    #if ROS2_FOUND
    void InitializeROSConnection()
    {
        // Initialize ROS connection for this scene
        var rosConnection = GetComponent<ROSConnection>();
        if (rosConnection != null)
        {
            rosConnection.InitializeTCP("127.0.0.1", 10000);
        }
    }
    #endif
}
```

## Navigation

- [Unity Setup](./setup)
- [Module 3: The AI-Robot Brain](../../module-3-ai-brain/overview)
- [Introduction](/)