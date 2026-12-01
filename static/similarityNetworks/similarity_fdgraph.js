/**
 * @file Creates a network with forced directed layout.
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


/**
 * Function to create the similarity network as forced directed graph
 * 
 * @param {Object} data - Network object
 * @param {Array} snaMetricsNode - Metrics of all edges
 * @param {Array} snaMetricsEdge - Metrics of all nodes
 * @param {Array} communities - Data of communities
 * @param {number} filterEdgeWeight - Minimum edge weight
 * @returns {Element} - SVG-Element of the network
 * 
 * Adapted from original "fdGraph" from "fdGraph.js"
 * Source: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
 * Modifications: remove cluster nodes, add filter for min edge weight, changes in node and link visualization, adjustments to the network layout calculation 
 * Modified by Anna-Lena Buccoli (2026)
 */
function similarity_fdGraph(
    data, snaMetricsNode, snaMetricsEdge, communities, filterEdgeWeight
) {

    const width = 1000;
    const height = 600;
    const turbo = t => d3.interpolateTurbo(0.1 + t*0.8);
    const colorCommunities = d3.scaleOrdinal(d3.quantize(turbo, communities.length+1));
    const links = data.edges.filter(d => d.weight >= filterEdgeWeight).map(d => ({...d}));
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
        if (Object.keys(communities[0]).length > 0){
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
    
    const density = links.length / (nodes.length * (nodes.length - 1));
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


    node.append("text")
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
        
        link.attr("class", "");
        let connectedLinks = link.filter(d => d.source.id == id || d.target.id == id)
            .attr("class", "sel");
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

    return svg.node();
}


export { similarity_fdGraph }
