import { getRequest, postRequest } from "./utils.js"
import { fdGraph } from "./fdgraph.js"
import { initMap } from "./map.js"
import { similarity_fdGraph } from "./similarityNetworks/similarity_fdgraph.js"
import { loadNetworkStats, openRunInfo } from "./similarityNetworks/inspector.js"
import { openSettingsSna, reloadAttributes, getNewSettings, saveSettingsSna, checkSettingsConsistency } from "./settings/settings.js"
import { openLayerComparison, loadMultilayerAnalysis } from "./similarityNetworks/layer_comparison.js"
import { openMultilayerNetwork, openMultilayerLegend, reloadMultilayerNetwork, layerColors, checkedLayers } from "./similarityNetworks/multilayer_network.js"
import { downloadNetwork, downloadMapNetwork, downloadMultilayer } from "./download.js"
import { timeMap, initRunFilter } from "./init_tools.js"
import { getPathSettings } from "./settings/settings_paths.js"

let snaMetricsNode;

let snaMetricSection = (snaMetrics) => {
    let snaHtml = /*html*/`
    <label>${snaMetrics.num_edges.toFixed(2)}</label>
    <label class="sec"> degree</label>
    <label class="sep">|</label>
    <label>${snaMetrics.pagerank.toFixed(2)}</label>
    <label class="sec">pagerank</label>
    <label class="sep">|</label>
    <label>${snaMetrics.av_neighbor_degree.toFixed(0)}</label>
    <label class="sec">avg neighbor degree</label>
    <div class="line"></div>
    <label>${snaMetrics.degree_centrality.toFixed(2)}</label>
    <label class="sec">degree centrality</label><br>
    <label>${snaMetrics.betweenness_centrality.toFixed(2)}</label>
    <label class="sec">betweenness centrality</label><br>
    <label>${snaMetrics.closeness_centrality.toFixed(2)}</label>
    <label class="sec">closeness centrality</label>
    `;
    return snaHtml;
}

let openInspector = async (id) => {
    $("#inspector-container").show();
    $("#inspector-comparison-heading").show();
    $("#inspector-comparison").show();
    $("#inspector-heading").html(id);
    $("#inspector-comparison").html("");

    let clusterData = await getRequest("cluster", { clusterId: id });
    //console.log(clusterData);

    let snaMetrics = snaMetricsNode.find(d => d.node === id);
    let snaHtml = snaMetricSection(snaMetrics)
    $("#sna-section").html(snaHtml);

    $("#coin-section").html("");
    for (let fs in clusterData) {
        let sectionHtml = /*html*/`<h4 style="margin: 8px 0">${fs}</h4><div class="grid">`;
        for (let coin of clusterData[fs]) {
            sectionHtml += /*html*/`
                        <label class="sec flex coin-img-container">
                        <img class="coin-img" alt="${coin}" src="coinimg?id=${coin}&side=${id.split("_")[1]}">
                        <input type="checkbox" value="${coin}_${id.split("_")[1]}" name="compare-coins">${coin}
                        </label>
                    `;
        }
        sectionHtml += `</div>`;
        $("#coin-section").append(sectionHtml)
    }
}

let openInspectorFs = async (id) => {
    $("#inspector-container").show();
    $("#inspector-comparison-heading").show();
    $("#inspector-comparison").show();
    $("#inspector-comparison").html("");
    
    let fsData = await getRequest("findspot", { fs: id });
    let fsOsm = await getRequest("findspotosm", { fs: id });
    //console.log(fsData);

    $("#inspector-heading").html(`<a href="https://openstreetmap.org/${fsOsm}" target="_blank">${id}</a>`);

    let snaMetrics = snaMetricsNode.find(d => d.node === id);
    let snaHtml = snaMetricSection(snaMetrics)
    $("#sna-section").html(snaHtml);
    //console.log(snaMetrics);

    $("#coin-section").html("");
    for (let cluster in fsData) {
        let sectionHtml = /*html*/`<h4 style="margin: 8px 0">Coins of findspot in ${cluster}</h4><div class="grid">`;
        for (let coin of fsData[cluster]) {
            sectionHtml += /*html*/`
                        <label class="sec flex coin-img-container">
                        <img class="coin-img" alt="${coin}" src="coinimg?id=${coin}&side=${cluster.split("_")[1]}">
                        <input type="checkbox" value="${coin}_${cluster.split("_")[1]}" name="compare-coins">${coin}
                        </label>
                    `;
        }
        sectionHtml += `</div>`;
        $("#coin-section").append(sectionHtml)
    }
}

