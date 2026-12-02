/**
 * @file Create filter page for data attribute definitions
 * @author Anna-Lena Buccoli
 */

import { getRequest, postRequest } from "../utils.js";
import { initMultiselect, createDropdown, createDropdownMultiple } from "./settings.js";

let numEdgetypes = 0;
let numLayers = 0;
let attributes = [];
let filterOpts = [];
let dataAvailable = false;


/**
 * Initialize data loaded from files
 * 
 * @param {boolean} initDataAvailable - Whether data attributes are available
 * @param {Object<string, string[]>} initFilterOpts - Keys are the names of the data attributes, values are lists of all values of this attribute
 * @param {string[]} initAttributes - List of all data attribute names
 */
function initDataParams(initDataAvailable, initFilterOpts, initAttributes){
    dataAvailable = initDataAvailable;
    filterOpts = initFilterOpts;
    attributes = initAttributes;
}


/**
 * Create page for definition of data attributes
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for data attributes section
 * @returns {void}
 */
function dataSettings(config, container){
    
    let htmlSection = `<h3 id="warning-data" style="display:none; color:red">Warning: Use 'Save & reload' to get the correct available options.</h3>
                        <h2 style='margin-bottom:8px'>Data attributes for similarity networks</h2>`;
    if (!dataAvailable){
        htmlSection += `<label>Data attribute definition not available: Please check the paths to the data</label>`;
        $(container).html(htmlSection);
        return;
    }

    htmlSection += `<div style='margin-bottom:8px'>
                    <label>In this section, it is possible to customize the attributes used for similarity and multilayer network calculation.</label>
                    <ul>
                        <li>Use the attribute <b>"type"</b> to refer cointypes based on the organization of the coin images.</li>
                        <li>Use the attributes <b>"dataset-obverse"</b> or <b>"dataset-reverse"</b> to refer to the selected die study files.</li>
                    </ul>
                </div>`;


    htmlSection += `<div style="display:flex; justify-content:space-around; margin: 16px 0px">
                        <div id="data-tabbar">
                            <div id="tabbar">
                                <div class="flex">
                                <button class="tab active" id="tab-coins">Coins</button>
                                <button class="tab" id="tab-node">Node</button>
                                <button class="tab" id="tab-edges">Edge types</button>
                                <button class="tab" id="tab-layer">Layer</button>
                                </div>
                            </div>
                        </div>
                    </div>`;
    
    htmlSection += `<div id="coins-setting-section"></div>
                    <div id="node-setting-section" style="display:none;"></div>
                    <div id="edges-setting-section" style="display:none;"></div>
                    <div id="layer-setting-section" style="display:none;"></div>`;
    

    $(container).html(htmlSection);
    
        
    $("#tab-coins").on("click", async () => {
        $("#tab-coins").addClass("active");
        $("#tab-node").removeClass("active");
        $("#tab-layer").removeClass("active");
        $("#tab-edges").removeClass("active");
        $("#coins-setting-section").show();
        $("#node-setting-section").hide();
        $("#layer-setting-section").hide();
        $("#edges-setting-section").hide();
    })
    
    $("#tab-node").on("click", async () => {
        $("#tab-node").addClass("active");
        $("#tab-coins").removeClass("active");
        $("#tab-layer").removeClass("active");
        $("#tab-edges").removeClass("active");
        $("#node-setting-section").show();
        $("#coins-setting-section").hide();
        $("#layer-setting-section").hide();
        $("#edges-setting-section").hide();
    })

    $("#tab-edges").on("click", async () => {
        $("#tab-edges").addClass("active");
        $("#tab-coins").removeClass("active");
        $("#tab-node").removeClass("active");
        $("#tab-layer").removeClass("active");
        $("#edges-setting-section").show();
        $("#coins-setting-section").hide();
        $("#node-setting-section").hide();
        $("#layer-setting-section").hide();
    })

    $("#tab-layer").on("click", async () => {
        $("#tab-layer").addClass("active");
        $("#tab-coins").removeClass("active");
        $("#tab-node").removeClass("active");
        $("#tab-edges").removeClass("active");
        $("#layer-setting-section").show();
        $("#coins-setting-section").hide();
        $("#node-setting-section").hide();
        $("#edges-setting-section").hide();
    })

    dataCoinsSettings(config, "#coins-setting-section");
    dataNodeSettings(config, "#node-setting-section");
    dataEdgesSettings(config, "#edges-setting-section");
    dataLayerSettings(config, "#layer-setting-section");
}


