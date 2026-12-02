/**
 * @file Create network settings page for settings
 * @author Anna-Lena Buccoli
 */

import { createInputText, createDropdown, createInputNumber } from "./settings.js";

let numEdgetypes = 0;
let numLayers = 0;
let attributes = [];
let filterOpts = [];
let dataAvailable = false;


/**
 * Create page for network settings
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for network settings section
 */
function networkSettings(config, container){
    
    let htmlSection = `<h2 style='margin-bottom:8px'>Network settings for similarity networks</h2>
                        <div style="margin-bottom:16px">The following settings are general configurations related to similarity and multilayer networks.</div>`;

    htmlSection += createInputText(config, "network_settings", "run_name", "Customizable name for this network configuration", "");
    htmlSection += createDropdown(config, "network_settings", "similarity_measure", "Similarity measure", ["binarized", "brainerd-robinson", "cosine", "euclidean", "jaccard", "manhattan"], "cosine");
    htmlSection += createDropdown(config, "network_settings", "normalization", "Normalization of findings per node: Calculation with relative frequencies or absolute frequencies.", [true, false], true, {true:"Relative frequencies", false:"Absolute frequencies"});
    htmlSection += createInputNumber(config, "network_settings", "min_objects_per_node", "Minimum number of findings per node: Nodes with fewer objects are removed from the resulting network.", "1", "1", "10000", "1");
    htmlSection += createInputNumber(config, "network_settings", "edge_weight_threshold", "Minimum edge weight: Edges with lower weight are removed before metrics calculation. A value of 0.0 provides more precise results but requires longer computation time. So increase the value for large networks to improve performance.", "0.0", "0.0", "1.0", "0.01")
    htmlSection += createDropdown(config, "network_settings", "aggregated_layer_data", "Select whether the overall network (shown as 'X') should be calculated using only the aggregated data of the layers or based on the complete dataset. (Relevant only if the layers do not cover the whole dataset. If no layers are defined, the complete dataset is used.)", [true, false], true, {true:"Aggregated data", false:"Complete dataset"});
    htmlSection += createDropdown(config, "network_settings", "inter_layer_coupling", "Inter-layer edge coupling for multilayer network ('categorical': connect nodes across all layers. 'oridnal': connect nodes in consecutive layers. 'none': no edges between layers)", ["categorical", "ordinal", "none"], "categorical");
    htmlSection += createInputNumber(config, "network_settings", "n_perm", "Number of permutations for testing the significance of the layer correlations in multilayer similarity analysis", "1000", "0", "10000", "100");

    // Create checkbox sections to choose export formats
    let exportCheckboxes = {"network_export_format": "Export formats for network export (saved at the 'Network & SNA export' directory defined in Path-section)",
                            "sna_results_export_format": "Export formats for SNA metrics export (saved at the 'Network & SNA export' directory defined in Path-section)"};
    let exportCheckboxesOptions = {"network_export_format": ["json","csv","graphml","gexf","geojson"],
                            "sna_results_export_format": ["json","csv"]};
    
    for (let option in exportCheckboxes){
        let selectedOpt = "";
        if ("network_settings" in config){
            if (option in config.network_settings){
                selectedOpt = config.network_settings[option];
            }
        }
        let options = exportCheckboxesOptions[option];
        htmlSection += `<div class="settings-row">
                            <label for="${option}" style="margin-bottom:4px">${exportCheckboxes[option]}</label>`;
        for (let opt of options){
            let id = option + "_" + opt;
            let checked = "";
            if (selectedOpt.includes(opt)){
                checked = "checked";
            }
            htmlSection += `<div><input type="checkbox" id="${id}" data-export="true" data-key="${option}" value="${opt}" ${checked}>
                            <label for="${id}">${opt}</label></div>`;
        }
        htmlSection += `</div>`;
    }    
    $(container).html(htmlSection);
}


/**
 * Get user input from network settings
 * 
 * @param {boolean} remove_empty - Whether to remove fields which are not allowed to be empty for saving
 * @returns {Object} - Configuration object with network settings
 */
function getNetworkSettings(remove_empty=false){
    let inputNetworkSettings = {};
        
    $("#settings-section input").each(function() {
        let id = $(this).attr("id");
        let val = $(this).val();
        if (id == "edge_weight_threshold"){
            let val_num = parseFloat(val);
            if (!isNaN(val_num)){
                inputNetworkSettings[id] = val;
            }
        } else if ((id == "n_perm") || (id == "min_objects_per_node")){
            let val_num = parseInt(val);
            if (!isNaN(val_num)){
                inputNetworkSettings[id] = val;
            }
        } else if (id == "run_name"){
            inputNetworkSettings[id] = val;
        }
    });

    let networkSelects = ["similarity_measure", "normalization", "aggregated_layer_data", "inter_layer_coupling"];
    $("#settings-section select").each(function() {
        let id = $(this).attr("id");
        let val = $(this).val();
        if (networkSelects.includes(id)){
            inputNetworkSettings[id] = val;
        }
    });

    let networkExportSettings = [];
    let snaExportSettings = [];

    $("#settings-section input[data-export='true']").each(function() {
        if (this.checked){
            let key = $(this).data("key");
            let format = $(this).val();
            if (key == "network_export_format"){
                networkExportSettings.push(format);
            } else if (key == "sna_results_export_format"){
                snaExportSettings.push(format);
            }
        }
    })

    inputNetworkSettings["network_export_format"] = networkExportSettings;
    inputNetworkSettings["sna_results_export_format"] = snaExportSettings;

    return inputNetworkSettings;
}


export { networkSettings, getNetworkSettings }
