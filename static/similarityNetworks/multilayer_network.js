/**
- @file Create a 3d visualization of a multilayer network
- @author Anna-Lena Buccoli
 */
import { getRequest } from "../utils.js";
import { openInspectorFs } from "./inspector.js";

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';

let layers_attribute_config = "";
let layers_config = [];
let layers_type_config = "";
let hasCoordinates = null;
let nodesRandomPos = new Map();
let checkedLayers = [];
let layerColors = new Map();
let layerZPositions = new Map();
let layerSpacing = 70; // Default distance between layers in z-direction
let showNodeLabels = false; // Whether node labels should be displayed
let currentMultilayerMinWeight = 0;


/**
- Get or generate random positions for nodes without GPS coordinates
- 
- @param {Object} data - Network data
- @returns {Object} - Network data with coordinates for each node
 */
function generateRandomCoords(data){
    data.nodes.forEach(n => {
        if (!("lat" in n && "lon" in n)){
            if (!nodesRandomPos.has(n.node_name)) {
                let x = Math.random() * (50 - 45) + 45;
                let y = Math.random() * (30 - 5) + 5;
                nodesRandomPos.set(n.node_name, [x,y]);
                n.lat = x;
                n.lon = y;
            } else {
                let pos = nodesRandomPos.get(n.node_name);
                n.lat = pos[0];
                n.lon = pos[1];
            }
        }
    })
    return data;
}


/**
- Scale positions for nodes
- 
- @param {Object} data - Network data
- @returns {Object} - Network data with scaled node positions
 */
function scaleCoords(data){

    let minLat = Math.min(...data.nodes.map(d => d.lat));
    let minLon = Math.min(...data.nodes.map(d => d.lon));
    let maxLat = Math.max(...data.nodes.map(d => d.lat));
    let maxLon = Math.max(...data.nodes.map(d => d.lon));
    let latRange = maxLat - minLat;
    let lonRange = maxLon - minLon;
    let maxRange = Math.max(latRange, lonRange);
    let posScale = 750 / (maxRange || 1);

    data.nodes.forEach(n => {
        if ("lat" in n && "lon" in n){
            n.lat = (n.lat - minLat) * posScale;
            n.lon = (n.lon - minLon) * posScale;
        }
    })
    return data;
}


/**
- Open multilayer network container and load the 3D visualization
 */
async function openMultilayerNetwork() {
    $("#multilayer-network-container").show();
    $("#multilayer-network-container").html("");
    layerColors.clear();
    layerZPositions.clear();
    layerSpacing = 70;
    currentMultilayerMinWeight = Number($("#edgeweight").val()) || 0;

    let data = await loadMultilayerNetwork();
    if (data){
        checkedLayers = [...new Set(data.nodes.map(n => n.layer))];
        hasCoordinates = data.nodes.some(n => "lat" in n && "lon" in n);
        data = generateRandomCoords(data);
        data = scaleCoords(data);
        showNetwork(data);
        
    }
}


/**
- Load 3d visualization of the network
- 
- @param {Object} data - Network data
 */
function showNetwork(data){
    const container = document.getElementById("multilayer-network-container");
    $(container).show();
    $(container).html("");

    let width = container.clientWidth;
    let height = container.clientHeight;

    let network = create3DNetwork(data, currentMultilayerMinWeight, width, height);
    container.appendChild(network.canvas);
    container.appendChild(network.filterPanel);
}


/**
- Reload network visualization
 */
async function reloadMultilayerNetwork(){
    let data = await loadMultilayerNetwork();
    if (data){
        hasCoordinates = data.nodes.some(n => "lat" in n && "lon" in n);
        data = generateRandomCoords(data);
        data = scaleCoords(data);
        showNetwork(data);
    }
}


/**
- Open network legend container
 */