/**
 * Create coin attribute definition page
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for coin attributes section
 */
function dataCoinsSettings(config, container){

    let htmlSection = `<div style="margin:20px 0px"><h3>Coins</h3>
                        <div  style="margin-bottom:16px"><label>These configurations relates to the coins in the csv file.</label></div>`;
    htmlSection += createDropdown(config, "network_settings", "id_attribute", "Select the name of the coin identifier column from csv file, e.g. 'id'. (This identifier is used to link coin data from csv file, die study files and coin images.)", attributes, "id");
    htmlSection += createDropdownMultiple(config, "network_settings", "coin_description", "By clicking on a node in the resulting networks, all coins of this node will be displayed in a node inspector. Select here which attributes, in addition to the coin ID, should be displayed.", attributes, []);

    let range_filter = [];
    if ("network_settings" in config){
        if ("filter_range_difference" in config.network_settings){
            range_filter = config.network_settings["filter_range_difference"];
        }
    }

    let selected = false;
    if (range_filter.length > 0){
        if ("attribute1" in range_filter[0] && "attribute2" in range_filter[0] && "max_difference" in range_filter[0]){
            selected = true;
        }
    }

    htmlSection += `<div class="line" style="border:1px dashed"></div>
                    <div class="settings-row">
                        <label for="range_filter" style="margin-bottom:4px">This configuration is only relevant, if the data includes time ranges for the coins.<br>
                        If there is uncertainty regarding the time specification, a maximum time range can be defined here. 
                        Coins with an imprecise - and therefore larger - time range will be ignored in the calculation.
                        Should such a filter be defined?
                        </label>
                        <div style="padding: 0 4px; width: 100%; position: relative;">
                            <select id="range_filter">
                                <option value="no" ${selected ? 'selected' : ""}>No</option>
                                <option value="yes" ${selected ? 'selected' : ""}>Yes</option>
                            </select>
                            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>
                        </div>
                    </div>`;

    htmlSection += `<div id="select-from-to">`;

    if (!selected){
        range_filter = [{"attribute1":"", "attribute2":"", "max_difference":0}];
    }

    
    let options1 = attributes.map(opt => `<option value="${opt}" ${range_filter[0]["attribute1"] === opt ? "selected" : ""}>${opt}</option>`).join("");
    htmlSection += `<div class="settings-row">
                        <label for="range_filter-attribute1" style="margin-bottom:4px">Column name from the csv file for the start time (e.g. dateFrom)</label>
                        <div style="padding: 0 4px; width: 100%; position: relative;">
                            <select id="range_filter-attribute1">
                                ${options1}
                            </select>
                            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>
                        </div>
                    </div>`;

    let options2 = attributes.map(opt => `<option value="${opt}" ${range_filter[0]["attribute2"] === opt ? "selected" : ""}>${opt}</option>`).join("");
    htmlSection += `<div class="settings-row">
                        <label for="range_filter-attribute2" style="margin-bottom:4px">Column name from the csv file for the end time (e.g. dateTo)</label>
                        <div style="padding: 0 4px; width: 100%; position: relative;">
                            <select id="range_filter-attribute2">
                                ${options2}
                            </select>
                            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>
                        </div>
                    </div>`;

    htmlSection += `<div class="settings-row">
                        <label for="range_filter-max_difference" style="margin-bottom:4px">Define a maximum time difference</label>
                        <div style="padding: 0 4px; margin-bottom:12px; width: 100%; position: relative;">
                            <input type="number" id="range_filter-max_difference" value="${range_filter[0]["max_difference"]}">
                        </div>
                    </div>`;


    htmlSection += `</div>`;

    $(container).html(htmlSection);

    $("#id_attribute").on("change", () => {
        $(`#reload-sna-settings`).show();
        $('#warning-paths').show();
        $('#warning-data').show();
        $('#warning-filter').show();
    })

    if ($("#range_filter").val() == "yes"){
        $("#select-from-to").show();
    } else {
        $("#select-from-to").hide();
    }

    $("#range_filter").on("change", () => {
        let selectedVal = $("#range_filter").val();
        if (selectedVal == "yes"){
            $("#select-from-to").show();
        } else {
            $("#select-from-to").hide();
        }
    })
}


