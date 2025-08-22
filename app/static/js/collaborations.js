document.addEventListener('DOMContentLoaded', function () {
    const nicheFilter = document.getElementById('niche-filter');
    const followersFilter = document.getElementById('followers-filter');
    const searchInput = document.getElementById('search-input');
    const searchBtn = document.getElementById('search-btn'); // New search button
    const influencerCards = document.querySelectorAll('.influencer-card');
    
    // --- Modal Elements ---
    const modal = document.getElementById('collab-modal');
    const collabForm = document.getElementById('collab-form');
    const modalRecipientText = document.getElementById('modal-recipient-text');
    const cancelBtn = document.getElementById('cancel-btn');
    const collabBtns = document.querySelectorAll('.collab-btn');

    function filterInfluencers() {
        const selectedNiche = nicheFilter.value.toLowerCase();
        const followerRange = followersFilter.value;
        const searchValue = searchInput.value.toLowerCase();

        influencerCards.forEach(card => {
            const cardNiche = card.dataset.niche.toLowerCase();
            const cardFollowers = parseInt(card.dataset.followers, 10);
            const cardUsername = card.dataset.username;

            const nicheMatch = (selectedNiche === 'all') || (cardNiche === selectedNiche);
            const searchMatch = cardUsername.includes(searchValue);

            let followerMatch = false;
            if (followerRange === 'all') {
                followerMatch = true;
            } else {
                const [min, max] = followerRange.split('-').map(Number);
                followerMatch = cardFollowers >= min && cardFollowers <= max;
            }

            if (nicheMatch && searchMatch && followerMatch) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });
    }

    // --- Event Listeners for Filters ---
    if (nicheFilter) nicheFilter.addEventListener('change', filterInfluencers);
    if (followersFilter) followersFilter.addEventListener('change', filterInfluencers);
    // Trigger search on button click
    if (searchBtn) searchBtn.addEventListener('click', filterInfluencers);

    // --- Event Listeners for Modal ---
    collabBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const recipientId = btn.dataset.recipientId;
            const recipientName = btn.dataset.recipientName;
            
            modalRecipientText.innerText = `You are sending a collaboration request to ${recipientName}.`;
            collabForm.action = `/collaborate/${recipientId}`;
            modal.classList.remove('hidden');
        });
    });

    if (cancelBtn) {
        cancelBtn.addEventListener('click', () => {
            modal.classList.add('hidden');
        });
    }
});
