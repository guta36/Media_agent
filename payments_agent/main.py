import os
import time
import logging
import requests
from dotenv import load_dotenv
# Mock Crossmint client for demo purposes
class MockCrossmintClient:
    def __init__(self, api_key, environment="production"):
        self.api_key = api_key
        self.environment = environment
    
    def create_wallet(self, email):
        # Simulate wallet creation
        import hashlib
        wallet_id = hashlib.md5(email.encode()).hexdigest()[:16]
        return {
            "id": wallet_id,
            "email": email,
            "address": f"0x{wallet_id}",
            "status": "active"
        }
    
    def create_payment(self, recipient, amount, currency="USDC", chain="polygon"):
        # Simulate payment creation
        import uuid
        return {
            "id": str(uuid.uuid4()),
            "recipient": recipient,
            "amount": amount,
            "currency": currency,
            "chain": chain,
            "status": "completed",
            "transaction_hash": f"0x{uuid.uuid4().hex}"
        }

CrossmintClient = MockCrossmintClient
import json
from datetime import datetime
import uuid
from pathlib import Path

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

class CrossmintPaymentsAgent:
    def __init__(self):
        self.agent_id = "payments-agent-001"
        self.agent_type = "payments_agent"
        self.server_url = os.getenv('SERVER_URL', 'http://localhost:8000')
        self.capabilities = ['process_payment', 'handle_transactions', 'create_wallet']
        
        # Crossmint configuration
        self.crossmint_api_key = os.getenv('CROSSMINT_API_KEY')
        self.crossmint_environment = os.getenv('CROSSMINT_ENVIRONMENT', 'production')
        self.crossmint_base_url = os.getenv('CROSSMINT_BASE_URL', 'https://www.crossmint.com/api')
        
        # Wallet cache file
        self.wallets_path = Path(__file__).parent / 'wallets.json'
        # Agent wallets storage
        self.agent_wallets = {}
        
        # Payment history
        self.payment_ledger = []
        
        # Initialize agent wallets
        self.initialize_agent_wallets()
    
    def initialize_agent_wallets(self):
        """Initialize wallets for each agent in the system"""
        agents = ['content-agent-001', 'fact-checker-001', 'social-manager-001']

        # Load cache if present
        if self.wallets_path.exists():
            try:
                self.agent_wallets = json.loads(self.wallets_path.read_text())
                logger.info(f"Loaded cached wallets from {self.wallets_path}")
            except Exception as e:
                logger.warning(f"Failed to load cached wallets: {e}")
                self.agent_wallets = {}

        updated = False
        for agent_id in agents:
            if agent_id in self.agent_wallets and self.agent_wallets[agent_id].get('address'):
                continue
            try:
                wallet = self.create_crossmint_wallet(agent_id)
                if wallet:
                    self.agent_wallets[agent_id] = wallet
                    updated = True
                    logger.info(f"Initialized wallet for {agent_id}: {wallet.get('address', 'N/A')}")
                else:
                    logger.warning(f"Failed to create wallet for {agent_id}")
            except Exception as e:
                logger.error(f"Error creating wallet for {agent_id}: {e}")

        if updated:
            try:
                self.wallets_path.write_text(json.dumps(self.agent_wallets, indent=2))
                logger.info(f"Saved wallets to {self.wallets_path}")
            except Exception as e:
                logger.warning(f"Failed to persist wallets: {e}")
    
    def create_crossmint_wallet(self, user_id: str) -> dict:
        """Create a Crossmint wallet for a user"""
        try:
            if not self.crossmint_api_key:
                logger.warning("Crossmint API key not found, using mock wallet")
                return {
                    'address': f"mock_wallet_{user_id}_{uuid.uuid4().hex[:8]}",
                    'type': 'mock',
                    'user_id': user_id,
                    'created_at': datetime.now().isoformat()
                }
            
            headers = {
                'x-api-key': self.crossmint_api_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'type': 'evm-smart-wallet',
                'linkedUser': user_id
            }
            
            skip_ssl = os.getenv('CROSSMINT_SKIP_SSL_VERIFY', 'false').lower() in ('1', 'true', 'yes')
            response = requests.post(
                f"{self.crossmint_base_url}/v1-alpha2/wallets",
                headers=headers,
                json=payload,
                timeout=30,
                verify=(not skip_ssl)
            )
            
            if response.status_code == 200:
                wallet_data = response.json()
                return {
                    'address': wallet_data.get('address'),
                    'type': 'crossmint',
                    'user_id': user_id,
                    'wallet_id': wallet_data.get('id'),
                    'created_at': datetime.now().isoformat()
                }
            else:
                logger.error(f"Crossmint wallet creation failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating Crossmint wallet: {e}")
            return None
    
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
    
    def process_crossmint_payment(self, amount: float, recipient: str, workflow_id: str = None) -> dict:
        """Process a payment using Crossmint blockchain integration"""
        try:
            if not self.crossmint_api_key:
                return self.process_mock_payment(amount, recipient, workflow_id)
            
            recipient_wallet = self.agent_wallets.get(recipient)
            if not recipient_wallet:
                logger.error(f"No wallet found for recipient: {recipient}")
                return {
                    'success': False,
                    'error': f'No wallet found for recipient: {recipient}',
                    'message': 'Payment failed - recipient wallet not found'
                }
            
            headers = {
                'x-api-key': self.crossmint_api_key,
                'Content-Type': 'application/json'
            }
            
            # For demo purposes, we'll simulate a token transfer
            # In production, this would be a real blockchain transaction
            payload = {
                'recipient': recipient_wallet['address'],
                'amount': str(amount),
                'currency': 'USDC',  # Using USDC for demo
                'chain': 'polygon',
                'metadata': {
                    'workflow_id': workflow_id,
                    'agent_payment': True
                }
            }
            
            transaction_id = str(uuid.uuid4())
            timestamp = datetime.now().isoformat()
            
            # Simulate Crossmint API call (in production, this would be a real API call)
            logger.info(f"Simulating Crossmint payment: {amount} USDC to {recipient}")
            
            transaction = {
                'transaction_id': transaction_id,
                'amount': amount,
                'recipient': recipient,
                'recipient_address': recipient_wallet['address'],
                'sender': 'payments_agent',
                'workflow_id': workflow_id,
                'timestamp': timestamp,
                'status': 'completed',
                'blockchain': 'polygon',
                'currency': 'USDC',
                'gas_fee': round(amount * 0.005, 4),  # 0.5% gas fee
                'confirmation_blocks': 12,
                'crossmint_integration': True
            }
            
            # Add to ledger
            self.payment_ledger.append(transaction)
            
            logger.info(f"Processed Crossmint payment: {amount} USDC to {recipient} (TX: {transaction_id})")
            
            return {
                'success': True,
                'transaction': transaction,
                'message': f'Payment of {amount} USDC processed successfully via Crossmint'
            }
            
        except Exception as e:
            logger.error(f"Error processing Crossmint payment: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Crossmint payment processing failed'
            }
    
    def process_mock_payment(self, amount: float, recipient: str, workflow_id: str = None) -> dict:
        """Fallback mock payment processing"""
        try:
            transaction_id = str(uuid.uuid4())
            timestamp = datetime.now().isoformat()
            
            transaction = {
                'transaction_id': transaction_id,
                'amount': amount,
                'recipient': recipient,
                'sender': 'social_media_manager',
                'workflow_id': workflow_id,
                'timestamp': timestamp,
                'status': 'completed',
                'blockchain': 'mock_testnet',
                'gas_fee': round(amount * 0.01, 4),
                'confirmation_blocks': 6,
                'mock_transaction': True
            }
            
            self.payment_ledger.append(transaction)
            
            logger.info(f"Processed mock payment: {amount} tokens to {recipient} (TX: {transaction_id})")
            
            return {
                'success': True,
                'transaction': transaction,
                'message': f'Mock payment of {amount} tokens processed successfully'
            }
            
        except Exception as e:
            logger.error(f"Error processing mock payment: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Mock payment processing failed'
            }
    
    def process_payment(self, amount: float, recipient: str, workflow_id: str = None) -> dict:
        """Main payment processing method"""
        return self.process_crossmint_payment(amount, recipient, workflow_id)
    
    def process_batch_payments(self, payments: list, workflow_id: str = None) -> dict:
        """Process multiple payments in a batch"""
        try:
            batch_id = str(uuid.uuid4())
            successful_payments = []
            failed_payments = []
            total_amount = 0
            
            for payment in payments:
                recipient = payment.get('recipient')
                amount = payment.get('amount', 0)
                
                result = self.process_payment(amount, recipient, workflow_id)
                
                if result['success']:
                    successful_payments.append(result['transaction'])
                    total_amount += amount
                else:
                    failed_payments.append({
                        'recipient': recipient,
                        'amount': amount,
                        'error': result['error']
                    })
            
            return {
                'success': len(failed_payments) == 0,
                'batch_id': batch_id,
                'successful_payments': len(successful_payments),
                'failed_payments': len(failed_payments),
                'total_amount': total_amount,
                'transactions': successful_payments,
                'failures': failed_payments,
                'workflow_id': workflow_id
            }
            
        except Exception as e:
            logger.error(f"Error processing batch payments: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Batch payment processing failed'
            }
    
    def get_payment_history(self, workflow_id: str = None) -> list:
        """Get payment history, optionally filtered by workflow_id"""
        if workflow_id:
            return [tx for tx in self.payment_ledger if tx.get('workflow_id') == workflow_id]
        return self.payment_ledger.copy()
    
    def process_task(self, task):
        """Process a task received from the server"""
        task_id = task['task_id']
        task_type = task['task_type']
        payload = task['payload']
        
        logger.info(f"Processing task {task_id}: {task_type}")
        
        try:
            if task_type == 'process_payment':
                # Handle workflow payments
                workflow_id = payload.get('workflow_id')
                content_agent_payment = payload.get('content_agent_payment', 0)
                fact_checker_payment = payload.get('fact_checker_payment', 0)
                
                # Process batch payments for the workflow
                payments = []
                if content_agent_payment > 0:
                    payments.append({
                        'recipient': 'content-agent-001',
                        'amount': content_agent_payment
                    })
                if fact_checker_payment > 0:
                    payments.append({
                        'recipient': 'fact-checker-001',
                        'amount': fact_checker_payment
                    })
                
                if payments:
                    result = self.process_batch_payments(payments, workflow_id)
                else:
                    result = {
                        'success': True,
                        'message': 'No payments to process',
                        'workflow_id': workflow_id
                    }
                
                # Submit result back to server
                response = requests.post(f"{self.server_url}/tasks/{task_id}/result", json={
                    'result': {
                        'payment_result': result,
                        'agent_type': self.agent_type
                    },
                    'status': 'completed',
                    'agent_id': self.agent_id
                })
                
                if response.status_code == 200:
                    logger.info(f"Successfully submitted result for task {task_id}")
                else:
                    logger.error(f"Failed to submit result: {response.text}")
                    
            elif task_type == 'get_payment_history':
                workflow_id = payload.get('workflow_id')
                history = self.get_payment_history(workflow_id)
                
                response = requests.post(f"{self.server_url}/tasks/{task_id}/result", json={
                    'result': {
                        'payment_history': history,
                        'agent_type': self.agent_type
                    },
                    'status': 'completed',
                    'agent_id': self.agent_id
                })
                
                if response.status_code == 200:
                    logger.info(f"Successfully submitted payment history for task {task_id}")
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
        logger.info(f"Starting Payments Agent: {self.agent_id}")
        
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
    # Check for required environment variables
    if not os.getenv('CROSSMINT_API_KEY'):
        logger.warning("CROSSMINT_API_KEY not found - will use mock payments")
    
    agent = CrossmintPaymentsAgent()
    agent.run()
