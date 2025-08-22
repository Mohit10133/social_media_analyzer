document.addEventListener('DOMContentLoaded', function () {
    // --- Element Selectors ---
    const analyzeBtn = document.getElementById('analyze-btn');
    const contentInput = document.getElementById('content-input');
    const resultsContainer = document.getElementById('results-container');
    const placeholder = document.getElementById('results-placeholder');
    
    const imageTabBtn = document.getElementById('image-tab-btn');
    const textTabBtn = document.getElementById('text-tab-btn');
    const imageSection = document.getElementById('image-analyzer-section');
    const textSection = document.getElementById('text-analyzer-section');
    
    const imageUpload = document.getElementById('image-upload');
    const imagePreview = document.getElementById('image-preview');
    const uploadPlaceholder = document.getElementById('upload-placeholder');

    const captionStyleSelect = document.getElementById('caption-style');
    const hashtagCountInput = document.getElementById('hashtag-count');

    let currentMode = 'image'; // Default mode

    // --- Tab Switching Logic ---
    imageTabBtn.addEventListener('click', () => {
        currentMode = 'image';
        imageSection.classList.remove('hidden');
        textSection.classList.add('hidden');
        imageTabBtn.classList.add('active');
        textTabBtn.classList.remove('active');
        analyzeBtn.innerText = 'Analyze Image';
    });

    textTabBtn.addEventListener('click', () => {
        currentMode = 'text';
        textSection.classList.remove('hidden');
        imageSection.classList.add('hidden');
        textTabBtn.classList.add('active');
        imageTabBtn.classList.remove('active');
        analyzeBtn.innerText = 'Analyze Text';
    });
    
    // --- Image Preview Logic ---
    imageUpload.addEventListener('change', function(event) {
        const file = event.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                imagePreview.src = e.target.result;
                imagePreview.classList.remove('hidden');
                uploadPlaceholder.classList.add('hidden');
            }
            reader.readAsDataURL(file);
        }
    });

    // --- Main Analyze Button Logic ---
    analyzeBtn.addEventListener('click', async function () {
        if (currentMode === 'text') {
            await analyzeText();
        } else {
            await analyzeImage();
        }
    });

    // --- Text Analysis Function ---
    async function analyzeText() {
        const content = contentInput.value;
        if (!content.trim()) {
            alert('Please enter some content to analyze.');
            return;
        }
        showLoadingState("Analyzing Text...");
        try {
            const response = await fetch('/api/analyze-content', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content: content }),
            });
            if (!response.ok) throw new Error('Network response was not ok');
            const results = await response.json();
            displayTextResults(results);
        } catch (error) {
            showErrorState(error.message);
        }
    }
    
    // --- Image Analysis Function ---
    async function analyzeImage() {
        const file = imageUpload.files[0];
        if (!file) {
            alert('Please upload an image first.');
            return;
        }
        showLoadingState("Analyzing Image with AI...");
        
        const formData = new FormData();
        formData.append('image', file);
        formData.append('caption_style', captionStyleSelect.value);
        formData.append('hashtag_count', hashtagCountInput.value);

        try {
            const response = await fetch('/api/analyze-image', {
                method: 'POST',
                body: formData,
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Image analysis failed.');
            }
            const results = await response.json();
            displayImageResults(results);
        } catch (error) {
            showErrorState(error.message);
        }
    }

    // --- UI Update Functions ---
    function showLoadingState(message) {
        placeholder.style.display = 'none';
        resultsContainer.innerHTML = `
            <div class="text-center py-16">
                <div class="animate-spin rounded-full h-12 w-12 border-4 border-gray-600 border-t-indigo-500 mx-auto mb-4"></div>
                <p>${message}</p>
            </div>
        `;
    }

    function showErrorState(errorMessage) {
        resultsContainer.innerHTML = `<div class="text-center py-16"><p class="text-red-400">Error: ${errorMessage}</p></div>`;
    }

    function displayTextResults(results) {
        const riskColorClass = `risk-${results.risk.toLowerCase()}`;
        const riskTextColor = { 'Low': 'text-green-400', 'Moderate': 'text-yellow-400', 'High': 'text-red-400' }[results.risk];

        resultsContainer.innerHTML = `
            <div class="result-card bg-gray-700 p-4 rounded-lg ${riskColorClass}">
                <h3 class="font-semibold text-gray-400 text-sm uppercase">Predicted Tone</h3>
                <p class="text-2xl font-bold text-indigo-400">${results.tone || 'N/A'}</p>
            </div>
            <div class="result-card bg-gray-700 p-4 rounded-lg ${riskColorClass}">
                <h3 class="font-semibold text-gray-400 text-sm uppercase">Brand Safety Risk</h3>
                <p class="text-2xl font-bold ${riskTextColor}">${results.risk || 'N/A'}</p>
            </div>
            <div class="bg-gray-700 p-4 rounded-lg">
                <h3 class="font-semibold text-gray-400 text-sm uppercase">AI Explanation</h3>
                <p class="text-gray-300 mt-2">${results.explanation || 'No explanation provided.'}</p>
            </div>
        `;
    }
    
    function displayImageResults(results) {
        const captionsHTML = (results.captions || []).map((cap, index) => `
            <div class="text-indigo-300 bg-gray-800 p-3 rounded-md flex justify-between items-center">
                <p class="pr-4">${index + 1}. ${cap}</p>
                <button class="copy-btn bg-gray-600 hover:bg-gray-500 text-white text-xs font-bold py-1 px-2 rounded flex-shrink-0" data-text="${cap}">Copy</button>
            </div>
        `).join('');

        resultsContainer.innerHTML = `
            <div class="bg-gray-700 p-4 rounded-lg">
                <h3 class="font-semibold text-gray-400 text-sm uppercase mb-3 flex items-center">
                    <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.536L16.732 3.732z"></path></svg>
                    Generated Captions
                </h3>
                <div class="space-y-3">${captionsHTML}</div>
            </div>
            <div class="bg-gray-700 p-4 rounded-lg">
                <div class="flex justify-between items-center mb-3">
                    <h3 class="font-semibold text-gray-400 text-sm uppercase flex items-center">
                        <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 20l4-16m2 16l4-16M6 9h14M4 15h14"></path></svg>
                        Suggested Hashtags
                    </h3>
                    <button id="copy-hashtags-btn" class="bg-gray-600 hover:bg-gray-500 text-white text-xs font-bold py-1 px-2 rounded">Copy All</button>
                </div>
                <div id="hashtag-container" class="flex flex-wrap gap-2">${(results.hashtags || []).map(tag => `<span class="bg-gray-600 text-gray-300 text-sm px-3 py-1 rounded-full">${tag}</span>`).join('')}</div>
            </div>
            <div class="bg-gray-700 p-4 rounded-lg">
                <h3 class="font-semibold text-gray-400 text-sm uppercase mb-3 flex items-center">
                    <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path></svg>
                    AI Art Director Feedback
                </h3>
                <ul class="list-disc list-inside space-y-2 text-gray-300">${(results.suggestions || []).map(sugg => `<li>${sugg}</li>`).join('')}</ul>
            </div>
        `;
        
        // Add event listeners to the new copy buttons
        document.querySelectorAll('.copy-btn').forEach(button => {
            button.addEventListener('click', function() {
                const textToCopy = this.dataset.text;
                navigator.clipboard.writeText(textToCopy).then(() => {
                    this.innerText = 'Copied!';
                    setTimeout(() => { this.innerText = 'Copy'; }, 2000);
                });
            });
        });

        const copyHashtagsBtn = document.getElementById('copy-hashtags-btn');
        if (copyHashtagsBtn) {
            copyHashtagsBtn.addEventListener('click', function() {
                const hashtags = Array.from(document.querySelectorAll('#hashtag-container span')).map(span => span.innerText).join(' ');
                navigator.clipboard.writeText(hashtags).then(() => {
                    this.innerText = 'Copied!';
                    setTimeout(() => { this.innerText = 'Copy All'; }, 2000);
                });
            });
        }
    }
});