/**
 * Create node definition page
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for node attributes section
 */
function dataNodeSettings(config, container){

    let htmlSection = `<div style="margin:20px 0px"><h3>Nodes</h3>
                        <div  style="margin-bottom:16px"><label>These configurations refer to the nodes of the resulting network.</label></div>`;
    htmlSection += createDropdown(config, "network_settings", "node_attribute", "Select a node attribute: Each value of the selected attribute results in a node, for which the similarity will be calculated.", attributes, "findspot");

    htmlSection += '<div id="network_max_size"></div>';

    let coord = "";
    if ("network_settings" in config){
        if ("node_coordinates" in config.network_settings){
            coord = config.network_settings["node_coordinates"];
        }
    }
    let mapping_coord = {"":"No coordinates", "osm":"Retrieve from OpenStreetMap", "csv":"Using columns from the csv file"}
    let options = Object.keys(mapping_coord).map(opt => `<option value="${opt}" ${coord === opt ? "selected" : ""}>${mapping_coord[opt]}</option>`).join("");
    htmlSection += `<div class="settings-row">
                        <label for="node_coordinates" style="margin-bottom:4px">Select whether and how GPS coordinates should be determined for the nodes</label>
                        <div style="padding: 0 4px; width: 100%; position: relative;">
                            <select id="node_coordinates">
                                ${options}
                            </select>
                            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>
                        </div>
                    </div>`;
    

    htmlSection += `<div id="select-lat-lon">`;
    htmlSection += createDropdown(config, "network_settings", "lat_attribute", "Column name from the csv file for latitudes", attributes, "lat");
    htmlSection += createDropdown(config, "network_settings", "lon_attribute", "Column name from the csv file for longitudes", attributes, "lon");
    htmlSection += `</div>`;

    $(container).html(htmlSection);
    
    if ($("#node_coordinates").val() == "csv"){
        $("#select-lat-lon").show();
    } else {
        $("#select-lat-lon").hide();
    }

    $("#node_attribute").on("change", () => {
        let selectedNode = $("#node_attribute").val();
        let maxNodes = filterOpts[selectedNode].filter(item => item != "").length;
        let maxEdges = (maxNodes * (maxNodes-1)) / 2;
        $("#network_max_size").html(`<p style="padding-left:12px; margin-top:0px">
            This could result in a network with up to ${maxNodes} nodes and a maximum of ${maxEdges} edges.
            This is an upper limit; real networks may be smaller.<br>
            Running the SNA Pipeline can take a few minutes for large networks.
            Use filters to reduce the network size.
            </p>`);
    })

    $("#node_coordinates").on("change", () => {
        let selectedVal = $("#node_coordinates").val();
        if (selectedVal == "csv"){
            $("#select-lat-lon").show();
        } else {
            $("#select-lat-lon").hide();
        }
    })
}


/**
 * Create edge definition page
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for edge section
 */