let openAnalysisDataPage = async () => {
    $("#analysis-data-container").show();

    const analysisList = [...await getRequest("analysislist", {})];
    //console.log(analysisList);
    $("#analysis-list").html("");
    for (let analysis of analysisList) {
        $("#analysis-list").append(/*html*/`
            <div class="list-item">
                <div class="flex">
                    <label class="file-name">${analysis[0]}</label>
                    <div class="flex" style="gap: 8px">
                        <label class="sec">RI</label>
                        <label style="width: 30px">${Math.round(analysis[1] * 100) / 100}</label>
                        <label class="sec">ARI</label>
                        <label style="color: hsl(${((analysis[2]) * 128)}, 100%, 40%); width: 30px">${Math.round(analysis[2] * 100) / 100}</label>
                        <label class="sec">AMI</label>
                        <label style="color: hsl(${((analysis[4]) * 128)}, 100%, 40%); width: 30px">${Math.round(analysis[4] * 100) / 100}</label>
                        <label><input type="radio" name="dataset-obverse" value="${analysis[0]}" ${analysis[3].includes("a") ? "checked" : ""}>Av</label>
                        <label><input type="radio" name="dataset-reverse" value="${analysis[0]}" ${analysis[3].includes("r") ? "checked" : ""}>Rv</label>
                    </div>
                </div>
                <div class="coinsperdie-chart"></div>
            </div>
            `);
    }
}

let loadGraphs = async () => {
    $("#graph-container").html("");
    let time = $("#time-control").val();
    time = timeMap[time];
    let avrv = $("#avrvfilter").val();
    let graphtype = $("#graphtype").val();
    let runId = $("#runId").val();
    if (graphtype == ""){
        runId = "";
    }
    let filterEdgeWeight = Number($("#edgeweight").val()) || 0;

    const graphData = await getRequest("graphdata", { filterTime: time, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId });
    if (graphData == 500) {
        alert(`Error: Filter ${avrv} ${time} not available because of an error in the SNA pipeline`);
        return;
    }

    snaMetricsNode = await getRequest("snametricsnode", { filterTime: time, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId })
    const snaMetricsEdge = await getRequest("snametricsedge", { filterTime: time, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId })
    const communities = await getRequest("communities", { filterTime: time, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId })

    try {
        if (graphtype == "_sim"){
            $("#graph-container").empty();
            let chart = similarity_fdGraph(graphData, snaMetricsNode, snaMetricsEdge, communities, filterEdgeWeight);
            $("#graph-container").prepend(chart);
        } else {
            let chart = fdGraph(graphData, snaMetricsNode, snaMetricsEdge, communities);
            $("#graph-container").html(chart);
        }
    } catch (RangeError) {
        console.log("Network does not exist. The SNA pipeline might not have been run for this filter.");
        $("#graph-container").html("");
    }

    initMap(graphData, snaMetricsNode, snaMetricsEdge, communities, graphtype, filterEdgeWeight);

    const activeTabId = document.querySelector(".tab.active")?.id;
    if (activeTabId !== "map-graph-btn") {
        $("#visualization-info").hide();
    }
}

// Delete the selected run
async function deleteFiles(runId){
    let graphtype = $("#graphtype").val()
    await postRequest("deleteRun",  JSON.stringify({filterGraphType: graphtype, filterRunId: runId }));
}


