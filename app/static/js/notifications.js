document.addEventListener('DOMContentLoaded', function () {
    const notificationBtn = document.getElementById('notification-btn');
    const notificationDropdown = document.getElementById('notification-dropdown');
    const notificationList = document.getElementById('notification-list');
    const notificationBadge = document.getElementById('notification-badge');

    // --- Function to fetch and display notifications ---
    async function fetchNotifications() {
        try {
            const response = await fetch('/api/notifications');
            if (!response.ok) {
                throw new Error('Failed to fetch notifications.');
            }
            const data = await response.json();

            // Update the badge with the unread count
            if (data.unread_count > 0) {
                notificationBadge.innerText = data.unread_count;
                notificationBadge.classList.remove('hidden');
            } else {
                notificationBadge.classList.add('hidden');
            }

            // Populate the dropdown list
            if (data.notifications.length > 0) {
                notificationList.innerHTML = data.notifications.map(notif => `
                    <a href="${notif.link}" class="block px-4 py-2 text-sm text-gray-300 hover:bg-gray-600">
                        <p class="${notif.is_read ? '' : 'font-bold text-white'}">${notif.message}</p>
                        <p class="text-xs text-gray-500">${notif.timestamp}</p>
                    </a>
                `).join('');
            } else {
                notificationList.innerHTML = '<p class="px-4 py-3 text-sm text-gray-400">You have no notifications.</p>';
            }
        } catch (error) {
            console.error("Error fetching notifications:", error);
            notificationList.innerHTML = '<p class="px-4 py-3 text-sm text-red-400">Could not load notifications.</p>';
        }
    }

    // --- Function to mark notifications as read ---
    async function markNotificationsAsRead() {
        try {
            await fetch('/api/notifications/mark-read', { method: 'POST' });
            // After marking as read, update the badge immediately
            notificationBadge.classList.add('hidden');
        } catch (error) {
            console.error("Error marking notifications as read:", error);
        }
    }

    // --- Event Listeners ---
    notificationBtn.addEventListener('click', (e) => {
        e.stopPropagation(); // Prevent the window click event from firing immediately
        const isHidden = notificationDropdown.classList.toggle('hidden');
        
        // If we are opening the dropdown and there are unread notifications
        if (!isHidden && !notificationBadge.classList.contains('hidden')) {
            markNotificationsAsRead();
        }
    });

    // Close the dropdown if the user clicks outside of it
    window.addEventListener('click', () => {
        if (!notificationDropdown.classList.contains('hidden')) {
            notificationDropdown.classList.add('hidden');
        }
    });

    // Prevent the dropdown from closing when clicking inside it
    notificationDropdown.addEventListener('click', (e) => {
        e.stopPropagation();
    });

    // --- Initial Load ---
    fetchNotifications();
    // Optional: Poll for new notifications every minute
    // setInterval(fetchNotifications, 60000); 
});
