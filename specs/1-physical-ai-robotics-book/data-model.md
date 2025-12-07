# Data Model: Physical AI & Humanoid Robotics Book

## Book Entity

### Book
- **name**: string - The title of the book
- **subtitle**: string - Descriptive subtitle
- **description**: string - Brief overview of the book's content
- **wordCount**: integer - Total word count (target: 30,000-50,000)
- **chapters**: integer - Number of chapters (target: 10-20)
- **modules**: Module[] - Array of modules that compose the book
- **authors**: Author[] - Array of book authors
- **contributors**: Contributor[] - Array of contributors
- **publishedDate**: date - Date of publication
- **lastUpdated**: date - Date of last content update
- **version**: string - Version identifier
- **license**: string - Content license
- **repositoryUrl**: string - GitHub repository URL
- **deploymentUrl**: string - GitHub Pages URL

## Module Entity

### Module
- **id**: string - Unique identifier (e.g., "module-1-ros2")
- **title**: string - Module title
- **description**: string - Brief description of the module
- **priority**: string - Priority level (P1, P2, P3)
- **chapters**: Chapter[] - Array of chapters in the module
- **prerequisites**: string[] - List of prerequisites for the module
- **learningObjectives**: string[] - What the reader should learn
- **estimatedDuration**: integer - Estimated time to complete (in hours)
- **dependencies**: string[] - Other modules this module depends on

## Chapter Entity

### Chapter
- **id**: string - Unique identifier (e.g., "module-1-ros2-architecture")
- **title**: string - Chapter title
- **description**: string - Brief description of the chapter content
- **content**: string - Main content in Markdown format
- **wordCount**: integer - Word count for the chapter
- **estimatedReadingTime**: integer - Estimated reading time (in minutes)
- **sections**: Section[] - Array of sections within the chapter
- **codeExamples**: CodeExample[] - Array of code examples in the chapter
- **diagrams**: Diagram[] - Array of diagrams in the chapter
- **references**: Reference[] - Array of references cited in the chapter
- **prerequisites**: string[] - Prerequisites for this chapter
- **learningObjectives**: string[] - Learning objectives for this chapter

## Section Entity

### Section
- **id**: string - Unique identifier
- **title**: string - Section title
- **content**: string - Section content in Markdown format
- **type**: string - Section type (e.g., "concept", "tutorial", "example", "exercise")
- **order**: integer - Order within the chapter
- **wordCount**: integer - Word count for the section

## Code Example Entity

### CodeExample
- **id**: string - Unique identifier
- **title**: string - Title/description of the code example
- **description**: string - Explanation of what the code does
- **language**: string - Programming language (e.g., "python", "cpp", "bash")
- **code**: string - The actual code content
- **fileName**: string - Suggested file name
- **dependencies**: string[] - Required dependencies/packages
- **executionEnvironment**: string - Where the code should run (e.g., "ROS2", "Unity", "Isaac")
- **expectedOutput**: string - Description of expected output
- **tested**: boolean - Whether the example has been tested
- **lastTested**: date - Date the example was last tested
- **relatedSections**: string[] - IDs of related sections

## Diagram Entity

### Diagram
- **id**: string - Unique identifier
- **title**: string - Title of the diagram
- **description**: string - Explanation of what the diagram illustrates
- **type**: string - Diagram type (e.g., "architecture", "flowchart", "sequence", "class")
- **format**: string - Format (e.g., "mermaid", "plantuml", "svg", "png")
- **source**: string - Source code for generating the diagram (if applicable)
- **filePath**: string - Path to the diagram file in the repository
- **altText**: string - Alternative text for accessibility
- **relatedSections**: string[] - IDs of related sections

## Reference Entity

