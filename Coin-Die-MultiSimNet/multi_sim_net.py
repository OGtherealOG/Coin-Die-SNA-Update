""" Main script for multilayer network analysis pipeline.

This script orchestrates the full workflow and initializes all required modules.
It loads and validates the configuration, reads the input data, creates the monoplex and multilayer networks,
calculates SNA metrics, calculates layer similarities for the multilayer network and exports the results.

It also provides a function to retrieve the attributes and values of the input data.

"""

__author__ = "Anna-Lena Buccoli"

import sys
import os
import logging
import networkx as nx
from datetime import datetime
from network_config_check import load_local_config, check_config, check_config_attributes
from read_data import get_data
from data_to_network import create_network, create_multilayer_network, prepare_data
from sna_metrics import sna_metrics_weighted, get_communities
from multilayer_similarity_analysis import sna_layer_comparison
from exporter.export_manager import export_network, export_metrics
from cache_geolocation import init_cache

logging.getLogger().setLevel(logging.CRITICAL)


def run_multi_sim_net(config=None):
    """ Read the data and config. Calculate similarity and multilayer networks, SNA metrics and multilayer analysis. Save the results.

        Args:
            config (dict | None): Configuration with paths to the data and network config. If None, a local config will be used.
    """

    # Read the local config, if no config is given
    if config is None: 
        config = load_local_config()
    # Check the config
    if config:
        config = check_config(config)
    if config is None:
        return None

    if config["network_settings"]["node_coordinates"] == "osm":
        init_cache()

    # Read the data from the given paths
    try:
        data = get_data(config)
    except FileNotFoundError as e:
        print(e)
        return None
    
    if len(data) < 1:
        return None

    config = check_config_attributes(config, data.columns)
    if config is None:
        return None

    if "run_id" not in config["network_settings"]:
        run_id = f"{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}"
        config["network_settings"]["run_id"] = run_id

    filename_ending = f"{config["network_settings"]["network_name"]}_{config["network_settings"]["run_id"]}"

    if config["network_settings"]["run_name"] == "":
        config["network_settings"]["run_name"] = config["network_settings"]["run_id"].replace("_", " ")
        

    # Get basic configurations
    network_config = config["network_settings"]
    output_directory =config["paths"]["sna_output_directory"]
    cache_directory = config["paths"]["cache_dir"]
    network_output = {output_directory: network_config["network_export_format"], cache_directory:["json"]}
    sna_output = {output_directory: network_config["sna_results_export_format"], cache_directory:["json"]}
       
    data = prepare_data(network_config, data)

    if len(data) < 1:
        return None

    if network_config["save_network_sna"]:
        # Similarity networks created with all data
        for edgetype in network_config["edgetypes"]:
            layer_filter = None
            if network_config["aggregated_layer_data"] and len(network_config["layers"]) > 0:
                if network_config["layers_type"] == "discrete":
                   layer_filter = list({j for i in network_config["layers"] for j in i["layer_values"]})
                elif network_config["layers_type"] == "continuous":
                    layer_filter = [[i["layer_values"][0], i["layer_values"][1]] for i in network_config["layers"]]
            network = create_network(network_config, data, edgetype, layer_filter) # Create the network
            if network == None:
                continue
            sna_results = sna_metrics_weighted(network) # SNA metric calculations
            community_data = get_communities(network) # Community detection

            # Save the data to cache and output directories
            export_network(network, network_output, f"X_{edgetype["id"]}", filename_ending) # Save the network
            export_metrics(sna_results, sna_output, "SNA_results", f"X_{edgetype["id"]}", filename_ending) # Save SNA metrics
            export_metrics(community_data, sna_output, "subgraphs", f"X_{edgetype["id"]}", filename_ending) # Save the community data
       
    allLayers = set()
    if len(network_config["layers"]) > 0:
        sys.stdout = open(os.devnull, "w")
        sys.stderr = open(os.devnull, "w")
        # Similarity networks as multilayer network
        isMultilayer = True
        for edgetype in network_config["edgetypes"]:
            ml_network, layers = create_multilayer_network(network_config, data, edgetype) # Create the network
            if len(layers) == 0:
                continue
            allLayers.update(layers)

            # Save the multilayer network data, if it is explicitly declared
            if network_config["save_network_sna"]:
                export_network(ml_network, network_output, f"multilayer_{edgetype["id"]}", filename_ending, isMultilayer)
            
            # Calc and save the multilayer comparison, if it is explicitly declared
            if network_config["calc_layer_comparison"] and len(layers) > 1:
                ml_sna_results = sna_layer_comparison(network_config, ml_network, layers, edgetype)
                export_metrics(ml_sna_results, sna_output, "SNA_results", f"multilayer_{edgetype["id"]}", filename_ending, isMultilayer)
          
            # Calc and save metrics and communities for each layer, if it is explicitly declared
            if network_config["save_network_sna"]:
                layer_names, layer_networks, _ = ml_network.get_layers()
                for layer_name, layer_network in zip(layer_names, layer_networks):
                    nx_network = nx.Graph(layer_network)
                    sna_results = sna_metrics_weighted(nx_network) # SNA metric calculation
                    community_data = get_communities(nx_network) # Community detection

                    export_network(nx_network, network_output, f"{layer_name}_{edgetype["id"]}", filename_ending, isMultilayer) # Save the network
                    export_metrics(sna_results, sna_output, "SNA_results", f"{layer_name}_{edgetype["id"]}", filename_ending, isMultilayer) # Save SNA metrics
                    export_metrics(community_data, sna_output, "subgraphs", f"{layer_name}_{edgetype["id"]}", filename_ending, isMultilayer) # Save the community data

        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__


    # Save only layers that exist with this configuration
    existing_layers = []
    for l in config["network_settings"]["layers"]:
        if l["layer_name"] in allLayers:
            existing_layers.append(l)
    config["network_settings"]["layers"] = existing_layers

    # Save the config
    if network_config["save_network_sna"]:
        if len(network_config["network_export_format"]) > 0 or len(network_config["network_export_format"]) > 0:
            config_output = {output_directory: ["json"], cache_directory: ["json"]}
        else:
            config_output = {cache_directory: ["json"]}
        export_metrics({"config":config}, config_output, "config", "run_config", filename_ending)


def data_attributes(config=None):
    """ Find column names and values of the given data.

        Args:
            config (dict | None): Configuration with paths to the data and network config. If None, a local config will be used.

        Returns:
            dict: Column names as keys and values of each column
    """
    
    # Read the local config, if no config is given
    if not config: 
        config = load_local_config()
    # Check the config
    if config:
        config = check_config(config)
    if not config:
        return None

    # Read the data from the given paths
    try:
        data = get_data(config)
    except FileNotFoundError as e:
        print(e)
        return None
    
    data = data.fillna("")
    result = {col: data[col].apply(lambda x: tuple(x) if isinstance(x, list) else x).unique().tolist() for col in data.columns}

    return result



if __name__ == "__main__":
    run_multi_sim_net()
