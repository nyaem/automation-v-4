// file: static/script.js
document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    const cards = document.querySelectorAll('.card');
    const resultContent = document.getElementById('result-content');
    const copyButton = document.getElementById('copy-button');
    const dialogOverlay = document.getElementById('dialog-overlay');
    const dialogMessage = document.getElementById('dialog-message');
    const dialogCloseBtn = document.getElementById('dialog-close-btn');

    let currentTool = 'hash';

    function showDialog(message) {
        dialogMessage.textContent = message;
        dialogOverlay.style.display = 'flex';
    }

    dialogCloseBtn.addEventListener('click', () => { dialogOverlay.style.display = 'none'; });
    dialogOverlay.addEventListener('click', (e) => {
        if (e.target === dialogOverlay) { dialogOverlay.style.display = 'none'; }
    });

    cards.forEach(card => {
        card.addEventListener('click', (e) => {
            e.preventDefault();
            cards.forEach(c => c.classList.remove('active'));
            card.classList.add('active');
            currentTool = card.dataset.tool;
            searchInput.placeholder = `Enter '${currentTool} value' and press Enter`;
            searchInput.focus();
        });
    });

    // file: static/script.js

    // --- Logika Pencarian saat menekan Enter ---
    // DIUBAH: Gunakan event listener untuk kedua input
    const handleEnter = async (e) => {
        if (e.key === 'Enter') {
            const hashValue = document.getElementById('hash-input').value.trim();
            const fileName = document.getElementById('filename-input').value.trim();

            if (!hashValue) {
                showDialog('Please enter a hash value.');
                return;
            }

            resultContent.textContent = `Analyzing '${hashValue}'...\nPlease wait, this may take a moment.`;
            copyButton.disabled = true;

            try {
                const response = await fetch('/api/check', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    // DIUBAH: Tambahkan file_name ke data yang dikirim
                    body: JSON.stringify({
                        ioc_value: hashValue,
                        file_name: fileName, 
                        ioc_type: currentTool,
                    }),
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.error || 'An unknown error occurred.');
                }

                const data = await response.json();
                resultContent.textContent = data.results;

            } catch (error) {
                resultContent.textContent = `Error: ${error.message}`;
                showDialog(`An error occurred: ${error.message}`);
            } finally {
                copyButton.disabled = false;
            }
        }
    };

    document.getElementById('hash-input').addEventListener('keydown', handleEnter);
    document.getElementById('filename-input').addEventListener('keydown', handleEnter);

    copyButton.addEventListener('click', () => {
        navigator.clipboard.writeText(resultContent.textContent).then(() => {
            showDialog('Results copied to clipboard!');
        }).catch(err => {
            showDialog('Failed to copy text.');
            console.error('Copy error:', err);
        });
    });
});