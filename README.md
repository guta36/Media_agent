# 🌊 Coral Media Agents

A decentralized multi-agent system built on the Coral Protocol for automated social media content creation, fact-checking, and publishing. This hackathon project demonstrates AI agents collaborating to create, verify, and distribute social media content while handling secure micro-transactions.

## 🏗️ Architecture

The system consists of 6 containerized services that communicate through a central Coral Protocol server:

### Core Services

1. **🖥️ Coral Protocol Server** (`server/`)
   - Central communication hub for all agents
   - Task queue management and result coordination
   - Agent registration and discovery
   - RESTful API for inter-agent communication

2. **✍️ Content Creation Agent** (`content_agent/`)
   - Generates engaging social media posts using OpenAI GPT-4
   - Optimized for Twitter's 280-character limit
   - Creates content with hashtags and engaging copy

3. **🔍 Fact Checker Agent** (`fact_checker_agent/`)
   - Verifies factual accuracy of generated content
   - Web scraping with trusted source validation
   - Confidence scoring based on source reliability

4. **📱 Social Media Manager Agent** (`social_manager_agent/`)
   - Orchestrates the complete workflow
   - Coordinates between all other agents
   - Handles Twitter/X API integration for publishing
   - Manages the end-to-end content pipeline

5. **💰 Payments Agent** (`payments_agent/`)
   - Processes secure micro-transactions via Crossmint
   - Real blockchain integration with wallet management
   - Batch payment processing for workflows
   - Transaction history and audit trails
   - Automatic wallet creation for all agents

6. **🖱️ Client Application** (`client/`)
   - User interface for triggering workflows
   - Interactive and command-line modes
   - Real-time workflow progress monitoring
   - Detailed result visualization

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenAI API key
- (Optional) Twitter API credentials for actual posting

### 1. Clone and Setup

```bash
git clone <repository-url>
cd coral-media-agents-full
```

### 2. Configure Environment

**Quick Setup with Crossmint:**
```bash
# Run the Crossmint setup script (API key already configured)
python3 setup_crossmint.py

# Add your OpenAI API key to .env
nano .env
```

**Manual Setup:**
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your API keys
nano .env
```

**Required Configuration:**
```env
# OpenAI (Required)
OPENAI_API_KEY=your_openai_api_key_here

# Crossmint (Real blockchain integration)
CROSSMINT_API_KEY=your_crossmint_api_key_here
CROSSMINT_ENVIRONMENT=production

# Twitter/X (Optional - will simulate if not provided)
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
TWITTER_ACCESS_TOKEN=your_twitter_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_twitter_access_token_secret

# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
LOG_LEVEL=INFO
```

### 3. Start the System

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check service health
curl http://localhost:8000/health
```

### 4. Run a Workflow

```bash
# Interactive mode
docker-compose exec client python app.py interactive

# Single workflow
docker-compose exec client python app.py "The future of artificial intelligence"

# Command line with topic
docker-compose exec client python app.py "Climate change solutions"
```

## 📋 Workflow Process

The system follows a structured 4-step workflow:

1. **📝 Content Generation**
   - Client submits topic to Social Media Manager
   - Manager requests content from Content Creation Agent
   - GPT-4 generates engaging social media post

2. **🔍 Fact Verification**
   - Generated content sent to Fact Checker Agent
   - Web scraping validates claims against trusted sources
   - Confidence scoring determines if content should proceed

3. **📱 Content Publishing**
   - Verified content published to Twitter/X (or simulated)
   - Publication status and URLs tracked
   - Error handling for failed publications

4. **💰 Payment Processing**
   - Real blockchain micro-transactions via Crossmint
   - USDC payments on Polygon network
   - Automatic wallet creation and management
   - Payment history maintained for audit

## 🛠️ Development

### Project Structure

