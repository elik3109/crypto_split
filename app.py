from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import re
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Store proposal data temporarily (in production, use a database)
current_proposal = {}

def is_valid_ethereum_address(address):
    """Validate Ethereum address format"""
    if not address:
        return False
    # Check if it matches Ethereum address pattern: 0x followed by 40 hex characters
    pattern = r'^0x[a-fA-F0-9]{40}$'
    return bool(re.match(pattern, address))

def get_crypto_balances(wallet_address: str):
    alchemy_api_key = os.getenv('ALCHEMY_API_KEY', 'alcht_lmjcceI89Cegi4BmyiN2fel2QwfAC3')
    eth_mainnet_url = f"https://eth-mainnet.g.alchemy.com/v2/{alchemy_api_key}"
    eth_testnet_url = f"https://eth-sepolia.g.alchemy.com/v2/{alchemy_api_key}"
    
    print(f"\nChecking balances for address: {wallet_address}")
    
    # Get native ETH balance first
    eth_payload = {
        "id": 1,
        "jsonrpc": "2.0",
        "method": "eth_getBalance",
        "params": [wallet_address, "latest"]
    }
    
    try:
        eth_response = requests.post(eth_testnet_url, json=eth_payload)
        eth_data = eth_response.json()
        
        if 'result' in eth_data:
            eth_balance_wei = int(eth_data['result'], 16)
            eth_balance = eth_balance_wei / 10**18  # Convert wei to ETH
            print(f"Sepolia ETH Balance: {eth_balance:.6f} ETH")
        else:
            print("Could not fetch ETH balance")
            eth_balance_wei = 0
            eth_balance = 0
            
    except Exception as e:
        print(f"Error fetching ETH balance: {e}")
        eth_balance_wei = 0
        eth_balance = 0

    # Get ERC-20 token balances
    token_payload = {
        "id": 2,
        "jsonrpc": "2.0",
        "method": "alchemy_getTokenBalances",
        "params": [wallet_address, "erc20"]
    }

    total_token_balance = 0  # Initialize total token balance
    
    try:
        token_response = requests.post(eth_testnet_url, json=token_payload)
        token_data = token_response.json()
        
        if 'result' in token_data and 'tokenBalances' in token_data['result']:
            token_balances = token_data['result']['tokenBalances']
            
            has_tokens = False
            for token in token_balances:
                balance = int(token['tokenBalance'], 16)
                if balance > 0:
                    if not has_tokens:
                        print("\nERC-20 Token Balances:")
                        has_tokens = True
                    print(f"  Contract: {token['contractAddress']}, Balance: {balance}")
                    total_token_balance += balance
            
            if not has_tokens:
                print("No ERC-20 tokens found")
                    
        else:
            print("Warning: Unexpected token response structure.")
        
    except Exception as e:
        print(f"Error fetching token balances: {e}")
    
    # Return ETH balance in wei for consistency with rest of code
    return eth_balance_wei, eth_balance