async function openMultilayerLegend(){

    $("#inspector-container").show();
    $("#inspector-comparison-heading").hide();
    $("#inspector-comparison").hide();

    $("#inspector-heading").html(`<a>Network legend & settings</a>`);
    $("#sna-section").html("");
    $("#coin-section").html("");


    let htmlSection = `<label>This multilayer network is based on the selected data and configuration.
                            Each layer is a network with the selected attribute as nodes and edges calculated based on the similarity of the nodes according to the selected attributes.
                            The edges between layers connect the same nodes between the layers.
                            Intra-layer edges with low weights are displyed with less intensity, while those with high weights are displayed with greater intensity.
                            <ul>
                            <li><b>Click on i</b> next to the selected run (left menu bar) to see more details about the data and configuartion.</li>
                            <li>Use the cursor to <b>zoom</b> (scroll), <b>rotate</b> (left mouse) or <b>move</b> (right mouse or shift + left mouse) the network.</li>
                            <li><b>Click on a node</b> to inspect that node's metrics and coins at the selected layer.</li>
                            <li>To inspect a single layer, go to "Force Graph" or "Map View" and select the layer using the slider at the top.</li>
                            <li>The following list shows which layer is represented by which color. Use the checkboxes to <b>show or hide</b> layers.</li>
                            <li><b>Change the spacing</b> between the layers under "Layers distance". Set it to 0 so that the layers overlap.</li>
                            </ul>
                        </label>
                        <div class="line"></div>`;

    let data = await loadMultilayerNetwork();
    if (data){
        htmlSection += `<div><h3 style="margin-bottom:10px">Layers of attribute '${layers_attribute_config}'</h3>`;
       for (let l of layers_config){
            let color = layerColor(l["layer_name"]).getStyle();
            let checked = "";
            if (checkedLayers.includes(l["layer_name"])){
                checked = "checked";
            }
            htmlSection += `<div><input type="checkbox" id="layer-${l["layer_name"]}" value="${l["layer_name"]}" ${checked}><label style="color:${color};">Layer "${l["layer_name"]}"</label> <br> <div style="margin-left:20px; margin-bottom:8px">`;
            if (layers_type_config == "continuous"){
                htmlSection += `<label>Range: ${l["layer_values"][0]} to ${l["layer_values"][1]}</label>`;
            } else {
                htmlSection += `<label>Values: ${l["layer_values"].map(v => v != "" ? v : "No value")}</label>`;
            }
            htmlSection += `</div></div>`;
        }
    
        htmlSection += `</div>
                        <div class="line"></div>
                        <div><h3>Node labels</h3><br>
                        <label><input type="checkbox" id="show-node-labels" ${showNodeLabels ? "checked" : ""}> Show node labels</label></div>
                        <div class="line"></div>
                        <div><h3>Layers distance</h3><br>
                        <input type="number" min="0" max="200" step="1" value="${layerSpacing}" id="layer-space"></div>
                        <div style="margin-top:20px; margin-bottom:20px"><button class="primary" id="save-multilayer-settings">Save</button></div>`;

        $("#sna-section").html(htmlSection);
    }

    $("#save-multilayer-settings").on("click", async (e) => {
        checkedLayers = [];
        $("#sna-section input").each(function() {
            if (this.checked && this.id !== "show-node-labels"){
                let showSelectedLayer = $(this).val();
                checkedLayers.push(showSelectedLayer);
            }
        })
        layerZPositions.clear();

        showNodeLabels = $("#show-node-labels").is(":checked");

        let newSpace = $("#layer-space").val();
        if (newSpace){
            layerSpacing = newSpace;
        }

        data = generateRandomCoords(data);
        data = scaleCoords(data);
        showNetwork(data);
    })
}


/**
- Open node inspector for a selected node
- 
- @param {Object} nodeData - Data of a selected node
 */
async function openInspectorMultilayer(nodeData) {

    let time = nodeData.layer;
    let avrv = $("#avrvfilter").val();
    let graphtype = $("#graphtype").val();
    let runId = $("#runId").val();

    const snaMetricsNode = await getRequest("snametricsnode", { filterTime: time, filterAvRv: avrv, filterGraphType: graphtype, filterRunId: runId })

    openInspectorFs(nodeData.id, nodeData, snaMetricsNode, hasCoordinates);
}


/**
- Request the data of the selected network
- 
- @returns {Object} nodeData - Data of a selected node
 */
async function loadMultilayerNetwork() {

    let avrv = $("#avrvfilter").val();
    let graphType = $("#graphtype").val();
    let runId = $("#runId").val();

    let data = await getRequest("multilayernetwork", { filterAvRv: avrv, filterGraphType: graphType, filterRunId: runId })
    if (JSON.stringify(data) == "{}"){
        $("#visualization-info").html("<label style='padding:4px'>Multilayer network not found. There may be no layers defined.</label>");
        $("#visualization-info").show();
        return;
    }
    $("#visualization-info").hide();

    let config = await getRequest("configfile", { filterGraphType: graphType, filterRunId: runId });
    layers_attribute_config = "";
    layers_config = [];
    if (JSON.stringify(config) != "{}"){
        if ("network_settings" in config){
            if ("layers_attribute" in config.network_settings){
                layers_attribute_config = config.network_settings["layers_attribute"];
            }
            if ("layers" in config.network_settings){
                layers_config = config.network_settings["layers"];
            }
            if ("layers_type" in config.network_settings){
                layers_type_config = config.network_settings["layers_type"];
            }
        }
    }

    return data;
}


