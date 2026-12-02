""" Manage the export of the networks, metrics and communities.

This module provides functions to handle the export of the networks as well as the metric and community detection results.
Registries are used to call the functions associated with the defined export formats.

"""

__author__ = "Anna-Lena Buccoli"

import os
import copy
import networkx as nx
import numpy as np
from .network_exporters import export_network_json, export_network_csv, export_network_graphml, export_network_gexf, export_network_geojson
from .sna_results_exporters import export_sna_json, export_sna_csv


# Mapping of export format to function
NETWORK_EXPORTERS = {
    "json": export_network_json,
    "csv": export_network_csv,
    "graphml": export_network_graphml,
    "gexf": export_network_gexf,
    "geojson": export_network_geojson
}

SNA_RESULTS_EXPORTERS = {
    "json": export_sna_json,
    "csv": export_sna_csv
}

# List of all implemented export formats to check the given configuration
VALID_NETWORK_EXPORT_FORMATS = NETWORK_EXPORTERS.keys()
VALID_SNA_EXPORT_FORMATS = SNA_RESULTS_EXPORTERS.keys()


def remove_np_array_json(network):
    """ Remove numpy arrays from given network json object 

        Args:
            network (json): Network data
        
        Returns:
            json object: Network data without numpy arrays
    """

    network_copy = copy.deepcopy(network)

    for data in network_copy["nodes"]:
        for key, value in list(data.items()):
            if isinstance(value, np.ndarray):
                del data[key]

    for data in network_copy["edges"]:
        for key, value in list(data.items()):
            if isinstance(value, np.ndarray):
                del data[key]

    return network_copy


def export_network(network, directory_formats, folder, ending, multilayer=False):
    """ Handle the export of network.

        Args:
            network (NetworkX Graph | Py3plex multinet): Network which should be saved
            directory_formats (dict): Export information as {directory:[formats]} 
            folder (str): Defining in which folder the network should be saved (e.g. type_side)
            ending (str): Ending of the filename 
            multilayer (boolean): Whether the network is (part of) a multilayer network            
    """

    # Convert network to json object to standardize subsequent handling
    if not multilayer:
        network = nx.node_link_data(network, edges="edges")
    else:
        if isinstance(network, nx.Graph):
            network = nx.node_link_data(network, edges="edges")
            network = remove_np_array_json(network)
        else:
            network = network.to_json()
            network = remove_np_array_json(network)

    # Remove distance from edge attributes
    for i in network["edges"]:
        if "distance" in i: 
            del i["distance"]

    # If a directory is defined, export the network in all given formats
    for directory, formats in directory_formats.items():
        if directory == "":
            continue
        for f in formats:
            if f not in NETWORK_EXPORTERS:
                print(f"Network export format {f} not supported")
                continue
            output_directory = os.path.join(directory, "graph_export", folder)
            NETWORK_EXPORTERS[f](network, output_directory, ending, multilayer)


def export_metrics(sna_results, directory_formats, metric, folder, ending, multilayer=False):
    """ Handle the export of sna results and community data

        Args:
            sna_results (dict): Data to save as {result_type:data} (e.g. result_type could be community_data, node_sna_metrics)
            directory_formats (dict): Export information as {directory:[formats]}
            metric (str): Sub-directory where the data should be saved (e.g. SNA results)
            folder (str): Defining in which folder the network should be saved (e.g. type_side)
            ending (str): Ending of the filename 
            multilayer (boolean): Whether the data is (part of) a multilayer network            
    """

    for metric_type,results in sna_results.items():
        # Remove distance from edge attributes
        if metric_type == "edge_sna_metrics":
            for data in results:
                del data["distance"]

        # If a directory is defined, export the data in all given formats
        for directory, formats in directory_formats.items():
            if directory == "":
                continue
            for f in formats:
                if f not in SNA_RESULTS_EXPORTERS:
                    print(f"SNA results export format {f} not supported")
                    continue

                output_directory = os.path.join(directory, metric, folder, f"{metric_type}_{ending}.{f}")
                os.makedirs(os.path.dirname(output_directory), exist_ok=True)
                SNA_RESULTS_EXPORTERS[f](results, output_directory, multilayer)

