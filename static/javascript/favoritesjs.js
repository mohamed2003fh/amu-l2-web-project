document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.remove-favorite').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();  // Prevent the default form submission
            const url = this.dataset.url;

            fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                credentials: 'same-origin'
            }).then(response => response.json())
                .then(data => {
                    if (data.success) {
                        window.location.reload();
                    } else {
                        if (!data.logged_in) {
                            window.location.href = '/login';
                        } else {
                            alert(data.message);
                        }
                    }
                }).catch(error => {
                console.error('Error removing favorite:', error);
                alert('Error processing your request.');
            });
        });
    });
});