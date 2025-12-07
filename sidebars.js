/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    {
      type: 'category',
      label: 'Getting Started',
      items: [
        'intro',
        {
          type: 'category',
          label: 'Getting Started',
          items: [
            'getting-started/installation',
            'getting-started/prerequisites',
          ],
        },
      ],
    },
    {
      type: 'category',
      label: 'Module 1: The Robotic Nervous System (ROS 2)',
      items: [
        'module-1-ros2/overview',
        {
          type: 'category',
          label: 'Concepts',
          items: [
            'module-1-ros2/concepts/fundamentals',
            'module-1-ros2/concepts/architecture',
            'module-1-ros2/concepts/nodes-topics-services',
            'module-1-ros2/concepts/urdf-humanoids',
          ],
        },
        {
          type: 'category',
          label: 'Tutorials',
          items: [
            'module-1-ros2/tutorials/python-basics',
            'module-1-ros2/tutorials/real-time-control',
          ],
        },
        {
          type: 'category',
          label: 'Examples',
          items: [
            'module-1-ros2/examples/hello-world-node',
            'module-1-ros2/examples/move-arm-control',
            'module-1-ros2/examples/walking-pattern-generator',
          ],
        },
      ],
    },
    {
      type: 'category',
      label: 'Module 2: The Digital Twin (Gazebo & Unity)',
      items: [
        'module-2-digital-twin/overview',
        {
          type: 'category',
          label: 'Gazebo',
          items: [
            'module-2-digital-twin/gazebo/setup',
            'module-2-digital-twin/gazebo/sdf-urdf',
            'module-2-digital-twin/gazebo/sensor-simulation',
          ],
        },
        {
          type: 'category',
          label: 'Unity',
          items: [
            'module-2-digital-twin/unity/setup',
            'module-2-digital-twin/unity/ros-integration',
            'module-2-digital-twin/unity/scene-descriptions',
          ],
        },
        {
          type: 'category',
          label: 'Integration',
          items: [
            'module-2-digital-twin/integration/ros-gazebo',
            'module-2-digital-twin/integration/environment-building',
          ],
        },
        {
          type: 'category',
          label: 'Examples',
          items: [
            'module-2-digital-twin/examples/humanoid-urdf-example',
          ],
        },
      ],
    },
    {
      type: 'category',
      label: 'Module 3: The AI-Robot Brain (NVIDIA Isaac)',
      items: [
        'module-3-ai-brain/overview',
        {
          type: 'category',
          label: 'Isaac Sim',
          items: [
            'module-3-ai-brain/isaac-sim/setup',
          ],
        },
        {
          type: 'category',
          label: 'Perception',
          items: [
            'module-3-ai-brain/perception/synthetic-data',
            'module-3-ai-brain/perception/pipelines',
          ],
        },
        {
          type: 'category',
          label: 'Navigation',
          items: [
            'module-3-ai-brain/navigation/nav2-setup',
            'module-3-ai-brain/navigation/reinforcement-learning',
          ],
        },
      ],
    },
    {
      type: 'category',
      label: 'Module 4: Vision-Language-Action (VLA)',
      items: [
        'module-4-vla/overview',
        {
          type: 'category',
          label: 'Vision-Language',
          items: [
            'module-4-vla/vision-language/foundations',
            'module-4-vla/vision-language/voice-to-action',
            'module-4-vla/end-to-end-diagrams',
          ],
        },
        {
          type: 'category',
          label: 'Action Planning',
          items: [
            'module-4-vla/action-planning/llm-planning',
            'module-4-vla/action-planning/multi-modal',
            'module-4-vla/action-planning/example-planning-prompts',
            'module-4-vla/action-planning/ros2-action-examples',
          ],
        },
        {
          type: 'category',
          label: 'Capstone',
          items: [
            'module-4-vla/capstone/architecture',
            'module-4-vla/capstone/complete-workflow-example',
          ],
        },
      ],
    },
    {
      type: 'category',
      label: 'Appendices',
      items: [
        'appendices/overview',
        'appendices/glossary',
        'appendices/references',
        'appendices/troubleshooting',
        // Additional appendices will be added as needed
      ],
    },
  ],
};

module.exports = sidebars;