### Reference
- **id**: string - Unique identifier
- **title**: string - Title of the reference
- **type**: string - Type (e.g., "academic", "documentation", "blog", "video", "book")
- **authors**: string[] - Authors of the reference
- **publisher**: string - Publisher or source
- **url**: string - URL to the reference
- **doi**: string - DOI if applicable
- **publicationDate**: date - Date of publication
- **accessedDate**: date - Date the reference was accessed
- **citation**: string - APA-style citation
- **summary**: string - Brief summary of the reference content
- **relevance**: string - How this reference is relevant to the content

## Author/Contributor Entity

### Author
- **id**: string - Unique identifier
- **name**: string - Full name
- **email**: string - Contact email
- **bio**: string - Brief biography
- **expertise**: string[] - Areas of expertise
- **socialLinks**: SocialLink[] - Links to social profiles
- **contributions**: string[] - List of contributions to the book

### Contributor
- **id**: string - Unique identifier
- **name**: string - Full name
- **email**: string - Contact email
- **role**: string - Role (e.g., "reviewer", "editor", "technical-reviewer")
- **contributions**: string[] - List of contributions
- **socialLinks**: SocialLink[] - Links to social profiles

### SocialLink
- **platform**: string - Platform name (e.g., "github", "linkedin", "twitter")
- **url**: string - URL to the profile

## Technical Content Entity

### TechnicalConcept
- **id**: string - Unique identifier
- **name**: string - Name of the concept
- **definition**: string - Clear definition of the concept
- **examples**: string[] - Examples of the concept in practice
- **relatedConcepts**: string[] - IDs of related concepts
- **modules**: string[] - Modules where this concept appears
- **difficulty**: string - Difficulty level (e.g., "beginner", "intermediate", "advanced")

### APIReference
- **id**: string - Unique identifier
- **name**: string - Name of the API/function/class
- **type**: string - Type (e.g., "function", "class", "interface", "enum")
- **module**: string - Module where this API is relevant
- **description**: string - Description of what the API does
- **parameters**: Parameter[] - Array of parameters (if applicable)
- **returnType**: string - Return type (if applicable)
- **examples**: CodeExample[] - Examples of how to use the API
- **version**: string - Version of the API
- **deprecated**: boolean - Whether the API is deprecated
- **alternatives**: string[] - Alternatives if deprecated

### Parameter
- **name**: string - Parameter name
- **type**: string - Parameter type
- **required**: boolean - Whether the parameter is required
- **defaultValue**: string - Default value if applicable
- **description**: string - Description of the parameter

## Book-wide Metadata

### BookMetadata
- **sourceCount**: integer - Number of sources cited in the book (target: minimum 25)
- **moduleCount**: integer - Number of modules
- **chapterCount**: integer - Number of chapters
- **wordCount**: integer - Total word count
- **codeExampleCount**: integer - Number of code examples
- **diagramCount**: integer - Number of diagrams
- **lastBuildDate**: date - Date of last successful build
- **buildStatus**: string - Status of the last build (e.g., "success", "failed")
- **deploymentStatus**: string - Status of GitHub Pages deployment
- **pdfExportStatus**: string - Status of PDF export capability

## Relationships

### Book contains Modules
- A Book entity contains multiple Module entities
- Each Module belongs to exactly one Book

### Module contains Chapters
- A Module entity contains multiple Chapter entities
- Each Chapter belongs to exactly one Module

### Chapter contains Sections and Code Examples
- A Chapter entity contains multiple Section entities
- A Chapter entity contains multiple CodeExample entities
- A Chapter entity contains multiple Diagram entities
- A Chapter entity contains multiple Reference entities

### Code Examples and Diagrams reference Sections
- CodeExample entities can be related to multiple Section entities
- Diagram entities can be related to multiple Section entities

### Technical Concepts span across Modules
- TechnicalConcept entities can be referenced across multiple Modules
- TechnicalConcept entities can be related to other TechnicalConcept entities

### API References are Module-specific
- APIReference entities are associated with specific Modules
- APIReference entities may reference multiple CodeExample entities