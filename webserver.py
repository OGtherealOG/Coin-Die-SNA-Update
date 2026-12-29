import os
import sys
import glob
import traceback

# Set the submodule path for all subsequent imports in this process
SUBMODULE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Coin-Die-SNA-Interface")
if SUBMODULE_PATH not in sys.path:
    sys.path.insert(0, SUBMODULE_PATH)

# Set the submodule path for all subsequent imports in this process
NETWORK_SUBMODULE_PATH =  os.path.join(os.path.dirname(os.path.abspath(__file__)), "Coin-Die-MultiSimNet")
if NETWORK_SUBMODULE_PATH not in sys.path:
    sys.path.insert(0, NETWORK_SUBMODULE_PATH)



from flask import Flask, render_template, jsonify, request, send_file
import json
import glob
import re
import copy
from check_gt import check_gt_file
from main import social_network_analysis_pipeline
from cluster_to_graph import imagecluster_get_cluster, get_coin_findspots, map_clusters_to_findspots, plot_coint_per_die, map_findspots_to_clusters
from findspot_geolocation import get_findspot_osmtypeid
from config.config_manager import ConfigManager
from data_utils import find_file
from visualization.visualization_wrapper import VisualizationWrapper
from multi_sim_net import run_multi_sim_net, data_attributes


