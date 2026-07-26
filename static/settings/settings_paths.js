/**
 * @file Create path input page for settings
 * @author Anna-Lena Buccoli
 */

import { createInputText } from "./settings.js";

// Path ids and description
let mapping_path = {"findspot_data": "Coin & findspot data - csv (required)",
                    "output_dir": "Die study cluster files - directory (optional)",
                    "images_obverse":"Coin images obverse - directory (optional)",
                    "images_reverse": "Coin images reverse - directory (optional)",
                    "die_ground_truth":"Die ground truth - csv (optional)",
                    "sna_output_directory": "Network & SNA export - directory (optional)"}

let changes = false;
let allFilled = true;


/**
 * Set the variable which indicates whether file paths have been changed
 * 
 * @param {boolen} newVal - whether file paths have been changed
 */
function setChanges(newVal){
    changes = newVal;
}


/**
 * Returns whether all required paths have been specified
 * 
 * @returns {boolean} - Whether all required paths have been specified
 */
function getAllFilled(){
    return allFilled;
}


/**
 * Create page for path definitions
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for path section
 */
function pathsSettings(config, container) {

    let htmlSection = `<h3 id="warning-paths" style="display:none; color:red">Warning: If paths or id attribute have been changed, use 'Save & reload' to get the correct options for further configurations.</h3>
                        <h2 style='margin-bottom:8px'>Paths</h2>
                        <div style='margin-bottom:8px'>
                            <label>Configure the paths for network calculation.
                            <ul>
                                <li>The csv file containing the coin and findspot data is required.</li>
                                <li>All files from the 'Die study cluster files' directory will be shown in the 'Analysis Data' selection list.</li>
                                <li>The images for obverse and reverse must be located in different directories.</li>
                            </ul>
                            All the data attributes from 'Coin & findspot data', selected die study files and coin images can be used for network calculation.
                            <label>
                        </div>`;

    // Create input text fields for path definitions
    for (let path in mapping_path) {
        htmlSection += createInputText(config, "paths", path, mapping_path[path], "");
    }

    $(container).html(htmlSection);

    checkChanges();
}


/**
 * If path fields are changed, check that all required fields have been filled 
 * and whether the attribtues need to be reloaded
 */
function checkChanges(){

    let require_reload = ["findspot_data","output_dir","images_obverse","images_reverse"];

    for (let path in mapping_path) {
        if (require_reload.includes(path)){
            $(`#${path}`).on("change", () => {
                setChanges(true);
                $(`#reload-sna-settings`).show();
                $('#warning-paths').show();
                $('#warning-data').show();
                $('#warning-filter').show();
            })
        }
        if (mapping_path[path].includes("required")){
            $(`#${path}`).on("change", (e) => {
                if (e.target.value === ""){
                    alert(`${mapping_path[path].split('-')[0]} is missing`)
                    $(`#reload-sna-settings`).hide();
                    $(`#save-sna-settings`).hide();
                } 
                checkRequired();
            })
        }
    }
}


/**
 * Show save buttons only if required fields have been filled in
 */
function checkRequired(){

    let requiredPaths = Object.keys(mapping_path).filter(p => mapping_path[p].includes("required"));
    allFilled = requiredPaths.every(p => $(`#${p}`).val() !== "");
    if (allFilled){
        $(`#save-sna-settings`).show();
        if (changes){
            $(`#reload-sna-settings`).show();
        }
    } else {
        $(`#save-sna-settings`).hide();
        $(`#reload-sna-settings`).hide();
    }
}


/**
 * Get user input from path settings
 * 
 * @param {boolean} remove_empty - Whether to remove fields which are not allowed to be empty for saving
 * @returns {Object} - Configuration object with paths
 */
function getPathSettings(remove_empty=false){
    let inputPathSettings = {};

    $("#settings-section input").each(function() {
        let id = $(this).attr("id");
        let val = $(this).val();
        if (Object.keys(mapping_path).includes(id)) {
            inputPathSettings[id] = val;
        }
    });

    return inputPathSettings;
}


export { pathsSettings, getPathSettings, setChanges, getAllFilled }
