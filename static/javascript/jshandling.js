document.addEventListener('DOMContentLoaded', () => {
    const updateFavoriteButtons = (toolId, isFavorite) => {
        const buttonsToUpdate = document.querySelectorAll(`.toggle-favorite[data-tool-id="${toolId}"]`);
        buttonsToUpdate.forEach(button => {
            const icon = button.querySelector('.favorite-icon');
            icon.classList.toggle('far', !isFavorite);
            icon.classList.toggle('fas', isFavorite);
            button.dataset.favorite = isFavorite ? 'true' : 'false';
        });
    };

    document.querySelectorAll('.toggle-favorite').forEach(button => {
        button.addEventListener('click', function() {
            const toolId = this.dataset.toolId;
            const isFavorite = this.dataset.favorite === 'true';
            const actionUrl = isFavorite ? `/remove_from_favorites/${toolId}` : `/add_to_favorites/${toolId}`;

            fetch(actionUrl, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                // body: JSON.stringify({ tool_id: toolId }),  // This line might be unnecessary since you're not sending JSON data
                credentials: 'same-origin'  // Needed for including cookies with the request
            })
                .then(response => {
                    if (response.status === 401) {  // 401 Unauthorized response means user is not logged in
                        window.location.href = '/login';  // Redirect to login page
                        return null;  // Prevent further processing of the response
                    }
                    return response.json();
                })
                .then(data => {
                    if (data && data.success) {
                        // Update all buttons related to this tool
                        updateFavoriteButtons(toolId, !isFavorite);
                    } else if (data) {
                        alert('An error occurred.');
                    }
                });
        });
    });
});
