import os
import time
import logging
import requests
from dotenv import load_dotenv
import json
import tweepy

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

class SocialMediaManagerAgent:
    def __init__(self):
        self.agent_id = "social-manager-001"
        self.agent_type = "social_manager"
        self.server_url = os.getenv('SERVER_URL', 'http://localhost:8000')
        self.capabilities = ['manage_post_workflow', 'publish_content']
        
        # Initialize Twitter API (if credentials are available)
        self.twitter_client = None
        self.setup_twitter_api()
        
    def setup_twitter_api(self):
        """Setup Twitter API client if credentials are available"""
        try:
            api_key = os.getenv('TWITTER_API_KEY')
            api_secret = os.getenv('TWITTER_API_SECRET')
            access_token = os.getenv('TWITTER_ACCESS_TOKEN')
            access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
            
            if all([api_key, api_secret, access_token, access_token_secret]):
                self.twitter_client = tweepy.Client(
                    consumer_key=api_key,
                    consumer_secret=api_secret,
                    access_token=access_token,
                    access_token_secret=access_token_secret
                )
                logger.info("Twitter API client initialized successfully")
            else:
                logger.warning("Twitter API credentials not found - will simulate posting")
        except Exception as e:
            logger.error(f"Error setting up Twitter API: {e}")
            self.twitter_client = None
    
    def register_with_server(self):
        """Register this agent with the Coral Protocol server"""
        try:
            response = requests.post(f"{self.server_url}/agents/register", json={
                'agent_id': self.agent_id,
                'agent_type': self.agent_type,
                'capabilities': self.capabilities,
                'endpoint': None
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
    
    def submit_task_and_wait(self, task_type: str, payload: dict, target_agent: str = None, timeout: int = 60) -> dict:
        """Submit a task to the server and wait for the result"""
        try:
            # Submit task
            response = requests.post(f"{self.server_url}/tasks/submit", json={
                'task_type': task_type,
                'payload': payload,
                'requester': self.agent_id,
                'target_agent': target_agent
            })
            
            if response.status_code != 200:
                return {'error': f'Failed to submit task: {response.text}'}
            
            task_id = response.json()['task_id']
            logger.info(f"Submitted task {task_id}: {task_type}")
            
            # Wait for result
            start_time = time.time()
            while time.time() - start_time < timeout:
                result_response = requests.get(f"{self.server_url}/tasks/{task_id}/result")
                
                if result_response.status_code == 200:
                    result = result_response.json()
                    if result.get('status') == 'completed':
                        logger.info(f"Task {task_id} completed successfully")
                        return result.get('result', {})
                    elif result.get('status') == 'failed':
                        logger.error(f"Task {task_id} failed")
                        return {'error': 'Task failed'}
                
                time.sleep(2)  # Check every 2 seconds
            
            return {'error': 'Task timeout'}
            
        except Exception as e:
            logger.error(f"Error submitting task: {e}")
            return {'error': str(e)}
    
    def publish_to_twitter(self, content: str) -> dict:
        """Publish content to Twitter"""
        try:
            if self.twitter_client:
                # Actually post to Twitter
                response = self.twitter_client.create_tweet(text=content)
                tweet_id = response.data['id']
                logger.info(f"Successfully posted to Twitter: {tweet_id}")
                return {
                    'success': True,
                    'platform': 'twitter',
                    'post_id': tweet_id,
                    'url': f"https://twitter.com/user/status/{tweet_id}"
                }
            else:
                # Simulate posting
                logger.info(f"Simulating Twitter post: {content[:50]}...")
                return {
                    'success': True,
                    'platform': 'twitter_simulation',
                    'post_id': 'simulated_' + str(int(time.time())),
                    'content': content,
                    'note': 'This was a simulated post - Twitter API not configured'
                }
                
        except Exception as e:
            logger.error(f"Error publishing to Twitter: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def manage_post_workflow(self, topic: str) -> dict:
        """Main workflow function that coordinates with other agents"""
        logger.info(f"Starting post workflow for topic: {topic}")
        
        workflow_result = {
            'topic': topic,
            'steps': [],
            'final_status': 'failed',
            'content': None,
            'fact_check': None,
            'publication': None,
            'payment': None
        }
        
        try:
            # Step 1: Request content from Content Creation Agent
            logger.info("Step 1: Requesting content creation...")
            content_result = self.submit_task_and_wait(
                'create_post',
                {'topic': topic},
                'content_creator'
            )
            
            workflow_result['steps'].append({
                'step': 1,
                'action': 'content_creation',
                'status': 'completed' if 'error' not in content_result else 'failed',
                'result': content_result
            })
            
            if 'error' in content_result:
                logger.error(f"Content creation failed: {content_result['error']}")
                return workflow_result
            
            content = content_result.get('content', '')
            workflow_result['content'] = content
            
            # Step 2: Submit content for fact-checking
            logger.info("Step 2: Submitting for fact-checking...")
            fact_check_result = self.submit_task_and_wait(
                'fact_check',
                {'text': content},
                'fact_checker'
            )
            
            workflow_result['steps'].append({
                'step': 2,
                'action': 'fact_checking',
                'status': 'completed' if 'error' not in fact_check_result else 'failed',
                'result': fact_check_result
            })
            
            if 'error' in fact_check_result:
                logger.error(f"Fact checking failed: {fact_check_result['error']}")
                return workflow_result
            
            fact_check_data = fact_check_result.get('fact_check_result', {})
            workflow_result['fact_check'] = fact_check_data
            
            # Check if content is verified
            if not fact_check_data.get('verified', False):
                logger.warning(f"Content failed fact-check with confidence: {fact_check_data.get('confidence', 0)}")
                workflow_result['steps'].append({
                    'step': 3,
                    'action': 'publication',
                    'status': 'skipped',
                    'reason': 'Content failed fact-checking'
                })
                return workflow_result
            
            # Step 3: Publish content
            logger.info("Step 3: Publishing content...")
            publication_result = self.publish_to_twitter(content)
            
            workflow_result['steps'].append({
                'step': 3,
                'action': 'publication',
                'status': 'completed' if publication_result.get('success') else 'failed',
                'result': publication_result
            })
            
            workflow_result['publication'] = publication_result
            
            if not publication_result.get('success'):
                logger.error(f"Publication failed: {publication_result.get('error')}")
                return workflow_result
            
            # Step 4: Process payments
            logger.info("Step 4: Processing payments...")
            payment_result = self.submit_task_and_wait(
                'process_payment',
                {
                    'content_agent_payment': 10.0,
                    'fact_checker_payment': 5.0,
                    'workflow_id': f"workflow_{int(time.time())}"
                },
                'payments_agent'
            )
            
            workflow_result['steps'].append({
                'step': 4,
                'action': 'payment_processing',
                'status': 'completed' if 'error' not in payment_result else 'failed',
                'result': payment_result
            })
            
            workflow_result['payment'] = payment_result
            workflow_result['final_status'] = 'completed'
            
            logger.info(f"Workflow completed successfully for topic: {topic}")
            return workflow_result
            
        except Exception as e:
            logger.error(f"Error in workflow: {e}")
            workflow_result['steps'].append({
                'step': 'error',
                'action': 'workflow_error',
                'status': 'failed',
                'error': str(e)
            })
            return workflow_result
    
    def process_task(self, task):
        """Process a task received from the server"""
        task_id = task['task_id']
        task_type = task['task_type']
        payload = task['payload']
        
        logger.info(f"Processing task {task_id}: {task_type}")
        
        try:
            if task_type == 'manage_post_workflow':
                topic = payload.get('topic', 'general topic')
                result = self.manage_post_workflow(topic)
                
                # Submit result back to server
                response = requests.post(f"{self.server_url}/tasks/{task_id}/result", json={
                    'result': {
                        'workflow_result': result,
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
        logger.info(f"Starting Social Media Manager Agent: {self.agent_id}")
        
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
    agent = SocialMediaManagerAgent()
    agent.run()
