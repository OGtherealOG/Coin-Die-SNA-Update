/**
 * @file Functions to create baisc elements for settings and save settings
 * @author Anna-Lena Buccoli
 */

import { getRequest, postRequest } from "../utils.js";
import { getAllFilled, getPathSettings, pathsSettings, setChanges } from "./settings_paths.js";
import { getNetworkSettings, networkSettings } from "./settings_network.js";
import { initFilterParams, getFilterSettings, filterSettings } from "./settings_filter.js";
import { initDataParams, getDataSettings, dataSettings } from "./settings_data.js";

let attributes = [];
let filterOpts = [];
let dataAvailable = false;

/**
 * Create a dropdown selection for a specific config parameter
 * 
 * @param {Object} config - Configuration object
 * @param {string} configSection - Name of a section in the config object
 * @param {string} option - Name of a config parameter
 * @param {string} description - Description to explain the parameter
 * @param {string[]} dropdownOptions - List of dropdown options
 * @param {string} defaultVal - Default value from dropdown options
 * @param {Object} dropdownOptionsText - Replace text for dropdown options if dropdownOptions contains a keys 
 * @returns {string} - HTML string with dropdown element
 */
function createDropdown(config, configSection, option, description, dropdownOptions, defaultVal, dropdownOptionsText=undefined){

    let htmlSection = "";
    let selectedOpt = defaultVal;
    if (configSection in config){
        if (option in config[configSection]){
            selectedOpt = config[configSection][option];
        }
    }

    let options = dropdownOptions.map(opt => `<option value="${opt}" ${selectedOpt === opt ? "selected" : ""}>${dropdownOptionsText == undefined ? opt : dropdownOptionsText[opt]}</option>`).join("");
    htmlSection += `<div class="settings-row">
                        <label for="${option}" style="margin-bottom:4px">${description}</label>
                        <div style="padding: 0 4px; width: 100%; position: relative;">
                            <select id="${option}">
                                ${options}
                            </select>
                            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>
                        </div>
                    </div>`;
    
    return htmlSection;
}


/**
 * Create a multi-select dropdown selection for a specific config parameter
 * 
 * @param {Object} config - Configuration object
 * @param {string} configSection - Name of a section in the config object
 * @param {string} option - Name of a config parameter
 * @param {string} description - Description to explain the parameter
 * @param {string[]} dropdownOptions - List of dropdown options
 * @param {string} defaultVal - Default value from dropdown options
 * @returns {string} - HTML string with multi-select dropdown element
 */
function createDropdownMultiple(config, configSection, option, description, dropdownOptions, defaultVal){
    let htmlSection = "";
    let selectedOpt = defaultVal;
    if (configSection in config){
        if (option in config[configSection]){
            selectedOpt = config[configSection][option];
        }
    }

    let options = dropdownOptions.map(opt => `<option value="${opt}" ${selectedOpt.includes(opt) ? "selected" : ""}>${opt}</option>`).join("");
    htmlSection += `<div class="settings-row">
                        <label for="${option}" style="margin-bottom:4px">${description}</label>
                        <div style="padding: 0 4px; width: 100%; position: relative;">
                            <select class="js-example-basic-multiple" name="${option}[]" id="${option}" multiple="multiple">
                                ${options}
                            </select>
                            <i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>
                        </div>
                    </div>`;

    return htmlSection;
}


/**
 * Initialize the multi-select dropdown
 */
function initMultiselect(){
     $(".js-example-basic-multiple").select2({
        width:"90%"
    })
}


/**
 * Create an input number field
 * 
 * @param {Object} config - Configuration object
 * @param {string} configSection - Name of a section in the config object
 * @param {string} option - Name of a config parameter
 * @param {string} description - Description to explain the parameter
 * @param {string} defaultVal - Default value
 * @param {string} min - Minimum value
 * @param {string} max - Maximum value
 * @param {string} step - Size for steps
 * @returns {string} - HTML string with number input element
 */
function createInputNumber(config, configSection, option, description, defaultVal, min, max, step){
    let htmlSection = "";
    let value = defaultVal;
    if (configSection in config){
        if (option in config[configSection]){
            value = config[configSection][option];
        }
    }
    htmlSection += `<div class="settings-row" data-path="${option}">
                    <label for="${option}" style="margin-bottom:4px">${description}</label>
                    <input type="number" min="${min}" max="${max}" step="${step}" value="${value}" id="${option}" style="width:35%"></div>
                    </div>`;
    return htmlSection;
}


/**
 * Create an input text field
 * 
 * @param {Object} config - Configuration object
 * @param {string} configSection - Name of a section in the config object
 * @param {string} option - Name of a config parameter
 * @param {string} description - Description to explain the parameter
 * @param {string} defaultVal - Default value from dropdown options
 * @returns {string} - HTML string with text input element
 */
