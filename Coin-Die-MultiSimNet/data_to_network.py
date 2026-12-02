""" Calculate monoplex and multilayer networks for a dataset.

This module filters the data, calculates the incidence and adjacency matrices and creates a NetworkX network with node and edge attributes.
For multilayer networks, the networks of all layers are calculated and combined into a Py3plex multilayer network with connecting inter-layer edges.

"""

__author__ = "Anna-Lena Buccoli"

import numpy as np
import pandas as pd
import networkx as nx
import copy
from sklearn.metrics import pairwise_distances
from py3plex.core import multinet
from cache_geolocation import get_findspot_coordinate

# List of all implemented similarity measures to check the given configuration
VALID_METRICS = ["binarized", "brainerd-robinson", "manhattan", "euclidean", "jaccard", "cosine"]


def create_adjacency_matrix(incidence_matrix, metric, edge_weight_threshold):
    """ Calculate the adjacency matrix based on the selected similarity measure.
    
        Args:
            incidence_matrix (DataFrame): Incidence matrix
            metric (str): Metric for similarity calculation
            edge_weight_threshold (float): Edges with a lower weight will be removed (set to 0)

        Returns:
            DataFrame: Adjacency matrix
    """

    if metric == "binarized":
        adjacency = incidence_matrix.dot(incidence_matrix.T)
        adjacency = (adjacency > 0).astype(int)
    elif metric == "brainerd-robinson":
        incidence_matrix_norm = incidence_matrix.div(incidence_matrix.sum(axis=1), axis=0)
        incidence_matrix_norm = incidence_matrix_norm.fillna(0)
        dist = pairwise_distances(incidence_matrix_norm.to_numpy(), metric="manhattan")
        similarity_norm = 1 - dist / 2
        adjacency = pd.DataFrame(similarity_norm, index=incidence_matrix.index, columns=incidence_matrix.index)
    elif metric == "manhattan" or metric == "euclidean": 
        dist = pairwise_distances(incidence_matrix.to_numpy(), metric=metric)
        similarity = 1 / (1 + dist)
        adjacency = pd.DataFrame(similarity, index=incidence_matrix.index, columns=incidence_matrix.index)
    elif metric == "jaccard":
        incidence_matrix_bin = (incidence_matrix > 0).astype(int)
        dist = pairwise_distances(incidence_matrix_bin.to_numpy(), metric=metric)
        adjacency = pd.DataFrame(1-dist, index=incidence_matrix.index, columns=incidence_matrix.index)
    elif metric == "cosine": 
        dist = pairwise_distances(incidence_matrix.to_numpy(), metric="cosine") 
        adjacency = pd.DataFrame(1-dist, index=incidence_matrix.index, columns=incidence_matrix.index)
    else:
        adjacency = pd.DataFrame()

    adjacency = round(adjacency,10)
    adjacency = adjacency.clip(lower=0)
    adjacency[adjacency == 0] = 0

    # Remove edges with weight less than 'edge_weight_threshold'
    if edge_weight_threshold > 0:
        adjacency[adjacency < edge_weight_threshold] = 0

    values = adjacency.values.copy()
    np.fill_diagonal(values, 0)
    adjacency = pd.DataFrame(values, index=adjacency.index, columns=adjacency.columns)
    
    return adjacency