app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/graphdata")
def graphdata_api():
    """
    API endpoint to serve the pre-calculated network graph data (nodes and edges).

    Query Params:
        filterTime (str): Time period filter (default: "X").
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").
        
    Returns:
        Response: JSON object containing the graph data ('nodes' and 'edges') for visualization.
                  Returns empty structure if the file does not exist.
    """
    filterTime = request.args.get("filterTime", "X")
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    if filterGraphType == "":
        subdir = config_manager.get_combined_analysis_file_name()
    else:
        subdir = "*"

    file_path_pattern = os.path.join(cache_dir, subdir, "graph_export", f"{filterTime}_{filterAvRv}", f"networkx_export{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
         # Prevent crash if SNA pipeline hasn't run yet for this combination
        print(f"Graph file not found for: {file_path_pattern}. Did the SNA pipeline run?")
        return jsonify({"nodes": [], "edges": []})
    
    file_path = matching_files[0]

    with open(file_path, "r") as f:
        try:
            data = json.load(f)
            return jsonify(data)
        except json.JSONDecodeError as e:
            print(f"Error reading JSON from {file_path}: {e}")
            return jsonify({"nodes": [], "edges": []})


@app.route("/analysislist")
def analysislist_api():
    """
    API endpoint to retrieve a list of available coin die analysis files.

    Scans for analysis files, calculates metrics against Ground Truth (GT) if available,
    and marks files that are currently selected in the configuration.

    Returns:
        Response: A JSON response containing a list of tuples, where each tuple contains:
            - name (str): Filename of the analysis file.
            - ri (float): Rand Index metric (or None).
            - ari (float): Adjusted Rand Index metric (or None).
            - selected (str): 'r' if selected as reverse, 'a' if selected as obverse, else empty.
            - ami (float): Adjusted Mutual Information metric (or None).
    """
    analysis_list = []

    config = config_manager.config

    analysis_files = []
    if config_manager.get_output_dir() != os.path.join(os.path.dirname(os.path.abspath(__file__))) and config_manager.get_output_dir() != "":
        analysis_files = config_manager.get_coin_die_analysis_files()
    analysis_files.insert(0,("","No cluster file"))

    for path, name in analysis_files:
        ri, ari, ami = 0, 0, 0
        if path != "":
            side = "r" if ("reverse" in name) else "a"
            ri, ari, ami = check_gt_file(config, path, side)

        selected = ""
        if name == "No cluster file" and (config.get("paths", {}).get("dataset-reverse") == "" or not any(t[1] == config.get("paths", {}).get("dataset-reverse") for t in analysis_files)):
            selected += "r"
            config_manager.set_config_value(f'paths.dataset-reverse', "")
            config_manager.save_config()
        elif config.get("paths", {}).get("dataset-reverse") == name:
            selected += "r"

        if name == "No cluster file" and (config.get("paths", {}).get("dataset-obverse") == "" or not any(t[1] == config.get("paths", {}).get("dataset-obverse") for t in analysis_files)):
            selected += "a"
            config_manager.set_config_value(f'paths.dataset-obverse', "")
            config_manager.save_config()
        elif config.get("paths", {}).get("dataset-obverse") == name:
            selected += "a"

        analysis_list.append((name, ri, ari, selected, ami))

    json_data = jsonify(analysis_list)
    return json_data


@app.route("/config")
def config_api():
    """
    API endpoint to retrieve the current full configuration.

    Returns:
        Response: JSON object representing the current configuration state.
    """
    return jsonify(config_manager.config)


@app.route("/configset", methods=["POST"])
def config_set_api():
    """
    API endpoint to update a specific path configuration value.

    Expects a JSON payload with:
    - key (str): The configuration key (relative to 'paths').
    - value (str): The new value to set.

    Returns:
        Response: JSON confirmation {"text": "ok"}.
    """
    data = json.loads(request.data)
    key = data.get("key")
    value = data.get("value")

    if key is not None and value is not None:
        config_manager.set_config_value(f'paths.{key}', value)
        config_manager.save_config()

        return jsonify({"text": "ok"})
    return jsonify({"text":"failed: missing data"}), 400


@app.route("/configsetNetwork", methods=["POST"])
def config_set_networksettings_api():
    """
    API endpoint to update a specific network configuration value.

    Expects a JSON payload with:
    - key (str): The configuration key (relative to 'network_settings').
    - value (str): The new value to set.

    Returns:
        Response: JSON confirmation {"text": "ok"}.
    """
    data = json.loads(request.data)
    key = data.get("key")
    value = data.get("value")
    
    if key is not None and value is not None:
        if value == "false":
            value = False
        elif value == "true":
            value = True
        elif key == "edge_weight_threshold":
            try:
                value = float(value)
            except ValueError:
                pass
        elif key == "n_perm" or key == "min_objects_per_node":
            try:
                value = int(float(value))
            except ValueError:
                pass

        config_manager.set_config_value(f'network_settings.{key}', value)
        config_manager.save_config()

        return jsonify({"text": "ok"})
    return jsonify({"text":"failed: missing data"}), 400


@app.route("/snapipeline", methods=["POST"])
def start_sna_pipeline():
    """
    API endpoint to execute the Social Network Analysis (SNA) pipeline for a specific subset.

    Expects a JSON payload with:
    - filterTime (str): Time period filter (e.g., 'A', 'B', 'X').
    - filterAvRv (str): Side filter ('a' for obverse, 'r' for reverse, '' for both).

    Returns:
        Response: JSON object containing the status text (e.g., "A_r" on success or "A_r - ERROR").
    """
    data = json.loads(request.data)
    filterTime = data.get("filterTime")
    filterAvRv = data.get("filterAvRv")
    try:
        social_network_analysis_pipeline(filterTime, filterAvRv)
    except Exception as e:
        # Improved error logging with exception details
        print(
            f"\033[91m Test {10 * '='} [{filterTime}_{filterAvRv}] ERROR in SNA Pipeline: {e} {10 * '='} \033[00m")
        return jsonify({"text": filterTime + "_" + filterAvRv + " - ERROR"})

    return jsonify({"text": filterTime + "_" + filterAvRv})


def _validate_inputs_and_csv(cfg):
    import pandas as pd
    errors = []
    warnings = []

    paths = cfg.get("paths", {})
    net_settings = cfg.get("network_settings", {})

    # 1. Check file and directory paths
    csv_path = paths.get("findspot_data", "")
    if not csv_path or not os.path.isfile(csv_path):
        errors.append(f"CSV file not found: '{csv_path}'")
        return errors, warnings

    out_dir = config_manager.get_output_dir() if hasattr(config_manager, "get_output_dir") else paths.get("output_dir", "")
    for key, label in [
        ("images_obverse", "Coin images obverse"),
        ("images_reverse", "Coin images reverse"),
        ("dataset-obverse", "Die study obverse"),
        ("dataset-reverse", "Die study reverse"),
    ]:
        p = paths.get(key, "")
        if p and not os.path.exists(p) and not (out_dir and os.path.exists(os.path.join(out_dir, p))):
            warnings.append(f"{label}: Path does not exist ('{p}').")

    # 2. Check CSV structure & coordinates per findspot
    try:
        with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
            first_line = f.readline()
        sep = ";" if first_line.count(";") > first_line.count(",") else ","
        df = pd.read_csv(csv_path, sep=sep, dtype=str).fillna("")
        df.columns = [c.strip() for c in df.columns]

        if df.empty:
            errors.append("The CSV file contains no data rows.")
            return errors, warnings

        id_col = net_settings.get("id_attribute", "ID")
        if id_col not in df.columns:
            errors.append(f"ID column '{id_col}' is missing in the CSV (available: {', '.join(df.columns)}).")

        lat_col = next((c for c in df.columns if c.lower() in ("lat", "latitude", "y")), None)
        lon_col = next((c for c in df.columns if c.lower() in ("lon", "lng", "longitude", "x")), None)
        fs_col = next((c for c in df.columns if c.lower() in ("findspot", "fundort", "site", "location")), None)

        if not lat_col or not lon_col:
            warnings.append("No coordinate columns (lat/lon) found in the CSV – Map View is unavailable.")
        else:
            missing_coords = []
            invalid_coords = []
            for idx, row in df.iterrows():
                label = row[fs_col].strip() if fs_col and row[fs_col].strip() else f"Row {idx + 2}"
                raw_lat = row[lat_col].strip().replace(",", ".")
                raw_lon = row[lon_col].strip().replace(",", ".")
                if not raw_lat or not raw_lon:
                    missing_coords.append(label)
                else:
                    try:
                        float(raw_lat)
                        float(raw_lon)
                    except ValueError:
                        invalid_coords.append(f"{label} ({raw_lat}, {raw_lon})")

            if missing_coords:
                uniq = sorted(set(missing_coords))
                warnings.append(
                    f"Missing coordinates for {len(uniq)} findspot(s) – may disable Map View: "
                    + ", ".join(uniq[:10]) + (" ..." if len(uniq) > 10 else "")
                )
            if invalid_coords:
                warnings.append(f"Invalid coordinate format for: {', '.join(invalid_coords[:5])}")

        # 3. Validate configured edge-type attributes against CSV columns
        for et in net_settings.get("edgetypes", []):
            et_name = et.get("display_name") or et.get("id") or "Unnamed"
            attrs = et.get("attribute", [])
            if isinstance(attrs, str):
                attrs = [attrs]
            if not attrs:
                warnings.append(f"Edge type '{et_name}' has no attributes and will be ignored.")
            for a in attrs:
                if a not in df.columns and a not in ("dataset-obverse", "dataset-reverse", "type"):
                    warnings.append(f"Edge type '{et_name}': Column '{a}' does not exist in the CSV.")

    except Exception as e:
        errors.append(f"Error reading CSV file: {e}")

    return errors, warnings


@app.route("/snapipelineall", methods=["POST"])
def start_sna_pipeline_all():
    errors, warnings = _validate_inputs_and_csv(config_manager.config)

    # Abort immediately and report errors if the CSV itself is missing or invalid
    if errors:
        return jsonify({
            "text": "SNA Pipeline aborted – please check errors.",
            "errors": errors,
            "warnings": warnings
        })

    pipeline_errors = []
    for filterAvRv in ["", "r", "a"]:
        for filterTime in ["X", "A", "B", "C", "D", "E", "F", "G", "H", "P", "U"]:
            try:
                social_network_analysis_pipeline(filterTime, filterAvRv)
            except Exception as e:
                print(f"\033[91m{10 * '='} [{filterTime}_{filterAvRv}] ERROR in SNA Pipeline: {e} {10 * '='}\033[00m")
                traceback.print_exc()
                pipeline_errors.append(f"[{filterTime}_{filterAvRv}]: {e}")

    if pipeline_errors:
        warnings.append(f"SNA sub-pipelines with errors ({len(pipeline_errors)}): " + "; ".join(pipeline_errors[:3]))

    # Get the network config for similarity networks
    output_dir = config_manager.get_output_dir()
    analysis_file_a = config_manager.get_current_analysis_file("a")
    analysis_file_r = config_manager.get_current_analysis_file("r")
    analysis_files = config_manager.get_combined_analysis_file_name()

    network_config = copy.deepcopy(config_manager.config)
    if network_config["paths"]["dataset-obverse"] is None or output_dir is None or analysis_file_a is None:
        network_config["paths"]["dataset-obverse"] = ""
    elif network_config["paths"]["dataset-obverse"] != "" and not os.path.isabs(network_config["paths"]["dataset-obverse"]):
        network_config["paths"]["dataset-obverse"] = os.path.join(output_dir, analysis_file_a)
    if network_config["paths"]["dataset-reverse"] is None or output_dir is None or analysis_file_r is None:
        network_config["paths"]["dataset-reverse"] = ""
    elif network_config["paths"]["dataset-reverse"] != "" and not os.path.isabs(network_config["paths"]["dataset-reverse"]):
        network_config["paths"]["dataset-reverse"] = os.path.join(output_dir, analysis_file_r)
    if network_config["paths"]["cache_dir"] is None or analysis_files is None:
        network_config["paths"]["cache_dir"] = ""
    else:
        network_config["paths"]["cache_dir"] = os.path.join(os.path.abspath(network_config["paths"]["cache_dir"]), analysis_files)
    if "network_settings" not in network_config:
        network_config["network_settings"] = {}
    network_config["network_settings"]["network_name"] = "sim"
    network_config["network_settings"]["save_network_sna"] = True
    network_config["network_settings"]["calc_layer_comparison"] = False
    if "run_id" in network_config["network_settings"]:
        del network_config["network_settings"]["run_id"]

    try:
        run_multi_sim_net(network_config)
    except Exception as e:
        traceback.print_exc()
        errors.append(f"Error in run_multi_sim_net: {e}")

    # Post-check: Verify that a _sim network was generated and check node coordinates
    sim_exports = sorted(
        glob.glob(os.path.join(cache_dir, "*", "graph_export", "*", "networkx_export_sim*.json")),
        key=os.path.getmtime,
        reverse=True
    )
    if not sim_exports:
        warnings.append("No similarity network was generated (check edge types and CSV data).")
    else:
        with open(sim_exports[0], "r", encoding="utf-8") as f:
            g_data = json.load(f)
        nodes = g_data.get("nodes", [])
        links = g_data.get("links", []) or g_data.get("edges", [])
        if not nodes:
            warnings.append("The generated network contains 0 nodes.")
        elif not links:
            warnings.append("The generated network contains 0 edges (no matches found).")

        missing_pos = [
            n.get("id") for n in nodes
            if n.get("lat") in (None, "") or n.get("lon") in (None, "")
        ]
        if nodes and missing_pos:
            warnings.append(
                f"Map View notice: {len(missing_pos)} of {len(nodes)} nodes in the generated graph have no coordinates "
                f"({', '.join(map(str, missing_pos[:8]))})."
            )

    return jsonify({
        "text": "All SNA Pipelines finished",
        "errors": errors,
        "warnings": warnings
    })

@app.route("/cluster")
def cluster_api():
    """
    API endpoint to retrieve detailed information about a specific die cluster.

    Query Params:
        clusterId (str): The ID of the cluster to retrieve.

    Workflow:
    1. Loads cluster data for both reverse ('r') and obverse ('a') from the current analysis files.
    2. Merges these clusters.
    3. Maps the clusters to geographical findspots of the coins.
    4. Returns the specific data for the requested `clusterId`.

    Returns:
        Response: JSON object containing the cluster details and associated findspots.
    """
    cluster_id = request.args.get("clusterId", "")

    # Retrieve current analysis files via ConfigManager
    clusters_r = imagecluster_get_cluster(config_manager.get_current_analysis_file(), "r")
    clusters_a = imagecluster_get_cluster(config_manager.get_current_analysis_file("a"), "a")

    # Merge dictionaries
    clusters = clusters_r | clusters_a

    coin_findspots = get_coin_findspots()
    clusters_at_findspot = map_clusters_to_findspots(clusters, coin_findspots)

    return jsonify(clusters_at_findspot.get(cluster_id, {}))


@app.route("/findspot")
def findspot_api():
    """
    API endpoint to retrieve clusters associated with a specific findspot.

    Query Params:
        fs (str): The findspot name to filter by.

    Returns:
        Response: JSON object containing cluster data for the specified findspot.
    """
    findspot = request.args.get("fs", "")

    # Retrieve current analysis files
    clusters_r = imagecluster_get_cluster(config_manager.get_current_analysis_file(), "r")
    clusters_a = imagecluster_get_cluster(config_manager.get_current_analysis_file("a"), "a")

    # Merge clusters
    clusters = clusters_r | clusters_a

    coin_findspots = get_coin_findspots()
    cluster_at_fs = map_findspots_to_clusters(clusters, coin_findspots, findspot)

    return jsonify(cluster_at_fs)


@app.route("/findspotosm")
def findspotosm_api():
    """
    API endpoint to retrieve OpenStreetMap (OSM) type and ID for a given findspot.

    Query Params:
        fs (str): The findspot name.

    Returns:
        Response: JSON object containing OSM type and ID (e.g., {'type': 'node', 'id': 12345}).
    """
    findspot = request.args.get("fs", "")
    return jsonify(get_findspot_osmtypeid(findspot))


@app.route("/coinimg")
def coinimg():
    """
    API endpoint to retrieve the image file for a specific coin.

    Query Params:
        id (str): The unique coin ID.
        side (str): The side of the coin ('r' for reverse, 'a' for obverse).
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: The image file (MIME type image/png) if found, otherwise string "not available".
    """
    coin_id = request.args.get("id", "")
    side = request.args.get("side", "r")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    config = config_manager.config

    if filterGraphType == "_sim":

        file_path_pattern = os.path.join(cache_dir, "*", "config", "run_config", f"config{filterGraphType}{filterRunId}.json")
        matching_files = glob.glob(file_path_pattern)

        if not matching_files:
            print(f"Config file not found for: {file_path_pattern}")
            return jsonify({})
        
        file_path = matching_files[0]

        try:
            with open(file_path, "r") as f:
                config = json.load(f)
        except json.JSONDecodeError as e:
            print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
            
        if "paths" not in config:
            print(f"Config file invalid")
            return jsonify({})
    
    if side == "r":
        folder = config["paths"].get("images_reverse", "")
    else:
        folder = config["paths"].get("images_obverse", "")

    pattern = folder + "/**/" + coin_id + "_*"
    paths = glob.glob(pattern, recursive=True)

    if not paths:
        return "not available"
    else:
        return send_file(paths[0], mimetype="image/png")


@app.route("/coinsperdiechart")
def coinsperimg_chart():
    """
    API endpoint to generate and serve a chart showing the distribution of coins per die.

    Query Params:
        file (str): The filename of the analysis file to process.

    Returns:
        Response: An SVG image of the plot (MIME type image/svg+xml).
    """
    analysis_file = request.args.get("file", "")
    side = "r" if ("reverse" in analysis_file) else "a"

    clusters = imagecluster_get_cluster(find_file(config_manager.get_output_dir(), analysis_file),side)
    buffer = plot_coint_per_die(clusters)

    return send_file(buffer, mimetype="image/svg+xml")


@app.route("/coinmatching")
def coinmatching_img():
    """
    API endpoint to generate a visual comparison (matching points) between two coin images.

    Query Params:
        coinid1 (str): ID of the first coin.
        coinid2 (str): ID of the second coin.
        side (str): Side to compare ('r' or 'a').
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: A JPEG image showing the matches if available, otherwise string "not available".
    """
    coin_id1 = request.args.get("coinid1", "")
    coin_id2 = request.args.get("coinid2", "")
    side = request.args.get("side", "r")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    if filterGraphType == "_sim":

        file_path_pattern = os.path.join(cache_dir, "*", "config", "run_config", f"config{filterGraphType}{filterRunId}.json")
        matching_files = glob.glob(file_path_pattern)

        if not matching_files:
            print(f"Config file not found for: {file_path_pattern}")
            return jsonify({})
        
        file_path = matching_files[0]
        
        try:
            with open(file_path, "r") as f:
                config = json.load(f)
        except json.JSONDecodeError as e:
            print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
            
        if "paths" not in config:
            print(f"Config file invalid")
            return jsonify({})
        
        # Change file path to images for selected configuration
        old_path_a = ""
        old_path_r = ""
        if "images_obverse" in config["paths"]:
            config_manager.target_side = "obverse"
            old_path_a = config_manager.get_source_image_path()
            config_manager.set_config_value("paths.images_obverse", config["paths"]["images_obverse"]) 
        if "images_reverse" in config["paths"]:
            config_manager.target_side = "reverse"
            old_path_r = config_manager.get_source_image_path()
            config_manager.set_config_value("paths.images_reverse", config["paths"]["images_reverse"]) 

    try:
        files = config_manager.get_images_by_id_and_side(coin_id1, coin_id2, side)
        
        # Reset file paths for bipartite networks
        if filterGraphType == "_sim":
            config_manager.set_config_value("paths.images_obverse", old_path_a) 
            config_manager.set_config_value("paths.images_obverse", old_path_r) 
        
        if not files or files[0] is None or files[1] is None:
            return "Images not found", 404
        # Run Wrapper
        num_matches, img_matches_buffer = vis_wrapper.run(files[0], files[1], coin_id1, coin_id2,
            side)

        if img_matches_buffer is None:
            return "Visualization Failed (Check Server Logs)", 500

        return send_file(img_matches_buffer, mimetype="image/jpeg")
    except Exception as e:
        print(f"Visualization Error: {e}")
        return f"Error during visualization: {e}", 500


@app.route("/snametricsnode")
def snametrics_node():
    """
    API endpoint to serve node-level SNA metrics (e.g., centrality measures).

    Query Params:
        filterTime (str): Time period filter (default: "X").
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON object containing node metrics. Returns empty object if file not found.
    """
    filterTime = request.args.get("filterTime", "X")
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    if filterGraphType == "":
        subdir = config_manager.get_combined_analysis_file_name()
    else:
        subdir = "*"

    file_path_pattern = os.path.join(cache_dir, subdir, "SNA_results", f"{filterTime}_{filterAvRv}", f"node_sna_metrics{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Node metrics file not found for: {file_path_pattern}. The SNA pipeline might not have been run for this filter.")
        return jsonify({})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
            return jsonify(data)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({})


@app.route("/snametricsedge")
def snametrics_edge():
    """
    API endpoint to serve edge-level SNA metrics (e.g., betweenness centrality).

    Query Params:
        filterTime (str): Time period filter (default: "X").
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON object containing edge metrics. Returns empty object if file not found.
    """
    filterTime = request.args.get("filterTime", "X")
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    if filterGraphType == "":
        subdir = config_manager.get_combined_analysis_file_name()
    else:
        subdir = "*"

    file_path_pattern = os.path.join(cache_dir, subdir, "SNA_results", f"{filterTime}_{filterAvRv}", f"edge_sna_metrics{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Edge metrics not found for: {file_path_pattern}. Did the SNA pipeline run for this filter?")
        return jsonify({})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
            return jsonify(data)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({})


@app.route("/communities")
def communities():
    """
    API endpoint to serve community detection results (Louvain communities).

    Query Params:
        filterTime (str): Time period filter (default: "X").
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON object containing community assignments and metadata.
                  Returns empty structure if file not found.
    """
    filterTime = request.args.get("filterTime", "X")
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    if filterGraphType == "":
        subdir = config_manager.get_combined_analysis_file_name()
    else:
        subdir = "*"

    file_path_pattern = os.path.join(cache_dir, subdir, "subgraphs", f"{filterTime}_{filterAvRv}", f"community_data{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Community file not found for: {file_path_pattern}. The SNA pipeline might not have been run for this filter.")
        return jsonify({"communities": [], "metadata": {}})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
            return jsonify(data)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({"communities": [], "metadata": {}})
    

@app.route("/snametricsnetwork")
def snametrics_network():
    """
    API endpoint to serve network-level SNA metrics (e.g., density).

    Query Params:
        filterTime (str): Time period filter (default: "X").
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON object containing network metrics. Returns empty object if file not found.
    """
    filterTime = request.args.get("filterTime", "X")
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    if filterGraphType == "":
        subdir = config_manager.get_combined_analysis_file_name()
    else:
        subdir = "*"
    
    file_path_pattern = os.path.join(cache_dir, subdir, "SNA_results", f"{filterTime}_{filterAvRv}", f"network_sna_metrics{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Network metrics file not found found for: {file_path_pattern}.")
        return jsonify({})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
            return jsonify(data)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({})



@app.route("/startmultilayeranalysis", methods=["GET"])
def start_multilayer_analysis():
    """
    API endpoint to execute the multilayer analysis for the defined multilayer network.

    Extract the configurations and run the analysis.

    Query Params:
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON confirmation message when all pipelines have finished.
    """
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    file_path_pattern = os.path.join(cache_dir, "*", "config", "run_config", f"config{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Config file not found for: {file_path_pattern}")
        return jsonify({})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            network_config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({})
    
    if "network_settings" not in network_config:
        print(f"Config file invalid")
        return jsonify({})
    if "edgetypes" not in network_config["network_settings"]:
        print(f"Config file invalid")
        return jsonify({})

    network_config["network_settings"]["edgetypes"] = [i for i in network_config["network_settings"]["edgetypes"] if i["id"] == filterAvRv]
    network_config["network_settings"]["save_network_sna"] = False
    network_config["network_settings"]["calc_layer_comparison"] = True
    
    # Start the calculation fo multilayer comparison
    run_multi_sim_net(network_config)

    return jsonify({"text": "Multilayer analysis finished"})


@app.route("/multilayeranalysisresults")
def multilayer_analysis_results():
    """
    API endpoint to serve multilayer analysis results of the selected multilayer network.

    Query Params:
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON object containing multilayer analysis results. Returns empty object if file not found.
    """
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    file_path_pattern = os.path.join(cache_dir, "*", "SNA_results", f"multilayer_{filterAvRv}", f"layer_comparison{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Layer comparison file not found for: {file_path_pattern}")
        return jsonify({})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
            return jsonify(data)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({})


@app.route("/multilayernetwork")
def multilayer_network():
    """
    API endpoint to serve multilayer network.

    Query Params:
        filterAvRv (str): Side filter (default: "").
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON object containing multilayer network. Returns empty object if file not found.
    """
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    file_path_pattern = os.path.join(cache_dir, "*", "graph_export", f"multilayer_{filterAvRv}", f"networkx_export{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Multilayer network file not found for: {file_path_pattern}")
        return jsonify({})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
            return jsonify(data)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({})
    

@app.route("/filteroptions")
def filter_options():
    """
    API endpoint to serve filter options.

    Reads the data from the given paths and extract the attribtues and values.

    Returns:
        Response: JSON Object containing data attributes and corresponding values.
    """
    
    # Get the network config of similarity networks for multilayer comparison
    output_dir = config_manager.get_output_dir()
    analysis_file_a = config_manager.get_current_analysis_file("a")
    analysis_file_r = config_manager.get_current_analysis_file("r")
    analysis_files = config_manager.get_combined_analysis_file_name()
    
    network_config = copy.deepcopy(config_manager.config)
    if network_config["paths"]["dataset-obverse"] == None or output_dir == None or analysis_file_a == None:
        network_config["paths"]["dataset-obverse"] = ""
    elif network_config["paths"]["dataset-reverse"] != "" and not os.path.isabs(network_config["paths"]["dataset-obverse"]):
        network_config["paths"]["dataset-obverse"] = os.path.join(output_dir, analysis_file_a)
    if network_config["paths"]["dataset-reverse"] == None or output_dir == None or analysis_file_r == None:
        network_config["paths"]["dataset-reverse"] = ""
    elif network_config["paths"]["dataset-reverse"] != "" and not os.path.isabs(network_config["paths"]["dataset-reverse"]):
        network_config["paths"]["dataset-reverse"] = os.path.join(output_dir, analysis_file_r)
    if network_config["paths"]["cache_dir"] == None or analysis_files == None:
        network_config["paths"]["cache_dir"] = ""
    else:
        network_config["paths"]["cache_dir"] = os.path.join(os.path.abspath(network_config["paths"]["cache_dir"]), analysis_files)

    result = data_attributes(network_config)

    return jsonify(result)


@app.route("/runs")
def runs():
    """
    API endpoint to retrieve the runIDs from cache.

    Query Params:
        filterGraphType (str): Graph type filter (default: "").

    Returns:
        Response: JSON object containing the runIDs.
    """

    filterGraphType = request.args.get("filterGraphType", "")

    file_path_pattern = os.path.join(os.path.abspath(cache_dir), "*", "config", "run_config")
    matching_dirs = glob.glob(file_path_pattern)

    error = []
    json_files = []
    for dir in matching_dirs:
        if not os.path.isdir(dir):
            continue
        try:
            dir_files = os.listdir(dir)
        except PermissionError as e:
            print(f"No permisson for {dir}")
            error.append(e)
            continue
        except Exception as e:
            error.append(e)
        files = [f for f in dir_files if filterGraphType in f and f.endswith(".json")]
        json_files.extend([os.path.splitext(f)[0] for f in files])

    return jsonify({"result":json_files, "error":error})


@app.route("/configfile")
def load_config_file():
    """
    API endpoint to retrieve the config file of a specific run from cache.

    Query Params:
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON object containing the config file.
    """

    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")

    file_path_pattern = os.path.join(cache_dir, "*", "config", "run_config", f"config{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    if not matching_files:
        print(f"Config file not found found for: {file_path_pattern}")
        return jsonify({})
    
    file_path = matching_files[0]

    try:
        with open(file_path, "r") as f:
            data = json.load(f)
            return jsonify(data)
    except json.JSONDecodeError as e:
        print(f"Error reading JSON from {file_path}: Invalid JSON content: {e}")
        return jsonify({})


@app.route("/deleteRun", methods=["POST"])
def delete_run():
    """
    API endpoint to delete network and analysis results of a specific run.

    Expects a JSON payload with:
        filterGraphType (str): Graph type filter (default: "").
        filterRunId (str): RunID filter (default: "").

    Returns:
        Response: JSON confirmation {"text": "ok"}.
    """
    data = json.loads(request.data)

    for f in glob.iglob(cache_dir + f"/**/*{data["filterGraphType"] + data["filterRunId"]}.*", recursive=True):
        os.remove(f)

    return jsonify({"text": "ok"})

@app.route("/edgedetails")
def edge_details():
    import pandas as pd
    import re

    filterTime = request.args.get("filterTime", "X")
    filterAvRv = request.args.get("filterAvRv", "")
    filterGraphType = request.args.get("filterGraphType", "")
    filterRunId = request.args.get("filterRunId", "")
    source = request.args.get("source", "")
    target = request.args.get("target", "")

    if filterGraphType == "":
        subdir = config_manager.get_combined_analysis_file_name()
    else:
        subdir = "*"

    # 1. Load edge metrics
    file_path_pattern = os.path.join(cache_dir, subdir, "SNA_results", f"{filterTime}_{filterAvRv}", f"edge_sna_metrics{filterGraphType}{filterRunId}.json")
    matching_files = glob.glob(file_path_pattern)

    edge_data = {}
    if matching_files:
        with open(matching_files[0], "r", encoding="utf-8") as f:
            edges = json.load(f)
            for edge in edges:
                if (edge.get("source") == source and edge.get("target") == target) or \
                   (edge.get("source") == target and edge.get("target") == source):
                    edge_data = edge
                    break

    # 2. Load graph data (coin IDs per node)
    graph_path_pattern = os.path.join(cache_dir, subdir, "graph_export", f"{filterTime}_{filterAvRv}", f"networkx_export{filterGraphType}{filterRunId}.json")
    graph_files = glob.glob(graph_path_pattern)

    common_reasons = []
    source_coin_ids = set()
    target_coin_ids = set()

    if graph_files:
        with open(graph_files[0], "r", encoding="utf-8") as f:
            g_data = json.load(f)
            nodes = {n["id"]: n for n in g_data.get("nodes", [])}

            source_node = nodes.get(source, {})
            target_node = nodes.get(target, {})

            for coins in (source_node.get("relevant_coins_at_node") or {}).values():
                for c in (coins or []):
                    source_coin_ids.add(str(c[0]).strip())

            for coins in (target_node.get("relevant_coins_at_node") or {}).values():
                for c in (coins or []):
                    target_coin_ids.add(str(c[0]).strip())

            if filterGraphType != "_sim":
                s_clusters = {k for k in (source_node.get("relevant_coins_at_node") or {}).keys() if k}
                t_clusters = {k for k in (target_node.get("relevant_coins_at_node") or {}).keys() if k}
                shared_c = sorted(s_clusters & t_clusters)
                if shared_c:
                    common_reasons.extend([f"Shared die cluster: {c}" for c in shared_c])

    # Helper to resolve relative paths from config across project folders
    def resolve_cfg_path(raw_path, base_dir):
        if not raw_path:
            return ""
        candidates = [
            raw_path,
            os.path.join(base_dir, raw_path),
            os.path.join(base_dir, "Coin-Die-SNA-Interface", raw_path),
            os.path.join(os.path.dirname(base_dir), raw_path),
        ]
        for cand in candidates:
            if cand and os.path.exists(cand):
                return cand
        return ""

    # Helper to extract coin_id -> folder_type mapping from image directory structure
    def get_folder_types_from_images(run_cfg, base_dir):
        coin_to_types = {}
        paths_cfg = run_cfg.get("paths", {})
        img_roots = [
            resolve_cfg_path(paths_cfg.get("images_obverse", ""), base_dir),
            resolve_cfg_path(paths_cfg.get("images_reverse", ""), base_dir),
            resolve_cfg_path(config_manager.config.get("paths", {}).get("images_obverse", ""), base_dir),
            resolve_cfg_path(config_manager.config.get("paths", {}).get("images_reverse", ""), base_dir),
        ]
        visited_roots = set()
        for root_dir in img_roots:
            if not root_dir or not os.path.isdir(root_dir):
                continue
            norm_root = os.path.abspath(root_dir)
            if norm_root in visited_roots:
                continue
            visited_roots.add(norm_root)

            for sub_name in os.listdir(norm_root):
                sub_path = os.path.join(norm_root, sub_name)
                if not os.path.isdir(sub_path):
                    continue
                for fname in os.listdir(sub_path):
                    fpath = os.path.join(sub_path, fname)
                    if not os.path.isfile(fpath):
                        continue
                    stem = os.path.splitext(fname)[0].strip()
                    # Strip trailing side suffix (_a, _r, _av, _rev, _obv) if present
                    clean_id = re.sub(r"_(a|r|av|rev|obv)$", "", stem, flags=re.IGNORECASE)
                    for cid in {stem, clean_id}:
                        coin_to_types.setdefault(cid, set()).add(sub_name)
        return coin_to_types

    # 3. For Similarity Networks (_sim): evaluate run config, CSV & image folder structure
    if filterGraphType == "_sim" and source_coin_ids and target_coin_ids:
        cfg_pattern = os.path.join(cache_dir, "*", "config", "run_config", f"config{filterGraphType}{filterRunId}.json")
        cfg_files = glob.glob(cfg_pattern)

        if cfg_files:
            with open(cfg_files[0], "r", encoding="utf-8") as f:
                run_cfg = json.load(f)

            net_settings = run_cfg.get("network_settings", {})
            id_col = net_settings.get("id_attribute", "ID")
            raw_csv_path = run_cfg.get("paths", {}).get("findspot_data", "")
            base_dir = os.path.dirname(os.path.abspath(__file__))

            csv_path = resolve_cfg_path(raw_csv_path, base_dir) or \
                       resolve_cfg_path(config_manager.config.get("paths", {}).get("findspot_data", ""), base_dir)
            if not csv_path and raw_csv_path:
                csv_path = find_file(base_dir, os.path.basename(raw_csv_path)) or ""

            target_attributes = []
            edgetype_label = filterAvRv
            for et in net_settings.get("edgetypes", []):
                if et.get("id") == filterAvRv:
                    edgetype_label = et.get("display_name", filterAvRv)
                    attr = et.get("attribute", [])
                    target_attributes = attr if isinstance(attr, list) else [attr]
                    break

            df = None
            matched_id_col = None
            if csv_path and os.path.isfile(csv_path):
                try:
                    with open(csv_path, "r", encoding="utf-8", errors="replace") as f_csv:
                        first_line = f_csv.readline()
                    sep = ";" if first_line.count(";") > first_line.count(",") else ","

                    df = pd.read_csv(csv_path, sep=sep, dtype=str).fillna("")
                    df.columns = [c.strip() for c in df.columns]

                    for candidate_col in [id_col, "ID", "id", "coin_id"] + list(df.columns):
                        actual_id = next((c for c in df.columns if c.lower() == candidate_col.lower()), None)
                        if actual_id:
                            cleaned = df[actual_id].str.strip().str.replace(r"\.0$", "", regex=True)
                            if cleaned.isin(source_coin_ids).any():
                                matched_id_col = actual_id
                                df[actual_id] = cleaned
                                break
                except Exception as e:
                    common_reasons.append(f"CSV read error: {e}")

            for col in target_attributes:
                norm_target = col.lower().replace("_", "").replace(" ", "")
                actual_col = None
                if df is not None:
                    actual_col = next(
                        (c for c in df.columns if c.lower().replace("_", "").replace(" ", "") == norm_target),
                        None
                    )

                # Case A: Column exists in CSV
                if actual_col and df is not None and matched_id_col:
                    df_source = df[df[matched_id_col].isin(source_coin_ids)]
                    df_target = df[df[matched_id_col].isin(target_coin_ids)]

                    s_vals = df_source[actual_col].str.strip()
                    t_vals = df_target[actual_col].str.strip()

                    s_counts = s_vals[s_vals != ""].value_counts().to_dict()
                    t_counts = t_vals[t_vals != ""].value_counts().to_dict()

                    shared_vals = sorted(set(s_counts.keys()) & set(t_counts.keys()))
                    if shared_vals:
                        for val in shared_vals:
                            common_reasons.append(
                                f"<b>{actual_col}:</b> {val} ({source}: {s_counts[val]}×, {target}: {t_counts[val]}×)"
                            )
                    else:
                        s_list = ", ".join(f"{k} ({v}×)" for k, v in list(s_counts.items())[:5]) or "<i>no entries / empty</i>"
                        t_list = ", ".join(f"{k} ({v}×)" for k, v in list(t_counts.items())[:5]) or "<i>no entries / empty</i>"
                        common_reasons.append(f"<b>Dimension:</b> {edgetype_label} (<code>{actual_col}</code>)")
                        common_reasons.append(f"<b>{source}:</b> {s_list}")
                        common_reasons.append(f"<b>{target}:</b> {t_list}")

                # Case B: Die cluster attributes (dataset-obverse / dataset-reverse) from graph JSON
                elif norm_target in ("datasetobverse", "datasetreverse"):
                    side_suffix = "_a" if norm_target == "datasetobverse" else "_r"
                    s_clusters = {
                        k for k in (source_node.get("relevant_coins_at_node") or {}).keys()
                        if k and (k.endswith(side_suffix) or "_" not in k)
                    }
                    t_clusters = {
                        k for k in (target_node.get("relevant_coins_at_node") or {}).keys()
                        if k and (k.endswith(side_suffix) or "_" not in k)
                    }
                    shared_c = sorted(s_clusters & t_clusters)
                    if shared_c:
                        for c_id in shared_c:
                            s_cnt = len((source_node.get("relevant_coins_at_node") or {}).get(c_id, []))
                            t_cnt = len((target_node.get("relevant_coins_at_node") or {}).get(c_id, []))
                            common_reasons.append(
                                f"<b>{col}:</b> {c_id} ({source}: {s_cnt}×, {target}: {t_cnt}×)"
                            )
                    else:
                        common_reasons.append(f"<b>{col}:</b> No shared die clusters between {source} and {target}")

                # Case C: Attribute 'type' derived from image folder structure
                elif norm_target == "type":
                    coin_to_types = get_folder_types_from_images(run_cfg, base_dir)
                    if coin_to_types:
                        s_counts = {}
                        for cid in source_coin_ids:
                            for t_val in coin_to_types.get(cid, []):
                                s_counts[t_val] = s_counts.get(t_val, 0) + 1

                        t_counts = {}
                        for cid in target_coin_ids:
                            for t_val in coin_to_types.get(cid, []):
                                t_counts[t_val] = t_counts.get(t_val, 0) + 1

                        shared_vals = sorted(set(s_counts.keys()) & set(t_counts.keys()))
                        if shared_vals:
                            for val in shared_vals:
                                common_reasons.append(
                                    f"<b>type (folder):</b> {val} ({source}: {s_counts[val]}×, {target}: {t_counts[val]}×)"
                                )
                        else:
                            s_list = ", ".join(f"{k} ({v}×)" for k, v in list(s_counts.items())[:5]) or "<i>none</i>"
                            t_list = ", ".join(f"{k} ({v}×)" for k, v in list(t_counts.items())[:5]) or "<i>none</i>"
                            common_reasons.append(f"<b>Dimension:</b> {edgetype_label} (<code>type</code>)")
                            common_reasons.append(f"<b>{source}:</b> {s_list}")
                            common_reasons.append(f"<b>{target}:</b> {t_list}")
                    else:
                        common_reasons.append("Attribute 'type' could not be resolved from image directories (images_obverse / images_reverse empty or not found).")
                else:
                    common_reasons.append(f"Column '{col}' not found in CSV.")

            if not common_reasons:
                common_reasons.append(
                    f"Similarity dimension: <b>{edgetype_label}</b> ({', '.join(target_attributes)})"
                )

    edge_data["common_clusters"] = common_reasons
    return jsonify(edge_data)


@app.route("/dataprofile")
def data_profile():
    import html
    import math
    import pandas as pd

    csv_path = config_manager.config.get("paths", {}).get("findspot_data", "")
    if not csv_path or not os.path.isfile(csv_path):
        return f"CSV file not found: '{csv_path}'", 404

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        first_line = f.readline()
    sep = ";" if first_line.count(";") > first_line.count(",") else ","
    df = pd.read_csv(csv_path, sep=sep)
    df.columns = [str(c).strip() for c in df.columns]

    n_rows, n_cols = df.shape
    n_dupes = int(df.duplicated().sum())
    n_missing_cells = int(df.isna().sum().sum())
    total_cells = max(n_rows * n_cols, 1)
    missing_pct = (n_missing_cells / total_cells) * 100

    alerts = []
    column_cards = []

    if n_dupes > 0:
        alerts.append(("warn", f"<b>{n_dupes}</b> duplicate row(s) detected."))

    for col in df.columns:
        s = df[col]
        miss = int(s.isna().sum())
        miss_p = (miss / max(n_rows, 1)) * 100
        nunique = int(s.nunique(dropna=True))

        if miss > 0:
            alerts.append(("warn", f"<b>{html.escape(col)}:</b> {miss} missing value(s) ({miss_p:.1f}%)."))
        if nunique <= 1 and n_rows > 1:
            alerts.append(("info", f"<b>{html.escape(col)}:</b> constant value across all rows."))

        # Check if column is numeric (also handle comma decimal separators)
        s_clean = s.dropna()
        if pd.api.types.is_numeric_dtype(s):
            num_s = s.dropna().astype(float)
        else:
            parsed = pd.to_numeric(
                s_clean.astype(str).str.strip().str.replace(",", ".", regex=False),
                errors="coerce"
            )
            num_s = parsed.dropna() if len(s_clean) > 0 and parsed.notna().mean() >= 0.8 else pd.Series(dtype=float)

        if len(num_s) >= 4:
            mean_v = float(num_s.mean())
            std_v = float(num_s.std(ddof=1))
            min_v = float(num_s.min())
            max_v = float(num_s.max())
            q1 = float(num_s.quantile(0.25))
            median_v = float(num_s.median())
            q3 = float(num_s.quantile(0.75))
            iqr = q3 - q1

            # Outliers via 1.5 * IQR
            low_bound = q1 - 1.5 * iqr
            high_bound = q3 + 1.5 * iqr
            outliers = int(((num_s < low_bound) | (num_s > high_bound)).sum()) if iqr > 0 else 0
            if outliers > 0:
                alerts.append(("warn", f"<b>{html.escape(col)}:</b> {outliers} statistical outlier(s) detected (IQR)."))

            # Skewness, Kurtosis & Bimodality Coefficient (BC)
            skew_v = float(num_s.skew())
            kurt_v = float(num_s.kurt())  # excess kurtosis (normal = 0)
            n = len(num_s)
            bc = None
            if not math.isnan(skew_v) and not math.isnan(kurt_v) and n > 3:
                denom = kurt_v + 3.0 * ((n - 1) ** 2) / ((n - 2) * (n - 3))
                if denom > 0:
                    bc = (skew_v ** 2 + 1.0) / denom
                    if bc > 0.555 and nunique >= 5:
                        alerts.append((
                            "danger",
                            f"<b>{html.escape(col)}:</b> Possible <b>bimodal / camel-hump distribution</b> "
                            f"(Bimodality Coefficient = {bc:.3f} &gt; 0.555, Kurtosis = {kurt_v:.2f})."
                        ))
            if not math.isnan(skew_v) and abs(skew_v) > 1.5:
                alerts.append(("info", f"<b>{html.escape(col)}:</b> strongly skewed distribution (Skewness = {skew_v:.2f})."))

            # Build SVG Histogram (12 bins) with start-value label under each bar
            bins = 12
            if max_v > min_v:
                bin_edges = [min_v + i * (max_v - min_v) / bins for i in range(bins + 1)]
                counts = [0] * bins
                for val in num_s:
                    idx = int((val - min_v) / (max_v - min_v) * bins)
                    counts[min(idx, bins - 1)] += 1
            else:
                bin_edges = [min_v, max_v]
                counts = [len(num_s)]

            max_c = max(counts) or 1
            plot_w, plot_h, pad_l, pad_t = 240, 62, 22, 16
            bar_w = plot_w / max(len(counts), 1)
            mid_v = (min_v + max_v) / 2

            bars_svg = (
                f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" stroke="#ccc" stroke-width="1"/>'
                f'<line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{pad_l + plot_w}" y2="{pad_t + plot_h}" stroke="#ccc" stroke-width="1"/>'
                f'<text x="{pad_l - 4}" y="{pad_t + 6}" text-anchor="end" font-size="9" fill="#666">{max_c}</text>'
                f'<text x="{pad_l - 4}" y="{pad_t + plot_h}" text-anchor="end" font-size="9" fill="#666">0</text>'
            )

            for i, c in enumerate(counts):
                h = (c / max_c) * plot_h
                x = pad_l + i * bar_w + 1
                y = pad_t + plot_h - h
                b_start = bin_edges[i] if len(bin_edges) > i + 1 else min_v
                b_end = bin_edges[i + 1] if len(bin_edges) > i + 1 else max_v
                cx = x + (bar_w - 2) / 2

                bars_svg += (
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(bar_w - 2, 1):.1f}" height="{h:.1f}" fill="#2b8cbe" rx="2">'
                    f'<title>Range: {b_start:.2f} – {b_end:.2f} | Count: {c}</title></rect>'
                )
                # Count directly above non-empty bars
                if c > 0:
                    bars_svg += (
                        f'<text x="{cx:.1f}" y="{y - 3:.1f}" text-anchor="middle" '
                        f'font-size="8.5" fill="#333">{c}</text>'
                    )
                # Start value directly below every bar
                label_val = f"{b_start:.0f}" if abs(max_v - min_v) >= 10 else f"{b_start:.1f}"
                bars_svg += (
                    f'<text x="{cx:.1f}" y="{pad_t + plot_h + 11:.1f}" text-anchor="middle" '
                    f'font-size="7.5" fill="#777">{label_val}</text>'
                )

            bc_badge = (
                f'<span class="badge danger">Bimodal? BC={bc:.2f}</span>'
                if bc is not None and bc > 0.555 and nunique >= 5
                else (f'<span class="badge ok">BC={bc:.2f}</span>' if bc is not None else "")
            )

            column_cards.append(f"""
            <div class="card">
                <div class="card-head">
                    <h3>{html.escape(col)} <span class="type">numeric</span></h3>
                    <div>{bc_badge}</div>
                </div>
                <div class="card-body">
                    <table class="stats">
                        <tr><td>Unique</td><td>{nunique}</td><td>Mean</td><td>{mean_v:.3f}</td></tr>
                        <tr><td>Missing</td><td>{miss} ({miss_p:.1f}%)</td><td>Std Dev</td><td>{std_v:.3f}</td></tr>
                        <tr><td>Min / Max</td><td>{min_v:.3f} / {max_v:.3f}</td><td>Median</td><td>{median_v:.3f}</td></tr>
                        <tr><td>Skewness</td><td>{skew_v:.3f}</td><td>Kurtosis</td><td>{kurt_v:.3f}</td></tr>
                        <tr><td>Outliers (IQR)</td><td>{outliers}</td><td>Q1 / Q3</td><td>{q1:.3f} / {q3:.3f}</td></tr>
                    </table>
                    <div class="chart-box">
                        <svg width="268" height="96" viewBox="0 0 268 96">{bars_svg}</svg>
                        <div class="chart-axis" style="padding-left:22px;">
                            <span>{min_v:.2f}</span><span>Mid: {mid_v:.2f}</span><span>{max_v:.2f}</span>
                        </div>
                    </div>
                </div>
            </div>
            """)
        else:
            top_vals = s_clean.astype(str).value_counts().head(5)
            rows_html = "".join(
                f'<tr><td>{html.escape(str(k)[:40])}</td><td style="text-align:right">{v} ({v/max(len(s_clean),1)*100:.1f}%)</td></tr>'
                for k, v in top_vals.items()
            ) or '<tr><td colspan="2"><i>No values</i></td></tr>'

            column_cards.append(f"""
            <div class="card">
                <div class="card-head">
                    <h3>{html.escape(col)} <span class="type">categorical</span></h3>
                </div>
                <div class="card-body">
                    <table class="stats">
                        <tr><td>Unique</td><td>{nunique}</td><td>Missing</td><td>{miss} ({miss_p:.1f}%)</td></tr>
                    </table>
                    <div class="top-vals">
                        <div class="sub">Top values</div>
                        <table class="stats">{rows_html}</table>
                    </div>
                </div>
            </div>
            """)

    alerts_html = "".join(
        f'<div class="alert {level}">{msg}</div>' for level, msg in alerts
    ) or '<div class="alert ok">No anomalies or distribution warnings detected.</div>'

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Coin & Findspot Data Profile</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 24px 32px; background: #f4f6f8; color: #222; }}
  h1 {{ margin: 0 0 4px 0; }}
  .subtitle {{ color: #666; font-size: 13px; margin-bottom: 20px; }}
  .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin-bottom: 20px; }}
  .kpi {{ background: #fff; padding: 14px 16px; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
  .kpi .val {{ font-size: 24px; font-weight: 700; color: #2b8cbe; }}
  .kpi .lbl {{ font-size: 12px; color: #666; }}
  .alerts {{ background: #fff; padding: 14px 16px; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 20px; }}
  .alert {{ padding: 6px 10px; border-radius: 4px; margin-top: 6px; font-size: 13px; border-left: 4px solid #ccc; background: #fafafa; }}
  .alert.danger {{ border-left-color: #c62828; background: #fdecea; }}
  .alert.warn {{ border-left-color: #ef6c00; background: #fff4e5; }}
  .alert.info {{ border-left-color: #2b8cbe; background: #e8f4fa; }}
  .alert.ok {{ border-left-color: #2e7d32; background: #e8f5e9; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(460px, 1fr)); gap: 14px; }}
  .card {{ background: #fff; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); padding: 14px 16px; }}
  .card-head {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #eee; padding-bottom: 8px; margin-bottom: 10px; }}
  .card-head h3 {{ margin: 0; font-size: 15px; }}
  .type {{ font-size: 11px; font-weight: 500; color: #666; background: #eef1f4; padding: 2px 6px; border-radius: 4px; margin-left: 6px; }}
  .badge {{ font-size: 11px; font-weight: 600; padding: 2px 7px; border-radius: 10px; }}
  .badge.danger {{ background: #fdecea; color: #c62828; }}
  .badge.ok {{ background: #e8f5e9; color: #2e7d32; }}
  .card-body {{ display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap; }}
  .stats {{ border-collapse: collapse; font-size: 12px; flex: 1; min-width: 210px; }}
  .stats td {{ padding: 3px 6px; border-bottom: 1px solid #f0f0f0; }}
  .stats td:nth-child(odd) {{ color: #666; }}
  .chart-box {{ display: flex; flex-direction: column; align-items: stretch; }}
  .chart-axis {{ display: flex; justify-content: space-between; font-size: 10px; color: #777; }}
  .sub {{ font-size: 11px; font-weight: 600; color: #555; margin: 4px 0; }}
  .top-vals {{ flex: 1; min-width: 200px; }}
</style>
</head>
<body>
  <h1>Coin &amp; Findspot Data Profile</h1>
  <div class="subtitle">Source: {html.escape(csv_path)}</div>
  <div class="summary">
    <div class="kpi"><div class="val">{n_rows}</div><div class="lbl">Rows</div></div>
    <div class="kpi"><div class="val">{n_cols}</div><div class="lbl">Columns</div></div>
    <div class="kpi"><div class="val">{missing_pct:.1f}%</div><div class="lbl">Missing cells ({n_missing_cells})</div></div>
    <div class="kpi"><div class="val">{n_dupes}</div><div class="lbl">Duplicate rows</div></div>
  </div>
  <div class="alerts">
    <strong>Alerts &amp; Distribution Checks ({len(alerts)})</strong>
    {alerts_html}
  </div>
  <div class="grid">
    {''.join(column_cards)}
  </div>
</body>
</html>"""

    return page

if __name__ == "__main__":
    config_manager = ConfigManager('Coin-Die-SNA-Interface/config/config.json')
    cache_dir = config_manager.config["paths"]["cache_dir"]
    
    vis_wrapper = VisualizationWrapper(config_manager)
    app.run(host="0.0.0.0", port=5001, debug=True, use_reloader=False)


