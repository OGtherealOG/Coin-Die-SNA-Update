/**
 * @file Initialize tool bars
 * @author Anna-Lena Buccoli
 */

import { getRequest, postRequest } from "./utils.js"
import { loadMultilayerAnalysis } from "./similarityNetworks/layer_comparison.js"
import { openMultilayerNetwork } from "./similarityNetworks/multilayer_network.js"
import { loadGraphs } from "./main.js"

let timeMap = {};


/** 
 * Request runs of the selected graphtype and create the run filter
 * 
 * @param {string} container - ID of the element for the run filter
 * @returns {void}
 */
async function initRunFilter(container){
    let graphtype = $("#graphtype").val();
    if (graphtype == ""){
        $(container).html("");
        $("#filter-elements").hide();
        await initAvRvFilter("#avrvfilter-container", {});
        await initLayerFilter("#layer-filter-container", {});
    } else {
        $("#filter-elements").show();
        // Request the runs, create dropdown menu and buttons
        const all_runs = await getRequest("runs");
        if (all_runs["error"].length > 0){
            console.log(all_runs["error"])
        }
        let runs = all_runs["result"].sort();
        if (Object.keys(runs).length === 0){
            $(container).html("");
            console.log("No config files")
            await initAvRvFilter("#avrvfilter-multilayer-container", {});
            await initAvRvFilter("#avrvfilter-container", {});
            await initLayerFilter("#layer-filter-container", {});
            return;
        }
        let name = container.replace("#","").replace("-container","");
        let htmlSection = `<label>Configurations:</label>
                            <select id="${name}" name="${name}" style="width: auto; min-width: fit-content; padding-right:30px">`;
        for (let run of runs){
            let runId = run.replace("config","").replace(graphtype,"");
            let runConfig = await getRequest("configfile", { filterGraphType : graphtype, filterRunId: runId } );
            let runName = run.replace("config","").replace(graphtype,"").replace("_", " ");
            if ("network_settings" in runConfig){
                if ("run_name" in runConfig.network_settings){
                    runName = runConfig.network_settings["run_name"].trim();
                }
            }
            htmlSection += `<option value="${runId}">${runName}</option>`;
        }
        htmlSection += `</select>`;
        htmlSection += `<i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; top: 0px; pointer-events: none;"></i>`;
        htmlSection +=  `<button class="plain" id="info-selected-run" style="position: relative; right:10px; margin-right:4px">
                            <i class="fa-solid fa-info" style="position:relative;"></i>
                        </button>`;
        htmlSection +=  `<button class="plain" id="delete-selected-run" style="position: relative; right:10px">
                            <i class="fa-solid fa-trash" style="position:relative;"></i>
                        </button>`;
       
        $(container).html(htmlSection);

        // Load config of the selected run and load edge type selection
        let runId = $("#runId").val();
        const configFile = await getRequest("configfile", { filterGraphType: graphtype, filterRunId: runId });
        
        await initAvRvFilter("#avrvfilter-multilayer-container", configFile);
        await initAvRvFilter("#avrvfilter-container", configFile);
        await initLayerFilter("#layer-filter-container", configFile);
    
        // Reload edge type selection and graph on run change
        $("#runId").on("change", async () => {
            let graphtype = $("#graphtype").val();
            let runId = $("#runId").val();
            const configFile = await getRequest("configfile", { filterGraphType: graphtype, filterRunId: runId })
            await initAvRvFilter("#avrvfilter-container", configFile);
            await initLayerFilter("#layer-filter-container", configFile);

            let activeTab = document.querySelector('.tab.active');
            if (activeTab.id == "multilayer-network-btn"){
                openMultilayerNetwork();
            } else {
                loadGraphs();
            }   
            if ($("#inspector-container").is(":visible")){
                $("#inspector-container").hide();
            } 
        })

        $("#runId-multilayer").on("change", async () => {
            let graphtype = "_sim";
            let runId = $("#runId-multilayer").val();
            const configFile = await getRequest("configfile", { filterGraphType: graphtype, filterRunId: runId })
            await initAvRvFilter("#avrvfilter-multilayer-container", configFile);
            $("#multilayer-check").hide();
            loadMultilayerAnalysis();
        })
    }
}


/** 
 * Create dropdown menu to switch between edge types/bipartite graphs
 * 
 * @param {string} container - ID of the element for the edge types
 * @param {Object} config - Configuration object
 * @returns {void}
 */
