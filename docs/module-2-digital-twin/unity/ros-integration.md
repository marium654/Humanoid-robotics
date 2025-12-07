# ROS-Unity Integration

## Overview

This section covers the integration between ROS 2 and Unity for humanoid robotics applications. The integration enables bidirectional communication between the ROS 2 ecosystem and Unity's advanced visualization and simulation capabilities.

## Architecture of ROS-Unity Integration

### Communication Layer

The ROS-Unity integration uses a TCP connection bridge:

```
ROS 2 Nodes ←→ ROS-TCP-Endpoint ←→ Unity ROSConnection ←→ Unity Scene
```

### Message Flow

1. **ROS to Unity**: Commands, sensor data, and state information
2. **Unity to ROS**: Simulation status, visualization data, and feedback
3. **Synchronization**: Coordinate frames, timing, and state consistency

## Setting Up the Connection

### ROS-TCP-Endpoint

First, install and run the ROS-TCP-Endpoint:

```bash
# Install the ROS-TCP-Endpoint package
git clone https://github.com/Unity-Technologies/ROS-TCP-Endpoint.git
cd ROS-TCP-Endpoint
pip3 install -e .

# Run the endpoint
python3 ros_tcp_endpoint/endpoint.py --port 10000
```

### Unity ROS Connection

In Unity, add the ROSConnection prefab to your scene:

```csharp
// ROSConnectionSetup.cs
using Unity.Robotics.ROSTCPConnector;

public class ROSConnectionSetup : MonoBehaviour
{
    public string rosIPAddress = "127.0.0.1";
    public int rosPort = 10000;
    public bool useWebSocket = false;

    void Start()
    {
        ROSConnection.instance = this;
        if (useWebSocket)
        {
            ROSConnection.InitializeWebSocket(rosIPAddress, rosPort);
        }
        else
        {
            ROSConnection.InitializeTCP(rosIPAddress, rosPort);
        }
    }
}
```

## Publishing and Subscribing to Topics

### Publishing Messages from Unity

```csharp
// UnityPublisher.cs
using Unity.Robotics.ROSTCPConnector;
using Unity.Robotics.ROSTCPConnector.MessageTypes.Std_msgs;
using Unity.Robotics.ROSTCPConnector.MessageTypes.Sensor_msgs;
using UnityEngine;

public class UnityPublisher : MonoBehaviour
{
    ROSConnection ros;

    // Topics to publish
    public string jointStateTopic = "/unity_joint_states";
    public string tfTopic = "/unity_tf";
    public string robotStatusTopic = "/unity_robot_status";

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();

        // Register publishers
        ros.RegisterPublisher<JointStateMsg>(jointStateTopic);
        ros.RegisterPublisher<StringMsg>(robotStatusTopic);
    }

    void Update()
    {
        // Publish joint states periodically
        if (Time.frameCount % 60 == 0) // Every 60 frames (approx. 1 Hz if running at 60 FPS)
        {
            PublishJointStates();
            PublishRobotStatus();
        }
    }

    void PublishJointStates()
    {
        // Create joint state message
        var jointState = new JointStateMsg
        {
            name = new string[] { "hip_joint", "knee_joint", "ankle_joint" },
            position = new double[] { 0.1, 0.2, 0.3 },
            velocity = new double[] { 0.0, 0.0, 0.0 },
            effort = new double[] { 0.0, 0.0, 0.0 },
            header = new HeaderMsg
            {
                stamp = new TimeMsg { sec = (int)Time.time, nanosec = 0 },
                frame_id = "base_link"
            }
        };

        ros.Publish(jointStateTopic, jointState);
    }

    void PublishRobotStatus()
    {
        var statusMsg = new StringMsg($"Unity Simulation Time: {Time.time}");
        ros.Publish(robotStatusTopic, statusMsg);
    }
}
```

### Subscribing to ROS Topics in Unity

