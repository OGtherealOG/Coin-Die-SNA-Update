/**
 * @file Create inspectors for run, network and node statistics
 * Functions 'snaMetricSection' and 'openInspectorFs' are based on an existing implementation.
 * See its documentation for details.
 * @author Anna-Lena Buccoli
 */

import { getRequest } from "../utils.js"
import { timeMap } from "../init_tools.js";


/**
 * Create an element with the SNA metrics of a given node
 * 
 * @param {Object} snaMetrics - Metrics of this node
 * @param {number} num - Number of coins at this node
 * @param {number} num_relevant - Number of relevant coins at this node
 * @returns {string} - HTML string
 * 
 * Adapted from original "snaMetricSection" from "main.js" 
 * Source: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
 * Modifications: Extended with additional metrics
 * Modified by Anna-Lena Buccoli (2026)
 */
function snaMetricSection (snaMetrics, num, num_relevant) {

    let snaHtml = /*html*/`
    <label>${num}</label>
    <label class="sec"> coins at this node</label><br>
    <label>${num_relevant}</label>
    <label class="sec"> coins were relevant for the selected network</label><br>
    <label>${num - num_relevant}</label>
    <label class="sec"> coins were not relevant (shown in a grey border)</label><br>
    <div class="line"></div>
    <label>${snaMetrics.weighted_degree.toFixed(4)}</label>
    <label class="sec"> weighted degree</label><br>
    <label>${snaMetrics.degree.toFixed(0)}</label>
    <label class="sec"> degree</label><br>
    <label>${snaMetrics.avg_neighbor_degree.toFixed(4)}</label>
    <label class="sec">avg neighbor degree</label><br>
    <label>${snaMetrics.pagerank.toFixed(4)}</label>
    <label class="sec">pagerank</label><br>
    <label>${snaMetrics.clustering_coefficient.toFixed(4)}</label>
    <label class="sec">clustering coefficient</label><br>
    <label>${snaMetrics.constraint.toFixed(4)}</label>
    <label class="sec">constraint</label><br>
    <div class="line"></div>
    <label>${snaMetrics.degree_centrality.toFixed(4)}</label>
    <label class="sec">degree centrality</label><br>
    <label>${snaMetrics.betweenness_centrality.toFixed(4)}</label>
    <label class="sec">betweenness centrality</label><br>
    <label>${snaMetrics.closeness_centrality.toFixed(4)}</label>
    <label class="sec">closeness centrality</label><br>
    <label>${snaMetrics.eigenvector_centrality.toFixed(4)}</label>
    <label class="sec">eigenvector centrality</label><br>`;
    return snaHtml;
}


/**
 * Load coin images for node inspector
 * 
 * @param {string} coin_class - CSS-class name
 * @param {boolean} sideDefined - Whether a coin side is available
 * @param {string} coinId - ID of the coin
 * @param {string} side - Side of the coin
 * @param {string} info - Additional description for coin subtitle
 * @param {string} graphtype - Graphtype name
 * @param {string} runId - ID of the selected run
 * @returns {string} - HTML string
 */
async function coin_img_box(coin_class, sideDefined, coinId, side, info, graphtype, runId) {
    
    let sectionHtml = "";

    if (info != ""){
        info = "(" + info + ")";
    }
    if (!sideDefined){
        side = "ar";
    }

    if (side != undefined){
        for (let s of side){
            sectionHtml += `<label class="sec flex coin-img-container">
                                <img class="${coin_class}" alt="image not available" src="coinimg?id=${coinId}&side=${s}&filterGraphType=${graphtype}&filterRunId=${runId}">
                                <input type="checkbox" value="${coinId}_${s}" name="compare-coins">${coinId} ${info}
                            </label>`;
        }
    } else {
        sectionHtml += `<label class="sec flex coin-img-container">
                                <img class="${coin_class}" alt="image not available">
                                <input type="checkbox" value="${coinId}" name="compare-coins">${coinId} ${info}
                            </label>`;
    }

    return sectionHtml;
}


