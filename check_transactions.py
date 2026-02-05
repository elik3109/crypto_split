"""
Script to check Sepolia blockchain transactions for the crypto split app
and verify if the split transaction was executed correctly.
"""

import requests
import os

# Addresses from the user
PERSON1_ADDRESS = "0x10676787c11211e03EB5a93AddaA1c10F16762F9"
PERSON2_ADDRESS = "0x84f7Aa990C0B89D8AA4216CC39A69Fc4E493fBFE"

# Alchemy API (using the one from app.py)
ALCHEMY_API_KEY = os.getenv('ALCHEMY_API_KEY', 'alcht_lmjcceI89Cegi4BmyiN2fel2QwfAC3')
SEPOLIA_URL = f"https://eth-sepolia.g.alchemy.com/v2/{ALCHEMY_API_KEY}"

def get_balance(address):
    """Get ETH balance for an address"""
    payload = {
        "id": 1,
        "jsonrpc": "2.0",
        "method": "eth_getBalance",
        "params": [address, "latest"]
    }
    
    try:
        response = requests.post(SEPOLIA_URL, json=payload)
        data = response.json()
        
        if 'result' in data:
            balance_wei = int(data['result'], 16)
            balance_eth = balance_wei / 10**18
            return balance_wei, balance_eth
        else:
            print(f"Error fetching balance: {data}")
            return 0, 0
    except Exception as e:
        print(f"Exception fetching balance: {e}")
        return 0, 0

def get_transactions(address, limit=10):
    """Get recent transactions for an address using Etherscan API"""
    # Note: This would require an Etherscan API key for full functionality
    # For now, we'll use Alchemy's getAssetTransfers method
    payload = {
        "id": 1,
        "jsonrpc": "2.0",
        "method": "alchemy_getAssetTransfers",
        "params": [{
            "fromBlock": "0x0",
            "toBlock": "latest",
            "fromAddress": address,
            "category": ["external"],
            "maxCount": limit
        }]
    }
    
    try:
        response = requests.post(SEPOLIA_URL, json=payload)
        data = response.json()
        return data.get('result', {}).get('transfers', [])
    except Exception as e:
        print(f"Error fetching transactions: {e}")
        return []

def check_split_transaction():
    """Check if a transaction occurred between the two addresses"""
    print("=" * 60)
    print("CRYPTO SPLIT TRANSACTION VERIFICATION")
    print("=" * 60)
    print(f"\nPerson 1 Address: {PERSON1_ADDRESS}")
    print(f"Person 2 Address: {PERSON2_ADDRESS}")
    print("\n" + "-" * 60)
    
    # Get current balances
    print("\nFetching current balances...")
    p1_wei, p1_eth = get_balance(PERSON1_ADDRESS)
    p2_wei, p2_eth = get_balance(PERSON2_ADDRESS)
    
    print(f"\nCurrent Balances:")
    print(f"  Person 1: {p1_eth:.9f} ETH ({p1_wei} wei)")
    print(f"  Person 2: {p2_eth:.9f} ETH ({p2_wei} wei)")
    print(f"  Total:    {p1_eth + p2_eth:.9f} ETH")
    
    # Check for transactions between addresses
    print("\n" + "-" * 60)
    print("\nChecking for transactions between addresses...")
    
    # Get outgoing transactions from Person 1
    p1_outgoing = get_transactions(PERSON1_ADDRESS)
    p2_outgoing = get_transactions(PERSON2_ADDRESS)
    
    print(f"\nPerson 1 outgoing transactions found: {len(p1_outgoing)}")
    print(f"Person 2 outgoing transactions found: {len(p2_outgoing)}")
    
    # Check if any transaction went between these addresses
    found_transaction = False
    
    for tx in p1_outgoing:
        to_addr = tx.get('to', '').lower()
        if to_addr == PERSON2_ADDRESS.lower():
            found_transaction = True
            amount = int(tx.get('value', 0), 16) / 10**18
            print(f"\n[OK] Found transaction from Person 1 to Person 2!")
            print(f"  Amount: {amount:.9f} ETH")
            print(f"  Block: {tx.get('blockNum', 'N/A')}")
            print(f"  Hash: {tx.get('hash', 'N/A')}")
    
    for tx in p2_outgoing:
        to_addr = tx.get('to', '').lower()
        if to_addr == PERSON1_ADDRESS.lower():
            found_transaction = True
            amount = int(tx.get('value', 0), 16) / 10**18
            print(f"\n[OK] Found transaction from Person 2 to Person 1!")
            print(f"  Amount: {amount:.9f} ETH")
            print(f"  Block: {tx.get('blockNum', 'N/A')}")
            print(f"  Hash: {tx.get('hash', 'N/A')}")
    
    if not found_transaction:
        print("\n[X] No transactions found between Person 1 and Person 2 addresses")
        print("  This suggests the split transaction was not executed.")
    
    print("\n" + "=" * 60)
    print("\nANALYSIS:")
    print("=" * 60)
    
    if not found_transaction:
        print("\n[WARNING] ISSUE DETECTED:")
        print("  Person 2 clicked 'Agree & Sign' but no blockchain transaction")
        print("  was found between the two addresses.")
        print("\n  Possible reasons:")
        print("  1. Transaction was rejected in MetaMask")
        print("  2. Transaction failed due to insufficient gas")
        print("  3. Wrong wallet was connected")
        print("  4. Transaction is still pending (check Etherscan)")
        print("  5. App error prevented transaction execution")
    else:
        print("\n[OK] Transaction found! The split appears to have been executed.")
    
    print("\n" + "=" * 60)
    print("\nTo verify manually, check:")
    print(f"  Person 1: https://sepolia.etherscan.io/address/{PERSON1_ADDRESS}")
    print(f"  Person 2: https://sepolia.etherscan.io/address/{PERSON2_ADDRESS}")
    print("=" * 60)

if __name__ == "__main__":
    check_split_transaction()