```csharp
// UnitySubscriber.cs
using Unity.Robotics.ROSTCPConnector;
using Unity.Robotics.ROSTCPConnector.MessageTypes.Std_msgs;
using Unity.Robotics.ROSTCPConnector.MessageTypes.Sensor_msgs;
using UnityEngine;

public class UnitySubscriber : MonoBehaviour
{
    ROSConnection ros;

    // Topics to subscribe to
    public string jointCommandTopic = "/joint_commands";
    public string robotCommandTopic = "/robot_command";

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();

        // Subscribe to topics
        ros.Subscribe<Float32Msg>(jointCommandTopic, OnJointCommandReceived);
        ros.Subscribe<StringMsg>(robotCommandTopic, OnRobotCommandReceived);
    }

    void OnJointCommandReceived(Float32Msg msg)
    {
        Debug.Log($"Received joint command: {msg.data}");
        // Process the joint command
        ProcessJointCommand(msg.data);
    }

    void OnRobotCommandReceived(StringMsg msg)
    {
        Debug.Log($"Received robot command: {msg.data}");
        // Process the robot command
        ProcessRobotCommand(msg.data);
    }

    void ProcessJointCommand(float command)
    {
        // Apply the command to the Unity robot model
        // This could update joint angles, torques, etc.
    }

    void ProcessRobotCommand(string command)
    {
        // Process high-level robot commands
        switch (command.ToLower())
        {
            case "move_forward":
                MoveRobotForward();
                break;
            case "turn_left":
                TurnRobotLeft();
                break;
            case "turn_right":
                TurnRobotRight();
                break;
            case "stop":
                StopRobot();
                break;
        }
    }

    void MoveRobotForward()
    {
        // Implementation for moving robot forward
        transform.Translate(Vector3.forward * Time.deltaTime);
    }

    void TurnRobotLeft()
    {
        // Implementation for turning robot left
        transform.Rotate(Vector3.up, -90 * Time.deltaTime);
    }

    void TurnRobotRight()
    {
        // Implementation for turning robot right
        transform.Rotate(Vector3.up, 90 * Time.deltaTime);
    }

    void StopRobot()
    {
        // Implementation for stopping robot
        // This might involve setting velocities to zero
    }
}
```

## Humanoid Robot Control Integration

### Forward Kinematics in Unity

```csharp
// ForwardKinematics.cs
using UnityEngine;
using System.Collections.Generic;

public class ForwardKinematics : MonoBehaviour
{
    [System.Serializable]
    public class Joint
    {
        public Transform transform;
        public float angle;
        public Vector3 axis = Vector3.up;
        public float lowerLimit = -90f;
        public float upperLimit = 90f;
    }

    public List<Joint> joints = new List<Joint>();
    public Transform endEffector;

    void Update()
    {
        CalculateFK();
    }

    void CalculateFK()
    {
        // Apply joint angles to transforms
        foreach (var joint in joints)
        {
            // Apply angle limits
            joint.angle = Mathf.Clamp(joint.angle, joint.lowerLimit, joint.upperLimit);

            // Rotate the joint
            joint.transform.localRotation = Quaternion.AngleAxis(joint.angle, joint.axis);
        }
    }

    public void SetJointAngles(float[] angles)
    {
        for (int i = 0; i < Mathf.Min(angles.Length, joints.Count); i++)
        {
            joints[i].angle = angles[i];
        }
    }

    public float[] GetJointAngles()
    {
        float[] angles = new float[joints.Count];
        for (int i = 0; i < joints.Count; i++)
        {
            angles[i] = joints[i].angle;
        }
        return angles;
    }
}
```

### Inverse Kinematics Integration

```csharp
// InverseKinematics.cs
using UnityEngine;

public class InverseKinematics : MonoBehaviour
{
    public Transform target;  // Where we want the end effector to go
    public Transform pole;    // Optional pole for orientation

    [Header("Chain Configuration")]
    public Transform joint1;
    public Transform joint2;
    public Transform joint3;  // End effector

    [Header("Constraints")]
    public float maxIterations = 10;
    public float precision = 0.01f;

    void LateUpdate()
    {
        SolveIK();
    }

    void SolveIK()
    {
        if (target == null) return;

        Vector3 targetPosition = target.position;
        Vector3 startJointPos = joint1.position;

        // Calculate vectors
        Vector3 toTarget = targetPosition - startJointPos;
        Vector3 toJoint3 = joint3.position - startJointPos;

        // Calculate lengths
        float len1 = Vector3.Distance(joint1.position, joint2.position);
        float len2 = Vector3.Distance(joint2.position, joint3.position);
        float targetLength = toTarget.magnitude;

        // Check if target is reachable
        if (targetLength > len1 + len2)
        {
            // Target is unreachable - stretch toward it
            joint2.position = startJointPos + toTarget.normalized * len1;
            joint3.position = joint2.position + (targetPosition - joint2.position).normalized * len2;
        }
        else if (targetLength < Mathf.Abs(len1 - len2))
        {
            // Target is inside reachable range - compress
            Vector3 direction = (targetPosition - startJointPos).normalized;
            joint2.position = startJointPos + direction * len1;
            joint3.position = startJointPos + direction * (len1 + len2);
        }
        else
        {
            // Target is reachable - calculate elbow position
            float cosAngle2 = (len1 * len1 + len2 * len2 - targetLength * targetLength) / (2 * len1 * len2);
            float angle2 = Mathf.Acos(Mathf.Clamp(cosAngle2, -1f, 1f));

            float angle1 = Mathf.Atan2(toTarget.y, toTarget.x) -
                          Mathf.Atan2(len2 * Mathf.Sin(angle2), len1 + len2 * Mathf.Cos(angle2));

            // Apply rotations
            joint2.localRotation = joint1.localRotation * Quaternion.Euler(0, 0, angle1 * Mathf.Rad2Deg);
            joint3.localRotation = joint2.localRotation * Quaternion.Euler(0, 0, (angle2 - Mathf.PI) * Mathf.Rad2Deg);
        }

        // Align end effector with target
        joint3.LookAt(target);
    }
}
```