function createInputText(config, configSection, option, description, defaultVal){
    let htmlSection = "";
    let value = defaultVal;
    if (configSection in config){
        if (option in config[configSection]){
            value = config[configSection][option];
        }
    }
    htmlSection += `<div class="settings-row" data-path="${option}">
                    <label for="${option}" style="margin-bottom:4px">${description}</label>
                    <input type="text" value="${value}" id="${option}" style="width:100%"></div>
                    </div>`;
    return htmlSection;
}


/**
 * Create settings container
 */
async function openSettingsSna() {
    $("#settings-container").show();
    $("#settings-heading").show();

    const config = await getRequest("config");

    $("#settings-tabbar").html("");
    $("#settings-section").html("");

    let htmlTabSection = `<div id="tabbar">
                            <div class="flex">
                            <button class="tab active" id="tab-paths">Paths</button>
                            <button class="tab" id="tab-data">Data attributes</button>
                            <button class="tab" id="tab-filter">Filter</button>
                            <button class="tab" id="tab-network">Network settings</button>
                            </div>
                        </div>`;
    $("#settings-tabbar").append(htmlTabSection);

    let htmlSection = `<div id="paths-setting-section"></div>
                        <div id="data-setting-section" style="display:none;"></div>
                        <div id="filter-setting-section" style="display:none;"></div>
                        <div id="network-setting-section" style="display:none;"></div>`;

    $("#settings-section").html(htmlSection);

    $("#tab-paths").on("click", async () => {
        $("#tab-paths").addClass("active");
        $("#tab-data").removeClass("active");
        $("#tab-filter").removeClass("active");
        $("#tab-network").removeClass("active");
        $("#paths-setting-section").show();
        $("#data-setting-section").hide();
        $("#filter-setting-section").hide();
        $("#network-setting-section").hide();
    })

    $("#tab-data").on("click", async () => {
        $("#tab-data").addClass("active");
        $("#tab-paths").removeClass("active");
        $("#tab-filter").removeClass("active");
        $("#tab-network").removeClass("active");
        $("#paths-setting-section").hide();
        $("#data-setting-section").show();
        $("#filter-setting-section").hide();
        $("#network-setting-section").hide();
    })

    $("#tab-filter").on("click", async () => {
        $("#tab-data").removeClass("active");
        $("#tab-paths").removeClass("active");
        $("#tab-filter").addClass("active");
        $("#tab-network").removeClass("active");
        $("#paths-setting-section").hide();
        $("#data-setting-section").hide();
        $("#filter-setting-section").show();
        $("#network-setting-section").hide();
    })

    $("#tab-network").on("click", async () => {
        $("#tab-network").addClass("active");
        $("#tab-paths").removeClass("active");
        $("#tab-filter").removeClass("active");
        $("#tab-data").removeClass("active");
        $("#paths-setting-section").hide();
        $("#data-setting-section").hide();
        $("#filter-setting-section").hide();
        $("#network-setting-section").show();
    })

    
    pathsSettings(config, "#paths-setting-section");
    networkSettings(config, "#network-setting-section");

    filterOpts = [];
    filterOpts = await getRequest("filteroptions");
    
    if (filterOpts !== null && Object.keys(filterOpts).length > 0){
        for (let i in filterOpts){
            filterOpts[i] = filterOpts[i].map(String);
        }
        dataAvailable = true;
    } else {
        dataAvailable = false;
    }

    attributes = await initFilterParams(dataAvailable, filterOpts);
    await initDataParams(dataAvailable, filterOpts, attributes);

    await filterSettings(config, "#filter-setting-section");
    await dataSettings(config, "#data-setting-section");

    initMultiselect(); 

    if (getAllFilled){
        $("#save-sna-settings").show();
    }
    $("#save-check").hide();

    $('select').on('change', function() {
        $("#save-check").hide();
    });
    $('input').on('change', function() {
        $("#save-check").hide();
    });
}


/**
 * Reload data attributes (e.g. after saving new paths)
 */
async function reloadAttributes(){

    const config = await getRequest("config");
    filterOpts = [];
    filterOpts = await getRequest("filteroptions");

    if (filterOpts !== null && Object.keys(filterOpts).length > 0){
        dataAvailable = true;
    } else {
        dataAvailable = false;
    }
    attributes = await initFilterParams(dataAvailable, filterOpts);
    await initDataParams(dataAvailable, filterOpts, attributes);
    
    await filterSettings(config, "#filter-setting-section");
    await dataSettings(config, "#data-setting-section");

    initMultiselect();
    if (getAllFilled){
        $("#save-sna-settings").show();
    }
    $("#save-check").hide();
    setChanges(false);
}


