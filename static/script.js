const movieInput = document.getElementById('movie-input');
const movieForm = document.getElementById('movie-form');
const datalist = document.getElementById('movies-list');
const recommendBtn = document.getElementById('recommend-btn');
const resultsSection = document.getElementById('results-section');
const resultsDiv = document.getElementById('results');
const resultsTitle = document.getElementById('results-title');
let suggestionTimer;
let searchController;
let staticCatalog;

async function initializeCatalog() {
    try {
        const response = await fetch(new URL('./static/recommendations.json', document.baseURI));
        if (!response.ok) throw new Error('Static recommendations are not available.');
        staticCatalog = await response.json();
    } catch (error) {
        console.info('Using the Flask API for recommendations.');
        if (window.location.hostname.endsWith('github.io')) {
            document.getElementById('search-hint').textContent = 'Movie data is still loading. Please refresh this page shortly.';
            return;
        }
    }
    loadSuggestions();
}

async function loadSuggestions(query = '') {
    if (staticCatalog) {
        const normalizedQuery = query.toLocaleLowerCase();
        const titles = staticCatalog
            .filter((movie) => movie.title.toLocaleLowerCase().includes(normalizedQuery))
            .slice(0, 10)
            .map((movie) => movie.title);
        datalist.replaceChildren(...titles.map((title) => {
            const option = document.createElement('option');
            option.value = title;
            return option;
        }));
        return;
    }

    if (searchController) searchController.abort();
    searchController = new AbortController();

    try {
        const response = await fetch(`/search?q=${encodeURIComponent(query)}`, { signal: searchController.signal });
        if (!response.ok) throw new Error('Could not load movie suggestions.');
        const titles = await response.json();
        datalist.replaceChildren(...titles.map((title) => {
            const option = document.createElement('option');
            option.value = title;
            return option;
        }));
    } catch (error) {
        if (error.name !== 'AbortError') console.error(error);
    }
}

movieInput.addEventListener('focus', () => loadSuggestions(movieInput.value.trim()));
movieInput.addEventListener('input', () => {
    window.clearTimeout(suggestionTimer);
    suggestionTimer = window.setTimeout(() => loadSuggestions(movieInput.value.trim()), 180);
});

movieForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const movie = movieInput.value.trim();
    if (!movie) {
        movieInput.focus();
        return;
    }

    resultsSection.hidden = false;
    resultsSection.setAttribute('aria-busy', 'true');
    resultsTitle.textContent = 'Finding your next watch…';
    resultsDiv.replaceChildren();
    resultsDiv.innerHTML = '<p class="message">Matching stories to your taste…</p>';
    recommendBtn.disabled = true;

    try {
        let data;
        if (staticCatalog) {
            const match = staticCatalog.find((item) => item.title.toLocaleLowerCase() === movie.toLocaleLowerCase());
            data = { recommendations: match?.recommendations || [] };
        } else {
            if (window.location.hostname.endsWith('github.io')) {
                throw new Error('The movie list did not load. Refresh this page and try again.');
            }
            const response = await fetch('/recommend', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ movie })
            });
            data = await response.json();
            if (!response.ok) throw new Error(data.error || 'Recommendations are unavailable right now.');
        }

        resultsDiv.replaceChildren();
        if (!data.recommendations?.length) {
            resultsTitle.textContent = 'No match yet';
            resultsDiv.innerHTML = '<p class="message">We couldn’t find that title. Choose a movie from the suggestions and try again.</p>';
            return;
        }

        resultsTitle.textContent = `If you loved ${movie}…`;
        data.recommendations.forEach((item, index) => {
            const card = document.createElement('article');
            card.className = 'movie-card';
            card.style.animationDelay = `${index * 60}ms`;

            const poster = document.createElement('img');
            poster.className = 'poster-img';
            poster.src = item.poster || new URL('./static/no-poster.svg', document.baseURI);
            poster.alt = `Poster for ${item.title}`;
            poster.loading = 'lazy';
            poster.onerror = () => { poster.src = new URL('./static/no-poster.svg', document.baseURI); };

            const info = document.createElement('div');
            info.className = 'movie-info';
            const number = document.createElement('span');
            number.className = 'movie-number';
            number.textContent = `MATCH 0${index + 1}`;
            info.append(number, document.createTextNode(item.title));
            card.append(poster, info);
            resultsDiv.append(card);
        });
    } catch (error) {
        resultsTitle.textContent = 'Something went wrong';
        resultsDiv.replaceChildren();
        const message = document.createElement('p');
        message.className = 'message';
        message.textContent = error.message;
        resultsDiv.append(message);
    } finally {
        resultsSection.setAttribute('aria-busy', 'false');
        recommendBtn.disabled = false;
    }
});

initializeCatalog();
