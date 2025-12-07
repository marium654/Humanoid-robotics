# Quickstart Guide: Physical AI & Humanoid Robotics Book

## Prerequisites

Before you begin working with the Physical AI & Humanoid Robotics Book project, ensure you have the following installed:

- **Node.js**: Version 18.x or higher
- **npm**: Version 8.x or higher (usually comes with Node.js)
- **Git**: For version control
- **A modern web browser**: For previewing the documentation

## Setting Up the Development Environment

### 1. Clone the Repository

```bash
git clone https://github.com/[your-username]/humanoid-robotics.git
cd humanoid-robotics
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Start the Development Server

```bash
npm start
```

This command starts a local development server and opens the book in your default browser at `http://localhost:3000`. Most changes are reflected live without requiring a server restart.

## Project Structure Overview

```
humanoid-robotics/
├── docs/                    # Book content (Markdown files)
│   ├── intro.md
│   ├── getting-started/
│   ├── module-1-ros2/
│   ├── module-2-digital-twin/
│   ├── module-3-ai-brain/
│   ├── module-4-vla/
│   └── appendices/
├── static/                  # Static assets (images, files)
├── src/                     # Custom React components
├── docusaurus.config.js     # Docusaurus configuration
├── package.json            # Project dependencies and scripts
└── README.md
```

## Adding New Content

### Creating a New Chapter

1. Navigate to the appropriate module directory in `docs/`
2. Create a new `.md` file with a descriptive name
3. Add frontmatter at the top of the file:

```markdown
---
title: Chapter Title
sidebar_label: Chapter Title
description: Brief description of the chapter
keywords: [keyword1, keyword2, keyword3]
---

# Chapter Title

Your chapter content here...
```

### Adding Code Examples

Docusaurus supports syntax highlighting for over 100 languages:

```markdown
```python
def example_function():
    """This is a Python example."""
    return "Hello, ROS 2!"
```
```

For line highlighting:

```markdown
```python {1-2} title="example.py"
def example_function():
    """This line will be highlighted."""
    return "Hello, ROS 2!"
```
```

### Adding Diagrams

Use Mermaid for creating diagrams:

```markdown
```mermaid
graph TD;
    A[ROS 2 Node] --> B{Message};
    B --> C[Topic];
    C --> D[Subscriber];
```
```

## Building the Book

### Local Build

To build the book locally:

```bash
npm run build
```

This command generates a `build/` directory with a static version of the book that can be served by any static hosting service.

### Testing the Build

To test the build locally:

```bash
npm run serve
```

This serves the built site on `http://localhost:3000` to simulate the production environment.

## Deploying to GitHub Pages

The book is configured to deploy to GitHub Pages automatically via GitHub Actions. When you push changes to the `main` branch, the workflow will:

1. Build the static site
2. Deploy it to the `gh-pages` branch
3. Make it available at `https://[your-username].github.io/humanoid-robotics/`

### Manual Deployment

To deploy manually:

```bash
GIT_USER=[your GitHub username] npm run deploy
```

## Content Guidelines

### Writing Style

- Write for a professional software audience (developers, CS students, AI engineers)
- Maintain Flesch-Kincaid Grade 9-12 reading level
- Use active voice when possible
- Be consistent with terminology throughout the book

### Code Examples

- All code examples must be tested and valid
- Include language identifiers in code blocks
- Provide expected output where applicable
- Use realistic, practical examples

### References

- Cite sources using APA style
- Include at least 40% peer-reviewed academic references
- All factual claims must be traceable to sources
- Zero plagiarism tolerance

## Running Tests

The book doesn't have traditional unit tests, but you can validate the build and check for broken links:

```bash
npm run build
# Check for any build warnings or errors
```

## PDF Export

To generate a PDF version of the book:

1. Build the site: `npm run build`
2. Use your browser's print function to save as PDF
3. For automated PDF generation, a Puppeteer-based solution is configured in the GitHub Actions workflow

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Commit your changes (`git commit -m 'Add amazing feature'`)
5. Push to the branch (`git push origin feature/amazing-feature`)
6. Open a Pull Request

## Troubleshooting

### Common Issues

- **Module not found errors**: Run `npm install` to ensure all dependencies are installed
- **Build fails**: Check for syntax errors in Markdown files and ensure all links are valid
- **Local server doesn't start**: Verify Node.js and npm are properly installed

### Getting Help

- Check the [Docusaurus documentation](https://docusaurus.io/docs)
- Open an issue in the repository for technical problems
- Review existing issues for similar problems and solutions

## Next Steps

1. Review the [full specification](spec.md) for detailed requirements
2. Check the [implementation plan](plan.md) for architectural decisions
3. Look at the [task list](tasks.md) for current work items
4. Start contributing by adding content to the appropriate module directory