function dataEdgesSettings(config, container){

    // Edge type section explanation
    let htmlSection = `<div style="margin-top:20px"><h3>Edge types</h3>
                        <label>The following sections define <b>how to calculate the similarity of nodes</b>.
                            More precisely, they specify based on which data the edges will be calculated.
                            Each subsection defines one edge type.
                            Multiple edge types can be defined. Networks will be calculated and visualized for each defined edge type.
                        <ul>
                            <li>Note that, <b>edge types with empty name or missing attributes will be ignored.</b></li>
                            <li>Use the button <b>"Add new edge type"</b> to create a new edge type.</li>
                            <li>Use the button <b>"Delete"</b> to delete the corresponding edge type.</li>
                            <li>Use the button <b>"Reset to default"</b> to use default the edge types based on the obverse and reverse datasets.</li>
                        </ul>
                        Please note: If no die study files are selected, edge types that contain "dataset-obverse" or "dataset-reverse" will be ignored, and the coins will be grouped by type.
                        If no type exists, coins will be shown ungrouped.
                    </label>
                    </div>`;
    htmlSection += `<div class="settings-row" id="edgetype-container"></div>`;

    if ("network_settings" in config) {
        if ("edgetypes" in config.network_settings){
            numEdgetypes = config.network_settings["edgetypes"].length;
        }
    }

    $(container).html(htmlSection);
    loadEdgetypes(config, "#edgetype-container");
}


/**
 * Create section for edge type definition
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for edge type definition
 */
function loadEdgetypes(config, container) {

    let htmlSection = "";
    
    if ("network_settings" in config){
        if ("edgetypes" in config.network_settings){    
            let edgetypes = config.network_settings.edgetypes;

            for (let edgeNr = 0; edgeNr < edgetypes.length; edgeNr++){
                let edge = edgetypes[edgeNr];
                htmlSection += `<div class="line" style="border:1px dashed"></div>
                                <div style="display:flex;justify-content:space-between">
                                <label>Edge type</label>
                                <button style="padding:4px;" id="remove-${edgeNr}">Delete</button>
                                </div>`;
                
                let checked_ungrouped = "checked";
                let checked_t = "";
                let checked_c = "";
                if (edge["display_groups"] == "type"){
                    checked_ungrouped = "";
                    checked_t = "checked";
                    checked_c = "";
                } else if (edge["display_groups"] == "dataset-obverse,dataset-reverse"){
                    checked_ungrouped = "";
                    checked_t = "";
                    checked_c = "checked";
                } else if (edge["display_groups"] == "not-grouped"){
                    checked_ungrouped = "checked";
                    checked_t = "";
                    checked_c = "";
                }

                htmlSection += `<div class="settings-row">
                                <label for="edge-${edgeNr}-display_name" style="margin-bottom:4px">Name of the edge type (Used for selection in the visualization)</label>
                                <input type="text" style="margin-bottom:12px" id="edge-${edgeNr}-display_name" value="${edge["display_name"]}">
                                <label for="edge-${edgeNr}-id" style="margin-bottom:4px">Unique ID for folder name (Used to save the results in the corresponding subfolders)</label>
                                <input type="text" style="margin-bottom:12px" id="edge-${edgeNr}-id" value="${edge["id"]}">`;
                                
                let options = attributes.map(opt => `<option value="${opt}" ${edge["attribute"].includes(opt) ? "selected" : ""}>${opt}</option>`).join("");
                htmlSection += `<label for="edge-${edgeNr}-attribute" style="margin-bottom:4px">Select the name of one or more attributes to be used for the edge calculation</label>
                                    <div style="padding: 0 4px; margin-bottom:12px; width: 100%; position: relative;">
                                        <select class="js-example-basic-multiple" name="edge-${edgeNr}-attribute[]" id="edge-${edgeNr}-attribute" multiple="multiple">
                                            ${options}
                                        </select>
                                        <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>
                                    </div>`;

                htmlSection += `<label for="edge-${edgeNr}-display_groups" style="margin-bottom:4px">Show coins in the node inspector grouped by</label>
                                <div style="margin-bottom:12px">
                                <label><input type="radio" name="edge-${edgeNr}-display_groups" id="edge-${edgeNr}-display_groups" value="type" ${checked_t}>Type</label>
                                <label><input type="radio" name="edge-${edgeNr}-display_groups" id="edge-${edgeNr}-display_groups" value="dataset-obverse,dataset-reverse"${checked_c}>Cluster from die study files</label>
                                <label><input type="radio" name="edge-${edgeNr}-display_groups" id="edge-${edgeNr}-display_groups" value="not-grouped" ${checked_ungrouped}>Not grouped</label>
                                </div>
                                </div>`;
            }
        }
    }

    htmlSection += `<div class="line" style="border:1px dashed"></div>
                    <div style="display:flex;">
                        <button id="add-edgetype" style="padding:4px; margin: 8px">Add new edge type</button>
                        <button id="default-edgetypes" style="padding:4px; margin: 8px">Reset to default</button>
                    </div>`;

    $(container).html(htmlSection);
    edgetypesButtons(config, container);
}