def create_incidence_matrix(original_data, row, columns, layer_attribute, layers_type, layer_value, min_objects, normalization):
    """ Create an incidence matrix with the number of relations between row attribute and column attribute(s).
    
        Args:
            original_data (DataFrame): Data for incidence matrix calculation, has to contain row and column attributes
            row (str): Name of the attribute whose values should appear in the rows
            columns (list[str]): Name of the attribute or list with names of multiple attributes whose values should appear in the columns
            layer_attribute (str): Attribute name of the layers
            layers_type (str): Whether the layers are defined for discrete or continuous values
            layer_value (list[str] | list[list[float]] | None): Values of the currently calculated layer
            min_objects (int): Rows with less than min_objects will be removed
            normalization (boolean): Whether the incidence matrix should be normalized by row

        Returns:
            DataFrame: Incidence matrix
    """

    data = copy.deepcopy(original_data)

    # If the layer attribute is also selected as node or edge attribute,
    # filter for layer values of currently calculated layers to count only this values
    if layer_value is not None:
        if layers_type == "continuous" and isinstance(layer_value[0], (int, float)):
            layer_value = [layer_value]

        def filter_discrete_layer_val(entry):
            if entry is None:
                return None
            allowed_values = set(str(i) for i in layer_value)
            if isinstance(entry, list):
                values = [i for i in entry if str(i) in allowed_values]
                if len(values) > 0:
                    return values
            else:
                if str(entry) in allowed_values:
                    return entry
            return None

        def filter_continuous_layer_val(entry):
            if entry is None:
                return None
            if isinstance(entry, list):
                values = [i for i in entry if any(min_val <= i <= max_val for min_val, max_val in layer_value)]
                if len(values) > 0:
                    return values            
            else:
                if any(min_val <= entry <= max_val for min_val, max_val in layer_value):
                    return entry
            return None

        if layer_attribute in (columns + [row]):
            if layers_type == "discrete":
                data[layer_attribute] = data[layer_attribute].apply(filter_discrete_layer_val)
            elif layers_type == "continuous":
                data[layer_attribute] = data[layer_attribute].apply(convert_to_float)
                data[layer_attribute] = data[layer_attribute].apply(filter_continuous_layer_val)

        data = data.dropna(subset=[layer_attribute])

    # Explode the list of columns and row attributes
    list_columns = [i for i in columns + [row] if data[i].apply(lambda x: isinstance(x, list)).any()]
    if list_columns:
        data = data.explode(list_columns)
    
    df_long = data.melt(id_vars=row, value_vars=columns, var_name="var", value_name="val")
    df_long = df_long.dropna()
    df_long = df_long[df_long[row].astype(str).str.strip() != ""]
    df_long = df_long[df_long["val"].astype(str).str.strip() != ""]

    incidence_matrix = pd.crosstab(df_long[row].astype(str), df_long["val"].astype(str))
    incidence_matrix.index = incidence_matrix.index.astype(str)
    incidence_matrix.columns = incidence_matrix.columns.astype(str)

    # Remove rows with less than 'min_objects' objects
    if min_objects > 1:
        obj_per_row = data[row].value_counts()
        obj_per_row.index = obj_per_row.index.astype(str)
        obj_per_row = obj_per_row[obj_per_row.index.isin(incidence_matrix.index)]
        incidence_matrix = incidence_matrix.loc[obj_per_row[obj_per_row >= min_objects].index]


    # Remove columns and rows where all entries are zero
    incidence_matrix = incidence_matrix[(incidence_matrix != 0).any(axis=1)]
    incidence_matrix = incidence_matrix.loc[:, (incidence_matrix != 0).any(axis=0)]
 
    # Normalize the matrix row by row, if defined
    if normalization:
        incidence_matrix = incidence_matrix.div(incidence_matrix.sum(axis=1), axis=0)
    incidence_matrix = incidence_matrix.fillna(0)

    return incidence_matrix


def group_coins_at_node(data, attributes):
    """ Group the coin data by existing attributes cluster or type.
    
        Args:
            data (DataFrame): Data which will be used to group the coins
            attributes (list[str]): Attributes which should be used to group the data

        Returns:
            dict: Cluster, type or 'dataset' as keys and (coinID, coin_description) as values  
    """

    result = {}
  
    if "dataset-obverse" in data.columns and "dataset-obverse" in attributes:
        for value, idx_list in sorted(data.groupby("dataset-obverse").groups.items()):
            result[value] = [(idx, data.loc[idx, "coin_description"]) for idx in sorted(idx_list)]
    if "dataset-reverse" in data.columns and "dataset-reverse" in attributes:
        for value, idx_list in sorted(data.groupby("dataset-reverse").groups.items()):
            result.setdefault(value, [])
            result[value].extend((idx, data.loc[idx, "coin_description"]) for idx in sorted(idx_list))
            result[value] = sorted(result[value])
    if "type_str" in data.columns and "type" in attributes:
        for value, idx_list in sorted(data.groupby("type_str").groups.items()):
            result.setdefault(value, [])
            result[value].extend((idx, data.loc[idx, "coin_description"]) for idx in sorted(idx_list))
            result[value] = sorted(result[value])
    if "not-grouped" in attributes:
        result["dataset"] = [(idx, row["coin_description"]) for idx, row in data.iterrows()]


    return result


