document.addEventListener('DOMContentLoaded', () => {
    let charts = {};
    const filters = document.getElementById('filters');
    const searchBtn = document.getElementById('search-btn');
    const loadingOverlay = document.getElementById('loading-overlay');
    const kpiContainer = document.getElementById('kpi-cards');
    const tableBody = document.getElementById('data-table-body');
    const tableHead = document.querySelector('table thead');
    const recommendationsList = document.getElementById('recommendations-list');
    const forecastContainer = document.getElementById('forecast-container');

    // NEW: State for location filter
    let currentLocationFilter = 'all';

    fetchDataAndUpdateDashboard();

    filters.addEventListener('change', fetchDataAndUpdateDashboard);
    searchBtn.addEventListener('click', fetchDataAndUpdateDashboard);
    
    // --- Main Fetch and Update Function ---
    async function fetchDataAndUpdateDashboard() {
        loadingOverlay.classList.remove('hidden');
        
        const category = document.getElementById('category-filter').value;
        const platform = document.getElementById('platform-filter').value;
        const days = document.getElementById('daterange-filter').value;
        const searchQuery = document.getElementById('search-bar').value;
        
        // NEW: Add location filter to the API request
        const response = await fetch(`/api/dashboard-data?category=${category}&platform=${platform}&days=${days}&search=${searchQuery}&location=${currentLocationFilter}`);
        const data = await response.json();
        
        updateKPIs(data.kpis);
        updateRecommendations(data.recommendations);
        updateForecast(data.forecast);
        updateCharts(data.charts);
        updateTable(data.table);
        
        loadingOverlay.classList.add('hidden');
    }

    // --- Update UI Component Functions ---
    function updateKPIs(kpis) {
        kpiContainer.innerHTML = `
            <div class="bg-gray-700 p-6 rounded-lg"><h3 class="text-gray-400 text-sm">Total Posts</h3><p class="text-3xl font-bold">${kpis.total_posts || 0}</p></div>
            <div class="bg-gray-700 p-6 rounded-lg"><h3 class="text-gray-400 text-sm">Top Hashtag</h3><p class="text-3xl font-bold text-indigo-400">${kpis.top_hashtag || 'N/A'}</p></div>
            <div class="bg-gray-700 p-6 rounded-lg"><h3 class="text-gray-400 text-sm">Highest Engagement</h3><p class="text-3xl font-bold">${kpis.highest_engagement || 0}</p></div>
            <div class="bg-gray-700 p-6 rounded-lg"><h3 class="text-gray-400 text-sm">Avg. Sentiment</h3><p class="text-3xl font-bold">${(kpis.avg_post_sentiment || 0).toFixed(2)}</p></div>
        `;
    }

    function updateRecommendations(recommendations) {
        if (recommendations && recommendations.length > 0) {
            recommendationsList.innerHTML = recommendations.map(rec => `<li>${rec}</li>`).join('');
        } else {
            recommendationsList.innerHTML = `<li>No specific recommendations right now. Try broadening your filters!</li>`;
        }
    }
    
    function updateForecast(forecastData) {
        // Clear previous forecast chart if it exists
        if (charts.forecastChart) {
            charts.forecastChart.destroy();
        }

        if (forecastData && forecastData.data && Object.keys(forecastData.data).length > 0) {
            forecastContainer.innerHTML = `<canvas id="forecastChart"></canvas><div id="forecast-interpretation" class="interpretation-box"></div>`;
            const forecastCtx = document.getElementById('forecastChart').getContext('2d');
            charts.forecastChart = new Chart(forecastCtx, {
                type: 'bar',
                data: {
                    labels: Object.keys(forecastData.data),
                    datasets: [{
                        label: 'Growth Score',
                        data: Object.values(forecastData.data),
                        backgroundColor: '#818cf8'
                    }]
                },
                options: {
                    indexAxis: 'y',
                    plugins: { legend: { display: false } }
                }
            });
            document.getElementById('forecast-interpretation').innerText = forecastData.interpretation;
        } else {
            forecastContainer.innerHTML = `<p class="text-gray-500 text-sm">No emerging trends detected for the current filters.</p>`;
        }
    }

    function updateCharts(chartData) {
        // This function is now only for the main charts, not the forecast
        Object.values(charts).forEach(chart => {
            if (chart.canvas.id !== 'forecastChart') {
                chart.destroy();
            }
        });

        if (chartData.velocity && chartData.velocity.data && Object.keys(chartData.velocity.data).length > 0) {
            charts.velocityChart = new Chart(document.getElementById('velocityChart'), { type: 'line', data: { labels: Object.keys(chartData.velocity.data), datasets: [{ label: 'Posts per Day', data: Object.values(chartData.velocity.data), borderColor: '#818cf8', tension: 0.1 }] } });
            document.getElementById('velocity-interpretation').innerText = chartData.velocity.interpretation;
        }
        if (chartData.opportunity_trends && chartData.opportunity_trends.data && Object.keys(chartData.opportunity_trends.data).length > 0) {
            charts.opportunityChart = new Chart(document.getElementById('opportunityChart'), { type: 'bar', data: { labels: Object.keys(chartData.opportunity_trends.data), datasets: [{ label: 'Opportunity Score', data: Object.values(chartData.opportunity_trends.data), backgroundColor: '#818cf8' }] }, options: { indexAxis: 'y' } });
            document.getElementById('opportunity-interpretation').innerText = chartData.opportunity_trends.interpretation;
        }
        if (chartData.format && chartData.format.data && Object.keys(chartData.format.data).length > 0) {
             charts.formatChart = new Chart(document.getElementById('formatChart'), { type: 'doughnut', data: { labels: Object.keys(chartData.format.data), datasets: [{ data: Object.values(chartData.format.data), backgroundColor: ['#818cf8', '#a78bfa', '#c084fc'] }] } });
             document.getElementById('format-interpretation').innerText = chartData.format.interpretation;
        }
        if (chartData.geo && chartData.geo.data) {
            renderGeoHeatmap(chartData.geo.data);
            document.getElementById('geo-interpretation').innerText = chartData.geo.interpretation;
        }
    }

    function updateTable(tableData) {
        tableHead.innerHTML = `<tr>${['Hashtag', 'Category', 'Engagement', 'Opportunity Score'].map(h => `<th class="px-6 py-3">${h}</th>`).join('')}</tr>`;
        if (tableData && tableData.length > 0) {
            tableBody.innerHTML = tableData.map(row => `
                <tr class="bg-gray-800 border-b border-gray-700 hover:bg-gray-700">
                    <td class="px-6 py-4">${row.hashtag}</td><td>${row.category}</td><td>${row.engagement}</td>
                    <td><span class="bg-indigo-500 text-white text-xs font-semibold mr-2 px-2.5 py-0.5 rounded-full">${row.opportunity_score}</span></td>
                </tr>
            `).join('');
        } else {
            tableBody.innerHTML = `<tr><td colspan="4" class="text-center py-8 text-gray-400">No data found for the selected filters.</td></tr>`;
        }
    }

    // --- D3 Geo Heatmap with Click Events ---
    async function renderGeoHeatmap(geoData) {
        const svg = d3.select("#geoHeatmap");
        svg.selectAll("*").remove();
        const { width, height } = svg.node().getBoundingClientRect();
        svg.attr("viewBox", `0 0 ${width} ${height || 400}`);

        const projection = d3.geoMercator().fitSize([width, height || 400], {type: "Sphere"});
        const path = d3.geoPath().projection(projection);

        const world = await d3.json("https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json");
        const countries = topojson.feature(world, world.objects.countries).features;
        const maxPosts = Math.max(...Object.values(geoData), 0);
        const colorScale = d3.scaleSequential(d3.interpolatePurples).domain([0, maxPosts]);

        svg.selectAll("path")
            .data(countries)
            .enter().append("path")
            .attr("d", path)
            .attr("class", "country")
            .style("fill", d => {
                if (d.properties.name === currentLocationFilter) {
                    return '#a78bfa';
                }
                return colorScale(geoData[d.properties.name] || 0);
            })
            .on("click", function(event, d) {
                const countryName = d.properties.name;
                if (currentLocationFilter === countryName) {
                    currentLocationFilter = 'all';
                } else {
                    currentLocationFilter = countryName;
                }
                fetchDataAndUpdateDashboard();
            })
            .append("title")
            .text(d => `${d.properties.name}: ${geoData[d.properties.name] || 0} posts`);
        
        const interpretationBox = document.getElementById('geo-interpretation');
        if (currentLocationFilter !== 'all') {
            interpretationBox.innerHTML = `
                <div class="flex justify-between items-center">
                    <span>Filtering by: <strong>${currentLocationFilter}</strong></span>
                    <button id="reset-location-filter" class="text-xs bg-gray-600 hover:bg-gray-500 px-2 py-1 rounded-md">Reset</button>
                </div>
            `;
            document.getElementById('reset-location-filter').addEventListener('click', () => {
                currentLocationFilter = 'all';
                fetchDataAndUpdateDashboard();
            });
        } else {
            // This part needs chartData to be in scope, which it isn't.
            // A better approach is to pass the interpretation text directly.
            // This will be fixed when we update the main.py file.
        }
    }
});