/**
 * Create and open an inspector for the node statistics
 * 
 * @param {string} id - ID of the selected node
 * @param {Object} fsNodes - Attributes of the selected node
 * @param {Array} snaMetricsNode - Metrics of all nodes
 * @param {boolean} coordinates - Whether the node has coordinates
 * @returns {void}
 * 
 * Adapted from original "openInspectorFs" from "main.js"
 * Source: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
 * Modifications: The coin image section has been expanded to provide a more detailed view
 * Modified by Anna-Lena Buccoli (2026)
 */
async function openInspectorFs(id, fsNodes, snaMetricsNode, coordinates) {

    $("#inspector-container").show();
    $("#inspector-comparison-heading").show();
    $("#inspector-comparison").show();
    $("#inspector-comparison").html("");

    if (coordinates){
        const fsOsm = await getRequest("findspotosm", { fs: id.split("_")[0] || id });
        $("#inspector-heading").html(`<a href="https://openstreetmap.org/${fsOsm}" target="_blank">${id.split("_")[0] || id}</a>`);
    } else {
        $("#inspector-heading").html(`<a>${id}</a>`);
    }

    let snaMetrics = snaMetricsNode.find(d => d.node === id);
    let snaHtml = snaMetricSection(snaMetrics, fsNodes.num_coins_at_node, fsNodes.num_relevant_coins_at_node)
    $("#sna-section").html(snaHtml);  
    $("#coin-section").html("");

    let graphtype = $("#graphtype").val();
    let runId = $("#runId").val();

    let config = await getRequest("configfile", { filterGraphType: graphtype, filterRunId: runId })
    if (Object.keys(config).length == 0){
        $("#inspector-container").hide();
        console.log("Config file not found");
        return;
    }
    if (!("paths" in config)){
        console.log("Config file is missing network settings");
        return;
    }
    let allCluster = new Set([...Object.keys(fsNodes.relevant_coins_at_node),...Object.keys(fsNodes.not_relevant_coins_at_node)]);
        
    // Get the coin images depending on the selected network configuration
    if (config.paths["images_obverse"] == "" && config.paths["images_reverse"] == ""){
        let coins_without_img = new Set((Object.values(fsNodes.relevant_coins_at_node).flatMap(coins => coins ?? [])).map(coin => coin[0]));
        let coins_without_img_nr = new Set((Object.values(fsNodes.not_relevant_coins_at_node).flatMap(coins => coins ?? [])).map(coin => coin[0]));

        if (coins_without_img.size > 0){
            let sectionHtml = `<h4 style="margin: 8px 0">Coins of this node</h4><div class="grid">`;
            for (let coin of coins_without_img) {
                sectionHtml += `<label style="text-align:center">${coin}</label>`;
            }
            for (let coin of coins_without_img_nr){
                sectionHtml += `<label style="text-align:center;border: 4px solid gray">${coin}</label>`;
            }
            sectionHtml += `</div>`;
            $("#coin-section").append(sectionHtml);
        }
    } else {
        let sideDefined = false;
        for (let cluster of allCluster) {
            if (cluster.split("_")[1] !== undefined) {
                sideDefined = true;
                break;
            }
        }

        for (let cluster of allCluster){
            let sectionHtml = `<h4 style="margin: 8px 0">Coins of this node in ${cluster}</h4><div class="grid">`;
            
            if (cluster in fsNodes.relevant_coins_at_node){
                for (let coin of fsNodes.relevant_coins_at_node[cluster]) {
                    sectionHtml += await coin_img_box("coin-img", sideDefined, coin[0], cluster.split("_")[1], coin[1], graphtype, runId);
                }
            } 
            if (cluster in fsNodes.not_relevant_coins_at_node){
                for (let coin_nr of fsNodes.not_relevant_coins_at_node[cluster]){
                    sectionHtml += await coin_img_box("coin-img-nr", sideDefined, coin_nr[0], cluster.split("_")[1], coin_nr[1], graphtype, runId);
                }
            }
            sectionHtml += `</div>`;
            $("#coin-section").append(sectionHtml);
            
        }
    }   
}


/**
 * Get statistics of the selected network and open inspector
 */