def add_network_attributes(network, network_config, network_data, data, data_attributes):
    """ Add node and edge attributes to a given network.

        Args:
            network (NetworkX Graph): Network where attributes should be added
            network_config (dict): General network configuration
            network_data (DataFrame): Data which were the basis for the network
            data (DataFrame): Complete dataset, also containing non-relevant entries
            data_attributes (list[str]): Attributes which should be used to group the data

        Returns:
            NetworkX Graph: Network with node and edge attributes 
    """
   
    network_type = network_config["network_name"]
    nodes_attribute = network_config["node_attribute"]
    node_coordinates = network_config["node_coordinates"]
    lat_attribute = network_config["lat_attribute"]
    lon_attribute = network_config["lon_attribute"]
    
    attributes = {}
    for n in network.nodes:

        # coins_at_node will contain the coins which were the basis for this network calculation at the node
        # coins_at_node_nr will contain the coins at the node, which are not relevant for the selected network configuration
        filtered_network_data = network_data.loc[network_data[nodes_attribute].apply(lambda x: (str(x) == str(n)) if not isinstance(x, (list, tuple, set)) else (str(n) in [str(i) for i in x]))]
        filtered_data = data.loc[data[nodes_attribute].apply(lambda x: (str(x) == str(n)) if not isinstance(x, (list, tuple, set)) else (str(n) in [str(i) for i in x]))]

        filtered_network_data = filtered_network_data.groupby(level=0).first()
        filtered_data = filtered_data.groupby(level=0).first()

        coins_at_node = group_coins_at_node(filtered_network_data, data_attributes)
        coins_at_node_nr = {}
        all_coins_at_node = group_coins_at_node(filtered_data, data_attributes)
        for k, v in all_coins_at_node.items():
            missing = [i for i in v if k not in coins_at_node or i not in coins_at_node[k]]
            if missing:
                coins_at_node_nr[k] = missing
        
        coords = False
        if node_coordinates == "osm":
            try:
                lat, lon = get_findspot_coordinate(n)
                coords = True
            except:
                coords = False
        elif node_coordinates == "csv":
            try:
                lat = float(filtered_network_data[lat_attribute].drop_duplicates().iloc[0])
                lon = float(filtered_network_data[lon_attribute].drop_duplicates().iloc[0])
                coords = True
            except:
                coords = False

        # Add node attributes
        if coords:
            attributes[n] = {
                "category":network_type,
                "node_name":n,
                "num_coins_at_node":len(filtered_data),
                "num_relevant_coins_at_node":len(filtered_network_data),
                "lat": lat,
                "lon": lon,
                "relevant_coins_at_node":coins_at_node, 
                "not_relevant_coins_at_node":coins_at_node_nr
            }
        else:
            attributes[n] = {
                "category":network_type,
                "node_name":n,
                "num_coins_at_node":len(filtered_data),
                "num_relevant_coins_at_node":len(filtered_network_data),
                "relevant_coins_at_node":coins_at_node,
                "not_relevant_coins_at_node":coins_at_node_nr
            }
    nx.set_node_attributes(network, attributes)

    # Calc the distance as 1-weight, which is necessary for metrics calculation
    # Add small epsilon value to avoid a network only containing zero-distances
    epsilon = 1e-9
    distances = {(u, v): (1 - data["weight"]) + epsilon for u, v, data in network.edges(data=True)}

    nx.set_edge_attributes(network, distances, name="distance")

    return network


def apply_filter(data, config_filter):
    """ Filter the data for the defined filter.
        
        Args:
            data (DataFrame): Data from all coins
            config_filter (list[dict]): defining filter attributes and values

        Returns:
            DataFrame: Data matching the defined filters
    """

    for f in config_filter:
        if len(f["values"]) > 0:
            data = data[data[f["attribute"]].apply(lambda v: any(str(i) in f["values"] for i in v) if isinstance(v, list) else str(v) in f["values"])]

    return data


def apply_range_filter(data, config_filter):
    """ Filter the data for the defined range filters.
        
        Args:
            data (DataFrame): Data from all coins
            config_filter (list[dict]): defining filter attributes and values

        Returns:
            DataFrame: Data matching the defined filters
    """

    for f in config_filter:
        if f["max_difference"] >= 0:

            a1 = data[f["attribute1"]].astype(str).str.replace(",",".", regex=False)
            a2 = data[f["attribute2"]].astype(str).str.replace(",",".", regex=False)

            a1 = pd.to_numeric(a1, errors="coerce")
            a2 = pd.to_numeric(a2, errors="coerce")

            # Skip filter if a column contains no numbers
            if not (a1.notna() & a2.notna()).any():
                continue

            numeric_rows = a1.notna() & a2.notna()
            difference_rows = (a1 - a2).abs() <= f["max_difference"]

            data = data[numeric_rows & difference_rows]

    return data


