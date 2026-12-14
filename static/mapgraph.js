import { openInspector, openInspectorFs } from "./main.js";
/* ISC License

Copyright 2017–2023 Observable, Inc.

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
*/
function mapGraph(
    data, svg, map, snaMetricsNode, snaMetricsEdge, communities, graphtype
) {
    const isFlights = graphtype && graphtype.trim().startsWith("flight");

    // Zoom out to world view if flight data is selected
    if (isFlights) {
        map.setView([20.0, 0.0], 2);
    } else {
        map.setView([48.029, 10.180], 7);
    }
    
    const color = d3.scaleOrdinal(["Findspot", "Clusterr", "Clustera"], ["#0ec253ff", "#1c4ee4ff", "#08b7dfff"]);
    const colorLinks = d3.scaleOrdinal(d3.quantize(d3.interpolateTurbo, communities.length + 1));
    const flightColorScale = d3.scaleSequential(d3.interpolateYlOrRd).domain([1, 150]);

    const allLinks = data.edges.map(d => ({ ...d }));
    const nodes = data.nodes.map(d => ({ ...d })).filter(d => d.type == "Cluster");
    const allFsNodes = data.nodes.map(d => ({ ...d })).filter(d => d.type == "Findspot");

    const hasValidFsCoords = n =>
        Array.isArray(n.findspot_coordinates) &&
        n.findspot_coordinates.length >= 2 &&
        n.findspot_coordinates[0] !== null && n.findspot_coordinates[0] !== "" && !Number.isNaN(Number(n.findspot_coordinates[0])) &&
        n.findspot_coordinates[1] !== null && n.findspot_coordinates[1] !== "" && !Number.isNaN(Number(n.findspot_coordinates[1]));

    const fsNodes = allFsNodes.filter(hasValidFsCoords);
    const missingFsNodes = allFsNodes.filter(n => !hasValidFsCoords(n));

    if (allFsNodes.length > 0 && fsNodes.length === 0) {
        $("#visualization-info").show();
        $("#visualization-info").html("<label style='padding:4px; color:#c62828;'>None of the findspots have coordinates. Use 'Force Graph' view.</label>");
        return;
    }

    if (missingFsNodes.length > 0) {
        const missingNames = missingFsNodes.map(n => n.label || n.node_name || n.id).join(", ");
        $("#visualization-info").show();
        $("#visualization-info").html(
            `<label style='padding:4px; color:#ef6c00;'><b>Map warning:</b> ${missingFsNodes.length} findspot(s) hidden due to missing coordinates: ${missingNames}</label>`
        );
    } else {
        $("#visualization-info").hide();
    }

    const validNodeIds = new Set([
        ...nodes.map(n => String(n.id)),
        ...fsNodes.map(n => String(n.id))
    ]);
    const links = allLinks.filter(e => {
        const s = String(typeof e.source === "object" ? e.source.id : e.source);
        const t = String(typeof e.target === "object" ? e.target.id : e.target);
        return validNodeIds.has(s) && validNodeIds.has(t);
    });

    fsNodes.forEach(node => {
        if (node.findspot_coordinates) {
            const layerPoint = map.latLngToLayerPoint(node.findspot_coordinates);
            node.fx = layerPoint.x;
            node.fy = layerPoint.y;
        }

        for (let elem of snaMetricsNode) {
            if (elem.node === node.id) {
                node.betweenness_centrality = elem.betweenness_centrality;
            }
        }
    });

    nodes.forEach(node => {
        for (let elem of snaMetricsNode) {
            if (elem.node === node.id) {
                node.numEdges = elem.num_edges;
            }
        }
    });

    links.forEach(edge => {
        for (let elem of snaMetricsEdge) {
            if ((elem.From === edge.source && elem.To === edge.target) || (elem.From === edge.target && elem.To === edge.source)) {
                edge.betweenness_centrality = elem.edge_betweeness_centrality;
            }
        }

        for (let community of communities) {
            for (let elem of community.edges) {
                if ((elem[0] === edge.source && elem[1] === edge.target) || (elem[0] === edge.target && elem[1] === edge.source)) {
                    edge.community = community.id;
                    break;
                }
            }
        }
    });

    const simulation = d3.forceSimulation([...nodes, ...fsNodes])
        .force("link", d3.forceLink(links).id(d => d.id).distance(30))
        .force("charge", d3.forceManyBody().strength(graphtype === "flights" ? 0 : -50))
        .force("collide", d3.forceCollide((d) => 10 + Math.sqrt(d.numEdges || 0)))
        .on("tick", ticked)
        .alphaMin(0.01);

    const g = svg.select("g");
    g.selectAll("*").remove(); // Clear previous drawings on switch

    // 1. Draw edges (flight routes / links)
    const link = g.append("g")
        .attr("stroke-opacity", isFlights ? 0.15 : 0.7)
        .selectAll()
        .data(links)
        .join("path")
        .attr("fill", "none")
        .attr("stroke", d => d.community ? colorLinks(d.community) : (isFlights ? "#3182bd" : "#444"))
        .attr("stroke-width", d => isFlights ? 0.4 : (1 + Math.sqrt((d.betweenness_centrality || 0) * 1000)));

    // 2. Cluster nodes (empty for flight data)
    const node = g.append("g")
        .selectAll("g")
        .data(nodes)
        .join("g")
        .attr("id", d => d.id)
        .attr("class", "node");

    node.append("circle")
        .attr("stroke", "#fff")
        .attr("stroke-width", 1.5)
        .attr("r", d => 3 + Math.sqrt(d.num_coins_in_cluster || 0))
        .attr("fill", d => color(d.type + d.node_type));

    node.append("text")
        .attr("font-size", d => 6 + Math.sqrt(d.numEdges || 0))
        .attr("x", 0)
        .attr("y", 12)
        .text(d => graphtype === "flights" ? "" : d.id);

    node.call(d3.drag()
        .on("start", dragstarted)
        .on("drag", dragged)
        .on("end", dragended));

    node.on("click", (e) => {
        let id = e.currentTarget.id;
        openInspector(id);

        link.attr("class", "");
        link.filter(d => d.source.id == id || d.target.id == id)
            .attr("class", "sel");
    });

    // 3. Findspot nodes (airports)
    const fsNode = g.append("g")
        .selectAll("g")
        .data(fsNodes)
        .join("g")
        .attr("id", d => d.id)
        .attr("class", "node");

    fsNode.append("circle")
        .attr("stroke", isFlights ? "#333" : "#fff")
        .attr("stroke-width", isFlights ? 0.3 : 1.5)
        .attr("r", d => {
            if (isFlights) {
                const deg = d.degree || d.numEdges || 1;
                return 2 + Math.min(6, Math.sqrt(deg));
            }
            return 5 + Math.sqrt((d.betweenness_centrality || 0) * 200);
        })
        .attr("fill", d => {
            if (isFlights) {
                const deg = d.degree || d.numEdges || 1;
                return flightColorScale(deg);
            }
            return color(d.type + d.node_type);
        });

    // Show node names on hover as tooltip
    fsNode.append("title")
        .text(d => d.label || d.node_name || d.id);

    fsNode.on("click", (e) => {
        let id = e.currentTarget.id;
        openInspectorFs(id);

        link.attr("class", "");
        link.filter(d => d.source.id == id || d.target.id == id)
            .attr("class", "sel");
        
        let connectedEdges = links.filter(d => d.source.id == id || d.target.id == id);
        
        for (let connection of connectedEdges) {
            let otherNode = connection.source.id != id ? connection.source.id : connection.target.id;
            link.filter(d => d.source.id == otherNode || d.target.id == otherNode)
                .attr("class", "sel");
        }
    });

    function ticked() {
        if (isFlights) {
            link.attr("d", d => {
                const dx = d.target.x - d.source.x;
                const dy = d.target.y - d.source.y;
                // Create a slight curved arc
                const cx = (d.source.x + d.target.x) / 2 - dy * 0.15;
                const cy = (d.source.y + d.target.y) / 2 + dx * 0.15;
                return `M${d.source.x},${d.source.y} Q${cx},${cy} ${d.target.x},${d.target.y}`;
            });
        } else {
            link
                .attr("x1", d => d.source.x)
                .attr("y1", d => d.source.y)
                .attr("x2", d => d.target.x)
                .attr("y2", d => d.target.y);
        }

        node
            .attr("cx", d => d.x)
            .attr("cy", d => d.y)
            .attr("transform", d => `translate(` + d.x + `,` + d.y + `)`);
    }

    function dragstarted(event, d) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        if (d.fx === undefined && d.fy === undefined) {
            d.fx = d.x;
            d.fy = d.y;
        }
    }
    function dragged(event, d) {
        d.fx = event.x;
        d.fy = event.y;
    }
    function dragended(event, d) {
        if (!event.active) simulation.alphaTarget(0);
        if (!d.fixed) {
            d.fx = null;
            d.fy = null;
        }
    }

    function drawAndUpdate() {
        fsNode
            .attr("transform", (d) => {
                if (d.findspot_coordinates) {
                    let layerPoint = map.latLngToLayerPoint(d.findspot_coordinates);
                    d.fx = layerPoint.x;
                    d.fy = layerPoint.y;
                    return `translate(${layerPoint.x},${layerPoint.y})`;
                }
                return `translate(0,0)`;
            });

        simulation.alpha(0.1).restart();
    }

    drawAndUpdate();
    map.on("moveend", drawAndUpdate);

    // --- FILTER MENU & ROUTE HIGHLIGHTING FOR FLIGHT DATA ---
    const existingPanel = document.getElementById("flight-filter-panel");
    if (existingPanel) existingPanel.remove();

    if (isFlights) {
        // 1. Global functions for route highlighting from the inspector
        window.highlightFlightRoute = (srcId, tgtId) => {
            const routesCheckbox = document.getElementById("toggle-routes");
            if (routesCheckbox && !routesCheckbox.checked) {
                routesCheckbox.checked = true;
            }

            link
                .style("display", d => {
                    const s = String(d.source.id);
                    const t = String(d.target.id);
                    const isMatch = (s === srcId && t === tgtId) || (s === tgtId && t === srcId);
                    return isMatch ? null : "none";
                })
                .attr("stroke", d => {
                    const s = String(d.source.id);
                    const t = String(d.target.id);
                    const isMatch = (s === srcId && t === tgtId) || (s === tgtId && t === srcId);
                    return isMatch ? "#ff5500" : "#3182bd";
                })
                .attr("stroke-width", d => {
                    const s = String(d.source.id);
                    const t = String(d.target.id);
                    const isMatch = (s === srcId && t === tgtId) || (s === tgtId && t === srcId);
                    return isMatch ? 3.5 : 0.4;
                })
                .attr("stroke-opacity", 0.95);

            // Highlight origin and destination airports
            fsNode.select("circle")
                .attr("stroke", d => (String(d.id) === tgtId || String(d.id) === srcId) ? "#ff5500" : "#222")
                .attr("stroke-width", d => (String(d.id) === tgtId || String(d.id) === srcId) ? 2.5 : 0.4);
        };

        window.resetFlightHighlight = () => {
            link
                .attr("stroke", "#3182bd")
                .attr("stroke-width", 0.4)
                .attr("stroke-opacity", 0.15);

            fsNode.select("circle")
                .attr("stroke", "#222")
                .attr("stroke-width", 0.4);

            if (typeof applyFilters === "function") {
                applyFilters();
            }
        };

        // 2. Collect all countries alphabetically for the dropdown
        const countries = Array.from(new Set(
            fsNodes
                .map(d => d.country)
                .filter(c => c && c !== "-" && c !== "nan")
        )).sort();

        const countryOptions = countries
            .map(c => `<option value="${c}">${c}</option>`)
            .join("");

        // 3. Build filter panel
        const panel = document.createElement("div");
        panel.id = "flight-filter-panel";
        panel.style.cssText = `
            position: absolute;
            top: 190px;
            left: 12px;
            z-index: 1001;
            background: rgba(255, 255, 255, 0.96);
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.25);
            font-family: sans-serif;
            font-size: 13px;
            color: #333;
            width: 230px;
            overflow: hidden;
        `;

        panel.innerHTML = `
            <div id="flight-filter-header" style="
                padding: 10px 12px;
                background: #2b8cbe;
                color: white;
                font-weight: bold;
                cursor: pointer;
                display: flex;
                justify-content: space-between;
                align-items: center;
                user-select: none;
            ">
                <span>Flight Network Filter</span>
                <span id="flight-filter-toggle">▼</span>
            </div>
            <div id="flight-filter-body" style="padding: 12px; display: block;">
                
                <!-- Search -->
                <div style="margin-bottom: 10px;">
                    <label for="airport-search" style="display: block; font-weight: 600; margin-bottom: 3px;">Search (Name / IATA):</label>
                    <input type="text" id="airport-search" placeholder="e.g. FRA, Frankfurt, JFK..." style="width: 100%; box-sizing: border-box; padding: 5px 7px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px;">
                </div>

                <!-- Country Filter -->
                <div style="margin-bottom: 10px;">
                    <label for="country-filter" style="display: block; font-weight: 600; margin-bottom: 3px;">Country:</label>
                    <select id="country-filter" style="width: 100%; box-sizing: border-box; padding: 5px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px; background: white;">
                        <option value="">All countries (${countries.length})</option>
                        ${countryOptions}
                    </select>
                </div>

                <!-- Hub Slider -->
                <div style="margin-bottom: 10px;">
                    <label for="degree-slider" style="display: flex; justify-content: space-between; font-weight: 600; margin-bottom: 3px;">
                        <span>Min. routes (Hubs):</span>
                        <span id="degree-val" style="color: #2b8cbe;">0</span>
                    </label>
                    <input type="range" id="degree-slider" min="0" max="150" value="0" step="5" style="width: 100%; cursor: pointer;">
                    <div style="display: flex; justify-content: space-between; font-size: 10px; color: #777;">
                        <span>All (0)</span>
                        <span>Major hubs (150+)</span>
                    </div>
                </div>

                <!-- Routes Checkbox & Reset -->
                <div style="border-top: 1px solid #eee; padding-top: 8px; display: flex; justify-content: space-between; align-items: center;">
                    <label style="display: flex; align-items: center; gap: 5px; cursor: pointer; font-size: 12px;">
                        <input type="checkbox" id="toggle-routes" checked style="cursor: pointer;">
                        <span>Show routes</span>
                    </label>
                    <button id="reset-all-filters" style="padding: 3px 7px; font-size: 11px; cursor: pointer; background: #eee; border: 1px solid #ccc; border-radius: 4px;">
                        Reset
                    </button>
                </div>

                <div id="filter-stats" style="margin-top: 8px; font-size: 11px; color: #666;">
                    Visible airports: ${fsNodes.length}
                </div>
            </div>
        `;

        map.getContainer().appendChild(panel);
        L.DomEvent.disableClickPropagation(panel);
        L.DomEvent.disableScrollPropagation(panel);

        // Expand / collapse
        const header = panel.querySelector("#flight-filter-header");
        const body = panel.querySelector("#flight-filter-body");
        const toggleIcon = panel.querySelector("#flight-filter-toggle");
        header.addEventListener("click", () => {
            const isHidden = body.style.display === "none";
            body.style.display = isHidden ? "block" : "none";
            toggleIcon.textContent = isHidden ? "▼" : "▶";
        });

        // Filter elements
        const searchInput = panel.querySelector("#airport-search");
        const countrySelect = panel.querySelector("#country-filter");
        const slider = panel.querySelector("#degree-slider");
        const degreeVal = panel.querySelector("#degree-val");
        const routesCheckbox = panel.querySelector("#toggle-routes");
        const resetBtn = panel.querySelector("#reset-all-filters");
        const statsText = panel.querySelector("#filter-stats");

        function applyFilters() {
            const query = searchInput.value.trim().toLowerCase();
            const selectedCountry = countrySelect.value;
            const minDegree = parseInt(slider.value, 10);
            const showRoutes = routesCheckbox.checked;
            degreeVal.textContent = minDegree;

            let visibleCount = 0;
            const visibleNodeIds = new Set();

            // 1. Filter nodes
            fsNode.style("display", d => {
                const deg = d.degree || d.numEdges || 0;
                const matchesDegree = deg >= minDegree;
                const matchesCountry = !selectedCountry || d.country === selectedCountry;
                const matchesSearch = !query || 
                    (d.label && d.label.toLowerCase().includes(query)) ||
                    (d.city && d.city.toLowerCase().includes(query)) ||
                    (d.iata && d.iata.toLowerCase().includes(query)) ||
                    (d.icao && d.icao.toLowerCase().includes(query));

                const isVisible = matchesDegree && matchesCountry && matchesSearch;
                if (isVisible) {
                    visibleCount++;
                    visibleNodeIds.add(String(d.id));
                }
                return isVisible ? null : "none";
            });

            // 2. Filter edges
            link.style("display", d => {
                if (!showRoutes) return "none";
                const srcId = String(d.source.id);
                const tgtId = String(d.target.id);
                const srcDeg = d.source.degree || d.source.numEdges || 0;
                const tgtDeg = d.target.degree || d.target.numEdges || 0;

                if (srcDeg < minDegree || tgtDeg < minDegree) return "none";

                if (query || selectedCountry) {
                    return (visibleNodeIds.has(srcId) || visibleNodeIds.has(tgtId)) ? null : "none";
                }

                return (visibleNodeIds.has(srcId) && visibleNodeIds.has(tgtId)) ? null : "none";
            });

            statsText.textContent = `Visible airports: ${visibleCount}`;
        }

        searchInput.addEventListener("input", applyFilters);
        countrySelect.addEventListener("change", applyFilters);
        slider.addEventListener("input", applyFilters);
        routesCheckbox.addEventListener("change", applyFilters);

        resetBtn.addEventListener("click", () => {
            searchInput.value = "";
            countrySelect.value = "";
            slider.value = 0;
            routesCheckbox.checked = true;
            window.resetFlightHighlight();
        });
    }

    return svg.node();
}

export { mapGraph }
