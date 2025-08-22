document.addEventListener('DOMContentLoaded', function () {
    // This function will run once the page is fully loaded.

    // Get the filter elements from the page
    const nicheFilter = document.getElementById('niche-filter');
    const compensationFilter = document.getElementById('compensation-filter');
    const searchInput = document.getElementById('search-input');
    
    // Get all the campaign cards
    const campaignCards = document.querySelectorAll('.campaign-card');

    function filterCampaigns() {
        // Get the current values from the filters
        const nicheValue = nicheFilter.value.toLowerCase();
        const compensationValue = compensationFilter.value.toLowerCase();
        const searchValue = searchInput.value.toLowerCase();

        // Loop through each campaign card to decide if it should be shown or hidden
        campaignCards.forEach(card => {
            const cardNiche = card.dataset.niche.toLowerCase();
            const cardCompensation = card.dataset.compensation.toLowerCase();
            const cardTitle = card.dataset.title.toLowerCase();
            const cardDescription = card.dataset.description.toLowerCase();

            // Check if the card matches all the active filters
            const nicheMatch = (nicheValue === 'all') || cardNiche === nicheValue;
            const compensationMatch = (compensationValue === 'all') || cardCompensation === compensationValue;
            const searchMatch = cardTitle.includes(searchValue) || cardDescription.includes(searchValue);

            // Show or hide the card based on whether it matches
            if (nicheMatch && compensationMatch && searchMatch) {
                card.style.display = 'flex'; // Show the card
            } else {
                card.style.display = 'none'; // Hide the card
            }
        });
    }

    // Add event listeners to run the filter function whenever a filter value changes
    if (nicheFilter) nicheFilter.addEventListener('change', filterCampaigns);
    if (compensationFilter) compensationFilter.addEventListener('change', filterCampaigns);
    if (searchInput) searchInput.addEventListener('input', filterCampaigns);
});
