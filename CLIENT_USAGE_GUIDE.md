# 🌊 Coral Media Agents - Client Usage Guide

## 📱 How Clients Use the System

The Coral Media Agents system provides multiple ways for clients to interact with the decentralized AI agents and blockchain payment system.

## 🚀 Usage Methods

### 1. **Interactive Client Mode** (Recommended for Users)

Start the interactive client for a user-friendly experience:

```bash
python client/app.py interactive
```

**Features:**
- Real-time agent status monitoring
- Interactive workflow creation
- Step-by-step progress tracking
- Detailed result visualization

**Example Session:**
```
🌊 Coral Media Agents - Interactive Client
==================================================
✅ Server is healthy - 4 agents registered

📋 Registered Agents (4):
  • content-agent-001 (content_creator) - active
  • fact-checker-001 (fact_checker) - active  
  • payments-agent-001 (payments_agent) - active
  • social-manager-001 (social_manager) - active

Commands:
  • Type a topic to create a social media post
  • Type 'agents' to list registered agents
  • Type 'health' to check server health
  • Type 'quit' to exit

🎯 Enter topic or command: artificial intelligence trends
```

### 2. **Command Line Mode** (Quick Workflows)

Run single workflows directly from command line:

```bash
python client/app.py "your topic here"
```

**Example:**
```bash
python client/app.py "blockchain technology in 2024"
```

**Output:**
```
🌊 Coral Media Agents Client
✅ Server is healthy - 4 agents registered

🚀 Starting workflow for topic: 'blockchain technology in 2024'
📝 Workflow submitted with task ID: abc123...
✅ Workflow completed successfully!

📊 Workflow Results:
  ✅ Step 1: content_creation - completed
  ✅ Step 2: fact_checking - completed  
  ✅ Step 3: publication - completed
  ✅ Step 4: payment_processing - completed

📝 Generated Content: "Blockchain technology continues to evolve..."
🔍 Fact Check: ✅ Verified (85% confidence)
📱 Publication: ✅ Published to Twitter
💰 Payments: ✅ $15 USDC distributed via Crossmint
```

### 3. **REST API Integration** (For Developers)

Direct API calls for custom integrations:

#### Submit Workflow
```bash
curl -X POST http://localhost:8000/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "manage_post_workflow",
    "payload": {
      "topic": "AI and Web3 integration",
      "workflow_id": "custom-workflow-001"
    },
    "requester": "my-app",
    "target_agent": "social_manager"
  }'
```

#### Check Results
```bash
curl http://localhost:8000/tasks/{task_id}/result
```

#### Monitor System Health
```bash
curl http://localhost:8000/health
```

#### List Active Agents
```bash
curl http://localhost:8000/agents
```

### 4. **Direct Payment Processing**

Process blockchain payments directly:

```bash
curl -X POST http://localhost:8000/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "process_payment",
    "payload": {
      "workflow_id": "payment-batch-001",
      "payments": [
        {
          "recipient": "content-agent-001",
          "amount": 10.0,
          "description": "Content creation reward"
        },
        {
          "recipient": "fact-checker-001", 
          "amount": 5.0,
          "description": "Fact checking service"
        }
      ]
    },
    "target_agent": "payments_agent"
  }'
```

## 🔧 Configuration

### Environment Setup
Create `.env` file with required API keys:

```bash
# Required for content generation
OPENAI_API_KEY=your_openai_key_here

# Optional for Twitter publishing
TWITTER_API_KEY=your_twitter_key
TWITTER_API_SECRET=your_twitter_secret
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret

# Crossmint blockchain payments (already configured)
CROSSMINT_API_KEY=your_crossmint_key
CROSSMINT_ENVIRONMENT=production
```

### Quick Setup Script
```bash
# Use the automated setup script
python setup_crossmint.py
```

## 📊 Workflow Process

Every client request follows this automated pipeline:

1. **Content Creation** 🤖
   - AI generates social media content
   - Uses OpenAI GPT-4 for high-quality posts

2. **Fact Checking** 🔍  
   - Validates content accuracy
   - Web scraping from trusted sources
   - Confidence scoring

3. **Publication** 📱
   - Posts to social media platforms
   - Twitter/X integration (or simulation)
   - URL tracking and analytics

4. **Payment Processing** 💰
   - Crossmint blockchain payments
   - USDC on Polygon network
   - Automatic wallet management
   - Transaction history

## 🎯 Use Cases

### Content Creators
```bash
python client/app.py interactive
# Enter topics like: "sustainable technology", "crypto news", "AI breakthroughs"
```

### Businesses
```bash
# Automated social media campaigns
python client/app.py "product launch announcement"
python client/app.py "company milestone celebration"
```

### Developers
```python
import requests

# Custom integration
response = requests.post('http://localhost:8000/tasks/submit', json={
    'task_type': 'manage_post_workflow',
    'payload': {'topic': 'custom content'},
    'requester': 'my-application'
})
```

### Blockchain Projects
- Automated content creation with crypto payments
- Decentralized social media management
- AI-powered fact-checking with blockchain rewards

## 🔒 Security Features

- **API Key Management**: Secure environment variable storage
- **Blockchain Security**: Crossmint enterprise-grade infrastructure  
- **Agent Authentication**: Registered agent verification
- **Transaction Auditing**: Complete payment history tracking

## 📈 Monitoring & Analytics

### Real-time Metrics
- Agent health and status
- Workflow success rates
- Payment transaction history
- Content performance tracking

### API Endpoints
- `/health` - System health check
- `/agents` - Active agent list
- `/tasks/{id}/result` - Workflow results
- Browser interface at `http://localhost:8000`

## 🤝 Integration Examples

### Web Application
```javascript
// Frontend integration
async function createPost(topic) {
  const response = await fetch('/api/coral-agents/workflow', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({topic})
  });
  return response.json();
}
```

### Mobile App
```swift
// iOS integration
func submitWorkflow(topic: String) {
    let url = URL(string: "http://localhost:8000/tasks/submit")!
    // Implementation...
}
```

### Discord Bot
```python
# Discord integration
@bot.command()
async def create_post(ctx, *, topic):
    result = await coral_agents.submit_workflow(topic)
    await ctx.send(f"Post created: {result['content']}")
```

## 🎉 Getting Started

1. **Start the system:**
   ```bash
   docker-compose up -d
   # OR run locally with virtual environment
   ```

2. **Test with interactive client:**
   ```bash
   python client/app.py interactive
   ```

3. **Try a workflow:**
   ```
   Enter topic: "future of artificial intelligence"
   ```

4. **Monitor results:**
   - View browser interface at `http://localhost:8000`
   - Check payment transactions in logs
   - Verify social media posts

The Coral Media Agents system provides a complete end-to-end solution for automated content creation, fact-checking, publishing, and blockchain payments!
