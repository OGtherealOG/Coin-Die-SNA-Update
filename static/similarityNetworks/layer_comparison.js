/**
 * @file Visualizes the results of the multilayer comparison analysis
 * @author Anna-Lena Buccoli
 */

import { getRequest } from "../utils.js";
import { downloadChart } from "../download.js";

/**
 * Open the layer comparison container and load analysis results
 */
function openLayerComparison() {
    $("#layer-comparison-container").show();
    loadMultilayerAnalysis();
}


/**
 * Create the sections of the multilayer analysis and load results
 * 
 * @returns {void}
 */
async function loadMultilayerAnalysis() {
    let avrv = $("#avrvfilter-multilayer").val();
    let runId = $("#runId-multilayer").val();
    let graphtype = "_sim";
    $("#analysis-config").html("");
    $("#multilayer-analysis-results").html("");

    // Load the similarity analysis results for the selected configuration
    let showSimilarities = true;
    const analysisData = await getRequest("multilayeranalysisresults", { filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId })
    if (JSON.stringify(analysisData) == "{}"){
        console.log("Analysis results not found. The multilayer similarity analysis might not have been run for this filter.");
        showSimilarities = false;
    }

    // Load global statistics and node development of the selected network configuration
    let layers = [];
    let configRun = await getRequest("configfile", { filterGraphType: graphtype, filterRunId: runId });
    if ("network_settings" in configRun){
        if ("layers" in configRun.network_settings){
            layers = configRun.network_settings["layers"].map(item => item["layer_name"]);
        }
    }
    if (layers.length == 0){
        $("#analysis-config").html('<p>For this network configuration are no layers defined. Please select a different configuration.</p>');
        return;
    }

    // Show the configuration of the selected results
    let data = [];
    if (showSimilarities){

        let configData = analysisData.filter(item => "config" in item)[0];
        data = analysisData.filter(item => !("config" in item));

        if ("config" in configData){
            let htmlSection = ""
            htmlSection += `<p>The results of "Statistics similarity" and "Layer similarity" are calculated with <b>${configData.config["similarity_measure"]}</b> similarity measure `;
            if (configData.config["normalization"]){
                htmlSection += `and <b>relative frequencies</b>. `;
            } else {
                htmlSection += `and <b>absolute frequencies</b>. `;
            }
            htmlSection += `Significance was calculated with <b>${configData.config["n_perm"]}</b> permutations. `
            htmlSection += `</p>`;
            $("#analysis-config").html(htmlSection);
        }
    }

    // Create the sections for global statistics and node development
    let listElements = `<div class="list-item" style="width:100%; padding:20px">
                        <div id="comparison-global-toggle">
                            <h2>Global statistics overview</h2>
                            <label>The table shows a comparison of the network statistics for all layers</label>
                        </div>
                        <div id="layer-comparison-global" style="display:none;"></div>
                    </div>
                    <div class="list-item" style="width:100%; padding:20px">
                        <div id="comparison-nodes-toggle">
                            <h2>Node metric development</h2>
                            <label>These graphs show the development of the node metrics in the layers</label>
                        </div>
                        <div id="node-development-charts" style="display:none; flex-direction:row;">
                            <div id="layer-comparison-nodes-1" style="display:none; margin: 20px 60px 20px 0; flex-direction: column;"></div>
                            <div id="layer-comparison-nodes-2" style="display:none; margin: 20px 60px 20px 0; flex-direction: column;"></div>
                        </div>
                    </div>`;

    // If similarity results are available, create the sections for them
    if (showSimilarities){
        listElements += `<div class="list-item" style="width:100%; padding:20px">
                            <div id="comparison-stats-toggle">
                                <h2>Statistics similarity (Unknown Node Correspondence)</h2>
                                <label>These calculations are based on the complete layers networks</label>
                            </div>
                            <div id="layer-comparison-stats" style="display:none;"></div>
                        </div>
                        <div class="list-item" style="width:100%; padding:20px">
                            <div id="comparison-subnets-toggle">
                                <h2>Layer similarity (Known Node Correspondence)</h2>
                                <label>These calculations are based on subnetworks with common nodes</label>
                            </div>
                            <div id="layer-comparison-subnets" style="display:none;"></div>
                        </div>`;
    }

    $("#multilayer-analysis-results").html(listElements);

    $("#comparison-global-toggle").on("click", () => {
        $("#layer-comparison-global").toggle();
    })

    $("#comparison-stats-toggle").on("click", () => {
        $("#layer-comparison-stats").toggle();
    })

    $("#comparison-subnets-toggle").on("click", () => {
        $("#layer-comparison-subnets").toggle();
    })

    $("#comparison-nodes-toggle").on("click", () => {
        $("#node-development-charts").toggle();
        $("#layer-comparison-nodes-1").toggle();
        $("#layer-comparison-nodes-2").toggle();
    })
    
    globalStatsContainer("#layer-comparison-global", graphtype, runId, layers, avrv);
    nodeDevelopmentContainer("#layer-comparison-nodes-1", graphtype, runId, layers, avrv);
    nodeDevelopmentContainer("#layer-comparison-nodes-2", graphtype, runId, layers, avrv);


    // Define and load similarity analysis as heatmaps
    if (showSimilarities){
        let heatmaps_global = [
            {title:"Edge overlap", description:"Jaccard similarity of edges between layers. The values range from 0 to 1 (light to dark). A low value means that only a few edges from one layer are present in the other layer. A higher value means that many edges from one layer are present in the other layer.", valueKey:"edge_overlap", valueDomain: [0,1]},
            {title:"Common nodes", description:"Total number of common nodes. The values range from 0 to the maximum number of common nodes (light to dark). A value of 0 means there are no common nodes in these layers. Otherwise, the number and list of common nodes is shown.", valueKey:"num_common_nodes", valueDomain: [0, d3.max(data, d => d.num_common_nodes)]},
            {title:"Clustering coefficient", description:"Absolute difference of average clustering coefficients. The values range from 0 to 1 (light to dark). This metric measures the average of the local connecticity of the nodes. A low value indicates that the networks of the layers have similar local structures. A high value indicates that the networks of the layers have different local structures.", valueKey:"clustering_coefficient", valueDomain: [0,1]},
            {title:"Eigenvector centrality", description:"Absolute difference of average eigenvector centralities. The values range from 0 to 1 (light to dark). This metric measures the extent to which a network is dominated by central nodes. A low value means that the networks of the layers have a similarly centralized node structure. A high value indicates that the networks of the layers have a different centrality structure.", valueKey:"avg_eigenvector_centrality", valueDomain: [0, 1]},
        ]

        let heatmaps_subnets = [
            {title:"Edge weight similarity", description:"Similarity of layers based on absolute edge weights difference of the adjacency matrices. The values range from 0 to 1 (light to dark). The metric measures the average edge similarity. It is a measure of absolute structural similarity, not relatvie patterns. A low values means that the networks have larger edge-weight differences. A high value indicates that the networks are similar and have smaller edge-weight differences.", valueKey:"layer_similarity_weights", valueDomain: [0,1]},
            {title:"Cosine similarity", description:"Similarity of layers based on cosine similarity of the adjacency matrices. The values range from 0 to 1 (light to dark). The metric measures how similar the edge weight patterns are in both networks. It is a measure of relative structure, not of absolute differences. A low similarity indicates that the networks of the layers have only a weak structural similarity. A high value indicates that the networks of the layers have a highly similar structure.", valueKey:"layer_similarity_cosine", valueDomain: [0,1]},
            {title:"Layer correlation", description:"Correlation of layers with pearson correlation coefficient (Significance with permutation test in brackets). The correlation values range from -1 to 1 (dark blue to light to dark red). The correlation measures how similar the edge patterns are. High values mean similar patterns. Values close to 0 indiacte a low similarity. Negative values indicate opposite patterns. The significance values range from 0 to 1. This value indicates the probability of obtaining a correlation at least as strong as the observed one when the networks are actually independent. A low value (typically < 0.05) indicates that the observed similarity or dissimilarity is statistically significant.", valueKey:"layer_similarity_pearson_corr", valueDomain: [-1,1]},
            {title:"Cross-layer degree correlation", description:"Correlation of node degrees between layers with pearson correlation coefficient (Significance with permutation test in brackets). The correlation values range from -1 to 1 (dark blue to light to dark red). This correlation measures whether nodes that are highly connected in one layer are also highly connected in the other, or whether they are weakly connected in both. High values indicate similar node-degree patterns. Values close to 0 indicate low similarity. Negative values indicate that nodes that are strongly connected in one layer are weak in the other. The significance values range from 0 to 1. This value indicates the probability of obtaining a correlation at least as strong as the observed one when the networks are actually independent. A low value (typically < 0.05) indicates that the observed similarity or dissimilarity is statistically significant.", valueKey:"crosslayer_degree_correlation", valueDomain: [-1,1]},
        ]

        for (let hm of heatmaps_global){
            if (hm.valueKey in data[0]){
                createHeatmap("#layer-comparison-stats", layers, hm.title, hm.description, data, hm.valueKey, hm.valueDomain);
            }
        }

        for (let hm of heatmaps_subnets){
            if (hm.valueKey in data[0]){
                createHeatmap("#layer-comparison-subnets", layers, hm.title, hm.description, data, hm.valueKey, hm.valueDomain);
            }
        }
    }
}