@app.route('/api/submit-split', methods=['POST'])
def submit_split():
    """
    Endpoint for Person 1 to submit the split proposal
    Expected JSON: {
        "person1_address": "0x...",
        "person2_address": "0x...",
        "person1_percentage": 60,
        "cryptocurrency": "ETH"
    }
    """
    global current_proposal
    
    try:
        data = request.json
        
        # Validate input data
        person1_address = data.get('person1_address')
        person2_address = data.get('person2_address')
        person1_percentage = data.get('person1_percentage')
        cryptocurrency = data.get('cryptocurrency', 'ETH')
        
        # Validate addresses
        if not is_valid_ethereum_address(person1_address):
            return jsonify({'error': 'Invalid Ethereum address for person 1'}), 400
        
        if not is_valid_ethereum_address(person2_address):
            return jsonify({'error': 'Invalid Ethereum address for person 2'}), 400
        
        # Validate percentage
        try:
            person1_percentage = float(person1_percentage)
            if person1_percentage < 0 or person1_percentage > 100:
                return jsonify({'error': 'Percentage must be between 0 and 100'}), 400
            person2_percentage = 100 - person1_percentage
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid percentage value'}), 400
        
        # Get balances
        person1_balance_wei, person1_balance_eth = get_crypto_balances(person1_address)
        person2_balance_wei, person2_balance_eth = get_crypto_balances(person2_address)
        
        # Calculate total and new balances
        total_crypto_wei = person1_balance_wei + person2_balance_wei
        total_crypto_eth = person1_balance_eth + person2_balance_eth
        
        person1_new_balance_wei = (total_crypto_wei / 100) * person1_percentage
        person2_new_balance_wei = (total_crypto_wei / 100) * person2_percentage
        
        person1_new_balance_eth = (total_crypto_eth / 100) * person1_percentage
        person2_new_balance_eth = (total_crypto_eth / 100) * person2_percentage
        
        # Determine who pays
        difference1 = person1_new_balance_wei - person1_balance_wei
        difference2 = person2_new_balance_wei - person2_balance_wei
        
        if difference1 < 0:
            payee = person1_address
            payment_amount_wei = abs(difference1)
            payment_to = person2_address
        elif difference2 < 0:
            payee = person2_address
            payment_amount_wei = abs(difference2)
            payment_to = person1_address
        else:
            payee = None
            payment_amount_wei = 0
            payment_to = None
        
        # Store the proposal
        current_proposal = {
            'person1_address': person1_address,
            'person2_address': person2_address,
            'person1_percentage': person1_percentage,
            'person2_percentage': person2_percentage,
            'cryptocurrency': cryptocurrency,
            'person1_current_balance_eth': person1_balance_eth,
            'person2_current_balance_eth': person2_balance_eth,
            'person1_new_balance_eth': person1_new_balance_eth,
            'person2_new_balance_eth': person2_new_balance_eth,
            'total_balance_eth': total_crypto_eth,
            'payee': payee,
            'payment_to': payment_to,
            'payment_amount_wei': payment_amount_wei,
            'payment_amount_eth': payment_amount_wei / 10**18 if payment_amount_wei else 0,
            'status': 'pending'
        }
        
        # Generate link for Person 2 - use request.host_url for dynamic URL
        base_url = os.getenv('BASE_URL', request.host_url.rstrip('/'))
        review_link = f"{base_url}?role=person2"
        
        return jsonify({
            'success': True,
            'proposal': current_proposal,
            'review_link': review_link,
            'message': f'Proposal created. Person {"1" if payee == person1_address else "2"} will pay {current_proposal["payment_amount_eth"]:.6f} ETH'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get-proposal', methods=['GET'])  
def get_proposal():
    """
    Get the current proposal for Person 2 to review
    """
    if not current_proposal:
        return jsonify({'error': 'No active proposal'}), 404
    
    return jsonify(current_proposal), 200

@app.route('/api/agree', methods=['POST'])
def agree_split():
    """
    Person 2 agrees to the split. If they are the payer, they may send tx_hash.
    If they are not the payer, we record agreement and return link for payer to execute.
    """
    global current_proposal

    if not current_proposal:
        return jsonify({'error': 'No active proposal'}), 404

    if current_proposal.get('status') not in ('pending',):
        return jsonify({'error': 'Proposal already processed'}), 400

    data = request.json or {}
    tx_hash = data.get('tx_hash')

    base_url = os.getenv('BASE_URL', request.host_url.rstrip('/'))

    if tx_hash:
        # Payer has executed the transaction; mark complete
        current_proposal['status'] = 'agreed'
        current_proposal['tx_hash'] = tx_hash
        current_proposal['explorer_url'] = f"https://sepolia.etherscan.io/tx/{tx_hash}"
        return jsonify({
            'success': True,
            'message': 'Split completed successfully! The crypto has been transferred.',
            'proposal': current_proposal,
            'tx_hash': tx_hash,
            'explorer_url': current_proposal['explorer_url']
        }), 200

    # No tx_hash: Person 2 is agreeing only (they are not the payer)
    payee = current_proposal.get('payee')
    if not payee or current_proposal.get('payment_amount_wei', 0) <= 0:
        # No payment needed; agreement alone completes the split
        current_proposal['status'] = 'agreed'
        return jsonify({
            'success': True,
            'message': 'Agreement confirmed! No payment was required.',
            'proposal': current_proposal,
            'tx_hash': None,
            'explorer_url': None
        }), 200

    # Payment required; payer must execute. Record Person 2's agreement.
    current_proposal['status'] = 'agreed_pending_payment'
    payer_is_person1 = payee.lower() == current_proposal['person1_address'].lower()
    payment_execution_link = f"{base_url}?role=person1&action=execute" if payer_is_person1 else f"{base_url}?role=person2&action=execute"
    current_proposal['payment_execution_link'] = payment_execution_link

    return jsonify({
        'success': True,
        'message': 'You have agreed to the split. The other party must now execute the payment.',
        'proposal': current_proposal,
        'payment_required_from': 'person1' if payer_is_person1 else 'person2',
        'payment_execution_link': payment_execution_link,
        'payment_amount_eth': current_proposal['payment_amount_eth']
    }), 200


@app.route('/api/confirm-payment', methods=['POST'])
def confirm_payment():
    """
    Payer submits the transaction hash after executing the transfer.
    Only valid when status is agreed_pending_payment.
    """
    global current_proposal

    if not current_proposal:
        return jsonify({'error': 'No active proposal'}), 404

    if current_proposal.get('status') != 'agreed_pending_payment':
        return jsonify({'error': 'No payment is pending. Proposal status: ' + current_proposal.get('status', 'unknown')}), 400

    data = request.json or {}
    tx_hash = data.get('tx_hash')
    if not tx_hash or not isinstance(tx_hash, str) or len(tx_hash) < 60:
        return jsonify({'error': 'Valid transaction hash required'}), 400

    current_proposal['status'] = 'agreed'
    current_proposal['tx_hash'] = tx_hash
    current_proposal['explorer_url'] = f"https://sepolia.etherscan.io/tx/{tx_hash}"

    return jsonify({
        'success': True,
        'message': 'Payment confirmed. Split completed successfully!',
        'proposal': current_proposal,
        'tx_hash': tx_hash,
        'explorer_url': current_proposal['explorer_url']
    }), 200

@app.route('/api/reject', methods=['POST'])
def reject_split():
    """
    Person 2 rejects the split
    """
    global current_proposal
    
    if not current_proposal:
        return jsonify({'error': 'No active proposal'}), 404
    
    if current_proposal.get('status') != 'pending':
        return jsonify({'error': 'Proposal already processed'}), 400
    
    data = request.json or {}
    reason = data.get('reason', 'No reason provided')
    
    current_proposal['status'] = 'rejected'
    current_proposal['rejection_reason'] = reason
    
    return jsonify({
        'success': True,
        'message': 'Split proposal rejected',
        'reason': reason
    }), 200

@app.route('/api/get-balances', methods=['POST'])
def get_balances():
    """
    Get crypto balances for given addresses
    """
    try:
        data = request.json
        addresses = data.get('addresses', [])
        
        if not addresses:
            return jsonify({'error': 'No addresses provided'}), 400
        
        balances = {}
        for address in addresses:
            if is_valid_ethereum_address(address):
                balance_wei, balance_eth = get_crypto_balances(address)
                balances[address] = {
                    'wei': balance_wei,
                    'eth': balance_eth
                }
            else:
                balances[address] = {'error': 'Invalid address'}
        
        return jsonify(balances), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def serve_html():
    """
    Serve the HTML file
    """
    with open('index.html', 'r', encoding='utf-8') as f:
        return f.read()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    print(f"Starting Flask server on port {port}")
    print(f"Debug mode: {debug}")
    app.run(debug=debug, host='0.0.0.0', port=port)