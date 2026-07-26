/**
 * @file Download functions for networks and charts
 * @author Anna-Lena Buccoli
 */

import * as THREE from 'three';


/** 
 * Download a chart as png (e.g. for heatmaps or line charts)
 * 
 * @param {string} svgID - ID of the chart element
 * @param {string} filename - Name of the file to save
 * @param {string} title - Title of the chart
 */
function downloadChart(svgID, filename, title){
    let svg = document.getElementById(svgID);
    let serializer = new XMLSerializer();
    let svgString = serializer.serializeToString(svg);
    let svgBlob = new Blob([svgString], { type: "image/svg+xml;charset=utf-8" });
    let url = URL.createObjectURL(svgBlob);

    let img = new Image();
    img.src = url;
    img.onload = function () {
        let scale = 2.5;
        let paddingTop = 50;

        let canvas = document.createElement("canvas");
        canvas.width = img.width * scale;
        canvas.height = (img.height + paddingTop) * scale;
        let context = canvas.getContext("2d");
        
        // Background
        context.fillStyle = "#ffffff";
        context.fillRect(0, 0, canvas.width, canvas.height);

        // Title
        context.fillStyle = "#000000";
        context.font = "45px sans-serif";
        context.textAlign = "center";
        context.fillText(title, (img.width * scale) / 2, 50);

        context.save();
        context.scale(scale,scale);

        context.drawImage(img, 0, paddingTop);
        URL.revokeObjectURL(url);
        let imgUrl = canvas.toDataURL("image/png");
        let a = document.createElement("a");
        a.download = `${filename}.png`;
        a.href = imgUrl;
        a.click();
    };
}


/**
 * Download a network as png
 * 
 * @param {string} svgID - ID of the network element
 * @param {string} filename - Name of the file to save
 * @param {number} scale - Scaling factor for the image
 */
function downloadNetwork(svgID, filename, scale){
    let svg = document.getElementById(svgID);
    let serializer = new XMLSerializer();
    let svgString = serializer.serializeToString(svg);
    let svgBlob = new Blob([svgString], { type: "image/svg+xml;charset=utf-8" });
    let url = URL.createObjectURL(svgBlob);
    
    let img = new Image();
    img.src = url;
    img.onload = function () {
        let paddingTop = 5;

        let canvas = document.createElement("canvas");
        canvas.width = img.width * scale;
        canvas.height = img.height * scale + paddingTop;
        let context = canvas.getContext("2d");

        // Background
        context.fillStyle = "#ffffff";
        context.fillRect(0, 0, canvas.width, canvas.height);

        context.save();
        context.scale(scale,scale);

        context.drawImage(img, 0, paddingTop);
        URL.revokeObjectURL(url);
        let imgUrl = canvas.toDataURL("image/png");
        let a = document.createElement("a");
        a.download = `${filename}.png`;
        a.href = imgUrl;
        a.click();
    };
}


/** 
 * Convert the map container to img element
 * 
 * @param {string} mapID - ID of the map element
 */
async function mapBackgroundImg(mapID){
    
    let mapElement = document.getElementById("map-container");
    let dataURL = await domtoimage.toPng(mapElement);
    let imgElement = document.getElementById(mapID);

    if (!imgElement){
        imgElement = document.createElement("img");
        imgElement.id = mapID;
        document.body.appendChild(imgElement);
    }

    imgElement.src = dataURL;
}


/** 
 * Download a network with map background as png
 * 
 * @param {string} svgID - ID of the network element
 * @param {string} mapID - ID of the map element
 * @param {string} filename - Name of the file to save
 */
async function downloadMapNetwork(svgID, mapID, filename){

    await mapBackgroundImg(mapID);

    let svg = document.getElementById(svgID);
    let mapElem = document.getElementById(mapID);
    
    let serializer = new XMLSerializer();
    let svgString = serializer.serializeToString(svg);
    let svgBlob = new Blob([svgString], { type: "image/svg+xml;charset=utf-8" });
    let url = URL.createObjectURL(svgBlob);

    let img = new Image();
    img.src = url;
    let mapImg = new Image();
    mapImg.src = mapElem.src;
  
    mapImg.onload = function () {
        img.onload = function () {

            let canvas = document.createElement("canvas");
            canvas.width = mapImg.width;
            canvas.height = mapImg.height;
            let context = canvas.getContext("2d");

            context.drawImage(mapImg, 0, 0);
            URL.revokeObjectURL(url);
            let imgUrl = canvas.toDataURL("image/png");
            let a = document.createElement("a");
            a.download = `${filename}.png`;
            a.href = imgUrl;
            a.click();
        };
    };
}


/** 
 * Determines the maximum width of the legend text
 * 
 * @param {string[]} checkedLayers - Names of the displayed layers
 * @returns {number} - Maximum width
 */
function getMaxWidth(layerColors){
    let canvas = document.createElement("canvas");
    let context = canvas.getContext("2d");
    context.font = "100px sans-serif";

    let maxWidth = context.measureText("Layer").width;
    for (let [layer, color] of layerColors){
        let w = context.measureText(layer).width;
            if (w > maxWidth) {
                maxWidth = w;
        }
    }
    return maxWidth;
}


/** 
 * Download the multilayer network as png
 * 
 * @param {string} containerId - ID of the multilayer network element
 * @param {string} filename - Name of the file to save
 * @param {Map<string, string>} layerColors - Names of all layers and their colors
 * @param {string[]} checkedLayers - Names of the displayed layers
 */
function downloadMultilayer(containerId, filename, layerColors, checkedLayers) {
    let container = document.getElementById(containerId);
    let canvas_network = container.querySelector("canvas");

    let maxWidth = getMaxWidth(layerColors, checkedLayers);
    let legendItemHeight = 140;
    let legendMinHeight = 250 + checkedLayers.length * legendItemHeight;
    let legendWidth = 200 + maxWidth;

    let canvas = document.createElement("canvas");
    canvas.width = canvas_network.width + legendWidth;
    canvas.height = Math.max(canvas_network.height, legendMinHeight);
    let context = canvas.getContext("2d");

    // Background
    context.fillStyle = "#ffffff";
    context.fillRect(0, 0, canvas.width, canvas.height);

    // Legend title
    context.fillStyle = "black";
    context.font = "120px sans-serif";
    context.fillText("Layer", canvas_network.width + 30, 200)

    let y = 200 + legendItemHeight;
    for (let [layer, color] of layerColors){
        if (checkedLayers.includes(layer)){
            // Color
            context.fillStyle = color.getStyle();
            context.fillRect(canvas_network.width + 50, y - 70, 60, 60);

            // Layer name
            context.fillStyle = "#000000";
            context.font = "100px sans-serif";
            context.fillText(layer, canvas_network.width + 125, y);

            y += legendItemHeight;
        }
    }

    context.drawImage(canvas_network, 0, 0);

    let imgUrl = canvas.toDataURL("image/png");
    let a = document.createElement("a");
    a.href = imgUrl;
    a.download = `${filename}.png`;
    a.click();
}


export { downloadChart, downloadNetwork, downloadMapNetwork, downloadMultilayer }