/**
 * Create a heatmap with the given data
 * 
 * @param {string} containerSelector - ID of the container element
 * @param {string[]} layers - Name of all layers
 * @param {string} title - Title of the chart
 * @param {string} description - Description for the chart
 * @param {Array} data - Data to display in the chart
 * @param {string} valueKey - Key of the data
 * @param {number[]} valueDomain - Minimum and maximum value range
 */
function createHeatmap(containerSelector, layers, title, description, data, valueKey, valueDomain){

    let margin = { top: 0, right: 30, bottom: 100, left: 120 };
    let width = 540 - margin.left - margin.right;
    let height = 490 - margin.top - margin.bottom;

    let container = d3.select(containerSelector)
        .append("div")
        .style("margin","20px 60px 20px 0")
        .style("width","550px")
        .style("white-space","normal");

    let header = container.append("div")
        .style("display", "flex")
        .style("justify-content", "space-between")
        .style("align-items", "center");

    header.append("h3").text(title);

    header.append("button")
        .attr("class", "primary")
        .attr("id", `download-${valueKey}`)
        .text("Download")
        .on("click", function(e) { 
            downloadChart(`chart-${valueKey}`, valueKey, title);
        });

    container.append("p").text(description);
    
    let svg = container
        .append("svg")
        .attr("id", `chart-${valueKey}`)
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
        .append("g")
        .attr("transform","translate(" + margin.left + "," + margin.top + ")");

    
    let tooltip = container
        .append("div")
        .style("position","absolute")
        .style("pointer-events","none")
        .style("opacity", 0)
        .style("background", "white")
        .style("border", "solid")
        .style("border-radius", "5px")
        .style("padding", "2px");

    let x = d3.scaleBand()
        .range([ 0, width ])
        .domain(layers)
        .padding(0.01);

    let xAxis = svg.append("g")
        .attr("transform", "translate(0," + height + ")")
        .call(d3.axisBottom(x))
    
    xAxis.selectAll("text")
        .attr("transform","rotate(-90)")
        .style("text-anchor","end")
        .attr("dx","-1em")
        .attr("dy","-0.5em");

    let y = d3.scaleBand()
        .range([ height, 0 ])
        .domain(layers)
        .padding(0.01);

    svg.append("g")
        .call(d3.axisLeft(y));


    let colorScale = d3.scaleSequential().interpolator(d3.interpolateReds).domain(valueDomain);
    if (valueDomain[0] < 0){
        colorScale = d3.scaleSequential().interpolator(d3.interpolateRdBu).domain([valueDomain[1],valueDomain[0]]);
    }
  
    let mouseover = function(event, d) {
        tooltip.style("opacity", 1);
        d3.select(this).style("stroke", "black");
    }
    let mousemove = function(event, d) {
        tooltip
        .html("Value: " + d[valueKey].toFixed(4))
        .style("left", (event.pageX+10) + "px")
        .style("top", (event.pageY -20) + "px")
        .style("max-width", "300px");
        if (valueKey == "layer_similarity_pearson_corr" || valueKey == "crosslayer_degree_correlation"){
            let pVal = d[valueKey + "_perm_test"].toFixed(4);
            tooltip.html("Value: " + d[valueKey].toFixed(4) + " (" + pVal + ")");
        }
        if (valueKey == "num_common_nodes"){
            let nodes = d["common_nodes"];
            if (nodes != "set()"){
                tooltip.html("Value: " + d[valueKey].toFixed(0) + " (" + nodes + ")");
            } else {
                tooltip.html("Value: " + d[valueKey].toFixed(0));
            }
        }
        
    }
    let mouseleave = function(event, d) {
        tooltip.style("opacity", 0);
        d3.select(this).style("stroke","none");
    }

    svg.selectAll()
        .data(data, function(d) {return d.layer1+':'+d.layer2;})
        .enter()
        .append("rect")
        .attr("x", function(d) { return x(d.layer1) })
        .attr("y", function(d) { return y(d.layer2) })
        .attr("width", x.bandwidth() )
        .attr("height", y.bandwidth() )
        .style("fill", function(d) { return colorScale(d[valueKey])})
        .on("mouseover", mouseover)
        .on("mousemove", mousemove)
        .on("mouseleave", mouseleave);
}