## Sensor Data Integration

### Camera Sensor Integration

```csharp
// UnityCameraSensor.cs
using Unity.Robotics.ROSTCPConnector;
using Unity.Robotics.ROSTCPConnector.MessageTypes.Sensor_msgs;
using Unity.Robotics.ROSTCPConnector.MessageTypes.Std_msgs;
using UnityEngine;

public class UnityCameraSensor : MonoBehaviour
{
    ROSConnection ros;
    public Camera sensorCamera;
    public string imageTopic = "/unity_camera/image_raw";
    public string infoTopic = "/unity_camera/camera_info";

    [Header("Camera Settings")]
    public int imageWidth = 640;
    public int imageHeight = 480;
    public float updateRate = 30f; // Hz

    private RenderTexture renderTexture;
    private Texture2D texture2D;
    private float lastUpdateTime;

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<ImageMsg>(imageTopic);

        SetupCamera();
    }

    void SetupCamera()
    {
        // Create render texture for camera output
        renderTexture = new RenderTexture(imageWidth, imageHeight, 24);
        sensorCamera.targetTexture = renderTexture;

        texture2D = new Texture2D(imageWidth, imageHeight, TextureFormat.RGB24, false);
    }

    void Update()
    {
        if (Time.time - lastUpdateTime >= 1f / updateRate)
        {
            PublishCameraImage();
            lastUpdateTime = Time.time;
        }
    }

    void PublishCameraImage()
    {
        // Set the active render texture and copy its contents
        RenderTexture.active = renderTexture;
        texture2D.ReadPixels(new Rect(0, 0, imageWidth, imageHeight), 0, 0);
        texture2D.Apply();

        // Convert texture to byte array
        byte[] imageData = texture2D.EncodeToJPG();

        // Create and publish ROS image message
        var imageMsg = new ImageMsg
        {
            header = new HeaderMsg
            {
                stamp = new TimeMsg { sec = (int)Time.time, nanosec = (int)((Time.time % 1) * 1e9) },
                frame_id = transform.name
            },
            height = (uint)imageHeight,
            width = (uint)imageWidth,
            encoding = "rgb8",
            is_bigendian = 0,
            step = (uint)(imageWidth * 3), // 3 bytes per pixel for RGB
            data = imageData
        };

        ros.Publish(imageTopic, imageMsg);
    }
}
```

## Coordinate System Conversion

Unity and ROS use different coordinate systems. Here's how to handle the conversion:

```csharp
// CoordinateConverter.cs
using UnityEngine;

public static class CoordinateConverter
{
    // Unity: X=right, Y=up, Z=forward
    // ROS: X=forward, Y=left, Z=up
    public static Vector3 UnityToRos(Vector3 unityVector)
    {
        return new Vector3(unityVector.z, -unityVector.x, unityVector.y);
    }

    public static Vector3 RosToUnity(Vector3 rosVector)
    {
        return new Vector3(-rosVector.y, rosVector.z, rosVector.x);
    }

    public static Quaternion UnityToRos(Quaternion unityRotation)
    {
        Vector3 euler = unityRotation.eulerAngles;
        // Convert Euler angles to ROS coordinate system
        Vector3 rosEuler = new Vector3(euler.x, euler.z, euler.y);
        rosEuler.x = -rosEuler.x; // Invert X
        rosEuler.y = -rosEuler.y; // Invert Y
        return Quaternion.Euler(rosEuler);
    }

    public static PoseMsg UnityToRosPose(Transform transform)
    {
        Vector3 position = UnityToRos(transform.position);
        Quaternion rotation = UnityToRos(transform.rotation);

        return new PoseMsg
        {
            position = new PointMsg { x = position.x, y = position.y, z = position.z },
            orientation = new QuaternionMsg { x = rotation.x, y = rotation.y, z = rotation.z, w = rotation.w }
        };
    }
}
```

## Best Practices for ROS-Unity Integration

### 1. Performance Optimization

- Use FixedUpdate for physics-related updates
- Batch messages when possible to reduce network overhead
- Implement proper update rates for different sensor types
- Use object pooling for frequently created/destroyed objects

### 2. Error Handling

- Implement reconnection logic for dropped connections
- Add timeouts for message exchanges
- Log connection status and errors for debugging
- Implement graceful degradation when connection is lost

### 3. Data Synchronization

- Maintain consistent timestamps between Unity and ROS
- Implement proper state synchronization mechanisms
- Handle latency in bidirectional communication
- Use appropriate interpolation for smooth visualization

## Navigation

- **Previous**: [Unity Setup](./setup)
- **Next**: [ROS-Gazebo Integration](../integration/ros-gazebo)
- [Introduction](/)