# Unity Setup for Humanoid Robotics

## Overview

This section covers the installation and configuration of Unity for humanoid robotics simulation and visualization. Unity provides advanced graphics capabilities and physics simulation that complement Gazebo for complex humanoid robot applications.

## Prerequisites

Before installing Unity, ensure you have:
- Windows 10/11, macOS 10.14+, or Ubuntu 18.04+ (LTS recommended)
- At least 8GB RAM (16GB+ recommended for complex humanoid scenes)
- Dedicated GPU with OpenGL 4.5+ or Vulkan support
- 15GB+ free disk space
- Internet connection for Unity Hub and package downloads

## Installing Unity

### Unity Hub

1. Download Unity Hub from the [Unity website](https://unity.com/download)
2. Install Unity Hub (required for managing Unity versions and projects)
3. Create a Unity ID or sign in with an existing account

### Unity Editor

1. Open Unity Hub
2. Go to the "Installs" tab
3. Click "Add" to install a Unity version
4. Select **Unity 2021.3 LTS** (recommended for robotics applications)
5. Select the following modules during installation:
   - Windows Build Support (IL2CPP) or Linux Build Support
   - Visual Studio Tools for Unity
   - Android Build Support (if needed)

## Installing Unity Robotics Hub

The Unity Robotics Hub provides essential tools for robotics development:

1. Open Unity Hub
2. Go to the "Packages" tab
3. Install "Unity Robotics Hub"
4. This includes:
   - Unity Robotics Tools
   - Unity Simulation
   - ROS-TCP-Connector
   - Unity Perception

## Creating a Robotics Project

### New Project Setup

1. In Unity Hub, click "New Project"
2. Select the "3D (Built-in Render Pipeline)" template
3. Name your project (e.g., "HumanoidRobotics")
4. Choose a location and click "Create"

### Importing Robotics Packages

After creating the project:

1. Go to Window → Package Manager
2. Install these essential packages:
   - **ROS-TCP-Connector**: For ROS 2 communication
   - **Unity Perception**: For synthetic data generation
   - **XR Interaction Toolkit**: For VR/AR interaction (if needed)
   - **Universal Render Pipeline** (optional, for better graphics)

## Configuring Unity for Humanoid Robotics

### Project Settings

Update your project settings for robotics applications:

1. Go to Edit → Project Settings
2. In "Player" settings:
   - Set "Api Compatibility Level" to .NET Standard 2.1
   - Configure "XR Settings" if using VR/AR
   - Set "Resolution and Presentation" to "Fullscreen Window" for simulation

3. In "Physics" settings:
   - Set "Default Solver Iterations" to 10+ for better stability
   - Set "Default Solver Velocity Iterations" to 2+ for humanoid joints
   - Consider using "Auto Simulation" and "Auto Sync Transforms"

### Scene Setup for Humanoid Robots

Create a basic scene structure:

1. Create a "Robot" empty GameObject as the root
2. Add a "Ground Plane" with appropriate physics material
3. Set up lighting (Directional Light for sun-like lighting)
4. Add a main camera with appropriate field of view

```csharp
// Example script for humanoid robot root
using UnityEngine;

public class HumanoidRobot : MonoBehaviour
{
    [Header("Robot Configuration")]
    public string robotName = "MyHumanoid";
    public float massScale = 1.0f;

    [Header("Simulation Settings")]
    public bool isControlledByROS = true;
    public float simulationSpeed = 1.0f;

    void Start()
    {
        Debug.Log($"Initializing humanoid robot: {robotName}");
        ConfigurePhysics();
    }

    void ConfigurePhysics()
    {
        // Apply mass scaling to all rigidbodies in the robot
        Rigidbody[] rigidbodies = GetComponentsInChildren<Rigidbody>();
        foreach (Rigidbody rb in rigidbodies)
        {
            rb.mass *= massScale;
        }
    }
}
```

## Unity-ROS 2 Connection

### Setting up ROS-TCP-Connector

1. In Unity, go to GameObject → Unity Robotics → ROS TCP Connector
2. This adds a ROSConnection prefab to your scene
3. Configure the connection settings:
   - Set the ROS communication method (TCP or WebSockets)
   - Specify the ROS master IP and port (typically localhost:10000)

### Basic ROS Communication Script

```csharp
// RobotController.cs
using System.Collections;
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using Unity.Robotics.ROSTCPConnector.MessageTypes.Std_msgs;

public class RobotController : MonoBehaviour
{
    ROSConnection ros;
    public string rosTopicName = "unity_robot_status";

    // Robot status information
    public float batteryLevel = 100.0f;
    public bool isMoving = false;

    void Start()
    {
        // Get the ROS connection static instance
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<StringMsg>(rosTopicName);

        // Start the status update coroutine
        StartCoroutine(SendStatus());
    }

    IEnumerator SendStatus()
    {
        while (true)
        {
            // Create and publish a message
            var statusMsg = new StringMsg(
                $"Robot: {gameObject.name}, Battery: {batteryLevel}%, Moving: {isMoving}"
            );

            ros.Publish(rosTopicName, statusMsg);

            // Wait for 1 second
            yield return new WaitForSeconds(1.0f);
        }
    }

    // Method to receive commands from ROS
    public void OnROSCommand(string command)
    {
        Debug.Log($"Received command: {command}");
        // Process the command
        ProcessCommand(command);
    }

    void ProcessCommand(string cmd)
    {
        switch (cmd.ToLower())
        {
            case "move_forward":
                isMoving = true;
                // Add movement logic here
                break;
            case "stop":
                isMoving = false;
                // Add stop logic here
                break;
            default:
                Debug.LogWarning($"Unknown command: {cmd}");
                break;
        }
    }
}
```

## Importing Humanoid Robot Models

### From URDF/SDF

Unity can import robot models in several ways:

1. **Manual Import**: Convert URDF to FBX using tools like `urdf2webots` or `sdf2urdf`
2. **Automatic Import**: Use the URDF Importer package (available via Package Manager)
3. **ROS Integration**: Use the ROS-TCP-Connector to send model information

### Setting up Joints and Colliders

For a humanoid robot model:

1. Ensure each link has a Collider component
2. Add Joint components between connected links:
   - **Hinge Joint**: For single-axis rotation (knees, elbows)
   - **Configurable Joint**: For complex multi-axis joints (hips, shoulders)
   - **Fixed Joint**: For permanent connections

```csharp
// JointController.cs - Example for controlling a humanoid joint
using UnityEngine;

[RequireComponent(typeof(Joint))]
public class JointController : MonoBehaviour
{
    public float targetAngle = 0f;
    public float maxTorque = 1000f;
    public float maxForce = 1000f;

    private Joint joint;
    private ConfigurableJoint configJoint;

    void Start()
    {
        joint = GetComponent<Joint>();
        configJoint = GetComponent<ConfigurableJoint>();

        if (configJoint != null)
        {
            SetupConfigurableJoint();
        }
    }

    void SetupConfigurableJoint()
    {
        // Configure joint limits and motor
        JointDrive drive = new JointDrive();
        drive.positionSpring = 10000f;  // Stiffness
        drive.positionDamper = 100f;    // Damping
        drive.maximumForce = maxForce;

        configJoint.slerpDrive = drive;
        configJoint.rotationDriveMode = RotationDriveMode.XYAndZ;
    }

    void FixedUpdate()
    {
        if (configJoint != null)
        {
            // Apply target rotation
            Quaternion targetRotation = Quaternion.Euler(0, targetAngle, 0);
            configJoint.targetRotation = targetRotation;
        }
    }

    public void SetTargetAngle(float angle)
    {
        targetAngle = angle;
    }
}
```

## Performance Optimization for Humanoid Simulation

### Graphics Settings

For real-time humanoid simulation:

1. Go to Edit → Project Settings → Quality
2. Adjust settings based on your target hardware:
   - **Real-time Global Illumination**: Disable for performance
   - **Anti-aliasing**: FXAA is often sufficient
   - **Shadows**: Set to "Hard Only" or disable for performance

### Physics Optimization

1. In Project Settings → Physics:
   - Set "Fixed Timestep" to match your desired control rate (e.g., 0.01 for 100Hz)
   - Limit "Maximum Allowed Timestep" to prevent instability
   - Adjust solver settings for humanoid stability

### LOD (Level of Detail) for Complex Robots

For complex humanoid robots with many parts:

1. Use LOD groups to reduce detail at distance
2. Implement occlusion culling for parts not in view
3. Use simpler collision meshes than visual meshes

## Troubleshooting Common Issues

### Connection Issues
- Ensure ROS bridge is running before starting Unity
- Check firewall settings that might block TCP connections
- Verify IP addresses and ports match between Unity and ROS

### Performance Issues
- Reduce scene complexity for real-time simulation
- Use object pooling for frequently instantiated objects
- Consider using Unity's Profiler to identify bottlenecks

### Physics Instability
- Ensure proper mass distribution in humanoid model
- Use appropriate joint limits and safety controllers
- Adjust physics solver settings for stability

## Navigation

- **Previous**: [Module 2 Overview](../overview)
- **Next**: [ROS-Unity Integration](./ros-integration)
- [Introduction](/)