/** 
 * Show the global statistics
 * 
 * @param {string} containerSelector - ID of the container element
 * @param {string} graphtype - Graphtype name
 * @param {string} runId - ID of the selected run
 * @param {string[]} layers - Name of all layers
 * @param {string} avrv - ID of the selected edge type
 */
async function globalStatsContainer(containerSelector, graphtype, runId, layers, avrv){
    
    // Fetch the data of the selected network
    let metrics = {};
    for (let l of layers){
        let snaMetricsNetwork = await getRequest("snametricsnetwork", { filterTime: l, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId});
        metrics[l] = snaMetricsNetwork;
    }

    // Create a table and insert the results of the metrics for each layer
    let table = `<div style="overflow-x:auto"><table id="layer-comparison-table"><tr><th>Measure</th>`;
    for (let l of layers){
        if (metrics[l].length > 0){
            table += `<th>${l}</th>`;
        }
    } 
    table += `</tr>`;

    let metricsMap = {"num_nodes":"Nodes", "num_edges":"Edges", "density":"Density", "avg_degree":"Avg. weighted degree",
                     "avg_clustering":"Avg. clustering coefficient", "closed_triads":"Closed triads", "open_triads":"Open triads",
                     "transitivity":"Transitivity", "isolates":"Isolates", "num_connected_components":"Connected components",
                     "largest_cc_nodes":"Nodes (largest connected component)", "largest_cc_edges":"Edges (largest connected component)",
                     "diameter":"Diameter (largest connected component)", "avg_shortest_path_length_lcc":"Avg. shortest path length (largest connected component)"};

    for (let key of Object.keys(metricsMap)){
        table += `<tr><td>${metricsMap[key]}</td>`;
        for (let l of layers){
            if (metrics[l].length > 0){
                let value = metrics[l][0][key];
                if (!Number.isInteger(value)){
                    value = value.toFixed(4);
                }
                table += `<td>${value}</td>`;
            }
        }
        table += `</tr>`;
    }
    table += `</table></div>`;

    $(containerSelector).html(table);
}


