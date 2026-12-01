/**
 * @file Creates a network with a map layout.
 * @author Anna-Lena Buccoli (adapted from existing implementation)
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


// Function to create the similarity network on a map 
// Adapted from original "mapGraph" from "mapgraph.js"
// Source: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
// Modifications: remove cluster nodes, add filter for min edge weight, focus map view, changes in node and link visualization
// Modified by Anna-Lena Buccoli (2026)

/**
 * Function to create the similarity network on a map 
 * 
 * @param {Object} data - Network object
 * @param {d3.Selection} svg - D3 selection containing the SVG-Element
 * @param {L.Map} map - Leaflat map
 * @param {Array} snaMetricsNode - Metrics of all edges
 * @param {Array} snaMetricsEdge - Metrics of all nodes
 * @param {Array} communities - Data of communities
 * @param {number} filterEdgeWeight - Minimum edge weight
 * @returns {Element} - SVG-Element of the network
 * 
 * Adapted from original "mapGraph" from "mapgraph.js"
 * Source: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
 * Modifications: remove cluster nodes, add filter for min edge weight, focus map view, changes in node and link visualization
 * Modified by Anna-Lena Buccoli (2026)
 */
function similarity_mapGraph(
    data, svg, map, snaMetricsNode, snaMetricsEdge, communities, filterEdgeWeight
) {
    const turbo = t => d3.interpolateTurbo(0.1 + t*0.8);
    const colorCommunities = d3.scaleOrdinal(d3.quantize(turbo, communities.length+1));

    const links = data.edges.filter(d => d.weight >= filterEdgeWeight).map(d => ({...d}));
    const fsNodes = data.nodes.map(d => ({ ...d }));
    
    const missingCoordinates = fsNodes.some(n => !("lat" in n) || !("lon" in n));
    if (missingCoordinates){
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
        if (Object.keys(communities[0]).length > 0){
            for (let community of communities) {
                if (community.nodes.includes(node.id)) {
                    node.community = community.id;
                    break;
                }
            }
        }
    })

    map.fitBounds([[minLat, minLon],[maxLat, maxLon]], {padding: [120,120]});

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

    const opacityScale = d3.scaleQuantile().domain(fsNodes.map(d => d.weighted_degree)).range([0.2, 0.4, 0.6, 0.8, 1.0]);
    const strokeScale = d3.scaleSqrt().domain([0,1]).range([0.1,4]);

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

    fsNode.append("text")
        .attr("font-size", 12)
        .attr("x", 0)
        .attr("y", 16)
        .text(d => d.node_name);

    fsNode.on("click", (e) => {
        let id = e.currentTarget.id;
        openInspectorFs(id, fsNodes.find(d => d.id == id), snaMetricsNode, true);

        link.attr("class", "");
        let connectedLinks = link.filter(d => d.source.id == id || d.target.id == id)
           .attr("class", "sel");
        
        connectedLinks.each(function() {
        this.parentNode.appendChild(this);
    });
    })
    
    $("#close-inspector").on("click", () => {
        link.attr("class", "");
    })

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
            })

        simulation.alpha(0.1).restart();
    }

    drawAndUpdate();
    map.on("moveend", drawAndUpdate);

    return svg.node();
}


export { similarity_mapGraph }