/**
 * Check attribute configuration for logical consistency
 * 
 * @param {Object} settings - Configuration object (new settings)
 * @returns {string} - HTML string with messages for inconsistency
 */
function checkSettingsConsistency(settings){

    let htmlSection = "";
    let edge_attributes = [];
    
    if ("network_settings" in settings){
        if ("edgetypes" in settings["network_settings"]){
            if (settings.network_settings["edgetypes"].length < 1){
                htmlSection += "<li>No edge types have been defined.</li>";
            }
            for (let edge of settings.network_settings["edgetypes"]){
                edge_attributes.push(...edge["attribute"]);
            }
        }
        if ("node_attribute" in settings["network_settings"]) {
            if (edge_attributes.includes(settings["network_settings"]["node_attribute"])){
                htmlSection += "<li>The node attribute is included in an edge type.</li>";
            }
        }
        if ("layers_attribute" in settings["network_settings"] && "layers" in settings["network_settings"]){
            if (edge_attributes.includes(settings["network_settings"]["layers_attribute"]) && settings.network_settings["layers"].length > 0){
                htmlSection += "<li>The layers attribute is included in an edge type.</li>";
            }
        } 
        if ("layers_attribute_end" in settings["network_settings"]){
            if (settings.network_settings["layers_attribute_end"] != "" && settings.network_settings["layers_type"] != "continuous"){
                htmlSection += "<li>The layer end attribute is only used for continuous layers.</li>";
            }
            if (settings.network_settings["layers_attribute_end"] == settings.network_settings["layers_attribute"]){
                htmlSection += "<li>Layer start and end attribute are the same.</li>";
            }
        }
        if ("node_attribute" in settings["network_settings"] && "layers_attribute" in settings["network_settings"] && "layers" in settings["network_settings"]){
            if (settings["network_settings"]["node_attribute"] == settings["network_settings"]["layers_attribute"] && settings.network_settings["layers"].length > 0){
                htmlSection += "<li>Node and layer attribute are the same.</li>";
            }
        }
    }
    
    return htmlSection;
}


/**
 * Get user input from settings
 * 
 * @param {boolean} remove_empty - Whether to remove fields which are not allowed to be empty for saving
 * @returns {Object} - Configuration object
 */
function getNewSettings(remove_empty=false){

    let settings = {};
    settings["paths"] = getPathSettings();
    settings["network_settings"] = {...getNetworkSettings(), 
                                    ...getDataSettings(true)["network_settings"],
                                    ...getFilterSettings()["network_settings"]}

    
    if (remove_empty && dataAvailable){
        let complete_defined_layers = [];
        for (let layer of settings.network_settings.layers){
            if (layer["layer_name"] != "" && layer["layer_values"].length > 0){
                complete_defined_layers.push(layer);
            }
        }
        settings.network_settings.layers = complete_defined_layers;

        let complete_defined_edges = [];
        for (let edge of settings.network_settings.edgetypes){
            if (edge["display_name"] != "" && edge["attribute"].length > 0){
                complete_defined_edges.push(edge);
            }
        }
        settings.network_settings.edgetypes = complete_defined_edges;
    }

    return settings;
}


/**
 * Compare new config with existing and save changes
 * 
 * @param {Object} newConfig - Configuration object
 */
async function saveSettingsSna(newConfig) {

    const config = await getRequest("config");

    for (let path in newConfig.paths){
        if (path == "findspot_data" && newConfig.paths[path] == ""){
            continue;
        }
        if (newConfig.paths[path] != config.paths[path]){
            await postRequest("configset", JSON.stringify({ key: path, value: newConfig.paths[path] }));
        }
    }

    // If files with data couldn't be loaded, don't save these settings
    let settingsDataAvailable = ["edgetypes", "id_attribute", "coin_description", 
                                "node_attribute", "node_coordinates", "lat_attribute", "lon_attribute",
                                "layers_attribute", "layers_attribute_end", "layers_type", "layers", 
                                "filter", "filter_range_difference"];
    for (let setting in newConfig.network_settings){
        if ((!dataAvailable) && settingsDataAvailable.includes(setting)){
            continue;
        }
        if ("network_settings" in config){
            if (newConfig.network_settings[setting] != config.network_settings[setting]){
                await postRequest("configsetNetwork", JSON.stringify({ key: setting, value: newConfig.network_settings[setting] }));
            }
        } else {
            await postRequest("configsetNetwork", JSON.stringify({ key: setting, value: newConfig.network_settings[setting] }));
        }
    }
}


export { openSettingsSna, reloadAttributes, getNewSettings, saveSettingsSna, checkSettingsConsistency, createInputText, createInputNumber, createDropdown, createDropdownMultiple, initMultiselect }
