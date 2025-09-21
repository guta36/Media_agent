from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import os
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

# In-memory storage for agents and tasks
registered_agents = {}
task_queue = []
task_results = {}

@app.route('/')
def home():
    return jsonify({
        'message': 'Coral Protocol Server',
        'version': '1.0.0',
        'registered_agents': len(registered_agents),
        'active_tasks': len(task_queue)
    })

@app.route('/agents/register', methods=['POST'])
def register_agent():
    """Register an agent with the protocol"""
    data = request.json
    agent_id = data.get('agent_id')
    agent_type = data.get('agent_type')
    capabilities = data.get('capabilities', [])
    endpoint = data.get('endpoint')
    
    if not agent_id or not agent_type:
        return jsonify({'error': 'agent_id and agent_type are required'}), 400
    
    registered_agents[agent_id] = {
        'agent_type': agent_type,
        'capabilities': capabilities,
        'endpoint': endpoint,
        'registered_at': datetime.now().isoformat(),
        'status': 'active'
    }
    
    logger.info(f"Agent registered: {agent_id} ({agent_type})")
    return jsonify({'message': 'Agent registered successfully', 'agent_id': agent_id})

@app.route('/agents', methods=['GET'])
def list_agents():
    """List all registered agents"""
    return jsonify(registered_agents)

@app.route('/tasks/submit', methods=['POST'])
def submit_task():
    """Submit a task to be processed by agents"""
    data = request.json
    task_id = str(uuid.uuid4())
    
    task = {
        'task_id': task_id,
        'task_type': data.get('task_type'),
        'payload': data.get('payload'),
        'requester': data.get('requester'),
        'target_agent': data.get('target_agent'),
        'created_at': datetime.now().isoformat(),
        'status': 'pending'
    }
    
    task_queue.append(task)
    logger.info(f"Task submitted: {task_id} ({task['task_type']})")
    
    return jsonify({'task_id': task_id, 'status': 'submitted'})

@app.route('/tasks/<task_id>/result', methods=['POST'])
def submit_task_result(task_id):
    """Submit task result"""
    data = request.json
    
    task_results[task_id] = {
        'task_id': task_id,
        'result': data.get('result'),
        'status': data.get('status', 'completed'),
        'agent_id': data.get('agent_id'),
        'completed_at': datetime.now().isoformat()
    }
    
    # Update task status in queue
    for task in task_queue:
        if task['task_id'] == task_id:
            task['status'] = 'completed'
            break
    
    logger.info(f"Task result submitted: {task_id}")
    return jsonify({'message': 'Result submitted successfully'})

@app.route('/tasks/<task_id>/result', methods=['GET'])
def get_task_result(task_id):
    """Get task result"""
    
    if task_id in task_results:
        return jsonify(task_results[task_id])
    
    # Check if task is still pending
    for task in task_queue:
        if task['task_id'] == task_id:
            return jsonify({'task_id': task_id, 'status': task['status']})
    
    return jsonify({'error': 'Task not found'}), 404

@app.route('/tasks/poll/<agent_type>', methods=['GET'])
def poll_tasks(agent_type):
    """Poll for tasks by agent type"""
    
    # Find pending tasks for this agent type
    available_tasks = []
    for task in task_queue:
        if (task['status'] == 'pending' and 
            (task['target_agent'] == agent_type or task['target_agent'] is None)):
            available_tasks.append(task)
    
    return jsonify(available_tasks)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'agents': len(registered_agents),
        'tasks': len(task_queue)
    })

if __name__ == '__main__':
    host = os.getenv('SERVER_HOST', '0.0.0.0')
    port = int(os.getenv('SERVER_PORT', 8000))
    app.run(host=host, port=port, debug=True)
