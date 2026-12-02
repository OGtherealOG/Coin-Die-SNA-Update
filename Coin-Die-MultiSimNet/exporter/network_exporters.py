""" Export functions for network data.

This module provides functions to export network objects in several formats.

"""

__author__ = "Anna-Lena Buccoli"

import json
import os
import copy
import networkx as nx
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from shapely.geometry import LineString


def remove_complex_attributes(network, multilayer=False, simplify_lists=True):
    """ Simplify complex attributes (e.g. lists or tupel) as they cannot be exported in some formats.
        For multilayer networks, nodeIDs are transformed to "nodeID_layer". 

        Args:
            network (json): Network data
            multilayer (boolean): Whether the data is from a multilayer network
            simplify_lists (boolean): Whether to simplify complex attributes (e.g. lists)

        Returns:
            json object: Network data without complex attributes
    """

    network_copy = copy.deepcopy(network)

    for data in network_copy["nodes"]:
        if not multilayer:
            data["id"] = data["node_name"]
        for key, value in list(data.items()):
            if multilayer and key == "id":
                data["layer"] = value[1]
                data["id"] = f"{value[0]}_{value[1]}"
            elif simplify_lists and not (isinstance(value, (str, int, float, bool)) or value is None):
                data[key] = str(data[key])

    for data in network_copy["edges"]:
        for key, value in list(data.items()):
            if multilayer and key in ["source", "target"]:
                data[f"{key}_layer"] = value[1]
                data[key] = f"{value[0]}_{value[1]}"
            elif simplify_lists and not (isinstance(value, (str, int, float, bool)) or value is None) or key == "key":
                data[key] = str(data[key])
           

    return network_copy


def export_network_json(network, directory, ending, multilayer=False):
    """ Export network as JSON file.

        Args:
            network (json): Network data which will be saved
            directory (str): Path where to save the data
            ending (str): Ending of the filename 
            multilayer (boolean): Whether the data is (part of) a multilayer network
    """  
  
    output_directory = os.path.join(directory, f"networkx_export_{ending}.json")
    os.makedirs(os.path.dirname(output_directory), exist_ok=True)

    simple_network = remove_complex_attributes(network, multilayer, False)

    simple_network = json.dumps(simple_network, indent=4)
    with open(output_directory, "w") as f:
            f.write(simple_network)


def export_network_csv(network, directory, ending, multilayer=False):
    """ Export network as CSV file.

        Args:
            network (json): Network data which will be saved
            directory (str): Path where to save the data
            ending (str): Ending of the filename 
            multilayer (boolean): Whether the data is (part of) a multilayer network
    """

    output_directory_nodes = os.path.join(directory, f"networkx_export_nodes_{ending}.csv")
    os.makedirs(os.path.dirname(output_directory_nodes), exist_ok=True)
    output_directory_edges = os.path.join(directory, f"networkx_export_edges_{ending}.csv")
    os.makedirs(os.path.dirname(output_directory_edges), exist_ok=True)

    simple_network = remove_complex_attributes(network, multilayer)

    nodes_df = pd.DataFrame(simple_network["nodes"])
    nodes_df = nodes_df.set_index("id")
    edges_df = pd.DataFrame(simple_network["edges"])

    nodes_df.to_csv(output_directory_nodes)
    edges_df.to_csv(output_directory_edges, index=False)


def export_network_graphml(network, directory, ending, multilayer=False):
    """ Export network as GraphML file.

        Args:
            network (json): Network data which will be saved
            directory (str): Path where to save the data
            ending (str): Ending of the filename 
            multilayer (boolean): Whether the data is (part of) a multilayer network
    """

    output_directory = os.path.join(directory, f"networkx_export_{ending}.graphml")
    os.makedirs(os.path.dirname(output_directory), exist_ok=True)

    simple_network = remove_complex_attributes(network, multilayer)
    nx.write_graphml(nx.node_link_graph(simple_network), output_directory)


def export_network_gexf(network, directory, ending, multilayer=False):
    """ Export network as GEXF file.

        Args:
            network (json): Network data which will be saved
            directory (str): Path where to save the data
            ending (str): Ending of the filename 
            multilayer (boolean): Whether the data is (part of) a multilayer network
    """

    output_directory = os.path.join(directory, f"networkx_export_{ending}.gexf")
    os.makedirs(os.path.dirname(output_directory), exist_ok=True)
    
    simple_network = remove_complex_attributes(network, multilayer)
    nx.write_gexf(nx.node_link_graph(simple_network), output_directory)


def export_network_geojson(network, directory, ending, multilayer=False):
    """ Export network as GeoJSON file.

        Args:
            network (json): Network data which will be saved
            directory (str): Path where to save the data
            ending (str): Ending of the filename 
            multilayer (boolean): Whether the data is (part of) a multilayer network
    """    

    simple_network = remove_complex_attributes(network, multilayer)

    points = {}
    node_features = []
    for data in simple_network["nodes"]:
        try:
            p = Point(data["lon"], data["lat"])
        except Exception as e:
            print(f"Node{data['id']} has no coordinates. Export as geojson not possible.")
            return
        points[data["id"]] = p
        node_features.append({
            "id": data["id"],
            "geometry": p,
            **{k:v for k,v in data.items() if k not in ["lat", "lon", "id", "geometry"]}
        })

    edge_features = []
    for data in simple_network["edges"]:
        p1 = points[data["source"]]
        p2 = points[data["target"]]
        edge_features.append({
            "source": data["source"],
            "target": data["target"],
            "geometry": LineString([p1, p2]),
            **{k:v for k,v in data.items() if k not in ["source", "target", "geometry"]}
        })

    nodes_output_directory = os.path.join(directory, f"networkx_export_nodes_{ending}.geojson")
    os.makedirs(os.path.dirname(nodes_output_directory), exist_ok=True)

    edges_output_directory = os.path.join(directory, f"networkx_export_edges_{ending}.geojson")
    os.makedirs(os.path.dirname(edges_output_directory), exist_ok=True)

    if len(node_features) > 0:
        gdf_nodes = gpd.GeoDataFrame(node_features, geometry="geometry", crs="EPSG:4326")
        gdf_nodes.to_file(nodes_output_directory, driver="GeoJSON", engine="pyogrio")

    if len(edge_features) > 0:
        gdf_edges = gpd.GeoDataFrame(edge_features, geometry="geometry", crs="EPSG:4326")
        gdf_edges.to_file(edges_output_directory, driver="GeoJSON", engine="pyogrio")
