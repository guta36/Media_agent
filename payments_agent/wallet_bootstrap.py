import os
import json
import logging
from datetime import datetime
from dotenv import load_dotenv
import requests

AGENTS = [
    'content-agent-001',
    'fact-checker-001',
    'social-manager-001'
]

WALLETS_PATH = os.path.join(os.path.dirname(__file__), 'wallets.json')


def save_wallets(data: dict):
    os.makedirs(os.path.dirname(WALLETS_PATH), exist_ok=True)
    with open(WALLETS_PATH, 'w') as f:
        json.dump(data, f, indent=2)


def load_wallets() -> dict:
    if os.path.exists(WALLETS_PATH):
        with open(WALLETS_PATH, 'r') as f:
            return json.load(f)
    return {}


def create_crossmint_wallet(base_url: str, api_key: str, user_id: str, verify_ssl: bool = True) -> dict | None:
    headers = {
        'x-api-key': api_key,
        'Content-Type': 'application/json'
    }
    payload = {
        'type': 'evm-smart-wallet',
        'linkedUser': user_id
    }

    try:
        resp = requests.post(
            f"{base_url}/v1-alpha2/wallets",
            headers=headers,
            json=payload,
            timeout=30,
            verify=verify_ssl
        )
        if resp.status_code == 200:
            data = resp.json()
            return {
                'address': data.get('address'),
                'type': 'crossmint',
                'user_id': user_id,
                'wallet_id': data.get('id'),
                'created_at': datetime.now().isoformat()
            }
        else:
            logging.error(f"Crossmint wallet creation failed for {user_id}: {resp.status_code} - {resp.text}")
            return None
    except Exception as e:
        logging.error(f"Error creating wallet for {user_id}: {e}")
        return None


def main():
    load_dotenv()
    logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
    logger = logging.getLogger(__name__)

    env = os.getenv('CROSSMINT_ENVIRONMENT', 'production')
    api_key = os.getenv('CROSSMINT_API_KEY')
    base_url = os.getenv('CROSSMINT_BASE_URL', 'https://www.crossmint.com/api')
    skip_ssl = os.getenv('CROSSMINT_SKIP_SSL_VERIFY', 'false').lower() in ('1', 'true', 'yes')

    wallets = load_wallets()
    updated = False

    for agent_id in AGENTS:
        if agent_id in wallets and wallets[agent_id].get('address'):
            logger.info(f"Wallet already present for {agent_id}: {wallets[agent_id]['address']}")
            continue

        if api_key:
            wallet = create_crossmint_wallet(base_url, api_key, agent_id, verify_ssl=(not skip_ssl))
            if wallet and wallet.get('address'):
                wallets[agent_id] = wallet
                updated = True
                logger.info(f"Created Crossmint wallet for {agent_id}: {wallet['address']}")
                continue

        # Fallback to mock wallet
        from uuid import uuid4
        mock = {
            'address': f"mock_wallet_{agent_id}_{uuid4().hex[:8]}",
            'type': 'mock',
            'user_id': agent_id,
            'created_at': datetime.now().isoformat()
        }
        wallets[agent_id] = mock
        updated = True
        logger.warning(f"Using mock wallet for {agent_id}: {mock['address']}")

    if updated:
        save_wallets(wallets)
        logger.info(f"Saved wallets to {WALLETS_PATH}")
    else:
        logger.info("No updates needed. Wallets already present.")


if __name__ == '__main__':
    main()