/**
 * Create a container to show the development of the sna metrics of nodes
 * 
 * @param {string} containerSelector - ID of the container element
 * @param {string} graphtype - Graphtype name
 * @param {string} runId - ID of the selected run
 * @param {string[]} layers - Name of all layers
 * @param {string} avrv - ID of the selected edge type
 */
async function nodeDevelopmentContainer(containerSelector, graphtype, runId, layers, avrv){

    let type = "";
    if (containerSelector.split("-").length == 4){
        type = `-${containerSelector.split("-")[3]}`;
    }

    // Fetch the SNA node metrics
    let metrics = {};
    let nodes = new Set();
    for (let l of layers){
        let snaMetricsNode = await getRequest("snametricsnode", { filterTime: l, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId });
        if (snaMetricsNode.length > 0){
            for (let entry of snaMetricsNode){
                nodes.add(entry.node.split("_")[0]);
            }
        metrics[l] = snaMetricsNode;
        }
    }

    // Create a dropdown to select a node
    let nodesSorted = Array.from(nodes).sort();
    let selectors = `<div><select id="node-select${type}" name="node-select${type}" style="width:270px">`
    nodesSorted.forEach(n => {
        selectors += `<option value=${n.replaceAll(" ", "_")}>${n}</option>`
    });
    selectors += `</select>
            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; pointer-events: none;"></i>`

    // Create a dropdown to select a SNA metric
    let metricsMap = {"avg_neighbor_degree":"Average neighbor degree", "betweenness_centrality":"Betweenness centrality", "closeness_centrality":"Closeness centrality", 
                     "clustering_coefficient":"Clustering coefficient", "constraint":"Constraint", "degree":"Degree", "degree_centrality":"Degree centrality",
                    "eigenvector_centrality":"Eigenvector centrality", "pagerank":"Pagerank", "weighted_degree":"Weighted degree"};
    
    selectors += `<select id="metrics-select${type}" name="metrics-select${type}" style="width:210px">`

    for (let key of Object.keys(metricsMap)){
        selectors += `<option value=${key}>${metricsMap[key]}</option>`;
    }
    selectors += `</select>
            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; pointer-events: none;"></i>
            <button class="primary" id="download-${type}">Download</button></div>`

    selectors += `<div id="node-activity${type}" style="margin-top:10px; margin-left:20px"></div><div id="node-development-chart${type}" style="margin-left:20px"></div>`

    $(containerSelector).html(selectors);

    // Load the line chart for the selected node and metric
    $(`#node-select${type}`).on("change", () => {
        let selectedNode = $(`#node-select${type}`).val().replaceAll("_", " ");
        let selectedMetric = $(`#metrics-select${type}`).val();
        $(`#node-development-chart${type}`).html("");
        $(`#node-activity${type}`).html("");

        createLineChart(selectedNode, selectedMetric, metrics, layers, type);
    })

    $(`#metrics-select${type}`).on("change", () => {
        let selectedNode = $(`#node-select${type}`).val().replaceAll("_", " ");
        let selectedMetric = $(`#metrics-select${type}`).val();
        $(`#node-development-chart${type}`).html("");
        $(`#node-activity${type}`).html("");

        createLineChart(selectedNode, selectedMetric, metrics, layers, type);
    })

    $(`#download-${type}`).on("click", () => {
        let selectedNode = $(`#node-select${type}`).val().replaceAll("_", " ");
        let selectedMetric = $(`#metrics-select${type}`).val();
        let filename = `${selectedNode}_${selectedMetric}`;
        let title = `${selectedNode}: ${metricsMap[selectedMetric]}`;
        
        downloadChart(`chart${type}`, filename, title);
    }) 

    let selectedNode = $(`#node-select${type}`).val().replaceAll("_", " ");
    let selectedMetric = $(`#metrics-select${type}`).val();
    $(`#node-development-chart${type}`).html("");
    $(`#node-activity${type}`).html("");
    createLineChart(selectedNode, selectedMetric, metrics, layers, type);
}


