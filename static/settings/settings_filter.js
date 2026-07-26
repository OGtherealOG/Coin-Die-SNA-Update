/**
 * @file Create filter page for settings
 * @author Anna-Lena Buccoli
 */

let attributes = [];
let filterOpts = [];
let dataAvailable = false;

/**
 * Initialize data loaded from files
 * 
 * @param {boolean} initDataAvailable - Whether data attributes are available
 * @param {Object<string, string[]>} initFilterOpts - Keys are the names of the data attributes, values are lists of all values of this attribute
 * @returns {string[]} - List of all data attribute names
 */
function initFilterParams(initDataAvailable, initFilterOpts){
  
    dataAvailable = initDataAvailable;

    if (!dataAvailable){
        return [];
    }

    filterOpts = initFilterOpts;

    attributes = [];
    attributes = Object.keys(filterOpts).sort((a,b) => a.toLowerCase().localeCompare(b.toLowerCase()));
    for (let attr of attributes){
        if (Array.isArray(filterOpts[attr])){
            filterOpts[attr] = filterOpts[attr].flat();
        }
        filterOpts[attr] = filterOpts[attr].sort();
    }
    
    return attributes;
}


/**
 * Create page for filter
 * 
 * @param {Object} config - Configuration object
 * @param {string} container - ID of the container for filter section
 * @returns {void}
 */
async function filterSettings(config, container){
    
    let htmlSection = `<h3 id="warning-filter" style="display:none; color:red">Warning: Use 'Save & reload' to get the correct available options</h3>
                        <h2 style='margin-bottom:8px'>Filter for similarity networks</h2>`;
    if (!dataAvailable){
        htmlSection += `<label>Filter not available: Please check the paths to the data</label>`;
        $(container).html(htmlSection);
        return;
    }

    htmlSection += `<div style='margin-bottom:8px'>
                        <label>Use these filters to customize the data for the similarity and multilayer network calculation.
                            <ul>
                                <li>Each attribute of the data is displayed in the following list.
                                    By clicking on an attribute, all existing values of that attribute will be displayed.</li>
                                <li>Use the checkboxes to select the values by which the data should be filtered.
                                    Please note that at least one value must be selected for each attribute. 
                                    Otherwise, no data would remain.</li>
                                <li>The entry <b>"No value"</b> represents empty fields in the data.</li>
                                <li>The attribute <b>"type"</b> is based on the organization of the coin images.</li>
                                <li>The attributes <b>"dataset-obverse"</b> and <b>"dataset-reverse"</b> refers to the selected die study files.</li>
                            </ul>
                        </label>
                    </div>`;


    let definedFilters = getDefinedFilters(config);
    
    htmlSection += `<div id="filter-list" class="list"></div>`;
    
    $(container).html(htmlSection);
    
    loadFilterList("#filter-list", definedFilters);
}


/**
 * Returns the currently defined filters
 * 
 * @param {Object} config - Configuration object
 * @returns {Object} - Data attributes and values of selected filters
 */
function getDefinedFilters(config){
    let definedFilters = {};
    if ("network_settings" in config){
        if ("filter" in config.network_settings){
            for (let f of config.network_settings["filter"]){
                if (Array.isArray(f.values)){
                    definedFilters[f.attribute] = f.values.flat();
                } else {
                    definedFilters[f.attribute] = f.values;
                }
            }
        }
    }
    return definedFilters;
}


/**
 * Load the values for each attribute and check which are defined in the config
 * 
 * @param {string} container - ID of the container for the filter list
 * @param {Object} definedFilters - Data attributes and values of selected filters
 */
