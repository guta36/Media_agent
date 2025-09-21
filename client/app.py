import os
import time
import requests
import json
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

class CoralMediaClient:
    def __init__(self):
        self.server_url = os.getenv('SERVER_URL', 'http://localhost:8000')
        
    def check_server_health(self):
        """Check if the Coral Protocol server is running"""
        try:
            response = requests.get(f"{self.server_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Server is healthy - {data['agents']} agents registered")
                return True
            else:
                print(f"❌ Server health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Cannot connect to server: {e}")
            return False
    
    def list_registered_agents(self):
        """List all registered agents"""
        try:
            response = requests.get(f"{self.server_url}/agents")
            if response.status_code == 200:
                agents = response.json()
                print(f"\n📋 Registered Agents ({len(agents)}):")
                for agent_id, info in agents.items():
                    print(f"  • {agent_id} ({info['agent_type']}) - {info['status']}")
                    print(f"    Capabilities: {', '.join(info['capabilities'])}")
                return agents
            else:
                print(f"❌ Failed to get agents: {response.text}")
                return {}
        except Exception as e:
            print(f"❌ Error getting agents: {e}")
            return {}
    
    def trigger_workflow(self, topic: str):
        """Trigger a complete social media workflow"""
        print(f"\n🚀 Starting workflow for topic: '{topic}'")
        
        try:
            # Submit workflow task
            response = requests.post(f"{self.server_url}/tasks/submit", json={
                'task_type': 'manage_post_workflow',
                'payload': {'topic': topic},
                'requester': 'client_app',
                'target_agent': 'social_manager'
            })
            
            if response.status_code != 200:
                print(f"❌ Failed to submit workflow: {response.text}")
                return None
            
            task_id = response.json()['task_id']
            print(f"📝 Workflow submitted with task ID: {task_id}")
            
            # Wait for completion and show progress
            start_time = time.time()
            timeout = 300  # 5 minutes timeout
            
            while time.time() - start_time < timeout:
                result_response = requests.get(f"{self.server_url}/tasks/{task_id}/result")
                
                if result_response.status_code == 200:
                    result = result_response.json()
                    
                    if result.get('status') == 'completed':
                        print(f"✅ Workflow completed successfully!")
                        self.display_workflow_results(result.get('result', {}))
                        return result
                    elif result.get('status') == 'failed':
                        print(f"❌ Workflow failed")
                        return result
                    else:
                        # Still processing
                        elapsed = int(time.time() - start_time)
                        print(f"⏳ Workflow in progress... ({elapsed}s elapsed)")
                
                time.sleep(5)  # Check every 5 seconds
            
            print(f"⏰ Workflow timed out after {timeout} seconds")
            return None
            
        except Exception as e:
            print(f"❌ Error in workflow: {e}")
            return None
    
    def display_workflow_results(self, result):
        """Display detailed workflow results"""
        if not result:
            return
        
        workflow_result = result.get('workflow_result', {})
        
        print(f"\n📊 Workflow Results for: '{workflow_result.get('topic', 'Unknown')}'")
        print(f"Status: {workflow_result.get('final_status', 'Unknown')}")
        
        # Show each step
        steps = workflow_result.get('steps', [])
        for step in steps:
            step_num = step.get('step', '?')
            action = step.get('action', 'Unknown')
            status = step.get('status', 'Unknown')
            
            status_icon = "✅" if status == "completed" else "❌" if status == "failed" else "⏭️"
            print(f"  {status_icon} Step {step_num}: {action} - {status}")
            
            if status == "skipped":
                print(f"    Reason: {step.get('reason', 'No reason provided')}")
        
        # Show content if available
        content = workflow_result.get('content')
        if content:
            print(f"\n📝 Generated Content:")
            print(f"  \"{content}\"")
        
        # Show fact-check results
        fact_check = workflow_result.get('fact_check')
        if fact_check:
            verified = fact_check.get('verified', False)
            confidence = fact_check.get('confidence', 0)
            print(f"\n🔍 Fact Check: {'✅ Verified' if verified else '❌ Not Verified'}")
            print(f"  Confidence: {confidence:.2%}")
            print(f"  Claims checked: {fact_check.get('claims_checked', 0)}")
        
        # Show publication results
        publication = workflow_result.get('publication')
        if publication:
            success = publication.get('success', False)
            platform = publication.get('platform', 'Unknown')
            print(f"\n📱 Publication: {'✅ Success' if success else '❌ Failed'}")
            print(f"  Platform: {platform}")
            if success and 'url' in publication:
                print(f"  URL: {publication['url']}")
            elif 'note' in publication:
                print(f"  Note: {publication['note']}")
        
        # Show payment results
        payment = workflow_result.get('payment')
        if payment:
            payment_result = payment.get('payment_result', {})
            success = payment_result.get('success', False)
            print(f"\n💰 Payments: {'✅ Success' if success else '❌ Failed'}")
            if success:
                total_amount = payment_result.get('total_amount', 0)
                successful_payments = payment_result.get('successful_payments', 0)
                print(f"  Total paid: {total_amount} CORAL")
                print(f"  Transactions: {successful_payments}")
    
    def interactive_mode(self):
        """Run in interactive mode"""
        print("🌊 Coral Media Agents - Interactive Client")
        print("=" * 50)
        
        # Check server health
        if not self.check_server_health():
            print("\n❌ Server is not available. Please start the server first.")
            return
        
        # List agents
        agents = self.list_registered_agents()
        if len(agents) == 0:
            print("\n⚠️  No agents registered. Please start the agents first.")
            return
        
        print("\n" + "=" * 50)
        print("Commands:")
        print("  • Type a topic to create a social media post")
        print("  • Type 'agents' to list registered agents")
        print("  • Type 'health' to check server health")
        print("  • Type 'quit' to exit")
        print("=" * 50)
        
        while True:
            try:
                user_input = input("\n🎯 Enter topic or command: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                elif user_input.lower() == 'agents':
                    self.list_registered_agents()
                elif user_input.lower() == 'health':
                    self.check_server_health()
                elif user_input:
                    self.trigger_workflow(user_input)
                else:
                    print("Please enter a topic or command.")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function with example usage"""
    client = CoralMediaClient()
    
    # Check if we should run in interactive mode or with example
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == 'interactive':
            client.interactive_mode()
        else:
            # Use command line argument as topic
            topic = ' '.join(sys.argv[1:])
            print(f"🌊 Coral Media Agents Client")
            print(f"Running workflow for topic: {topic}")
            
            if client.check_server_health():
                client.trigger_workflow(topic)
            else:
                print("❌ Server not available")
    else:
        # Run example workflow
        print("🌊 Coral Media Agents - Example Client")
        print("=" * 50)
        
        if client.check_server_health():
            client.list_registered_agents()
            
            # Example topics
            example_topics = [
                "The future of artificial intelligence",
                "Climate change solutions",
                "Space exploration achievements"
            ]
            
            print(f"\n🎯 Running example workflow...")
            topic = example_topics[0]  # Use first example topic
            client.trigger_workflow(topic)
        else:
            print("❌ Server not available. Please start with: docker-compose up")

if __name__ == "__main__":
    main()