/**
 * Create buttons for add or delete edge types
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for edge type definition
 */
function edgetypesButtons(config, container) {
    
    let edgetypes = []
    if ("network_settings" in config){
        if ("edgetypes" in config.network_settings){
            edgetypes = config.network_settings.edgetypes;
        }
    }
    // Delete buttons
    for (let i = 0; i < edgetypes.length; i++) {
        let btn = $(`#remove-${i}`);
        if (!btn) continue;

        btn.on("click", () => {
            config = getDataSettings();
            config.network_settings.edgetypes.splice(i, 1);
            numEdgetypes = config.network_settings.edgetypes.length;
            loadEdgetypes(config, container);
            initMultiselect();
            $("#save-check").hide();
        });
    }

    // Add button
    $("#add-edgetype").on("click", () => {
        config = getDataSettings();
        config.network_settings.edgetypes.push({
            display_name: "",
            id: "",
            display_groups: "",
            attribute: []
        });
        numEdgetypes = config.network_settings.edgetypes.length;
        loadEdgetypes(config, container);
        initMultiselect();
        $("#save-check").hide();
    });

    // Default button
    $("#default-edgetypes").on("click", () => {
        config = getDataSettings();
        config.network_settings.edgetypes = [];
        config.network_settings.edgetypes = [
            {
                display_name: "Av + Rv",
                id: "",
                display_groups: ["dataset-obverse", "dataset-reverse"],
                attribute: ["dataset-obverse", "dataset-reverse"]
            },
            {
                display_name: "Av",
                id: "a",
                display_groups: ["dataset-obverse", "dataset-reverse"],
                attribute: ["dataset-obverse"]
            },
            {
                display_name: "Rv",
                id: "r",
                display_groups: ["dataset-obverse", "dataset-reverse"],
                attribute: ["dataset-reverse"]
            }
        ];
        numEdgetypes = 3;
        loadEdgetypes(config, container);
        initMultiselect();
        $("#save-check").hide();
    })
}


/**
 * Create layer definition page
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for layers section
 */