/**
- Returns the color for the given layer or creates a new color
- 
- @param {string} layer - Name of a layer
- @returns {Object} - Color of the layer
 */
function layerColor(layer) {
    if (!layerColors.has(layer)) {
        let hue = layerColors.size / (layers_config.length || 1);
        let color = new THREE.Color().setHSL(hue, 0.8, 0.4);
        layerColors.set(layer, color);
    }
    return layerColors.get(layer);
}


/**
- Returns the color for the given layer with saturation and lightness depending on the edge weight
- 
- @param {string} layer - Name of a layer
- @param {number} weight - Weight of an edge
- @returns {THREE.Color} - Color of the edge
 */
function edgeColor(layer, weight){
    let color = layerColor(layer).clone();
    let hsl = {};
    color.getHSL(hsl);

    let newS = 0.2 + weight * 0.7;
    let newL = 0.7 - weight * 0.5;

    return new THREE.Color().setHSL(hsl.h, newS, newL);
}


/**
- Calculate the z-Position for the given layer
- 
- @param {string} layer - Name of a layer
- @returns {number} - Z-value for position
 */
function layerZ(layer) {
    if (!layerZPositions.has(layer)) {
        let index = layerZPositions.size;
        let z = index * layerSpacing;
        layerZPositions.set(layer, z);
    }
    return layerZPositions.get(layer) * 5;
}


/**
- Create a text sprite for a node label
- 
- @param {string} text - Label text
- @param {THREE.Color} color - Text color
- @returns {THREE.Sprite} - Sprite object
 */
function createLabelSprite(text, color) {
    let canvas = document.createElement("canvas");
    let ctx = canvas.getContext("2d");
    let fontSize = 48;
    ctx.font = `${fontSize}px sans-serif`;
    let width = ctx.measureText(text).width + 20;
    canvas.width = width;
    canvas.height = fontSize * 1.5;

    ctx.font = `${fontSize}px sans-serif`;
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#" + color.getHexString();
    ctx.textBaseline = "middle";
    ctx.fillText(text, 10, canvas.height / 2);

    let texture = new THREE.CanvasTexture(canvas);
    texture.minFilter = THREE.LinearFilter;
    let material = new THREE.SpriteMaterial({ map: texture, transparent: true, depthTest: false });
    let sprite = new THREE.Sprite(material);
    sprite.scale.set(canvas.width / 10, canvas.height / 10, 1);
    return sprite;
}


/**
- Create the 3D visualization of the multilayer network
- 
- @param {Object} data - Network object
- @param {number} minEdgeWeight - Minimum edge weight
- @param {number} width - Width of the graphic
- @param {number} height - Height of the graphic
- @returns {Object} - Canvas and filter panel elements
 */
