import streamlit as st
import pandas as pd
from datetime import datetime
from blockchain import Blockchain, VoteTransaction, sha256
from smart_contract import VotingSmartContract

# Initialize session state
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()

st.title("🔐 Blockchain Voting System")
st.markdown("---")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.selectbox("Choose a page", ["Vote", "Blockchain Status", "Vote History", "Test Users"])

blockchain = st.session_state.blockchain

if page == "Vote":
    st.header("Cast Your Vote")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Voter Information")
        user_id = st.text_input("Enter User ID", placeholder="e.g., user_001")
        age = st.number_input("Enter Age", min_value=1, max_value=120, value=25)
        
    with col2:
        st.subheader("Delegate Selection")
        delegate = st.selectbox("Choose a Delegate", ["D1", "D2", "D3", "D4", "D5"])
        
        # Show delegate descriptions
        delegate_info = {
            "D1": "Delegate 1 - Technology & Innovation",
            "D2": "Delegate 2 - Healthcare & Welfare", 
            "D3": "Delegate 3 - Education & Research",
            "D4": "Delegate 4 - Environment & Sustainability",
            "D5": "Delegate 5 - Economic Development"
        }
        st.info(delegate_info[delegate])
    
    if st.button("Submit Vote", type="primary"):
        if user_id:
            try:
                # Add vote to blockchain
                new_block = blockchain.add_vote(user_id, age, delegate)
                
                st.success(f"✅ Vote successfully recorded!")
                st.success(f"Block #{new_block.index} created with validator: {new_block.validator}")
                st.success(f"Your vote for {delegate} has been added to the blockchain.")
                
                # Show vote confirmation
                st.markdown("### Vote Confirmation")
                hashed_id = blockchain.contract.hash_user_id(user_id)
                st.write(f"**Voter Hash:** {hashed_id[:16]}...")
                st.write(f"**Delegate:** {delegate}")
                st.write(f"**Block Index:** {new_block.index}")
                st.write(f"**Timestamp:** {datetime.fromtimestamp(new_block.timestamp)}")
                
            except Exception as e:
                st.error(f"❌ {str(e)}")
        else:
            st.warning("Please enter a User ID")

elif page == "Blockchain Status":
    st.header("📊 Blockchain Status")
    
    # Get blockchain info
    info = blockchain.get_blockchain_info()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Blocks", info['total_blocks'])
    with col2:
        st.metric("Total Votes", info['total_votes'])
    with col3:
        st.metric("Remaining Voters", 100 - info['total_votes'])
    with col4:
        eligible_validators = len(blockchain.contract.get_eligible_validators())
        st.metric("Eligible Validators", eligible_validators)
    
    st.markdown("---")
    
    # Vote Results
    st.subheader("📈 Current Vote Results")
    vote_results = info['vote_results']
    
    if any(vote_results.values()):
        # Create a DataFrame for better visualization
        results_df = pd.DataFrame([
            {"Delegate": k, "Votes": v} for k, v in vote_results.items()
        ])
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.bar_chart(results_df.set_index('Delegate'))
            
        with col2:
            st.dataframe(results_df, use_container_width=True)
            
            # Show winner if there are votes
            if info['total_votes'] > 0:
                winner = max(vote_results, key=vote_results.get)
                st.success(f"🏆 Current Leader: {winner} ({vote_results[winner]} votes)")
    else:
        st.info("No votes have been cast yet.")
    
    # Latest Block Info
    if info['latest_block_hash']:
        st.markdown("---")
        st.subheader("🔗 Latest Block")
        st.code(f"Hash: {info['latest_block_hash']}")

elif page == "Vote History":
    st.header("📋 Vote History")
    
    vote_history = blockchain.get_vote_history()
    
    if vote_history:
        # Convert to DataFrame for better display
        df = pd.DataFrame(vote_history)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        df = df.sort_values('block_index', ascending=False)
        
        st.dataframe(
            df[['block_index', 'voter_hash', 'delegate', 'timestamp', 'validator']], 
            use_container_width=True,
            column_config={
                "block_index": "Block #",
                "voter_hash": "Voter Hash",
                "delegate": "Delegate",
                "timestamp": "Timestamp",
                "validator": "Validator"
            }
        )
        
        # Show detailed block information
        st.markdown("---")
        st.subheader("🔍 Detailed Block Information")
        
        selected_block = st.selectbox(
            "Select Block to View", 
            options=range(1, len(blockchain.chain)),
            format_func=lambda x: f"Block #{x}"
        )
        
        if selected_block:
            block = blockchain.chain[selected_block]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Block Index:** {block.index}")
                st.write(f"**Timestamp:** {datetime.fromtimestamp(block.timestamp)}")
                st.write(f"**Validator:** {block.validator}")
                st.write(f"**Previous Hash:** {block.previous_hash[:16]}...")
                
            with col2:
                st.write(f"**Block Hash:** {block.hash[:16]}...")
                st.write(f"**Transactions:** {len(block.transactions)}")
                
                for i, tx in enumerate(block.transactions):
                    st.write(f"**Vote {i+1}:** {tx.delegate}")
                    st.write(f"**Voter Hash:** {tx.voter_hash[:16]}...")
    else:
        st.info("No votes have been recorded yet.")

elif page == "Test Users":
    st.header("👥 Test Users")
    st.write("Here are some sample users you can use for testing:")
    
    # Show some sample users for testing
    sample_users = []
    for i in range(1, 21):  # Show first 20 users
        user_id = f"user_{i:03d}"
        user_data = blockchain.contract.get_user_by_original_id(user_id)
        if user_data:
            sample_users.append({
                "User ID": user_id,
                "Age": user_data['age'],
                "Eligible": "✅" if user_data['age'] >= 18 else "❌",
                "Voted": "✅" if blockchain.contract.hash_user_id(user_id) in blockchain.contract.voted else "❌"
            })
    
    df = pd.DataFrame(sample_users)
    st.dataframe(df, use_container_width=True)
    
    st.markdown("---")
    st.subheader("🧪 Test Scenarios")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("**Valid Vote Test**\n\nTry voting with:\n- user_001 (if age ≥ 18)\n- Any delegate D1-D5")
        
    with col2:
        st.warning("**Age Restriction Test**\n\nFind a user with age < 18\nand try to vote\n(Should be rejected)")
        
    with col3:
        st.error("**Double Vote Test**\n\nTry voting with the same\nuser ID twice\n(Second vote should fail)")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🔐 Secure Blockchain Voting System | Built with Streamlit & Python</p>
        <p>Features: Hash-based Privacy, Smart Contract Validation, Proof-of-Stake Consensus</p>
    </div>
    """, 
    unsafe_allow_html=True
)