function dataLayerSettings(config, container){

    let htmlSection = `<div style="margin:20px 0px"><h3>Layers</h3>
                        <label>The following sections can be used to <b>define the layers</b> for the multilayer network.</label>
                        <ul>
                            <li>First, select an attribute which should be used for layer categorization.</li>
                            <li>Second, select whether the layers should be defined for specific values (e.g. cointypes) or ranges (e.g. time intervals).</li>
                            <li>Then create layers, specifying which values of the selected attribute should be assigned to each layer.</li>
                            <li>Each subsection represents one layer. Note that, <b>layers with empty name or missing values will be ignored.</b></li>
                            <li>Use the button <b>"Add new layer"</b> to create a new layer.</li>
                            <li>Use the button <b>"Delete"</b> to delete the corresponding layer.</li>
                            <li>Use the button <b>"Reset to default"</b> to use the default layers based on the coin types.</li>
                        </ul>
                        </div>`;

    htmlSection += createDropdown(config,"network_settings", "layers_attribute", "Name of the attribute for layer categorization", attributes, "type");
    htmlSection += createDropdown(config, "network_settings", "layers_type", "Value type for the layer attribute (Select 'discrete' for specific values or 'continuous' to define ranges)", ["discrete", "continuous"], "discrete");
    htmlSection += createDropdown(config, "network_settings", "layers_attribute_end",
        "Optional: Name of the attribute for the end of a range (e.g. dateTo). Only used for continuous layers. Leave empty to use only the start attribute.",
        [""].concat(attributes), "");

    htmlSection += `<div id="layer-range-info" style="display:none;">
                    <label>To define layers based on a range, <b>specify a minimum and maximum value</b>. Please note the following rules for range definitions.</label>
                    <ul>
                        <li>The layer includes all data points where the acutal value is <b>greater than or equal to the minimum value</b> and <b>less than or equal to the maximum value.</b></li>
                        <li>If the specified minimum and maximum value are equal, the layer includes the data points where the actual value is equal to the specified ones.</li>
                        <li>Examples: Assume, the layers should be based on time ranges.</li>
                        <ul>
                            <li>A layer should include all coins between the years 100 and 105: Enter 100 as minimum and 105 as maximum value.</li>
                            <li>A layer should include all coins from the year 100: Enter 100 as minimum AND maximum value.</li>
                        <ul>
                    </ul>
                    </div>`;
    htmlSection += `<div class="settings-row" id="layer-container"></div>`;
    
    if ("network_settings" in config){
        if ("layers" in config.network_settings){
            numLayers = config.network_settings["layers"].length;
        }
    }

    $(container).html(htmlSection);
    loadLayers(config, "#layer-container");

    $("#layers_attribute").on("change", () => {
        config = getDataSettings();
        config.network_settings.layers = [];
        numLayers = 0;
        loadLayers(config, "#layer-container");
        initMultiselect();
    })

    $("#layers_type").on("change", () => {
        config = getDataSettings();
        config.network_settings.layers = [];
        numLayers = 0;
        loadLayers(config, "#layer-container");
        initMultiselect();
    })
}


/**
 * Create section for layer definition
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for layer definition
 */
function loadLayers(config, container){

    let htmlSection = "";
    let layers_type = $("#layers_type").val();

    if (layers_type == "continuous"){
        $("#layer-range-info").show();
    } else {
        $("#layer-range-info").hide();
    }

    if ("network_settings" in config){
        if ("layers" in config.network_settings && "layers_attribute" in config.network_settings){
            let layers = config.network_settings.layers;
            for (let layerNr = 0; layerNr < layers.length; layerNr++){
                let layer = layers[layerNr];
                htmlSection += `<div class="line" style="border: 1px dashed"></div>
                                <div style="display:flex; justify-content:space-between">
                                <label>Layer</label>
                                <button style="padding:4px" id="remove-layer-${layerNr}">Delete</button>
                                </div>`;
                //Input layer name
                htmlSection += `<div class="settings-row">
                                <label for="layer-${layerNr}-layer_name" style="margin-bottom:4px">Name of the layer (Used in the visualization)</label>
                                <input type="text" style="margin-bottom:12px" id="layer-${layerNr}-layer_name" value="${layer["layer_name"]}">`;

                if (layers_type == "discrete"){
                    //Layer value select
                    let options = "";
                    if (config.network_settings["layers_attribute"] in filterOpts){
                        options = filterOpts[config.network_settings["layers_attribute"]].map(opt => `<option value="${opt}" ${layer["layer_values"].includes(opt) ? "selected" : ""}>${opt != "" ? opt : "No value"}</option>`).join("");
                    }
                    htmlSection += `<label for="layer-${layerNr}-layer_values" style="margin-bottom:4px">Select the name of one or more values to be used for this layer</label>
                                    <div style="padding: 0 4px; margin-bottom:12px; width:100%; position:relative;">
                                        <select class="js-example-basic-multiple" name="layer-${layerNr}-layer_values[]" id="layer-${layerNr}-layer_values" multiple="multiple">
                                            ${options}
                                        </select>
                                        <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events-none;"></i>
                                    </div></div>`;
                } else {
                    let val_min = 0;
                    let val_max = 0;
                    if ("layer_values" in layer){
                        if (layer["layer_values"][0] != "" && Number(layer["layer_values"][0]) != NaN){
                            val_min = layer["layer_values"][0];
                        }
                        if (layer["layer_values"][1] != "" && Number(layer["layer_values"][1]) != NaN){
                            val_max = layer["layer_values"][1];
                        }
                    }

                    htmlSection += `<label for="layer-${layerNr}-layer_values-min" style="margin-bottom:4px">Enter the minimum value for this layer</label>
                                    <div style="padding: 0 4px; margin-bottom:12px; width: 100%; position: relative;">
                                        <input type="number" id="layer-${layerNr}-layer_values-min" value="${val_min}">
                                    </div>`;

                    htmlSection += `<label for="layer-${layerNr}-layer_values-max" style="margin-bottom:4px">Enter the maximum value for this layer</label>
                                    <div style="padding: 0 4px; margin-bottom:12px; width: 100%; position: relative;">
                                        <input type="number" id="layer-${layerNr}-layer_values-max" value="${val_max}">
                                    </div>`;
                }
            }
        }
    }

    htmlSection += `<div class="line" style="border:1px dashed"></div>
                    <div style="display:flex;">
                        <button id="add-layer" style="padding:4px; margin: 8px">Add new layer</button>
                        <button id="default-layer" style="padding:4px; margin: 8px">Reset to default</button>
                    </div>`;

    
    $(container).html(htmlSection);
    layersButtons(config, container);
}


