# Hello World Node Example

## Overview

This example demonstrates a complete ROS 2 node that serves as a "Hello World" for humanoid robotics. It includes a publisher, subscriber, and service, demonstrating the basic communication patterns.

## Complete Node Example

Here's a complete ROS 2 node that demonstrates multiple communication patterns:

```python
#!/usr/bin/env python3
# hello_world_node.py

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
from std_msgs.msg import String
from example_interfaces.srv import AddTwoInts
import time


class HelloWorldNode(Node):
    def __init__(self):
        super().__init__('hello_world_node')

        # Create QoS profile for real-time communication
        qos_profile = QoSProfile(
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            history=QoSHistoryPolicy.KEEP_LAST
        )

        # Publisher
        self.publisher_ = self.create_publisher(String, 'hello_world', qos_profile)

        # Subscriber
        self.subscription = self.create_subscription(
            String,
            'hello_response',
            self.listener_callback,
            qos_profile
        )

        # Service
        self.srv = self.create_service(AddTwoInts, 'hello_add', self.add_callback)

        # Timer for publishing
        timer_period = 2  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)

        # Counter
        self.i = 0

        self.get_logger().info('Hello World Node Started!')

    def timer_callback(self):
        """Callback for the timer that publishes messages"""
        msg = String()
        msg.data = f'Hello World: {self.i} - Time: {time.time()}'
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"')
        self.i += 1

    def listener_callback(self, msg):
        """Callback for the subscriber"""
        self.get_logger().info(f'Received: "{msg.data}"')

    def add_callback(self, request, response):
        """Callback for the service"""
        response.sum = request.a + request.b
        self.get_logger().info(f'Incoming request: {request.a} + {request.b} = {response.sum}')
        return response


def main(args=None):
    rclpy.init(args=args)

    hello_world_node = HelloWorldNode()

    try:
        rclpy.spin(hello_world_node)
    except KeyboardInterrupt:
        pass
    finally:
        hello_world_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Package Configuration

To run this example, you'll need to create a package with the following structure:

```
hello_world_package/
├── package.xml
├── setup.py
├── setup.cfg
└── hello_world_package/
    ├── __init__.py
    └── hello_world_node.py
```

### package.xml

```xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>hello_world_package</name>
  <version>0.0.0</version>
  <description>Hello World Package for ROS 2</description>
  <maintainer email="user@example.com">User Name</maintainer>
  <license>Apache-2.0</license>

  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_flake8</test_depend>
  <test_depend>ament_pep257</test_depend>
  <test_depend>python3-pytest</test_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

### setup.py

```python
from setuptools import setup
from glob import glob
import os

package_name = 'hello_world_package'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your.email@example.com',
    description='Hello World Package for ROS 2',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'hello_world_node = hello_world_package.hello_world_node:main',
        ],
    },
)
```

## Running the Example

1. Create the package structure as shown above
2. Copy the Python code into `hello_world_package/hello_world_node.py`
3. Copy the XML content into `package.xml`
4. Copy the setup.py content into `setup.py`
5. Build the package:
   ```bash
   colcon build --packages-select hello_world_package
   ```
6. Source the workspace:
   ```bash
   source install/setup.bash
   ```
7. Run the node:
   ```bash
   ros2 run hello_world_package hello_world_node
   ```

## Testing the Communication

You can test the different communication patterns:

### Publishing a Message
```bash
ros2 topic pub /hello_response std_msgs/String "data: 'Hello from command line!'"
```

### Calling the Service
```bash
ros2 service call /hello_add example_interfaces/srv/AddTwoInts "{a: 2, b: 3}"
```

### Listing Topics and Services
```bash
ros2 topic list
ros2 service list
```

## Expected Output

When running the node, you should see output like:

```
[INFO] [1699000000.123456789] [hello_world_node]: Hello World Node Started!
[INFO] [1699000002.123456789] [hello_world_node]: Publishing: "Hello World: 0 - Time: 1699000002.123456"
[INFO] [1699000004.123456789] [hello_world_node]: Publishing: "Hello World: 1 - Time: 1699000004.123456"
```

## Navigation

- **Previous**: [Real-time Control](../tutorials/real-time-control)
- [Introduction](/)
- [Module 2: The Digital Twin](../../module-2-digital-twin/overview)