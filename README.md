# Physical AI & Humanoid Robotics Book

This repository contains a comprehensive technical book on Physical AI and Humanoid Robotics, covering ROS 2, Digital Twin technologies (Gazebo and Unity), NVIDIA Isaac, and Vision-Language-Action systems.

## Table of Contents
- [Module 1: The Robotic Nervous System (ROS 2)](./docs/module-1-ros2/overview.md)
- [Module 2: The Digital Twin (Gazebo & Unity)](./docs/module-2-digital-twin/overview.md)
- [Module 3: The AI-Robot Brain (NVIDIA Isaac)](./docs/module-3-ai-brain/overview.md)
- [Module 4: Vision-Language-Action (VLA)](./docs/module-4-vla/overview.md)

## Getting Started

To run the book locally:

1. Clone the repository
2. Install dependencies: `npm install`
3. Start the development server: `npm start`

## Building the Book

To build the static version of the book:

```bash
npm run build
```

The built site will be available in the `build/` directory.

## Deployment

This book is configured for deployment to GitHub Pages. When you push changes to the `main` branch, the GitHub Actions workflow will automatically build and deploy the book.

## Contributing

Please read the [contributing guidelines](./CONTRIBUTING.md) before submitting changes.

## License

This book is licensed under [LICENSE NAME]. See the [LICENSE](./LICENSE) file for details.