async function loadNetworkStats() {
    let time = $("#time-control").val();
    time = timeMap[time];
    let avrv = $("#avrvfilter").val();
    let graphtype = $("#graphtype").val();
    let runId = $("#runId").val();

    const snaMetricsNetwork = await getRequest("snametricsnetwork", { filterTime: time, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId })

    const data = await getRequest("graphdata", { filterTime: time, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId });
    const coins = data.nodes.map(d => d.num_relevant_coins_at_node).reduce((acc, val) => acc + val, 0);

    $("#inspector-container").show();
    $("#inspector-comparison-heading").hide();
    $("#inspector-comparison").hide();

    $("#inspector-heading").html(`<a>Network legend & statistics</a>`);
    $("#sna-section").html("");
    $("#coin-section").html("");

    let htmlSection = `<label>This similarity network is based on the selected data and configuration.
                        The network is built with the selected attributes as nodes and edges calculated based on the similarity of the nodes according to the selected attributes. 
                       <ul>
                       <li><b>Click on i</b> next to the selected run (left menu bar) to see more details about the data and configuration.</li>
                       <li><b>Click on a node</b> to inspect that node's metrics and coins.</li>
                       <li>Nodes and edges of the same color belong to the same communities.</li>
                       <li>The line width of the edges increases with its weight.</li>
                       <li>The size of the nodes increases with its betweenness centrality.</li>
                       <li>The color intensity of nodes increases with its weighted degree.</li>
                       </ul>
                       </label>
                       <div class="line"></div>`;


    let snaMetrics = snaMetricsNetwork[0];

    htmlSection += `
    <label>${coins}</label>
    <label class="sec"> coins were relevant for the selected network</label><br>
    <div class="line"></div>
    <label>Network:</label><br>
    <label>${snaMetrics.num_nodes.toFixed(0)}</label>
    <label class="sec">Nodes</label>
    <label class="sep">|</label>
    <label>${snaMetrics.num_edges.toFixed(0)}</label>
    <label class="sec">Edges</label><br>
    <label>${snaMetrics.density.toFixed(4)}</label>
    <label class="sec">Density</label><br>
    <label>${snaMetrics.avg_degree.toFixed(4)}</label>
    <label class="sec">avg. weighted degree</label><br>
    <label>${snaMetrics.avg_clustering.toFixed(4)}</label>
    <label class="sec">avg. clustering coefficient</label><br>
    <label>${snaMetrics.closed_triads.toFixed(0)}</label>
    <label class="sec">Closed triads</label><br>
    <label>${snaMetrics.open_triads.toFixed(0)}</label>
    <label class="sec">Open triads</label><br>
    <label>${snaMetrics.transitivity.toFixed(4)}</label>
    <label class="sec">Transitivity</label><br>
    <label>${snaMetrics.isolates.toFixed(0)}</label>
    <label class="sec">Isolates</label><br>
    <label>${snaMetrics.num_connected_components.toFixed(0)}</label>
    <label class="sec">Connected components</label><br>
    <div class="line"></div>
    <label>Largest connected component:</label><br>
    <label>${snaMetrics.largest_cc_nodes.toFixed(0)}</label>
    <label class="sec">Nodes</label>
    <label class="sep">|</label>
    <label>${snaMetrics.largest_cc_edges.toFixed(0)}</label>
    <label class="sec">Edges</label><br>
    <label>${snaMetrics.diameter.toFixed(4)}</label>
    <label class="sec">Diameter</label><br>
    <label>${snaMetrics.avg_shortest_path_length_lcc.toFixed(4)}</label>
    <label class="sec">avg. shortest path length</label><br>
    `;

    $("#sna-section").html(htmlSection);
}


/**
 * Get configuration of the selected run and open inspector
 * 
 * @param {string} graphtype - Graphtype name
 * @param {string} runId - ID of the selected run
 * @returns {void}
 */
