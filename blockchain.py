import hashlib, json, time, random
from smart_contract import VotingSmartContract

def sha256(data): 
    return hashlib.sha256(data.encode()).hexdigest()

class VoteTransaction:
    def __init__(self, voter_hash, delegate, user_id):
        self.voter_hash = voter_hash  # Hashed user ID for privacy
        self.delegate = delegate  # Publicly visible vote choice
        self.user_id = user_id  # Original user ID (for internal processing)
        self.timestamp = time.time()

    def to_dict(self):
        return {
            'voter_hash': self.voter_hash, 
            'delegate': self.delegate, 
            'timestamp': self.timestamp
        }

    def __str__(self):
        return json.dumps(self.to_dict(), sort_keys=True)

class Block:
    def __init__(self, index, prev_hash, transactions, validator, contract):
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = prev_hash
        self.validator = validator
        self.contract_snapshot = json.dumps(list(contract.voted))
        self.hash = self.compute_hash()

    def compute_hash(self):
        tx_str = ''.join(str(tx) for tx in self.transactions)
        block_string = f"{self.index}{self.timestamp}{tx_str}{self.previous_hash}{self.validator}{self.contract_snapshot}"
        return sha256(block_string)

    def to_dict(self):
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'validator': self.validator,
            'hash': self.hash
        }

class Blockchain:
    def __init__(self):
        self.chain = []
        self.contract = VotingSmartContract()
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis_block = Block(0, '0', [], 'genesis', self.contract)
        self.chain.append(genesis_block)

    def select_validator(self):
        """Select validator using Proof-of-Stake from eligible users who haven't voted"""
        eligible_validators = self.contract.get_eligible_validators()
        if eligible_validators:
            # Randomly select a validator from eligible users (simplified PoS)
            return random.choice(eligible_validators)
        return "default_validator"

    def add_vote(self, user_id, age, delegate):
        """Add a single vote as a new block"""
        # Validate vote using smart contract
        can_vote, message = self.contract.can_vote(user_id, age, delegate)
        if not can_vote:
            raise Exception(f"Vote rejected: {message}")
        
        # Create transaction with hashed user ID
        hashed_id = self.contract.hash_user_id(user_id)
        transaction = VoteTransaction(hashed_id, delegate, user_id)
        
        # Select validator using PoS
        validator = self.select_validator()
        
        # Mark user as voted in smart contract
        self.contract.mark_voted(user_id, delegate)
        
        # Create new block with the vote transaction
        new_block = Block(
            len(self.chain), 
            self.chain[-1].hash, 
            [transaction], 
            validator, 
            self.contract
        )
        
        self.chain.append(new_block)
        return new_block

    def get_blockchain_info(self):
        """Get blockchain information for display"""
        return {
            'total_blocks': len(self.chain),
            'total_votes': self.contract.get_total_votes(),
            'vote_results': self.contract.get_vote_results(),
            'latest_block_hash': self.chain[-1].hash if self.chain else None
        }

    def get_all_blocks(self):
        """Get all blocks for detailed view"""
        return [block.to_dict() for block in self.chain]

    def get_vote_history(self):
        """Get all vote transactions across all blocks"""
        votes = []
        for block in self.chain[1:]:  # Skip genesis block
            for tx in block.transactions:
                votes.append({
                    'block_index': block.index,
                    'voter_hash': tx.voter_hash[:16] + '...',  # Show partial hash for privacy
                    'delegate': tx.delegate,
                    'timestamp': tx.timestamp,
                    'validator': block.validator
                })
        return votes