```
coral-media-agents-full/
├── server/                 # Coral Protocol Server
│   ├── main.py            # Flask server with task management
│   ├── requirements.txt   # Python dependencies
│   └── Dockerfile         # Container configuration
├── content_agent/         # Content Creation Agent
│   ├── main.py            # OpenAI integration
│   ├── requirements.txt   # Dependencies
│   └── Dockerfile         # Container config
├── fact_checker_agent/    # Fact Checking Agent
│   ├── main.py            # Web scraping & verification
│   ├── requirements.txt   # Dependencies
│   └── Dockerfile         # Container config
├── social_manager_agent/  # Workflow Orchestrator
│   ├── main.py            # Twitter API & coordination
│   ├── requirements.txt   # Dependencies
│   └── Dockerfile         # Container config
├── payments_agent/        # Payment Processing
│   ├── main.py            # Mock blockchain transactions
│   ├── requirements.txt   # Dependencies
│   └── Dockerfile         # Container config
├── client/                # Client Application
│   ├── app.py             # Interactive client
│   ├── requirements.txt   # Dependencies
│   └── Dockerfile         # Container config
├── docker-compose.yml     # Service orchestration
├── .env.example          # Environment template
└── README.md             # This file
```

### API Endpoints

The Coral Protocol Server exposes these endpoints:

- `GET /` - Server status and info
- `GET /health` - Health check
- `POST /agents/register` - Register new agent
- `GET /agents` - List registered agents
- `POST /tasks/submit` - Submit new task
- `GET /tasks/{id}/result` - Get task result
- `POST /tasks/{id}/result` - Submit task result
- `GET /tasks/poll/{agent_type}` - Poll for tasks

### Adding New Agents

1. Create new directory with `main.py`, `requirements.txt`, `Dockerfile`
2. Implement agent class with `register_with_server()` and `poll_for_tasks()`
3. Add service to `docker-compose.yml`
4. Update environment variables as needed

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API key for content generation | Yes | - |
| `TWITTER_API_KEY` | Twitter API key | No | - |
| `TWITTER_API_SECRET` | Twitter API secret | No | - |
| `TWITTER_ACCESS_TOKEN` | Twitter access token | No | - |
| `TWITTER_ACCESS_TOKEN_SECRET` | Twitter access token secret | No | - |
| `SERVER_HOST` | Server bind address | No | `0.0.0.0` |
| `SERVER_PORT` | Server port | No | `8000` |
| `LOG_LEVEL` | Logging level | No | `INFO` |

### Docker Compose Services

All services are configured with:
- Health checks and restart policies
- Shared network (`coral-net`)
- Environment variable injection
- Dependency management

## 🧪 Testing

### Manual Testing

```bash
# Test server health
curl http://localhost:8000/health

# List registered agents
curl http://localhost:8000/agents

# Submit test task
curl -X POST http://localhost:8000/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{"task_type": "create_post", "payload": {"topic": "test"}, "requester": "test"}'
```

### Example Workflows

```bash
# Technology topics
docker-compose exec client python app.py "Quantum computing breakthroughs"
docker-compose exec client python app.py "The metaverse and virtual reality"

# Environmental topics  
docker-compose exec client python app.py "Renewable energy innovations"
docker-compose exec client python app.py "Ocean conservation efforts"

# Interactive mode for custom topics
docker-compose exec client python app.py interactive
```

## 🔒 Security Considerations

- **API Keys**: Never commit actual API keys to version control
- **Environment Variables**: Use `.env` files for local development
- **Production**: Use secure secret management systems
- **Network**: Services communicate only through defined APIs
- **Validation**: All inputs are validated before processing

## 🚧 Known Limitations

- **Fact Checking**: Uses basic web scraping; production would need more sophisticated verification
- **Payment System**: Mock implementation; real deployment needs actual blockchain integration
- **Rate Limiting**: No rate limiting implemented for API calls
- **Persistence**: In-memory storage only; production needs databases
- **Error Recovery**: Basic error handling; needs more robust retry mechanisms

## 🎯 Hackathon Features

This project demonstrates:

- ✅ **Multi-Agent Coordination**: Agents communicate via Coral Protocol
- ✅ **AI Integration**: OpenAI GPT-4 for content generation
- ✅ **Web Scraping**: Automated fact-checking with source validation
- ✅ **Social Media**: Twitter/X API integration
- ✅ **Real Blockchain Integration**: Crossmint payments with USDC on Polygon
- ✅ **Containerization**: Full Docker deployment
- ✅ **Real-time Processing**: Live workflow monitoring
- ✅ **Interactive Client**: User-friendly interface

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Coral Protocol** for the decentralized agent framework concept
- **OpenAI** for GPT-4 API
- **Twitter** for social media API
- **Docker** for containerization platform

---

**Built for the Coral Protocol Hackathon** 🏆

*Demonstrating the future of decentralized AI agent collaboration*
