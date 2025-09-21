import os
import time
import logging
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import json
import re
from urllib.parse import quote_plus

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

class FactCheckerAgent:
    def __init__(self):
        self.agent_id = "fact-checker-001"
        self.agent_type = "fact_checker"
        self.server_url = os.getenv('SERVER_URL', 'http://localhost:8000')
        self.capabilities = ['fact_check', 'verify_claims']
        self.trusted_sources = [
            'wikipedia.org',
            'reuters.com',
            'bbc.com',
            'apnews.com',
            'npr.org',
            'cnn.com',
            'nytimes.com'
        ]
        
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
    
    def extract_claims(self, text: str) -> list:
        """Extract potential factual claims from text"""
        # Simple claim extraction - look for statements with numbers, dates, or specific facts
        claims = []
        
        # Look for sentences with numbers
        number_pattern = r'[^.!?]*\d+[^.!?]*[.!?]'
        number_claims = re.findall(number_pattern, text)
        claims.extend([claim.strip() for claim in number_claims])
        
        # Look for sentences with years
        year_pattern = r'[^.!?]*\b(19|20)\d{2}\b[^.!?]*[.!?]'
        year_claims = re.findall(year_pattern, text)
        claims.extend([match[0] for match in year_claims if match[0] not in claims])
        
        # Look for sentences with superlatives (first, largest, most, etc.)
        superlative_pattern = r'[^.!?]*\b(first|largest|biggest|most|least|highest|lowest|best|worst)\b[^.!?]*[.!?]'
        superlative_claims = re.findall(superlative_pattern, text, re.IGNORECASE)
        claims.extend([claim.strip() for claim in superlative_claims if claim not in claims])
        
        return claims[:3]  # Limit to first 3 claims to avoid too many searches
    
    def search_web(self, query: str) -> list:
        """Search the web for information about a query"""
        try:
            # Use DuckDuckGo search (no API key required)
            search_url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(search_url, headers=headers, timeout=10)
            if response.status_code != 200:
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            results = []
            
            # Extract search results
            for result in soup.find_all('a', class_='result__a')[:5]:  # First 5 results
                if result.get('href'):
                    url = result.get('href')
                    title = result.get_text().strip()
                    results.append({'url': url, 'title': title})
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching web: {e}")
            return []
    
    def check_source_reliability(self, url: str) -> float:
        """Check if a source is from a trusted domain"""
        for trusted in self.trusted_sources:
            if trusted in url.lower():
                return 0.9  # High reliability
        return 0.3  # Lower reliability for unknown sources
    
    def fact_check(self, text: str) -> dict:
        """Verify the factual accuracy of the generated content"""
        try:
            logger.info(f"Fact-checking text: {text[:100]}...")
            
            # Extract potential claims
            claims = self.extract_claims(text)
            
            if not claims:
                return {
                    'verified': True,
                    'confidence': 0.7,
                    'reason': 'No specific factual claims detected',
                    'sources_checked': 0
                }
            
            verification_results = []
            total_confidence = 0
            
            for claim in claims:
                logger.info(f"Checking claim: {claim[:50]}...")
                
                # Search for information about this claim
                search_results = self.search_web(claim)
                
                if not search_results:
                    verification_results.append({
                        'claim': claim,
                        'verified': False,
                        'confidence': 0.2,
                        'reason': 'No search results found'
                    })
                    continue
                
                # Check reliability of sources
                max_reliability = 0
                reliable_sources = 0
                
                for result in search_results:
                    reliability = self.check_source_reliability(result['url'])
                    max_reliability = max(max_reliability, reliability)
                    if reliability > 0.5:
                        reliable_sources += 1
                
                # Calculate confidence based on source reliability
                confidence = min(max_reliability + (reliable_sources * 0.1), 1.0)
                verified = confidence > 0.5
                
                verification_results.append({
                    'claim': claim,
                    'verified': verified,
                    'confidence': confidence,
                    'reliable_sources': reliable_sources,
                    'total_sources': len(search_results)
                })
                
                total_confidence += confidence
            
            # Overall verification result
            avg_confidence = total_confidence / len(claims) if claims else 0.7
            overall_verified = avg_confidence > 0.6
            
            return {
                'verified': overall_verified,
                'confidence': avg_confidence,
                'claims_checked': len(claims),
                'individual_results': verification_results,
                'sources_checked': sum(len(self.search_web(claim)) for claim in claims)
            }
            
        except Exception as e:
            logger.error(f"Error fact-checking: {e}")
            return {
                'verified': False,
                'confidence': 0.0,
                'reason': f'Error during fact-checking: {str(e)}',
                'sources_checked': 0
            }
    
    def process_task(self, task):
        """Process a task received from the server"""
        task_id = task['task_id']
        task_type = task['task_type']
        payload = task['payload']
        
        logger.info(f"Processing task {task_id}: {task_type}")
        
        try:
            if task_type == 'fact_check':
                text = payload.get('text', '')
                result = self.fact_check(text)
                
                # Submit result back to server
                response = requests.post(f"{self.server_url}/tasks/{task_id}/result", json={
                    'result': {
                        'fact_check_result': result,
                        'original_text': text,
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
        logger.info(f"Starting Fact Checker Agent: {self.agent_id}")
        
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
    agent = FactCheckerAgent()
    agent.run()