def convert_to_float(values):
    """ Try to convert a value or a list of values into float.

        Args:
            values (str or list[str]): Values to be converted

        Returns:
            float | list[float]: Converted float value or list with float values
    """

    if not isinstance(values, list):
        try:
            return float(values)
        except:
            return None

    result = []
    for i in values:
        try:
            result.append(float(i))
        except:
            pass
    return result


def prepare_data(network_config, data):
    """ Fill missing fields in data and add columns for further processing

        Args:
            network_config (dict): General network configuration
            data (DataFrame): Data from all coins

        Returns:
            DataFrame: Added and converted rows for further progressing
    """
        
    data = data.fillna("")
    
    # Map type to type_str to display type not as a list
    if "type" in data.columns:
        data.loc[:, "type_str"] = data["type"].apply(lambda x: ",".join(map(str, x)) if isinstance(x, (list, tuple)) else str(x))

    # Join data for coin descriptions for node attributes
    def join_coin_description(entry):
        description_attributes = []
        for i in network_config["coin_description"]:
            value = entry[i]
            if (isinstance(value, (list,tuple)) and len(value) > 0) or (not isinstance(value, (list, tuple)) and str(value) != ""):
                a_name = i.capitalize().replace("_"," ")
                a_val = str(entry[i]).strip("()[]")
                description_attributes.append(f"{a_name} {a_val}")
        if len(description_attributes) > 0:
            return " - ".join(description_attributes)
        return ""
        
    data["coin_description"] = data.apply(join_coin_description, axis=1)


    # Add column for selected layer attribute 
    if len(network_config["layers"]) > 0:
        data["layers"] = data[network_config["layers_attribute"]]
        data["layers"] = data["layers"].apply(lambda x: x if isinstance(x, list) else [x])
        if network_config["layers_type"] == "continuous":
            data["layers"] = data["layers"].apply(convert_to_float)

        # Optional end attribute for interval-based continuous layers
        if network_config["layers_type"] == "continuous" and network_config.get("layers_attribute_end"):
            data["layers_end"] = data[network_config["layers_attribute_end"]]
            data["layers_end"] = data["layers_end"].apply(lambda x: x if isinstance(x, list) else [x])
            data["layers_end"] = data["layers_end"].apply(convert_to_float)
    else:
        data["layers"] = [[] for i in range(len(data))]

    return data


def filter_layer_data(network_data, layers_type, layer_value):
    """ Filter the data for the defined layer values.

        Args:
            network_data (DataFrame): Data from all coins
            layers_type (str): Whether the layers are defined for discrete or continuous values
            layer_value (list[str] | list[list[float]] | None): Values of the currently calculated layer

        Returns:
            DataFrame: Filtered data for the layer.
    """

    if layer_value and layers_type == "discrete":
        network_data = network_data[network_data["layers"].apply(lambda x: bool(set(str(i) for i in x) & set(str(j) for j in layer_value)))]
    elif layer_value and layers_type == "continuous":
        if isinstance(layer_value[0], (int, float)):
            layer_value = [layer_value]

        if "layers_end" in network_data.columns:
            # Interval overlap: coin [start, end] overlaps layer [min_val, max_val]
            def overlaps(x):
                starts = x["layers"]
                ends = x["layers_end"]
                for s in starts:
                    for e in ends:
                        for min_val, max_val in layer_value:
                            if s <= max_val and e >= min_val:
                                return True
                return False
            network_data = network_data[network_data.apply(overlaps, axis=1)]
        else:
            network_data = network_data[network_data["layers"].apply(lambda x: any(any(min_val <= i <= max_val for i in x) for min_val, max_val in layer_value))]

    return network_data


def create_network(network_config, data, edgetype, layer_value=None):
    """ Create a similarity network based on the given data and configuration.

        Args:
            network_config (dict): General network configuration
            data (DataFrame): Data from all coins
            edgetype (dict): Configuration of the selected edgetype, defining the basis for calculation of edges
            layer_value (list[str] | list[list[float]] | None): Values of the currently calculated layer

        Returns:
            NetworkX Graph: Network with weighted edges and attributes 
    """   
    
    network_data = copy.deepcopy(data)
    
    # Filter the given data for current layer values -> layer data
    if layer_value:
        network_data = filter_layer_data(network_data, network_config["layers_type"], layer_value)
  
    if len(network_data) < 1:
        return None

    if len(network_config["filter"]) > 0:
        network_data = apply_filter(network_data, network_config["filter"])

    if len(network_data) < 1:
        return None

    if len(network_config["filter_range_difference"]) > 0:
        network_data = apply_range_filter(network_data, network_config["filter_range_difference"])

    if len(network_data) < 1:
        return None
    
    # Calculation of the incidence matrix depending on the defined edgetype
    incidence = create_incidence_matrix(network_data, network_config["node_attribute"], edgetype["attribute"],
                                         network_config["layers_attribute"], network_config["layers_type"], layer_value,
                                         network_config["min_objects_per_node"], network_config["normalization"])

    if incidence.empty:
        return None

    # Calculation of the adjacency matrix
    adjacency = create_adjacency_matrix(incidence, network_config["similarity_measure"], network_config["edge_weight_threshold"])

    # Create the network and add attributes
    network = nx.from_pandas_adjacency(adjacency)
    network = add_network_attributes(network, network_config, network_data, data, edgetype["display_groups"])

    return network