function create3DNetwork(data, minEdgeWeight, width=1000, height=600) {

    let raycaster = new THREE.Raycaster();
    let mouse = new THREE.Vector2();

    let renderer = new THREE.WebGLRenderer({ antialias: true,  preserveDrawingBuffer: true });
    renderer.setSize(width, height);
    renderer.setClearColor(0xffffff,1);
    renderer.setPixelRatio(3);
    
    let scene = new THREE.Scene();

    let camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 10000);
    camera.position.set(-1000,1200,1350);

    // Nodes
    let geo = new THREE.SphereGeometry(4, 16, 16);
    let clickableNodes = [];
    let labelSprites = [];
    let nodesPos = {}
    data.nodes.forEach(n => {
        if (checkedLayers.includes(n.layer)){
            let mat = new THREE.MeshBasicMaterial({ color: layerColor(n.layer), transparent: true, opacity: 0.4 });
            let node = new THREE.Mesh(geo, mat);
            n.x = - n.lon;
            n.y = n.lat;
            n.z = layerZ(n.layer);
            node.position.set(n.x, n.y, n.z);
            nodesPos[n.id] = new THREE.Vector3(n.x, n.y, n.z);
            node.userData = n;
            scene.add(node);
            clickableNodes.push(node);

            let label = createLabelSprite(n.node_name || n.id, layerColor(n.layer));
            label.position.set(n.x, n.y + 12, n.z);
            label.visible = showNodeLabels;
            label.userData = { nodeId: String(n.id) };
            scene.add(label);
            labelSprites.push(label);
        }
    });

    // Edges (alle Kanten einmalig erzeugen, damit sie in Echtzeit ein-/ausgeblendet werden können)
    let intraEdgeObjects = [];
    let interEdgeObjects = [];

    data.edges.forEach(e => {
        if ((e.target_layer == e.source_layer) && (checkedLayers.includes(e.source_layer))){
            let start = nodesPos[e.source];
            let end = nodesPos[e.target];
            if (!start || !end) return;
            let geometry = new LineGeometry();
            geometry.setPositions([start.x, start.y, start.z, end.x, end.y, end.z]);
            let material = new LineMaterial({ color: edgeColor(e.source_layer, e.weight), linewidth: 1 + e.weight * 3 });
            let line = new Line2(geometry, material);
            line.computeLineDistances();
            line.userData = e;
            scene.add(line);
            intraEdgeObjects.push(line);
        } else if ((e.target_layer != e.source_layer) && (checkedLayers.includes(e.target_layer)) && checkedLayers.includes(e.source_layer)){
            let start = nodesPos[e.source];
            let end = nodesPos[e.target];
            if (!start || !end) return;
            let geometry = new LineGeometry();
            geometry.setPositions([start.x, start.y, start.z, end.x, end.y, end.z]);
            let material = new LineMaterial({ color: 0x7c7c7c, linewidth: 0.5 });
            let line = new Line2(geometry, material);
            line.computeLineDistances();
            line.userData = e;
            scene.add(line);
            interEdgeObjects.push(line);
        }
    });

    // Animate to zoom, pan and turn the network
    let controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(-230,230,1350);
    controls.enableDamping = true; 
    controls.dampingFactor = 0.05;
    controls.enablePan = true;
    controls.screenSpacePanning = true;
    controls.cursorStyle = 'grab';

    let animating = false;

    function animate() { 
        if (animating){
            requestAnimationFrame(animate); 
            controls.update(); 
            renderer.render(scene, camera); 
        }
    } 

    function startAnimation(){
        if (!animating){
            animating = true;
            animate();
        }
    }

    function stopAnimation(){
        animating = false;
    }

    controls.addEventListener('start', startAnimation);
    controls.addEventListener('end', () => { setTimeout(stopAnimation, 200); })

    startAnimation();
    setTimeout(stopAnimation, 200);
   

    // Open Node Inspector on click & Hover-Tooltip
    renderer.domElement.addEventListener('click', onClick, false);
    function onClick(event) {
        let rect = renderer.domElement.getBoundingClientRect();
        mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
        mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
        raycaster.setFromCamera(mouse, camera);
        let intersects = raycaster.intersectObjects(clickableNodes.filter(n => n.visible));

        if (intersects.length > 0) {
            let clickedNode = intersects[0].object;
            let nodeData = clickedNode.userData;
            openInspectorMultilayer(nodeData);
        }
    }

    renderer.domElement.addEventListener('mousemove', (event) => {
        let rect = renderer.domElement.getBoundingClientRect();
        mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
        mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
        raycaster.setFromCamera(mouse, camera);
        let intersects = raycaster.intersectObjects(clickableNodes.filter(n => n.visible));
        if (intersects.length > 0) {
            const d = intersects[0].object.userData;
            renderer.domElement.title = `${d.node_name || d.id} (Layer: ${d.layer})`;
            renderer.domElement.style.cursor = "pointer";
        } else {
            renderer.domElement.title = "";
            renderer.domElement.style.cursor = "grab";
        }
    }, false);

    // --- FILTER-MENÜ FÜR MULTILAYER NETWORK ---
    const availableLayers = Array.from(new Set(clickableNodes.map(n => n.userData.layer)));
    const layerOptions = availableLayers
        .map(l => `<option value="${l}">Layer: ${l}</option>`)
        .join("");

    const panel = document.createElement("div");
    panel.id = "ml-filter-panel";
    panel.style.cssText = `
        position: absolute;
        top: 190px;
        left: 12px;
        z-index: 1001;
        background: rgba(255, 255, 255, 0.96);
        border-radius: 8px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.25);
        font-family: sans-serif;
        font-size: 13px;
        color: #333;
        width: 240px;
        overflow: hidden;
    `;

    panel.innerHTML = `
        <div id="ml-filter-header" style="
            padding: 10px 12px;
            background: #2b8cbe;
            color: white;
            font-weight: bold;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            user-select: none;
        ">
            <span>Netzwerk-Filter</span>
            <span id="ml-filter-toggle">▶</span>
        </div>
        <div id="ml-filter-body" style="padding: 12px; display: none;">
            
            <!-- Fundort-Suche -->
            <div style="margin-bottom: 10px;">
                <label for="ml-node-search" style="display: block; font-weight: 600; margin-bottom: 3px;">Fundort suchen:</label>
                <input type="text" id="ml-node-search" placeholder="z.B. Nörvenich, Jülich..." style="width: 100%; box-sizing: border-box; padding: 5px 7px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px;">
            </div>

            <!-- Layer-Schnellfilter -->
            <div style="margin-bottom: 10px;">
                <label for="ml-layer-filter" style="display: block; font-weight: 600; margin-bottom: 3px;">Layer:</label>
                <select id="ml-layer-filter" style="width: 100%; box-sizing: border-box; padding: 5px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px; background: white;">
                    <option value="">Alle aktiven Layer (${availableLayers.length})</option>
                    ${layerOptions}
                </select>
            </div>

            <!-- Min. Edge Weight Slider -->
            <div style="margin-bottom: 10px;">
                <label for="ml-weight-slider" style="display: flex; justify-content: space-between; font-weight: 600; margin-bottom: 3px;">
                    <span>Min. edge weight:</span>
                    <span id="ml-weight-val" style="color: #2b8cbe;">${Number(minEdgeWeight).toFixed(2)}</span>
                </label>
                <input type="range" id="ml-weight-slider" min="0" max="1" value="${minEdgeWeight}" step="0.01" style="width: 100%; cursor: pointer;">
                <div style="display: flex; justify-content: space-between; font-size: 10px; color: #777;">
                    <span>0.0 (Alle)</span>
                    <span>1.0 (Identisch)</span>
                </div>
            </div>

            <!-- Optionen & Reset -->
            <div style="border-top: 1px solid #eee; padding-top: 8px; display: flex; flex-direction: column; gap: 6px;">
                <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                    <input type="checkbox" id="ml-toggle-intra" checked style="cursor: pointer;">
                    <span>Intra-Layer-Kanten</span>
                </label>
                <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                    <input type="checkbox" id="ml-toggle-inter" checked style="cursor: pointer;">
                    <span>Inter-Layer-Kanten</span>
                </label>
                <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                    <input type="checkbox" id="ml-hide-isolated" style="cursor: pointer;">
                    <span>Isolierte Orte ausblenden</span>
                </label>
                <label style="display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px;">
                    <input type="checkbox" id="ml-toggle-labels" ${showNodeLabels ? "checked" : ""} style="cursor: pointer;">
                    <span>Ortsnamen anzeigen</span>
                </label>
            </div>

            <div style="margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
                <div id="ml-filter-stats" style="font-size: 11px; color: #666;">
                    Orte: ${clickableNodes.length} | Kanten: ${intraEdgeObjects.length + interEdgeObjects.length}
                </div>
                <button id="ml-reset-filters" style="padding: 3px 8px; font-size: 11px; cursor: pointer; background: #eee; border: 1px solid #ccc; border-radius: 4px;">
                    Reset
                </button>
            </div>
        </div>
    `;

    const header = panel.querySelector("#ml-filter-header");
    const body = panel.querySelector("#ml-filter-body");
    const toggleIcon = panel.querySelector("#ml-filter-toggle");
    header.addEventListener("click", () => {
        const isHidden = body.style.display === "none";
        body.style.display = isHidden ? "block" : "none";
        toggleIcon.textContent = isHidden ? "▼" : "▶";
    });

    const searchInput = panel.querySelector("#ml-node-search");
    const layerSelect = panel.querySelector("#ml-layer-filter");
    const weightSlider = panel.querySelector("#ml-weight-slider");
    const weightVal = panel.querySelector("#ml-weight-val");
    const intraCheckbox = panel.querySelector("#ml-toggle-intra");
    const interCheckbox = panel.querySelector("#ml-toggle-inter");
    const isolatedCheckbox = panel.querySelector("#ml-hide-isolated");
    const labelsCheckbox = panel.querySelector("#ml-toggle-labels");
    const resetBtn = panel.querySelector("#ml-reset-filters");
    const statsText = panel.querySelector("#ml-filter-stats");

    function applyMultilayerFilters() {
        const query = searchInput.value.trim().toLowerCase();
        const selectedLayer = layerSelect.value;
        const minW = parseFloat(weightSlider.value);
        currentMultilayerMinWeight = minW;

        const showIntra = intraCheckbox.checked;
        const showInter = interCheckbox.checked;
        const hideIsolated = isolatedCheckbox.checked;
        showNodeLabels = labelsCheckbox.checked;

        weightVal.textContent = minW.toFixed(2);

        const matchingNodeIds = new Set();
        clickableNodes.forEach(mesh => {
            const d = mesh.userData;
            const matchesLayer = selectedLayer === "" || String(d.layer) === selectedLayer;
            const matchesSearch = !query || (d.node_name && d.node_name.toLowerCase().includes(query));
            if (matchesLayer && matchesSearch) {
                matchingNodeIds.add(String(d.id));
            }
        });

        let visibleLinksCount = 0;
        const connectedNodeIds = new Set();

        intraEdgeObjects.forEach(line => {
            const e = line.userData;
            const srcId = String(e.source);
            const tgtId = String(e.target);

            let isVisible = showIntra && ((e.weight || 0) >= minW);
            if (isVisible) {
                isVisible = query
                    ? (matchingNodeIds.has(srcId) || matchingNodeIds.has(tgtId))
                    : (matchingNodeIds.has(srcId) && matchingNodeIds.has(tgtId));
            }

            line.visible = isVisible;
            if (isVisible) {
                visibleLinksCount++;
                connectedNodeIds.add(srcId);
                connectedNodeIds.add(tgtId);
            }
        });

        interEdgeObjects.forEach(line => {
            const e = line.userData;
            const srcId = String(e.source);
            const tgtId = String(e.target);

            let isVisible = showInter && (selectedLayer === "");
            if (isVisible) {
                isVisible = query
                    ? (matchingNodeIds.has(srcId) || matchingNodeIds.has(tgtId))
                    : (matchingNodeIds.has(srcId) && matchingNodeIds.has(tgtId));
            }

            line.visible = isVisible;
            if (isVisible) {
                visibleLinksCount++;
                connectedNodeIds.add(srcId);
                connectedNodeIds.add(tgtId);
            }
        });

        let visibleNodesCount = 0;
        const visibleNodeIdSet = new Set();
        clickableNodes.forEach(mesh => {
            const idStr = String(mesh.userData.id);
            let isVisible = query
                ? (matchingNodeIds.has(idStr) || connectedNodeIds.has(idStr))
                : matchingNodeIds.has(idStr);

            if (isVisible && hideIsolated && !connectedNodeIds.has(idStr)) {
                isVisible = false;
            }

            mesh.visible = isVisible;
            if (isVisible) {
                visibleNodesCount++;
                visibleNodeIdSet.add(idStr);
            }
        });

        labelSprites.forEach(sprite => {
            sprite.visible = showNodeLabels && visibleNodeIdSet.has(sprite.userData.nodeId);
        });

        statsText.textContent = `Orte: ${visibleNodesCount} | Kanten: ${visibleLinksCount}`;
        renderer.render(scene, camera);
    }

    searchInput.addEventListener("input", applyMultilayerFilters);
    layerSelect.addEventListener("change", applyMultilayerFilters);
    weightSlider.addEventListener("input", applyMultilayerFilters);
    intraCheckbox.addEventListener("change", applyMultilayerFilters);
    interCheckbox.addEventListener("change", applyMultilayerFilters);
    isolatedCheckbox.addEventListener("change", applyMultilayerFilters);
    labelsCheckbox.addEventListener("change", applyMultilayerFilters);

    resetBtn.addEventListener("click", () => {
        searchInput.value = "";
        layerSelect.value = "";
        weightSlider.value = 0;
        intraCheckbox.checked = true;
        interCheckbox.checked = true;
        isolatedCheckbox.checked = false;
        applyMultilayerFilters();
    });

    applyMultilayerFilters();

    return { canvas: renderer.domElement, filterPanel: panel };
}



export { openMultilayerNetwork, openMultilayerLegend, reloadMultilayerNetwork, layerColors, checkedLayers }