/**
 * Create buttons for add and delete layers
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for layer definition
 */
function layersButtons(config, container){

    let layers = [];
    if ("network_settings" in config){
        if ("layers" in config.network_settings){
            layers = config.network_settings.layers;
        }
    }

    // Delete buttons
    for (let i = 0; i < layers.length; i++){
        let btn = $(`#remove-layer-${i}`);
        if (!btn) continue;

        btn.on("click", () => {
            config = getDataSettings();
            config.network_settings.layers.splice(i, 1);
            numLayers = config.network_settings.layers.length;
            loadLayers(config, container);
            initMultiselect();
            $("#save-check").hide();
        })
    }

    // Add button
    $("#add-layer").on("click", () => {
        config = getDataSettings();
        config.network_settings.layers.push({
            layer_name: "",
            layer_values: []
        });
        numLayers = config.network_settings.layers.length;
        loadLayers(config, container);
        initMultiselect();
        $("#save-check").hide();
    })

    // Default button
    $("#default-layer").on("click", () => {
        config = getDataSettings();
        config.network_settings.layers = [];
        config.network_settings.layers_attribute = "type";
        config.network_settings.layers = [
            {layer_name: "A", layer_values: ["A"]},
            {layer_name: "B", layer_values: ["B"]},
            {layer_name: "C", layer_values: ["C"]},
            {layer_name: "D", layer_values: ["D"]},
            {layer_name: "E", layer_values: ["E"]},
            {layer_name: "F", layer_values: ["F"]},
            {layer_name: "G", layer_values: ["G"]},
            {layer_name: "H", layer_values: ["H"]},
            {layer_name: "P", layer_values: ["Prot"]},
            {layer_name: "U", layer_values: ["undefined"]}
        ];
        numLayers = 10;
        $("#layers_attribute").val("type");
        $("#layers_type").val("discrete");
        loadLayers(config, container);
        initMultiselect();
        $("#save-check").hide();
    })
}


/**
 * Get user input from settings
 * 
 * @param {boolean} check_correctness - Whether to check for correctness before saving
 * @returns {Object} - Configuration object with data attribute settings
 */
