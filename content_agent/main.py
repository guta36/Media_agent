import os
import time
import logging
import requests
from openai import OpenAI
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

class ContentCreationAgent:
    def __init__(self):
        self.agent_id = "content-agent-001"
        self.agent_type = "content_creator"
        self.server_url = os.getenv('SERVER_URL', 'http://localhost:8000')
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.capabilities = ['create_post', 'generate_content']
        
    def register_with_server(self):
        """Register this agent with the Coral Protocol server"""
        try:
            response = requests.post(f"{self.server_url}/agents/register", json={
                'agent_id': self.agent_id,
                'agent_type': self.agent_type,
                'capabilities': self.capabilities,
                'endpoint': None  # This agent polls for tasks
            })
            if response.status_code == 200:
                logger.info(f"Successfully registered with server: {self.agent_id}")
                return True
            else:
                logger.error(f"Failed to register: {response.text}")
                return False
        except Exception as e:
            logger.error(f"Error registering with server: {e}")
            return False
    
    def create_post(self, topic: str) -> str:
        """Generate creative and engaging social media post content.
        Uses OpenAI when available, otherwise falls back to demo content."""
        try:
            # Reuse the robust generate_content method which has a demo fallback
            return self.generate_content(topic)
        except Exception as e:
            logger.error(f"Error creating post: {e}")
            return self.generate_demo_content(topic)
    
    def generate_content(self, topic):
        """Generate content using OpenAI or fallback to demo content"""
        try:
            if not self.openai_client or not os.getenv('OPENAI_API_KEY') or os.getenv('OPENAI_API_KEY') == 'sk-test-key-for-demo':
                # Generate demo content for demonstration
                demo_content = self.generate_demo_content(topic)
                logger.info(f"Generated demo content: {demo_content[:100]}...")
                return demo_content
            
            prompt = f"""Create an engaging social media post about: {topic}
            
            Requirements:
            - Keep it under 280 characters for Twitter
            - Make it conversational and engaging
            - Include relevant hashtags
            - Focus on interesting insights or trends
            
            Topic: {topic}"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a creative social media content creator who writes engaging, informative posts that spark conversation."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.7
            )
            
            content = response.choices[0].message.content.strip()
            logger.info(f"Generated content: {content[:100]}...")
            return content
            
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            # Fallback to demo content
            return self.generate_demo_content(topic)
    
    def generate_demo_content(self, topic):
        """Generate demo content for demonstration purposes"""
        import random
        
        # Demo content templates based on topic keywords
        templates = {
            'ai': [
                "🤖 The future of AI is here! From machine learning breakthroughs to ethical considerations, we're witnessing a technological revolution that will reshape every industry. What excites you most about AI's potential? #AI #MachineLearning #TechTrends",
                "🧠 Artificial Intelligence isn't just about robots - it's about augmenting human capabilities and solving complex problems. The collaboration between humans and AI will define the next decade. #ArtificialIntelligence #Innovation #Future"
            ],
            'blockchain': [
                "⛓️ Blockchain technology is revolutionizing more than just cryptocurrency! From supply chain transparency to digital identity verification, decentralized systems are building trust in our digital world. #Blockchain #Web3 #Decentralization",
                "🔗 Smart contracts are automating trust and eliminating intermediaries across industries. The potential for transparent, efficient, and secure transactions is reshaping how we do business. #SmartContracts #DeFi #Innovation"
            ],
            'technology': [
                "💡 Technology moves fast, but the human element remains crucial. As we advance into an increasingly digital world, the focus should be on creating inclusive, accessible, and beneficial innovations for everyone. #Technology #Innovation #DigitalTransformation",
                "🚀 The convergence of AI, blockchain, IoT, and quantum computing is creating unprecedented opportunities. We're not just building better tools - we're reimagining what's possible. #TechTrends #Innovation #FutureTech"
            ],
            'future': [
                "🔮 The future isn't something that happens to us - it's something we actively create through our choices, innovations, and collaborations today. What future are you helping to build? #Future #Innovation #Technology",
                "🌟 Looking ahead, the most exciting developments will come from the intersection of human creativity and technological capability. The future belongs to those who can bridge both worlds. #FutureTech #Innovation #HumanTech"
            ]
        }
        
        # Determine topic category
        topic_lower = topic.lower()
        category = 'technology'  # default
        
        if any(word in topic_lower for word in ['ai', 'artificial', 'intelligence', 'machine learning']):
            category = 'ai'
        elif any(word in topic_lower for word in ['blockchain', 'crypto', 'decentralized', 'web3']):
            category = 'blockchain'
        elif any(word in topic_lower for word in ['future', 'tomorrow', 'next', 'upcoming']):
            category = 'future'
        
        # Select random content from category
        content_options = templates.get(category, templates['technology'])
        selected_content = random.choice(content_options)
        
        return selected_content
    
    def process_task(self, task):
        """Process a task received from the server"""
        task_id = task['task_id']
        task_type = task['task_type']
        payload = task['payload']
        
        logger.info(f"Processing task {task_id}: {task_type}")
        
        try:
            if task_type == 'create_post':
                topic = payload.get('topic', 'general topic')
                result = self.create_post(topic)
                
                # Submit result back to server
                response = requests.post(f"{self.server_url}/tasks/{task_id}/result", json={
                    'result': {
                        'content': result,
                        'topic': topic,
                        'agent_type': self.agent_type
                    },
                    'status': 'completed',
                    'agent_id': self.agent_id
                })
                
                if response.status_code == 200:
                    logger.info(f"Successfully submitted result for task {task_id}")
                else:
                    logger.error(f"Failed to submit result: {response.text}")
                    
            else:
                logger.warning(f"Unknown task type: {task_type}")
                
        except Exception as e:
            logger.error(f"Error processing task {task_id}: {e}")
            # Submit error result
            requests.post(f"{self.server_url}/tasks/{task_id}/result", json={
                'result': {'error': str(e)},
                'status': 'failed',
                'agent_id': self.agent_id
            })
    
    def poll_for_tasks(self):
        """Poll the server for available tasks"""
        try:
            response = requests.get(f"{self.server_url}/tasks/poll/{self.agent_type}")
            if response.status_code == 200:
                tasks = response.json()
                for task in tasks:
                    self.process_task(task)
            return True
        except Exception as e:
            logger.error(f"Error polling for tasks: {e}")
            return False
    
    def run(self):
        """Main agent loop"""
        logger.info(f"Starting Content Creation Agent: {self.agent_id}")
        
        # Register with server
        if not self.register_with_server():
            logger.error("Failed to register with server. Exiting.")
            return
        
        # Main polling loop
        while True:
            try:
                self.poll_for_tasks()
                time.sleep(5)  # Poll every 5 seconds
            except KeyboardInterrupt:
                logger.info("Agent stopped by user")
                break
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}")
                time.sleep(10)  # Wait longer on error

if __name__ == "__main__":
    # Start agent even if OPENAI_API_KEY is missing; demo content will be used
    if not os.getenv('OPENAI_API_KEY'):
        logger.warning("OPENAI_API_KEY not set. Running in demo content mode.")
    
    agent = ContentCreationAgent()
    agent.run()
