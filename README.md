# 🚨 AI Incident Triage Assistant

An intelligent DevOps tool that uses machine learning to automatically classify, analyze, and provide solutions for system incidents and errors. Built with Python, Streamlit, and Docker for seamless local deployment.

## 🌟 Features

- **🤖 AI-Powered Classification**: Uses TF-IDF and machine learning to categorize incidents into 5 main types
- **🔍 Similarity Search**: Finds similar past incidents and their solutions
- **📚 Knowledge Base**: SQLite database with common fixes and solutions
- **📊 Live Dashboard**: Real-time log analysis with Streamlit interface
- **🐳 Docker Ready**: Fully containerized for easy deployment
- **🔄 CI/CD Integration**: GitHub Actions for automated testing and analysis
- **📈 Performance Monitoring**: Track model accuracy and solution success rates

## 🎯 Incident Categories

The system classifies incidents into these categories:

1. **Dependency Error** - Missing modules, packages, or libraries
2. **Timeout** - Connection timeouts, request timeouts
3. **Syntax Bug** - Code syntax errors, indentation issues
4. **Config Issue** - Configuration errors, missing environment variables
5. **Infra Failure** - Infrastructure failures, resource exhaustion

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.9+ (for local development)
- Git

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd ai-incident-triage-assistant

# Start the application
docker-compose up -d

# Access the dashboard
open http://localhost:8501
```

### Option 2: Local Development

```bash
# Clone the repository
git clone <repository-url>
cd ai-incident-triage-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run dashboard/app.py
```

## 📁 Project Structure

```
ai-incident-triage-assistant/
├── data/                          # Sample log data
│   └── sample_logs.json
├── models/                        # Trained ML models
├── kb/                           # Knowledge base (SQLite)
├── dashboard/                    # Streamlit dashboard
│   └── app.py
├── src/                         # Source code
│   ├── log_parser.py           # Log parsing module
│   ├── incident_classifier.py  # ML classification
│   ├── knowledge_base.py       # SQLite knowledge base
│   ├── similarity_search.py    # Similarity search
│   └── incident_triage_app.py  # Main application
├── tests/                       # Unit tests
├── .github/workflows/          # CI/CD pipelines
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 🔧 Usage

### 1. Dashboard Interface

Access the Streamlit dashboard at `http://localhost:8501` to:

- **Live Analysis**: Analyze individual log messages or bulk upload files
- **Historical Data**: View past incidents and patterns
- **Knowledge Base**: Browse solutions and add new cases
- **Model Performance**: Monitor classification accuracy

### 2. Programmatic Usage

```python
from src.incident_triage_app import IncidentTriageApp

# Initialize the application
app = IncidentTriageApp()
result = app.initialize()

# Analyze new logs
log_entries = [
    {
        'message': 'ModuleNotFoundError: No module named requests',
        'timestamp': '2024-01-15T10:30:45Z',
        'source': 'pipeline'
    }
]

results = app.analyze_new_logs(log_entries)

# Get predictions and solutions
for result in results:
    print(f"Category: {result['prediction']['predicted_category']}")
    print(f"Confidence: {result['prediction']['confidence']:.2%}")
    print(f"Recommended Action: {result['recommended_action']}")
```

### 3. Adding New Solutions

```python
# Add a new incident type
incident_id = app.knowledge_base.add_incident(
    category='new_error_type',
    error_pattern='CustomError: specific error message',
    description='Description of the error',
    solution='Step-by-step solution',
    steps='1. First step\n2. Second step',
    prevention_tips='How to prevent this error',
    severity='medium'
)

# Add a solution
app.knowledge_base.add_solution(
    incident_id=incident_id,
    solution_type='primary',
    solution_text='Detailed solution steps',
    success_rate=0.85
)
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src --cov-report=html

# Run specific test file
pytest tests/test_log_parser.py -v
```

## 🐳 Docker Configuration

### Dockerfile Features

- Python 3.9 slim base image
- Optimized layer caching
- Health checks
- Non-root user for security

### Docker Compose Services

- **ai-incident-triage**: Main application service
- **Port 8501**: Streamlit dashboard
- **Volumes**: Persistent data storage for logs and knowledge base

## 🔄 CI/CD Pipeline

The GitHub Actions workflow includes:

1. **Testing**: Unit tests with pytest and coverage reporting
2. **Building**: Docker image build and validation
3. **Security**: Trivy vulnerability scanning
4. **Incident Analysis**: Automated log analysis on commits
5. **Deployment**: Staging deployment with status reporting

## 📊 Model Performance

The ML model uses:

- **TF-IDF Vectorization**: Text feature extraction
- **Random Forest Classifier**: Multi-class classification
- **SVD Dimensionality Reduction**: Similarity search optimization
- **Pattern Recognition**: Error pattern detection

### Performance Metrics

- **Accuracy**: Typically 85-95% on test data
- **Categories**: 5 incident types supported
- **Features**: 1000+ TF-IDF features + 7 pattern features
- **Training Time**: < 30 seconds on sample data

## 🔧 Configuration

### Environment Variables

```bash
# Streamlit configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Application paths
PYTHONPATH=/app
```

### Knowledge Base

The SQLite knowledge base includes:

- **Incidents Table**: Error patterns and descriptions
- **Solutions Table**: Fixes with success rates
- **Historical Cases**: Past incidents for learning

## 🚀 Extending the System

### Adding New Incident Types

1. Update the `categories` list in `IncidentClassifier`
2. Add sample data in `data/sample_logs.json`
3. Retrain the model with new data
4. Update the knowledge base with solutions

### Kubernetes Integration

To extend to Kubernetes pod logs:

```python
# Example: Parse Kubernetes logs
import subprocess

def get_k8s_logs(namespace, pod_name):
    cmd = f"kubectl logs -n {namespace} {pod_name}"
    logs = subprocess.check_output(cmd, shell=True).decode()
    return parse_logs(logs)
```

### Custom Log Sources

Add new log parsers by extending the `LogParser` class:

```python
class CustomLogParser(LogParser):
    def parse_custom_format(self, file_path):
        # Implement custom parsing logic
        pass
```

## 📈 Monitoring and Analytics

The dashboard provides:

- **Real-time Metrics**: Error counts, success rates
- **Trend Analysis**: Incident patterns over time
- **Solution Effectiveness**: Success rate tracking
- **Model Performance**: Classification accuracy

## 🛠️ Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Change port in docker-compose.yml
   ports:
     - "8502:8501"
   ```

2. **Model Not Trained**
   ```python
   # Reinitialize the application
   app = IncidentTriageApp()
   app.initialize()
   ```

3. **Database Locked**
   ```bash
   # Restart the container
   docker-compose restart
   ```

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Portfolio

**Rajnikant Dhardwivedi**  
Portfolio: [https://rajnikantdhardwivedi-mu.vercel.app/#](https://rajnikantdhardwivedi-mu.vercel.app/#)

## 🙏 Acknowledgments

- Streamlit for the dashboard framework
- scikit-learn for machine learning capabilities
- SQLite for lightweight database storage
- Docker for containerization
- GitHub Actions for CI/CD automation

---

**Built with ❤️ for the DevOps community**
