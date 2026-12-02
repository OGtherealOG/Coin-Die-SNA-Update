/**
- @file Creates a network with forced directed layout.
- @author Anna-Lena Buccoli (adapted from existing implementation)
 */


import { openInspectorFs, openEdgeInspector } from "./inspector.js";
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


/**
- Function to create the similarity network as forced directed graph
- 
- @param {Object} data - Network object
- @param {Array} snaMetricsNode - Metrics of all edges
- @param {Array} snaMetricsEdge - Metrics of all nodes
- @param {Array} communities - Data of communities
- @param {number} filterEdgeWeight - Minimum edge weight
- @returns {Element} - SVG-Element of the network
- 
- Adapted from original "fdGraph" from "fdGraph.js"
- Source: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
- Modifications: remove cluster nodes, add filter for min edge weight, changes in node and link visualization, adjustments to the network layout calculation 
- Modified by Anna-Lena Buccoli (2026)
 */
function similarity_fdGraph(
    data, snaMetricsNode, snaMetricsEdge, communities, filterEdgeWeight
) {

    const width = 1000;
    const height = 600;
    const turbo = t => d3.interpolateTurbo(0.1 + t*0.8);
    const colorCommunities = d3.scaleOrdinal(d3.quantize(turbo, communities.length+1));

    // Alle Kanten ab 0 laden, damit der Regler im Panel stufenlos von 0.00 bis 1.00 filtern kann
    const links = data.edges.map(d => ({...d}));
    const nodes = data.nodes.map(d => ({ ...d }));

    nodes.forEach(node => {
        for (let elem of snaMetricsNode) {
            if (elem.node === node.id) {
                node.numEdges = elem.weighted_degree;
                node.betweenness_centrality = elem.betweenness_centrality;
                node.weighted_degree = elem.weighted_degree;
                node.degree_centrality = elem.degree_centrality;
            }
        }
        if (communities.length > 0 && Object.keys(communities[0]).length > 0){
            for (let community of communities) {
                if (community.nodes.includes(node.id)) {
                    node.community = community.id;
                    break;
                }
            }
        }
    })

    links.forEach(edge => {
        for (let community of communities) {
            for (let elem of community.edges) {
                if ((elem[0] === edge.source && elem[1] === edge.target) || (elem[0] === edge.target && elem[1] === edge.source)) {
                    edge.community = community.id;
                    break;
                }
            }
        }
    })
    
    const opacityScale = d3.scaleQuantile().domain(nodes.map(d => d.weighted_degree)).range([0.2, 0.4, 0.6, 0.8, 1.0]);  
    const strokeScale = d3.scaleSqrt().domain([0,1]).range([0.1,4]);
    
    const density = nodes.length > 1 ? links.length / (nodes.length * (nodes.length - 1)) : 0;
    const collideRadius = d3.scaleSqrt().domain([0,100]).range([10,80]).clamp(true);
    const chargeStrength = d3.scaleLinear().domain([0,1]).range([-50,-250]).clamp(true);
    const linkDistance = d3.scaleLinear().domain([0,1]).range([5,200]).clamp(true);

    const simulation = d3.forceSimulation(nodes)
        .force("link", d3.forceLink(links).id(d => d.id).distance(d => linkDistance(density)))
        .force("charge", d3.forceManyBody().strength(chargeStrength(density)))
        .force("collide", d3.forceCollide().radius(collideRadius(nodes.length)))
        .force("center", d3.forceCenter(width / 2, height / 2))
        .on("tick", ticked)
        .alphaMin(0.001);

    const svg = d3.create("svg")
        .attr("id","network")
        .attr("width", "100%")
        .attr("height", "100%")
        .attr("viewBox", [0, 0, width, height])
        .attr("cursor", "grab");

    const g = svg.append("g");

    const link = g.append("g")
        .attr("stroke-opacity", 0.7)
        .selectAll()
        .data(links)
        .join("line")
        .attr("stroke", d => d.community == null ? "gray" : colorCommunities(d.community))
        .attr("stroke-width", d => strokeScale(d.weight))
        .attr("class","link")
        .on("click", function(event, d) {
            console.log("Kante erfolgreich geklickt!", d);
            
            let sourceId = typeof d.source === "object" ? d.source.id : d.source;
            let targetId = typeof d.target === "object" ? d.target.id : d.target;
            
            openEdgeInspector(sourceId, targetId, d);

            d3.selectAll(".link").attr("class", "link");
            d3.select(this).attr("class", "link sel");
        });

    const node = g.append("g")
        .selectAll("g")
        .data(nodes)
        .join("g")
        .attr("id", d => d.id)
        .attr("class", "node");

    node.append("circle")
        .attr("stroke", "#fff")
        .attr("stroke-width", 1.5)
        .attr("r", (d) => 5 + Math.sqrt(d.betweenness_centrality * 100))
        .attr("fill", d => d.community == null ? "gray" : colorCommunities(d.community))
        .attr("fill-opacity", d => opacityScale(d.weighted_degree));

    // Hover-Tooltip für Ortsnamen
    node.append("title")
        .text(d => d.node_name);

    const nodeLabels = node.append("text")
        .attr("font-size", 8)
        .attr("font-weight", 500)
        .attr("fill", "var(--primary-text-color)")
        .attr("text-anchor", "middle")
        .attr("x", 0)
        .attr("y", 12)
        .text(d => d.node_name);

    node.call(d3.drag()
        .on("start", dragstarted)
        .on("drag", dragged)
        .on("end", dragended));

    node.on("click", (e) => {
        let id = e.currentTarget.id;
        let clicked_node = nodes.find(d => d.id == id);
        if ("lat" in clicked_node && "lon" in clicked_node){
            openInspectorFs(id, clicked_node, snaMetricsNode, true);
        } else {
            openInspectorFs(id, clicked_node, snaMetricsNode, false);
        }
        
        link.attr("class", "link");
        let connectedLinks = link.filter(d => d.source.id == id || d.target.id == id)
            .attr("class", "link sel");
    })
    
    $("#close-inspector").on("click", () => {
        link.attr("class", "link");
    })

    function ticked() {
        link
            .attr("x1", d => d.source.x)
            .attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x)
            .attr("y2", d => d.target.y);

        node
            .attr("cx", d => d.x)
            .attr("cy", d => d.y)
            .attr("transform", d => `translate( ` + d.x + `,` + d.y + `)`);
    }

    function dragstarted(event) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        event.subject.fx = event.subject.x;
        event.subject.fy = event.subject.y;
    }
    function dragged(event) {
        event.subject.fx = event.x;
        event.subject.fy = event.y;
    }
    function dragended(event) {
        if (!event.active) simulation.alphaTarget(0);
        event.subject.fx = null;
        event.subject.fy = null;
    }

    svg.call(d3.zoom()
        .scaleExtent([0.1, 5])
        .on("zoom", zoomed));

    function zoomed({ transform }) {
        g.attr("transform", transform)
    }

    // --- FILTER-MENÜ FÜR FORCE GRAPH (SIMILARITY NETWORK) ---
    const graphContainer = document.getElementById("graph-container");
    if (graphContainer) {
        const existingFdPanel = document.getElementById("fd-sim-filter-panel");
        if (existingFdPanel) existingFdPanel.remove();

        const communityIds = Array.from(new Set(
            nodes
                .map(d => d.community)
                .filter(c => c !== undefined && c !== null)
        )).sort((a, b) => a - b);

        const communityOptions = communityIds
            .map(c => `<option value="${c}">Community ${c}</option>`)
            .join("");

        const initialWeight = Number(filterEdgeWeight) || 0;

        const panel = document.createElement("div");
        panel.id = "fd-sim-filter-panel";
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
            width: 240px;
            overflow: hidden;
        `;

        panel.innerHTML = `
            <div id="fd-sim-filter-header" style="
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
                <span>Netzwerk-Filter</span>
                <span id="fd-sim-filter-toggle">▶</span>
            </div>
            <div id="fd-sim-filter-body" style="padding: 12px; display: none;">
                
                <!-- Fundort-Suche -->
                <div style="margin-bottom: 10px;">
                    <label for="fd-sim-node-search" style="display: block; font-weight: 600; margin-bottom: 3px;">Fundort suchen:</label>
                    <input type="text" id="fd-sim-node-search" placeholder="z.B. Nörvenich, Jülich..." style="width: 100%; box-sizing: border-box; padding: 5px 7px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px;">
                </div>

                <!-- Community-Filter -->
                <div style="margin-bottom: 10px;">
                    <label for="fd-sim-community-filter" style="display: block; font-weight: 600; margin-bottom: 3px;">Community:</label>
                    <select id="fd-sim-community-filter" style="width: 100%; box-sizing: border-box; padding: 5px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px; background: white;">
                        <option value="">Alle Communities (${communityIds.length})</option>
                        ${communityOptions}
                    </select>
                </div>

                <!-- Min. Edge Weight Slider -->
                <div style="margin-bottom: 10px;">
                    <label for="fd-sim-weight-slider" style="display: flex; justify-content: space-between; font-weight: 600; margin-bottom: 3px;">
                        <span>Min. edge weight:</span>
                        <span id="fd-sim-weight-val" style="color: #2b8cbe;">${initialWeight.toFixed(2)}</span>
                    </label>
                    <input type="range" id="fd-sim-weight-slider" min="0" max="1" value="${initialWeight}" step="0.01" style="width: 100%; cursor: pointer;">
                    <div style="display: flex; justify-content: space-between; font-size: 10px; color: #777;">
                        <span>0.0 (Alle)</span>
                        <span>1.0 (Identisch)</span>
                    </div>
                </div>

                <!-- Optionen & Reset -->
                <div style="border-top: 1px solid #eee; padding-top: 8px; display: flex; flex-direction: column; gap: 6px;">
                    <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                        <input type="checkbox" id="fd-sim-toggle-links" checked style="cursor: pointer;">
                        <span>Kanten anzeigen</span>
                    </label>
                    <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                        <input type="checkbox" id="fd-sim-hide-isolated" style="cursor: pointer;">
                        <span>Isolierte Orte ausblenden</span>
                    </label>
                    <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                        <input type="checkbox" id="fd-sim-toggle-labels" checked style="cursor: pointer;">
                        <span>Ortsnamen anzeigen</span>
                    </label>
                </div>

                <div style="margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
                    <div id="fd-sim-filter-stats" style="font-size: 11px; color: #666;">
                        Orte: ${nodes.length} | Kanten: ${links.length}
                    </div>
                    <button id="fd-sim-reset-filters" style="padding: 3px 8px; font-size: 11px; cursor: pointer; background: #eee; border: 1px solid #ccc; border-radius: 4px;">
                        Reset
                    </button>
                </div>
            </div>
        `;

        graphContainer.appendChild(panel);

        const header = panel.querySelector("#fd-sim-filter-header");
        const body = panel.querySelector("#fd-sim-filter-body");
        const toggleIcon = panel.querySelector("#fd-sim-filter-toggle");
        header.addEventListener("click", () => {
            const isHidden = body.style.display === "none";
            body.style.display = isHidden ? "block" : "none";
            toggleIcon.textContent = isHidden ? "▼" : "▶";
        });

        const searchInput = panel.querySelector("#fd-sim-node-search");
        const communitySelect = panel.querySelector("#fd-sim-community-filter");
        const weightSlider = panel.querySelector("#fd-sim-weight-slider");
        const weightVal = panel.querySelector("#fd-sim-weight-val");
        const linksCheckbox = panel.querySelector("#fd-sim-toggle-links");
        const isolatedCheckbox = panel.querySelector("#fd-sim-hide-isolated");
        const labelsCheckbox = panel.querySelector("#fd-sim-toggle-labels");
        const resetBtn = panel.querySelector("#fd-sim-reset-filters");
        const statsText = panel.querySelector("#fd-sim-filter-stats");

        function applyFdSimFilters() {
            const query = searchInput.value.trim().toLowerCase();
            const selectedComm = communitySelect.value;
            const minWeight = parseFloat(weightSlider.value);
            const showLinks = linksCheckbox.checked;
            const hideIsolated = isolatedCheckbox.checked;
            const showLabels = labelsCheckbox.checked;

            weightVal.textContent = minWeight.toFixed(2);
            nodeLabels.style("display", showLabels ? null : "none");

            const matchingNodeIds = new Set();
            nodes.forEach(d => {
                const matchesComm = selectedComm === "" || String(d.community) === selectedComm;
                const matchesSearch = !query || (d.node_name && d.node_name.toLowerCase().includes(query));
                if (matchesComm && matchesSearch) {
                    matchingNodeIds.add(String(d.id));
                }
            });

            let visibleLinksCount = 0;
            const connectedNodeIds = new Set();

            link.style("display", d => {
                if (!showLinks) return "none";
                if ((d.weight || 0) < minWeight) return "none";

                const srcId = String(d.source.id);
                const tgtId = String(d.target.id);

                let isEdgeVisible = query
                    ? (matchingNodeIds.has(srcId) || matchingNodeIds.has(tgtId))
                    : (matchingNodeIds.has(srcId) && matchingNodeIds.has(tgtId));

                if (isEdgeVisible) {
                    visibleLinksCount++;
                    connectedNodeIds.add(srcId);
                    connectedNodeIds.add(tgtId);
                    return null;
                }
                return "none";
            });

            let visibleNodesCount = 0;
            node.style("display", d => {
                const idStr = String(d.id);
                let isNodeVisible = query
                    ? (matchingNodeIds.has(idStr) || connectedNodeIds.has(idStr))
                    : matchingNodeIds.has(idStr);

                if (isNodeVisible && hideIsolated && !connectedNodeIds.has(idStr)) {
                    isNodeVisible = false;
                }

                if (isNodeVisible) {
                    visibleNodesCount++;
                    return null;
                }
                return "none";
            });

            statsText.textContent = `Orte: ${visibleNodesCount} | Kanten: ${visibleLinksCount}`;
        }

        searchInput.addEventListener("input", applyFdSimFilters);
        communitySelect.addEventListener("change", applyFdSimFilters);
        weightSlider.addEventListener("input", applyFdSimFilters);
        linksCheckbox.addEventListener("change", applyFdSimFilters);
        isolatedCheckbox.addEventListener("change", applyFdSimFilters);
        labelsCheckbox.addEventListener("change", applyFdSimFilters);

        resetBtn.addEventListener("click", () => {
            searchInput.value = "";
            communitySelect.value = "";
            weightSlider.value = 0;
            linksCheckbox.checked = true;
            isolatedCheckbox.checked = false;
            labelsCheckbox.checked = true;
            applyFdSimFilters();
        });

        applyFdSimFilters();
    }

    return svg.node();
}


export { similarity_fdGraph }