/**
 * Create a line chart to display the given data
 * 
 * @param {string} selectedNode - Name if the selected node
 * @param {string} selectedMetric - ID of the selected metric
 * @param {Object} metrics - Data with all metric values
 * @param {string[]} layers - Name of all layers
 * @param {string} type - Defining which chart is selected
 */
function createLineChart(selectedNode, selectedMetric, metrics, layers, type){

    // Get the data for the selected node and metric
    let nodeMetrics = [];
    for (let l of layers){
        if (l in metrics){
            for (let m of metrics[l]){
                if (m.node.split("_")[0] == selectedNode){
                    for (let key of Object.keys(m)){
                        if (key == selectedMetric)
                            nodeMetrics[l] = m[key];
                    }
                }
            }
        }
    }

    // Show in which layers the node exists
    $(`#node-activity${type}`).html(`<label>Node active in layers: ${Object.keys(nodeMetrics)}</label>`);

    let data = layers.map(key => ({
        key,
        value: Number((nodeMetrics[key] ?? 0).toFixed(4))
    }));

    // Create the line chart
    let margin = { top: 20, right: 20, bottom: 30, left: 40 };
    let width = 560 - margin.left - margin.right;
    let height = 350 - margin.top - margin.bottom;

    let tooltip = d3.select("body")
        .append("div")
        .style("position","absolute")
        .style("pointer-events","none")
        .style("opacity", 0)
        .style("background", "white")
        .style("border", "solid")
        .style("border-radius", "5px")
        .style("padding", "2px");

    let svg = d3.select(`#node-development-chart${type}`)
        .append("svg")
        .attr("id",`chart${type}`)
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
        .append("g")
        .attr("transform", `translate(${margin.left}, ${margin.top})`);

    let x = d3.scalePoint()
        .domain(data.map(d => d.key))
        .range([40, width - 50]);

    let y = d3.scaleLinear()
        .domain([0, d3.max(data, d => d.value)])
        .range([height - 30, 10]);

    let line = d3.line()
        .x(d => x(d.key))
        .y(d => y(d.value));

    svg.append("path")
        .datum(data)
        .attr("fill", "none")
        .attr("stroke", "steelblue")
        .attr("stroke-width", 2)
        .attr("d", line);

    let xAxis = svg.append("g")
        .attr("transform", `translate(0,${height - 30})`)
        .call(d3.axisBottom(x));
    
    xAxis.selectAll("text")
        .attr("transform","rotate(-90)")
        .style("text-anchor","end")
        .attr("dx","-1em")
        .attr("dy","-0.5em");

    svg.append("g")
        .attr("transform", "translate(40,0)")
        .call(d3.axisLeft(y));      
        
    let mouseover = function(event, d) {
        tooltip.style("opacity", 1);
        d3.select(this).style("stroke", "black");
    }

    let mousemove = function(event, d) {
        tooltip
        .html("Value: " + d.value.toFixed(4))
        .style("left", (event.pageX + 10) + "px")
        .style("top", (event.pageY - 20) + "px");
    }

    let mouseleave = function(event, d) {
        tooltip.style("opacity", 0);
        d3.select(this).style("stroke", "none");
    }
        
    svg.selectAll("circle")
        .data(data)
        .enter()
        .append("circle")
        .attr("cx", d => x(d.key))
        .attr("cy", d => y(d.value))
        .attr("r", 4)
        .attr("fill", "steelblue")
        .on("mouseover", mouseover)
        .on("mousemove", mousemove)
        .on("mouseleave", mouseleave);

}

export { openLayerComparison, loadMultilayerAnalysis }