function loadFilterList(container, definedFilters){

    let htmlSection = "";
    
    for (let idx in attributes){  
        let attr = attributes[idx];
        let checkedAll = "";
        if (Object.keys(definedFilters).length === 0 | !Object.keys(definedFilters).includes(attr)){
            checkedAll = "checked";
        } else if (Object.keys(definedFilters).includes(attr)) {
            if (definedFilters[attr].length === 0){
                checkedAll = "checked";
            } else if (definedFilters[attr].length === filterOpts[attr].length){
                checkedAll = "checked";
            }
        } 

        let filterChoosen = "";
        if (checkedAll == ""){
            filterChoosen = " (" + definedFilters[attr].length + ")";
        }

        htmlSection += `<div class="list-item">
                            <div id="${idx}-toggle">
                                <h3>${attr} ${filterChoosen}</h3>
                            </div>
                            <div id="${idx}-select-list" style="display:none;">
                            <input id="filter-${idx}-all" type="checkbox" value="all" ${checkedAll}><label>Select all</label><br>`;
        for (let optIdx in filterOpts[attr]){
            let opt = filterOpts[attr][optIdx];
            let checked = checkedAll;
            if (definedFilters != {} & Object.keys(definedFilters).includes(attr) & definedFilters[attr] != []){
                if (definedFilters[attr].includes(String(opt))){
                    checked = "checked";
                }
            }
            if (String(opt) == ""){
                htmlSection += `<input id="filter-${idx}-${optIdx}" type="checkbox" value="null" ${checked}><label>No value</label><br>`;
            } else {
                htmlSection += `<input id="filter-${idx}-${optIdx}" type="checkbox" value="${opt}" ${checked}><label>${opt}</label><br>`;
            }
        }
        htmlSection += `</div></div>`;
    }

    $(container).html(htmlSection);
    
    for (let idx in attributes){
        let attr = attributes[idx];

        // Collapse and expand value list of an attribute
        $(`#${idx}-toggle`).on("click", () => {
            $(`#${idx}-select-list`).toggle()
        })
      
        // Select and deselct of 'Select all' button
        $(`#filter-${idx}-all`).on("click", (e) => {
            let config = getFilterSettings();
            definedFilters = getDefinedFilters(config);
            if (e.currentTarget.checked){
                definedFilters[attr] = [];
                loadFilterList("#filter-list",definedFilters);
                $(`#${idx}-select-list`).toggle();
            } else {
                definedFilters[attr] = [filterOpts[attr][0]];
                loadFilterList("#filter-list", definedFilters);
                $(`#${idx}-select-list`).toggle();
            }
            $("#save-check").hide();
        })

        // Select and deselect for each value
        // incl ensuring that at least one element is selected
        for (let optIdx in filterOpts[attr]){
            let lastElement = false;
            let opt = filterOpts[attr][optIdx];
            $(`#filter-${idx}-${optIdx}`).on("click", (e) => {
                if (Object.keys(definedFilters).includes(attr)) {
                    if (definedFilters[attr].length == 1){
                        lastElement = true;
                    }
                }
                let config = getFilterSettings();
                definedFilters = getDefinedFilters(config);
                if (e.currentTarget.checked){
                    if (Object.keys(definedFilters).includes(attr)) {
                        if (definedFilters[attr].length === filterOpts[attr].length){
                            definedFilters[attr] = [];
                        }
                    }
                } else {
                    if (lastElement){
                        definedFilters[attr] = [filterOpts[attr][0]];
                    } else if (!Object.keys(definedFilters).includes(attr)){
                        definedFilters[attr] = filterOpts[attr].filter(o => o !== opt);
                    } else if (Object.keys(definedFilters).includes(attr)){
                        if (definedFilters[attr].length === 0){
                            definedFilters[attr] = filterOpts[attr].filter(o => o !== opt);
                        } else {
                            definedFilters[attr] = definedFilters[attr].filter(o => o !== opt);
                        }
                    }
                }
                loadFilterList("#filter-list",definedFilters);
                $(`#${idx}-select-list`).toggle();
                $("#save-check").hide();
            })

        }
    }
}


/**
 * Get user input from filters
 * 
 * @param {boolean} remove_empty - Whether to remove fields which are not allowed to be empty for saving
 * @returns {Object} - Configuration object with selected filters
 */
function getFilterSettings(remove_empty=false){
    let settings = {};
    settings["network_settings"] = {};
    settings.network_settings["filter"] = [];

    let allSelected = [];
    let selectedOptions = {};

    
    $("#settings-section input").each(function() {
        let id = $(this).attr("id");
        let val = $(this).val();

       if (id.includes("filter")){
            id = id.split("-");
            if (this.checked & id[2] == "all"){
                allSelected.push(attributes[id[1]]);
            } else if (this.checked){
                if (val == "null"){
                    val = "";
                }
                if (Object.keys(selectedOptions).includes(attributes[id[1]])){
                    selectedOptions[attributes[id[1]]].push(val);
                } else {
                    selectedOptions[attributes[id[1]]] = [val];
                }
            }
            
        }
    });
    
    for (let attr of Object.keys(selectedOptions)){
        if (!allSelected.includes(attr)){
            settings.network_settings.filter.push({"attribute":attr, "values":selectedOptions[attr]});
        }
    }

    return settings;
}


export { initFilterParams, filterSettings, getFilterSettings }