def create_multilayer_network(network_config, data, edgetype, interlayer_weight=0):
    """ Create a multilayer network based on the given data and configuration.

        Args:
            network_config (dict): General network configuration
            data (DataFrame): data from all coins
            edgetype (dict): Configuration of the selected edgetype, defining the basis for calculation of edges
            interlayer_weight (float): Weight for edges between layers

        Returns:
            tuple[Py3plex multinet, list[str]]: Mulitlayer network object and list of layer names
    """


    # Create an empty multilayer network
    network = multinet.multi_layer_network(directed=False)
    layers_nodes = {}

    # For each layer, create the network and add the edges and nodes as a new layer
    for i in network_config["layers"]:
        layer_name = i["layer_name"]
        layer_network = create_network(network_config, data, edgetype, i["layer_values"])
        if layer_network == None:
            continue
        network.add_nodes([{"source":node,"type":layer_name} | d for node, d in layer_network.nodes(data=True)])
        network.add_edges([{"source":u,"target":v,"source_type":layer_name,"target_type":layer_name} | d for u,v,d in layer_network.edges(data=True)])
        
        layers_nodes.update({layer_name:layer_network.nodes()})

    # Add edges between layers 
    if len(layers_nodes.keys()) > 1:
        if network_config["inter_layer_coupling"] == "ordinal":
            network = add_interlayer_edges_ordinal(network, layers_nodes, interlayer_weight)
        elif network_config["inter_layer_coupling"] == "categorical":
            network = add_interlayer_edges_categorical(network, layers_nodes, interlayer_weight)


    return network, list(layers_nodes.keys())


def add_interlayer_edges_categorical(network, layers_nodes, interlayer_weight=0):
    """ Add inter-layer edges between same nodes across all layers.

        Args:
            network (Py3plex multinet): Multilayer network object
            layers_nodes (dict): dict with layernames as keys and list of nodes as values
            interlayer_weight (float): Weight for edges between layers
    
        Returns:
            Py3plex multinet: Multilayer network with inter-layer edges  
    """

    layers = list(layers_nodes.keys())
    # Add inter-layer edges to connect the same nodes in each layers 
    for i in range(len(layers)):
        for j in range(len(layers)):
            if i < j:
                layer1 = layers[i]
                layer2 = layers[j]

                nodes_layer1 = set(layers_nodes[layer1])
                nodes_layer2 = set(layers_nodes[layer2])

                common_nodes = nodes_layer1.intersection(nodes_layer2)

                network.add_edges([{"source":n,"target":n,"source_type":layer1,"target_type":layer2, "weight":interlayer_weight} for n in common_nodes])

    return network


def add_interlayer_edges_ordinal(network, layers_nodes, interlayer_weight=0):
    """ Add inter-layer edges between same nodes in consecutive layers.

        Args:
            network (Py3plex multinet): Multilayer network object
            layers_nodes (dict): dict with layernames as keys and list of nodes as values
            interlayer_weight (float): Weight for edges between layers
    
        Returns:
            Py3plex multinet: Multilayer network with inter-layer edges  
    """

    layers = list(layers_nodes.keys())
    # Add inter-layer edges to connect the same nodes in consecutive layers 
    for i in range(len(layers)-1):
        layer1 = layers[i]
        layer2 = layers[i+1]

        nodes_layer1 = set(layers_nodes[layer1])
        nodes_layer2 = set(layers_nodes[layer2])

        common_nodes = nodes_layer1.intersection(nodes_layer2)

        network.add_edges([{"source":n,"target":n,"source_type":layer1,"target_type":layer2, "weight":interlayer_weight} for n in common_nodes])

    return network