async function openRunInfo(graphtype, runId){
    $("#inspector-container").show();
    $("#inspector-comparison-heading").hide();
    $("#inspector-comparison").hide();

    $("#inspector-heading").html(`<a>Info</a>`);
    $("#sna-section").html("");
    $("#coin-section").html("");

    let config = await getRequest("configfile", { filterGraphType: graphtype, filterRunId: runId })
    if (Object.keys(config).length == 0){
        $("#inspector-container").hide();
        console.log("Config file not found");
        return;
    }
    if (!("network_settings" in config)){
        console.log("Config file is missing network settings");
        return;
    }

   let mapping_path = {"findspot_data": "Coin & findspot data",
                        "dataset-obverse": "Cluster files obverse",
                        "dataset-reverse": "Cluster files reverse",
                        "images_obverse":"Coin images obverse",
                        "images_reverse": "Coin images reverse",
                        "die_ground_truth":"Die ground truth"
                        }
    
    let htmlSection = "";

    htmlSection += `<h3>This network and analysis results are based on the following configuration.</h3>`;

     if ("network_settings" in config){
        if ("run_name" in config.network_settings){
            htmlSection += `<p>Configuration name: ${config.network_settings["run_name"]}</p>`;
        }
        if ("run_id" in config.network_settings){
            htmlSection += `<p>Configuration id: ${config.network_settings["run_id"]}</p>`;
        }
    }


    htmlSection += `<p>Paths:</p><div id="info-list" class="list" style="margin-bottom:25px">`;
    for (let path of Object.keys(config.paths)){
        if (Object.keys(mapping_path).includes(path)){
            htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                <h3>${mapping_path[path]}:</h3> <label> ${config.paths[path]}</label></div>`;
        }
    }
    htmlSection += `</div>`;

   let mapping_network_settings = {"id_attribute": "ID attribute",
                        "node_attribute": "Node attribute",
                        "node_coordinates": "Nodes with coordinates",
                        "similarity_measure": "Similarity measure",
                        "normalization": "Calculated with",
                        "aggregated_layer_data": "Overall network ('X') calculated with",
                        "edge_weight_threshold": "Minimun edge weight",
                        "min_objects_per_node": "Minimum findings per node",
                        "layers_attribute": "Layer attribute",
                        "layers": "Layers",
                        "inter_layer_coupling":"Inter-layer edges coupling",
                        "n_perm": "Number of permutations (multilayer analysis)",
                        "network_export_format":"Network export formats",
                        "sna_results_export_format":"SNA results export formats",
                        "filter":"Filter",
                        "edgetypes":"Edge types"                     
                        }

    htmlSection += `<p>Network settings & filter:</p><div id="info-list" class="list">`;
    for (let setting of Object.keys(mapping_network_settings)){
        if (Object.keys(config.network_settings).includes(setting)){
            let coord = "no";
            let latLon = "";
            if (setting == "node_coordinates"){
                if (config.network_settings[setting] == "osm"){
                    coord = "retrieved from OpenStreetMap";
                } else if (config.network_settings[setting] == "csv"){
                    coord = "from csv file";
                    if ("lat_attribute" in config.network_settings){
                        latLon += `<br>Lat: ${config.network_settings["lat_attribute"]}`;
                    }
                    if ("lon_attribute" in config.network_settings){
                        latLon += `<br>Lon: ${config.network_settings["lon_attribute"]}`;
                    }
                }
                htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                <h3>${mapping_network_settings[setting]}:</h3> <label> ${coord}</label>`;
                if (latLon != ""){
                    htmlSection += `<label>${latLon}</label>`;
                }
                htmlSection += `</div>`;
            } else if (setting == "aggregated_layer_data"){
                let val = "aggregated data of the layers";
                if (config.network_settings[setting]){
                    val = "complete dataset";
                }
                htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                <h3>${mapping_network_settings[setting]}:</h3> <label> ${val}</label></div>`;
            } else if (setting == "normalization"){
                let norm = "absolute frequencies";
                if (config.network_settings[setting]){
                    norm = "relative frequencies";
                }
                htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                <h3>${mapping_network_settings[setting]}:</h3> <label> ${norm}</label></div>`;
            } else if (setting == "filter" & config.network_settings[setting].length > 0){
                htmlSection += `<div class="list-item" style="overflow-y:auto;"><h3>${mapping_network_settings[setting]}:</h3>
                                <div id="info-filter-list" class="list">`;
                for (let f in config.network_settings[setting]){
                    htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                    <h3>${config.network_settings[setting][f]["attribute"].replaceAll("_", " ")}:</h3> <label> ${config.network_settings[setting][f]["values"].map(v => v == ""? "No value" : v)}</label></div>`;
                }
                htmlSection += `</div></div>`;
            } else if (setting == "layers" & config.network_settings[setting].length > 0){
                htmlSection += `<div class="list-item" style="overflow-y:auto;"><h3>${mapping_network_settings[setting]}:</h3>
                                <div id="info-filter-list" class="list">`;
                for (let f in config.network_settings[setting]){
                    htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                    <label>Layer "${config.network_settings[setting][f]["layer_name"]}" <br> Values: ${config.network_settings[setting][f]["layer_values"].map(v => v == ""? "No value" : v)}</label></div>`;
                }
                htmlSection += `</div></div>`;
            } else if (setting == "edgetypes" & config.network_settings[setting].length > 0) {
                htmlSection += `<div class="list-item" style="overflow-y:auto;"><h3>${mapping_network_settings[setting]}:</h3>
                                <div id="info-filter-list" class="list">`;
                for (let f in config.network_settings[setting]){
                    let group = "type";
                    if (config.network_settings[setting][f]["display_groups"].includes("dataset-obverse")){
                        group = "cluster";
                    }
                    
                    htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                    <label>"${config.network_settings[setting][f]["display_name"]}" (ID: "${config.network_settings[setting][f]["id"]}", Coins grouped by: ${group}) <br> Values: ${config.network_settings[setting][f]["attribute"]}</label></div>`;
                }
                htmlSection += `</div></div>`;
            } else {
                if (config.network_settings[setting].length > 0 | (typeof config.network_settings[setting] === "number")){
                    htmlSection += `<div class="list-item" style="overflow-y:auto;">
                                    <h3>${mapping_network_settings[setting]}:</h3> <label>${config.network_settings[setting]}</label></div>`;
                }
            }
        }
    }
    htmlSection += `</div>`;

    $("#sna-section").html(htmlSection);
}

/**
 * Create and open an inspector for the edge statistics
 * 
 * @param {string} source - Source node ID
 * @param {string} target - Target node ID
 * @param {Object} edgeData - Attributes of the selected edge
 * @returns {void}
 */
async function openEdgeInspector(source, target, edgeData) {
    $("#inspector-container").show();
    $("#inspector-comparison-heading").hide();
    $("#inspector-comparison").hide();

    $("#inspector-heading").html(`<a>Edge: ${source} ↔ ${target}</a>`);
    $("#sna-section").html("");
    $("#coin-section").html("");

    let graphtype = $("#graphtype").val();
    let runId = $("#runId").val();
    let time = $("#time-control").val();
    time = timeMap[time] || "X";
    let avrv = $("#avrvfilter").val();

    const edgeMetrics = await getRequest("edgedetails", { 
        filterTime: time, 
        filterAvRv: avrv, 
        filterGraphType: graphtype, 
        filterRunId: runId,
        source: source,
        target: target
    });

    let weightVal = edgeMetrics.weight !== undefined ? edgeMetrics.weight : (edgeData ? edgeData.weight : undefined);

    let htmlSection = `
        <label><b>Source:</b> ${source}</label><br>
        <label><b>Target:</b> ${target}</label><br>
        <div class="line"></div>
        <label>${weightVal !== undefined ? Number(weightVal).toFixed(4) : "N/A"}</label>
        <label class="sec"> Edge Weight / Similarity</label><br>
    `;

    if (edgeMetrics.betweenness_centrality !== undefined) {
        htmlSection += `
            <label>${Number(edgeMetrics.betweenness_centrality).toFixed(4)}</label>
            <label class="sec"> Edge Betweenness Centrality</label><br>
        `;
    }

    let commonHtml = `<div class="line"></div><label><b>Shared attributes / basis:</b></label><br>`;
    if (edgeMetrics.common_clusters && edgeMetrics.common_clusters.length > 0) {
        commonHtml += `<ul style="margin: 5px 0 0 15px; padding: 0;">`;
        for (let cluster of edgeMetrics.common_clusters) {
            commonHtml += `<li>${cluster}</li>`;
        }
        commonHtml += `</ul>`;
    } else {
        commonHtml += `<label class="sec">No direct shared attributes or clusters listed.</label>`;
    }
    htmlSection += commonHtml;

    $("#sna-section").html(htmlSection);
}

export { openEdgeInspector, openInspectorFs, loadNetworkStats, openRunInfo }
