# Physical AI & Humanoid Robotics Book with RAG Validation System

This repository contains a comprehensive technical book on Physical AI and Humanoid Robotics, covering ROS 2, Digital Twin technologies (Gazebo and Unity), NVIDIA Isaac, and Vision-Language-Action systems. It also includes a RAG (Retrieval Augmented Generation) validation system to ensure accurate retrieval from vector stores.

## Table of Contents
- [Module 1: The Robotic Nervous System (ROS 2)](./docs/module-1-ros2/overview.md)
- [Module 2: The Digital Twin (Gazebo & Unity)](./docs/module-2-digital-twin/overview.md)
- [Module 3: The AI-Robot Brain (NVIDIA Isaac)](./docs/module-3-ai-brain/overview.md)
- [Module 4: Vision-Language-Action (VLA)](./docs/module-4-vla/overview.md)

## RAG Retrieval Validation System

The repository also includes a comprehensive validation system for the RAG (Retrieval Augmented Generation) pipeline, ensuring accurate retrieval from Qdrant vector store using Cohere embeddings.

### Overview

The RAG Retrieval Validation system validates:
- Retrieval accuracy (≥95% of test queries return correct top-k chunks)
- Performance (<200ms latency for single query)
- Metadata integrity (correct URL, chunk index, and text content)
- End-to-end pipeline functionality

### Prerequisites

- Python 3.8+
- Pip package manager

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-name>
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your Cohere API key and Qdrant configuration
   ```

### Environment Variables

Create a `.env` file with the following variables:

```env
COHERE_API_KEY=your_cohere_api_key_here
QDRANT_URL=your_qdrant_url_here
QDRANT_API_KEY=your_qdrant_api_key_here (optional if using cloud)
COLLECTION_NAME=your_collection_name
```

### Usage

#### Running Validation Tests

To run all validation tests:

```bash
python -m pytest tests/rag_validation_tests/
```

To run specific validation tests:

```bash
# Accuracy tests
python -m pytest tests/rag_validation_tests/test_retrieval_accuracy.py

# Performance tests
python -m pytest tests/rag_validation_tests/test_performance.py

# Metadata tests
python -m pytest tests/rag_validation_tests/test_metadata_integrity.py
```

#### Running the Validation API Server

To start the validation API server:

```bash
python main.py --host 0.0.0.0 --port 8000
```

Or with auto-reload during development:

```bash
python main.py --host 0.0.0.0 --port 8000 --reload
```

#### API Endpoints

Once the server is running, you can access the following endpoints:

- `POST /validate/retrieval` - Validate retrieval for a single query
- `GET /validate/metrics` - Get overall validation metrics
- `POST /validate/batch` - Validate retrieval for multiple queries
- `GET /validate/status` - Get validation service status
- `GET /health` - Health check endpoint

### Configuration Validation

To validate your Cohere and Qdrant configurations:

```bash
python scripts/validate_config.py
```

### Generating Validation Reports

To generate a comprehensive validation summary report:

```bash
python scripts/generate_validation_report.py
```

### Validation Process

The validation system follows these steps:

1. **Configuration Validation**: Ensures Cohere and Qdrant are properly configured
2. **Accuracy Testing**: Validates that retrieved chunks match expected results (≥95% accuracy)
3. **Performance Testing**: Ensures query latency is under 200ms (≥95% of queries)
4. **Metadata Integrity**: Verifies all metadata fields are correctly returned
5. **Batch Validation**: Tests multiple queries in a single batch
6. **Summary Report**: Generates a comprehensive report for pipeline readiness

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