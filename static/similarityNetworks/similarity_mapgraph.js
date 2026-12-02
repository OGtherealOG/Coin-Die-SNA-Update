/**
- @file Creates a network with a map layout.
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

function similarity_mapGraph(
    data, svg, map, snaMetricsNode, snaMetricsEdge, communities, filterEdgeWeight
) {
    const turbo = t => d3.interpolateTurbo(0.1 + t * 0.8);
    const colorCommunities = d3.scaleOrdinal(d3.quantize(turbo, communities.length + 1));

    // Alle Kanten vorhalten, damit der Slider im Panel stufenlos von 0.00 bis 1.00 filtern kann
    const links = data.edges.map(d => ({ ...d }));
    const fsNodes = data.nodes.map(d => ({ ...d }));

    const missingCoordinates = fsNodes.some(n => !("lat" in n) || !("lon" in n));
    if (missingCoordinates) {
        $("#visualization-info").show();
        $("#visualization-info").html("<label style='padding:4px'>Nodes have no coordinates. Use 'Force Graph' view.</label>");
        console.log("Network has no coordinates. Use 'Force Graph' view");
        return;
    }
    $("#visualization-info").hide();

    let minLat = Infinity;
    let minLon = Infinity;
    let maxLat = -Infinity;
    let maxLon = -Infinity;

    fsNodes.forEach(node => {
        minLat = Math.min(node.lat, minLat);
        minLon = Math.min(node.lon, minLon);
        maxLat = Math.max(node.lat, maxLat);
        maxLon = Math.max(node.lon, maxLon);

        const layerPoint = map.latLngToLayerPoint(new Array(node.lat, node.lon));
        node.fx = layerPoint.x;
        node.fy = layerPoint.y;

        for (let elem of snaMetricsNode) {
            if (elem.node === node.id) {
                node.betweenness_centrality = elem.betweenness_centrality;
                node.weighted_degree = elem.weighted_degree;
                node.degree_centrality = elem.degree_centrality;
            }
        }
        if (communities.length > 0 && Object.keys(communities[0]).length > 0) {
            for (let community of communities) {
                if (community.nodes.includes(node.id)) {
                    node.community = community.id;
                    break;
                }
            }
        }
    });

    map.fitBounds([[minLat, minLon], [maxLat, maxLon]], { padding: [120, 120] });

    links.forEach(edge => {
        for (let community of communities) {
            for (let elem of community.edges) {
                if ((elem[0] === edge.source && elem[1] === edge.target) || (elem[0] === edge.target && elem[1] === edge.source)) {
                    edge.community = community.id;
                    break;
                }
            }
        }
    });

    const opacityScale = d3.scaleQuantile().domain(fsNodes.map(d => d.weighted_degree)).range([0.2, 0.4, 0.6, 0.8, 1.0]);
    const strokeScale = d3.scaleSqrt().domain([0, 1]).range([0.1, 4]);

    const simulation = d3.forceSimulation([...fsNodes])
        .force("link", d3.forceLink(links).id(d => d.id).distance(30))
        .force("charge", d3.forceManyBody().strength(-50))
        .force("collide", d3.forceCollide((d) => 10 + Math.sqrt(d.numEdges)))
        .on("tick", ticked)
        .alphaMin(0.01);

    const g = svg.select("g");

    const link = g.append("g")
        .attr("stroke-opacity", 0.7)
        .selectAll()
        .data(links)
        .join("line")
        .attr("stroke", d => d.community == null ? "gray" : colorCommunities(d.community))
        .attr("stroke-width", d => strokeScale(d.weight))
        .attr("class", "link")
        .style("cursor", "pointer")
        .style("pointer-events", "stroke")
        .on("click", (event, d) => {
            event.stopPropagation();

            let sourceId = typeof d.source === "object" ? d.source.id : d.source;
            let targetId = typeof d.target === "object" ? d.target.id : d.target;

            openEdgeInspector(sourceId, targetId, d);

            d3.selectAll(".link").attr("class", "link");
            d3.select(event.currentTarget).attr("class", "link sel");
        });

    const fsNode = g.append("g")
        .selectAll("g")
        .data(fsNodes)
        .join("g")
        .attr("id", d => d.id)
        .attr("class", "node");

    fsNode.append("circle")
        .attr("stroke", "#fff")
        .attr("stroke-width", 1.5)
        .attr("r", d => 5 + Math.sqrt(d.betweenness_centrality * 100))
        .attr("fill", d => d.community == null ? "gray" : colorCommunities(d.community))
        .attr("fill-opacity", d => opacityScale(d.weighted_degree));

    // Hover-Tooltip für Ortsnamen
    fsNode.append("title")
        .text(d => d.node_name);

    const nodeLabels = fsNode.append("text")
        .attr("font-size", 12)
        .attr("x", 0)
        .attr("y", 16)
        .text(d => d.node_name)
        .style("display", "none");

    fsNode.on("click", (e) => {
        let id = e.currentTarget.id;
        openInspectorFs(id, fsNodes.find(d => d.id == id), snaMetricsNode, true);

        link.attr("class", "link");
        let connectedLinks = link.filter(d => d.source.id == id || d.target.id == id)
            .attr("class", "link sel");

        connectedLinks.each(function () {
            this.parentNode.appendChild(this);
        });
    });

    $("#close-inspector").on("click", () => {
        link.attr("class", "link");
    });

    function ticked() {
        link
            .attr("x1", d => d.source.x)
            .attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x)
            .attr("y2", d => d.target.y);

        fsNode
            .attr("cx", d => d.x)
            .attr("cy", d => d.y)
            .attr("transform", d => `translate( ` + d.x + `,` + d.y + `)`);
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
                let layerPoint = map.latLngToLayerPoint(new Array(d.lat, d.lon));
                d.fx = layerPoint.x;
                d.fy = layerPoint.y;
                return `translate(${layerPoint.x},${layerPoint.y})`;
            });

        simulation.alpha(0.1).restart();
    }

    drawAndUpdate();
    map.on("moveend", drawAndUpdate);

    // --- FILTER-MENÜ FÜR MAP VIEW (SIMILARITY NETWORK) ---
    const mapContainer = map.getContainer();
    const existingSimPanel = document.getElementById("sim-filter-panel");
    if (existingSimPanel) existingSimPanel.remove();

    const communityIds = Array.from(new Set(
        fsNodes
            .map(d => d.community)
            .filter(c => c !== undefined && c !== null)
    )).sort((a, b) => a - b);

    const communityOptions = communityIds
        .map(c => `<option value="${c}">Community ${c}</option>`)
        .join("");

    const initialWeight = Number(filterEdgeWeight) || 0;

    const panel = document.createElement("div");
    panel.id = "sim-filter-panel";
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
        <div id="sim-filter-header" style="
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
            <span id="sim-filter-toggle">▶</span>
        </div>
        <div id="sim-filter-body" style="padding: 12px; display: none;">
            
            <!-- Fundort-Suche -->
            <div style="margin-bottom: 10px;">
                <label for="sim-node-search" style="display: block; font-weight: 600; margin-bottom: 3px;">Fundort suchen:</label>
                <input type="text" id="sim-node-search" placeholder="z.B. Nörvenich, Jülich..." style="width: 100%; box-sizing: border-box; padding: 5px 7px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px;">
            </div>

            <!-- Community-Filter -->
            <div style="margin-bottom: 10px;">
                <label for="sim-community-filter" style="display: block; font-weight: 600; margin-bottom: 3px;">Community:</label>
                <select id="sim-community-filter" style="width: 100%; box-sizing: border-box; padding: 5px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px; background: white;">
                    <option value="">Alle Communities (${communityIds.length})</option>
                    ${communityOptions}
                </select>
            </div>

            <!-- Min. Edge Weight Slider -->
            <div style="margin-bottom: 10px;">
                <label for="sim-weight-slider" style="display: flex; justify-content: space-between; font-weight: 600; margin-bottom: 3px;">
                    <span>Min. edge weight:</span>
                    <span id="sim-weight-val" style="color: #2b8cbe;">${initialWeight.toFixed(2)}</span>
                </label>
                <input type="range" id="sim-weight-slider" min="0" max="1" value="${initialWeight}" step="0.01" style="width: 100%; cursor: pointer;">
                <div style="display: flex; justify-content: space-between; font-size: 10px; color: #777;">
                    <span>0.0 (Alle)</span>
                    <span>1.0 (Identisch)</span>
                </div>
            </div>

            <!-- Optionen & Reset -->
            <div style="border-top: 1px solid #eee; padding-top: 8px; display: flex; flex-direction: column; gap: 6px;">
                <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                    <input type="checkbox" id="sim-toggle-links" checked style="cursor: pointer;">
                    <span>Kanten anzeigen</span>
                </label>
                <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                    <input type="checkbox" id="sim-hide-isolated" style="cursor: pointer;">
                    <span>Isolierte Orte ausblenden</span>
                </label>
                <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                    <input type="checkbox" id="sim-toggle-labels" style="cursor: pointer;">
                    <span>Ortsnamen anzeigen</span>
                </label>
            </div>

            <div style="margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
                <div id="sim-filter-stats" style="font-size: 11px; color: #666;">
                    Orte: ${fsNodes.length} | Kanten: ${links.length}
                </div>
                <button id="sim-reset-filters" style="padding: 3px 8px; font-size: 11px; cursor: pointer; background: #eee; border: 1px solid #ccc; border-radius: 4px;">
                    Reset
                </button>
            </div>
        </div>
    `;

    L.DomEvent.disableClickPropagation(panel);
    L.DomEvent.disableScrollPropagation(panel);
    mapContainer.appendChild(panel);

    const header = panel.querySelector("#sim-filter-header");
    const body = panel.querySelector("#sim-filter-body");
    const toggleIcon = panel.querySelector("#sim-filter-toggle");
    header.addEventListener("click", () => {
        const isHidden = body.style.display === "none";
        body.style.display = isHidden ? "block" : "none";
        toggleIcon.textContent = isHidden ? "▼" : "▶";
    });

    const searchInput = panel.querySelector("#sim-node-search");
    const communitySelect = panel.querySelector("#sim-community-filter");
    const weightSlider = panel.querySelector("#sim-weight-slider");
    const weightVal = panel.querySelector("#sim-weight-val");
    const linksCheckbox = panel.querySelector("#sim-toggle-links");
    const isolatedCheckbox = panel.querySelector("#sim-hide-isolated");
    const labelsCheckbox = panel.querySelector("#sim-toggle-labels");
    const resetBtn = panel.querySelector("#sim-reset-filters");
    const statsText = panel.querySelector("#sim-filter-stats");

    function applySimFilters() {
        const query = searchInput.value.trim().toLowerCase();
        const selectedComm = communitySelect.value;
        const minWeight = parseFloat(weightSlider.value);
        const showLinks = linksCheckbox.checked;
        const hideIsolated = isolatedCheckbox.checked;
        const showLabels = labelsCheckbox.checked;

        weightVal.textContent = minWeight.toFixed(2);
        nodeLabels.style("display", showLabels ? null : "none");

        const matchingNodeIds = new Set();
        fsNodes.forEach(d => {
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
        fsNode.style("display", d => {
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

    searchInput.addEventListener("input", applySimFilters);
    communitySelect.addEventListener("change", applySimFilters);
    weightSlider.addEventListener("input", applySimFilters);
    linksCheckbox.addEventListener("change", applySimFilters);
    isolatedCheckbox.addEventListener("change", applySimFilters);
    labelsCheckbox.addEventListener("change", applySimFilters);

    resetBtn.addEventListener("click", () => {
        searchInput.value = "";
        communitySelect.value = "";
        weightSlider.value = 0;
        linksCheckbox.checked = true;
        isolatedCheckbox.checked = false;
        labelsCheckbox.checked = false;
        applySimFilters();
    });

    applySimFilters();

    return svg.node();
}

export { similarity_mapGraph };


export { similarity_mapGraph }