/**
- Event Handler
 */
$(() => {
    $("button#appearance").on("click", () => {
        $("body").toggleClass("white");
        $("button#appearance > i").toggleClass("fa-moon fa-sun");
    })

    $("button.tab").on("click", async (e) => {
        $("button.tab").removeClass("active");
        $(e.currentTarget).addClass("active");

        $("#main-pages").children().hide();
        if (e.currentTarget.id === "analysis-data-btn") {
            $("#inspector-container").hide();
            $("#filter-bar").hide();
            $("#visualization-info").hide();
            $("#network-stats").hide();
            $("#download-network").hide();
            $("#network-legend").hide();
            $("#toolbar").hide();
            $("#change-note").hide();
            $("#sna-check").hide();
            openAnalysisDataPage();
        } else if (e.currentTarget.id === "map-graph-btn") {
            $("#inspector-container").hide();
            $("#filter-bar").show();
            $("#network-legend").hide();
            $("#network-stats").show();
            $("#download-network").show();
            $("#toolbar").show();
            $("#map-container").show();
            loadGraphs();
        } else if (e.currentTarget.id === "force-graph-btn"){
            $("#inspector-container").hide();
            $("#filter-bar").show();
            $("#visualization-info").hide();
            $("#network-legend").hide();
            $("#network-stats").show();
            $("#download-network").show();
            $("#toolbar").show();
            $("#graph-container").show();
            loadGraphs();
        } else if (e.currentTarget.id === "multilayer-network-btn") {
            $("#inspector-container").hide();
            $("#filter-bar").show();
            $("#visualization-info").hide();
            $("#network-stats").hide();
            $("#download-network").show();
            $("#network-legend").show();
            $("#toolbar").show();
            openMultilayerNetwork();
        } else if (e.currentTarget.id === "multilayer-analysis-btn") {
            $("#inspector-container").hide();
            $("#filter-bar").hide();
            $("#visualization-info").hide();
            $("#network-stats").hide();
            $("#download-network").hide();
            $("#network-legend").hide();
            $("#toolbar").hide();
            $("#multilayer-check").hide();
            openLayerComparison();
         }
    })

    $("#analysis-list").on("click", ".list-item", (e) => {
        let name = $(e.currentTarget).find(".file-name")[0].innerHTML;
        if (name != "No cluster file"){
            if ($(e.currentTarget).find(".coinsperdie-chart").html() === "") {
                $(e.currentTarget).find(".coinsperdie-chart").html(`<img src="coinsperdiechart?file=${name}">`);
            } else {
                $(e.currentTarget).find(".coinsperdie-chart").html("")
            }
        }
    })

    $("#analysis-list").on("change", "input", (e) => {
        let key = e.currentTarget.name;
        if (e.currentTarget.value == "No cluster file"){
            let value = "";
            postRequest("configset", JSON.stringify({ key: key, value: value }));
        } else {
            let value = e.currentTarget.value;
            postRequest("configset", JSON.stringify({ key: key, value: value }));
        }
    })

    $("#sna-pipeline-settings").on("click", () => {
        $("#reload-sna-settings").hide();
        $("#warning-paths").hide();
        $("#warning-data").hide();
        $("#warning-filter").hide();
        $("#save-sna-settings").hide();
        openSettingsSna();
    })

    $("#reload-sna-settings").on("click", async () => {
        $("#save-sna-settings").hide();
        $("#reload-spinner").show();
        let settings = {};
        settings["paths"] = getPathSettings();
        settings["network_settings"] = {};
        let id_attr = $("#id_attribute").val();
        if (id_attr == null | id_attr == undefined | id_attr == ""){
            id_attr = "id";
        }
        settings["network_settings"]["id_attribute"] = id_attr;
        await saveSettingsSna(settings);
        await reloadAttributes();
        $("#reload-sna-settings").hide();
        $("#reload-spinner").hide();
        $("#warning-paths").hide();
        $("#warning-data").hide();
        $("#warning-filter").hide();
        openAnalysisDataPage();
    })
    
    $("#save-sna-settings").on("click", async () => {
        let settings = getNewSettings(true);
        await saveSettingsSna(settings);
        let consistency_check = checkSettingsConsistency(settings);
        $("#save-check").show();
        $("#change-note").show();
        $("#change-note").html("<label>Please start SNA pipeline to apply changes</label>");
        if (consistency_check != ""){
            $("#change-note").append(`<br><label>Warning: Please check the configuration.<br>
                <br>The following inconsistencies were identified:</label>
                <ul>${consistency_check}</ul><br>
                <label>The pipeline execution is possible, <br>but may not result in a functional network.</label>`);
        }
        openAnalysisDataPage();
    })

    $("#close-settings").on("click", () => {
        $("#reload-sna-settings").hide();
        $("#warning-paths").hide();
        $("#warning-data").hide();
        $("#warning-filter").hide();
        $("#save-sna-settings").hide();
        $("#settings-container").hide();
    })

    $("#network-stats").on("click", async () => {
        document.getElementById("close-inspector").click();
        loadNetworkStats();
    })

    $("#download-network").on("click", async () => {
        let time = $("#time-control").val();
        time = timeMap[time];
        let avrv = $("#avrvfilter").val();
        let runId = $("#runId").val() || "";
        let activeTab = document.querySelector('.tab.active');
        if (activeTab.id == "map-graph-btn"){
            let filename = `${time}_${avrv}${runId}`;
            downloadMapNetwork("network-map","map-background",filename);
        } else if (activeTab.id == "force-graph-btn"){
            let filename = `${time}_${avrv}${runId}`;
            downloadNetwork("network",filename,25);
        } else if (activeTab.id == "multilayer-network-btn"){
            let filename = `Multilayer_${avrv}${runId}`;
            downloadMultilayer("multilayer-network-container", filename, layerColors, checkedLayers);
        }
    })

    $("#network-legend").on("click", async () => {
        let activeTab = document.querySelector('.tab.active');
        if (activeTab.id == "multilayer-network-btn"){
            openMultilayerLegend();
        }
    })

    $("#start-multilayer-analysis").on("click", async () => {
        $("#multilayer-check").hide();
        $("#multilayer-spinner").show();
        let avrv = $("#avrvfilter-multilayer").val();
        let runId = $("#runId-multilayer").val();
        let graphtype = "_sim";
        const result = await getRequest("startmultilayeranalysis", { filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId});
        console.log(result);
        $("#multilayer-spinner").hide();
        $("#multilayer-check").show();
        loadMultilayerAnalysis();
    })
    
    $("#edgeweight").on("change", () => {
        let activeTab = document.querySelector('.tab.active');
        if (activeTab.id == "multilayer-network-btn"){
            reloadMultilayerNetwork();
        } else {
            loadGraphs();
        }
    })

    $("#start-sna").on("click", async (e) => {
        $("#sna-check").hide();
        $("#sna-spinner").show();
        $("#change-note").show().html("<label>Running SNA Pipeline...</label>");

        const result = await postRequest("snapipelineall", {});
        console.log(result);

        $("#sna-spinner").hide();

        const errors = (result && result.errors) ? result.errors : [];
        const warnings = (result && result.warnings) ? result.warnings : [];

        if (errors.length === 0 && warnings.length === 0) {
            $("#sna-check").show();
            $("#change-note").show().html(
                `<label style="color: #2e7d32;"><b>SNA Pipeline completed successfully.</b> No issues found with paths, CSV, or coordinates.</label>`
            );
        } else {
            if (errors.length === 0) {
                $("#sna-check").show();
            }
            let html = "";
            if (errors.length > 0) {
                html += `<label style="color: #c62828;"><b>Errors during network creation:</b></label><ul>`;
                errors.forEach(err => { html += `<li style="color: #c62828;">${err}</li>`; });
                html += `</ul>`;
            }
            if (warnings.length > 0) {
                html += `<label style="color: #ef6c00;"><b>Warnings / detected issues during network creation:</b></label><ul>`;
                warnings.forEach(warn => { html += `<li>${warn}</li>`; });
                html += `</ul>`;
            }
            $("#change-note").show().html(html);
        }

        await initRunFilter("#runId-container");
        await initRunFilter("#runId-multilayer-container");
        loadGraphs();
    })

    

    $("#graphtype").on("change", async () => {
        await initRunFilter("#runId-container");
        let activeTab = document.querySelector('.tab.active');
        if (activeTab.id == "multilayer-network-btn"){
            openMultilayerNetwork();
        } else {
            loadGraphs();
        }
        document.getElementById("close-inspector").click();
    })

    $("#close-inspector").on("click", () => {
        $("#inspector-container").hide();
    })


    $("#coin-section").on("change", "input[type=checkbox]", (e) => {
        let numChecked = $("#coin-section input[type=checkbox]:checked").length;
        if (numChecked > 2) {
            e.currentTarget.checked = false;
            return;
        }
        if (numChecked != 2) return;

        let coinId1 = $("#coin-section input[type=checkbox]:checked")[0].value.split("_")[0];
        let coinId2 = $("#coin-section input[type=checkbox]:checked")[1].value.split("_")[0];
        let side = $("#coin-section input[type=checkbox]:checked")[0].value.split("_")[1];
        let graphtype = $("#graphtype").val();
        let runId = $("#runId").val();
        $("#inspector-comparison").html(/*html*/`
            <img src="coinmatching?coinid1=${coinId1}&coinid2=${coinId2}&side=${side}&filterGraphType=${graphtype}&filterRunId=${runId}" class="matching-img">
            <br>
            <img src="coinmatching?coinid1=${coinId2}&coinid2=${coinId1}&side=${side}&filterGraphType=${graphtype}&filterRunId=${runId}" class="matching-img">
        `);
    })

    $(document).on("click","#delete-selected-run", async () => {
        let activeTab = document.querySelector('.tab.active');
        let runId = "";
        let runName = "";
        if (activeTab.id == "multilayer-analysis-btn"){
            runId = $("#runId-multilayer").val();
            runName = $("#runId-multilayer option:selected").text().trim();
        } else {
            runId = $("#runId").val();
            runName = $("#runId option:selected").text().trim();
        }
        if (runId == ""){
            return; 
        }
        let selectedRunId = runId.split("_")[1] + " " + runId.split("_")[2];
        const user_ok = confirm(`Networks and analysis results of this run '${runName}' [${selectedRunId}] will be deleted. Continue?`);

        if(user_ok){
            await deleteFiles(runId);
            await initRunFilter("#runId-container");
            await initRunFilter("#runId-multilayer-container");
        
            if (activeTab.id == "multilayer-network-btn"){
                openMultilayerNetwork();
            } else if (activeTab.id == "multilayer-analysis-btn"){
                loadMultilayerAnalysis();
            } else {
                loadGraphs();
            }
        }
        document.getElementById("close-inspector").click();
    })


    $(document).on("click","#info-selected-run", async () => {
        document.getElementById("close-inspector").click();
        let activeTab = document.querySelector('.tab.active');
        let runId = "";
        if (activeTab.id == "multilayer-analysis-btn"){
            runId = $("#runId-multilayer").val();
        } else {
        runId = $("#runId").val();
        }
        if (runId == ""){
            return; 
        }
        let graphtype = $("#graphtype").val();
        openRunInfo(graphtype, runId);
    })

})



/**
- Start Script
 */
$(async () => {
    await initRunFilter("#runId-container");
    await initRunFilter("#runId-multilayer-container");
    loadGraphs();
})



export { openInspector, openInspectorFs, loadGraphs }