function getDataSettings(check_correctness=false){
    let settings = {};
    settings["network_settings"] = {};
    settings.network_settings["filter_range_difference"] = [{}];
    settings.network_settings["layers"] = [];
    for (let i = 0; i < numLayers; i++){
        settings.network_settings["layers"].push({});
    }
    settings.network_settings["edgetypes"] = [];
    for (let i = 0; i < numEdgetypes; i++){
        settings.network_settings["edgetypes"].push({});
    }
    let edgeIds = [];
    let invalid_layers = new Set();
    let range_filter = "no";
    
    $("#settings-section input").each(function() {
        let id = $(this).attr("id");
        let val = $(this).val();

        if (id.includes("range_filter")){
            id = id.split("-");
            if (id[1] == "max_difference" && Number(val) != NaN){
                settings.network_settings["filter_range_difference"][0][id[1]] = Number(val);
            }
        } else if (id.includes("layer_name")){
            id = id.split("-");
            let idx = parseInt(id[1]);
            if (!isNaN(idx)){
                if (id[2] == "layer_name"){
                    settings.network_settings["layers"][idx][id[2]] = val;
                }
            }
        } else if (id.includes("layer_values")){
            id = id.split("-");
            let idx = parseInt(id[1]);
            if (!isNaN(idx)){
                if (id[2] == "layer_values" && $("#layers_type").val() == "continuous"){
                    let min_val = $(`#layer-${idx}-layer_values-min`).val();
                    let max_val = $(`#layer-${idx}-layer_values-max`).val();
                    if (Number(min_val) == NaN  || Number(max_val) == NaN){
                        invalid_layers.add($(`#layer-${idx}-layer_name`).val());
                        settings.network_settings["layers"][idx][id[2]] = [];
                    } else if (Number(min_val) > Number(max_val)){
                        invalid_layers.add($(`#layer-${idx}-layer_name`).val());
                        settings.network_settings["layers"][idx][id[2]] = [];
                    } else {
                        let range = [Number(min_val),Number(max_val)];
                        settings.network_settings["layers"][idx][id[2]] = range;
                    }
                }
            }
        } else if (id.includes("edge")) {
            id = id.split("-");
            let idx = parseInt(id[1]);
            if (!isNaN(idx)){
                if (id[2] == "display_groups"){
                    if (this.checked){
                        settings.network_settings["edgetypes"][idx][id[2]] = val.split(",");
                    }
                } else if (id[2] == "id"){
                    if (!edgeIds.includes(val)){
                        edgeIds.push(val);
                        settings.network_settings["edgetypes"][idx][id[2]] = val;
                    } else {
                        edgeIds.push(val);
                        val += String(edgeIds.length);
                        settings.network_settings["edgetypes"][idx][id[2]] = val;
                        edgeIds.push(val);
                    }
                } else {
                    settings.network_settings["edgetypes"][idx][id[2]] = val;
                }
            }
        } 
    });

    let dataSelects = ["id_attribute", "node_attribute", "node_coordinates", "coin_description", "layers_attribute", "layers_attribute_end", "layers_type", "layer_values"];
    $("#settings-section select").each(function() {
        let id = $(this).attr("id");
        let val = $(this).val();
        if (id.includes("range_filter")){
            id = id.split("-");
            if (id[1] == undefined){
                range_filter = val;
            } else if (id[1].includes("attribute")){
                settings.network_settings["filter_range_difference"][0][id[1]] = val;
            }
        } else if (id.includes("layer_values")){
            id = id.split("-");
            let idx = parseInt(id[1]);
            if (!isNaN(idx)){
                if (id[2] == "layer_values" && $("#layers_type").val() == "discrete"){
                    settings.network_settings["layers"][idx][id[2]] = val;
                }
            }
        } else if (id.includes("edge") && id.includes("attribute")){
            id = id.split("-");
            let idx = parseInt(id[1]);
            if (!isNaN(idx)){
                if (id[2] == "attribute"){
                    settings.network_settings["edgetypes"][idx][id[2]] = val;
                }
            } 
        } else if (id == "lat_attribute" || id == "lon_attribute"){
            if ($("#node_coordinates").val() == "csv"){
                settings.network_settings[id] = val;
            } else {
                settings.network_settings[id] = "";
            }
        } else if (dataSelects.includes(id)){
            settings.network_settings[id] = val;
        }
    });

    if (check_correctness && invalid_layers.size > 0){
        alert(`The defined range of layers '${[...invalid_layers].map(String).join(", ")}' are invalid. The minimum value is larger than the maximum value. So the layers will be ignored.`);
    }

    if (range_filter == "no"){
        settings.network_settings["filter_range_difference"] = [];
    }

    return settings;
}


export { initDataParams, getDataSettings, dataSettings }