async function initAvRvFilter(container, config) {
    let graphtype = $("#graphtype").val();
    if (graphtype == ""){
        config = {"network_settings":{"edgetypes":[
            {"id": "", "display_name": "Av + Rv"},
            {"id": "a", "display_name": "Av"},
            {"id": "r", "display_name": "Rv"}
            ]}};
    }
    if (Object.keys(config).length == 0){
        $(container).html("");
        return;
    }
    let edgetypes = config.network_settings.edgetypes;

    let name = container.replace("#","").replace("-container","");
    let htmlSection = `<select id="${name}" name="${name}" style="width: auto; min-width: fit-content; padding-right:35px">`;
    for (let edge of edgetypes){
        htmlSection += `<option value="${edge["id"]}">${edge["display_name"]}</option>`;
    }
    htmlSection += `</select>`;
    if (container.includes("multilayer")){
        htmlSection += `<i class="fa-solid fa-chevron-down" style="position: relative; right: 25px; pointer-events: none;"></i>`;
    } else {
        htmlSection += `<i class="fa-solid fa-chevron-down" style="position: absolute; right: 15px; top: 7px; pointer-events: none;"></i>`;
    }
    $(container).html(htmlSection);

    $("#avrvfilter").on("change", (e) => {
        let activeTab = document.querySelector('.tab.active');
        if (activeTab.id == "multilayer-network-btn"){
            openMultilayerNetwork();
        } else {
            loadGraphs();
            if ($("#inspector-container").is(":visible")){
                $("#inspector-container").hide();
            }
        }
    })

    $("#avrvfilter-multilayer").on("change", () => {
        $("#multilayer-check").hide();
        loadMultilayerAnalysis();
    }) 
}


/** 
 * Creates a slider for the layer selection
 * 
 * @param {Object<number, string>} times - Defines a number for each layer
 * @returns {string} - HTML string
 */
function createLayerSlider(times){
    let htmlSection = `<div class="flex" style="font-size: 10px; justify-content: space-around; line-height: 1;">`;
    for (let i of Object.values(times)){
        htmlSection += `<label>${i}</label>`;
    }
    htmlSection += `</div>
                    <div>
                    <input type="range" id="time-control" name="time" list="times" min="0" max="${Object.keys(times).length-1}" step="1"
                    value="0" style="width:210px;">
                    <datalist id="times">`;
    for (let i of Object.keys(times)){
        htmlSection += `<option>${i}</option>`;
    }
    htmlSection += `</datalist></div>`;

    return htmlSection;
}


/** 
 * Creates a dropdown menu for the layer selection
 * 
 * @param {Object<number, string>} times - Defines a number for each layer
 * @returns {string} - HTML string
 */
function createLayerDropdown(times){
    let htmlSection = "";

    htmlSection += `<div style="position:relative;">
                    <label>Layer:</label>
                    <select id="time-control" style="width:auto; min-width:fit-content; padding-right:35px">`;

    for (let i of Object.keys(times)){
        htmlSection += `<option value=${i}>${times[i]}</option>`;
    }

    htmlSection += `</select>
                    <i class="fa-solid fa-chevron-down" style="position: absolute; right: 15px; top: 7px; pointer-events: none;"></i>
                    </div>`;
    return htmlSection;
}

/** 
 * Create dropdown menu or slider to switch between layers/coin types
 * 
 * @param {string} container - ID of the element for the layer selection
 * @param {Object} config - Configuration object
 * @returns {void}
 */
async function initLayerFilter(container, config){
    if (Object.keys(config).length == 0){
        timeMap = {};
    }

    let graphtype = $("#graphtype").val();
    if (graphtype == ""){
        timeMap = { 0: "X", 1: "A", 2: "B", 3: "C", 4: "D", 5: "E", 6: "F", 7: "G", 8: "H", 9: "P", 10: "U"};
    } else {
        if ("network_settings" in config){
            if ("layers" in config.network_settings){
                timeMap = { 0: "X"}
                for (let i = 0; i < config.network_settings.layers.length; i++){
                    timeMap[i+1] = config.network_settings.layers[i].layer_name;
                }
            }
        }
    }

    if (Object.keys(timeMap).length == 0){
        $(container).html("");
        return;
    }
        
    let htmlSection = "";
    if (Object.values(timeMap).every(i => i.length === 1) && Object.keys(timeMap).length <= 15 && Object.keys(timeMap).length > 1){
        htmlSection = createLayerSlider(timeMap);
    } else {
        htmlSection = createLayerDropdown(timeMap);
    }

    $(container).html(htmlSection);

    $("#time-control").on("change", () => {
        let activeTab = document.querySelector('.tab.active');
        if (activeTab.id == "map-graph-btn" || activeTab.id == "force-graph-btn"){
            loadGraphs();
        }
        if ($("#inspector-container").is(":visible")){
            $("#inspector-container").hide();
        }
    })

}

export { timeMap, initRunFilter }
