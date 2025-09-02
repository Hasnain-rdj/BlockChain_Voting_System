import hashlib
import random

class VotingSmartContract:
    def __init__(self):
        self.voted = set()  # Store hashed user IDs who have voted
        self.eligible_users = self.generate_users()  # Generate 100 users
        self.delegates = ['D1', 'D2', 'D3', 'D4', 'D5']
        self.vote_count = {delegate: 0 for delegate in self.delegates}

    def generate_users(self):
        """Generate 100 users with user_id and age"""
        users = {}
        for i in range(1, 101):
            user_id = f"user_{i:03d}"
            age = random.randint(16, 65)  # Some users will be under 18
            hashed_id = self.hash_user_id(user_id)
            users[hashed_id] = {'original_id': user_id, 'age': age}
        return users

    def hash_user_id(self, user_id):
        """Hash user ID for privacy"""
        return hashlib.sha256(user_id.encode()).hexdigest()

    def get_user_by_original_id(self, original_id):
        """Find user by original ID"""
        hashed_id = self.hash_user_id(original_id)
        return self.eligible_users.get(hashed_id)

    def can_vote(self, user_id, age, delegate):
        """Check if user can vote based on smart contract rules"""
        hashed_id = self.hash_user_id(user_id)
        
        # Rule 1: User must be 18 or older
        if age < 18:
            return False, "User must be 18 or older to vote"
        
        # Rule 2: User can only vote once
        if hashed_id in self.voted:
            return False, "User has already voted"
        
        # Rule 3: Delegate must be valid
        if delegate not in self.delegates:
            return False, "Invalid delegate selection"
        
        return True, "Vote is valid"

    def mark_voted(self, user_id, delegate):
        """Mark user as voted and increment delegate count"""
        hashed_id = self.hash_user_id(user_id)
        self.voted.add(hashed_id)
        self.vote_count[delegate] += 1

    def get_eligible_validators(self):
        """Get list of eligible validators (users who haven't voted yet)"""
        eligible = []
        for hashed_id, user_data in self.eligible_users.items():
            if hashed_id not in self.voted and user_data['age'] >= 18:
                eligible.append(user_data['original_id'])
        return eligible

    def get_vote_results(self):
        """Get current voting results"""
        return self.vote_count.copy()

    def get_total_votes(self):
        """Get total number of votes cast"""
        return len(self.voted)