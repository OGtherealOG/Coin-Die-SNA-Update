""" Calculate similarity for the layers of a multilayer network.

This module provides functions to calculate pairwise similarity for all layers of a given Py3plex multilayer network.
It includes methods that calculate similarity for entire networks as well as methods that use only the intersection of the node sets.

"""

__author__ = "Anna-Lena Buccoli"

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from sklearn.metrics.pairwise import cosine_similarity
from py3plex.algorithms.statistics.multilayer_statistics import edge_overlap


def subnetwork_common_nodes(network1, network2, l1, l2):
    """ Calculate subnets with common nodes.

        Args:
            network1 (NetworkX MultiGraph): Network of l1
            network2 (NetworkX MultiGraph): Network of l2
            l1 (str): Name of one layer
            l2 (str): Name of one layer
    
        Returns:
            tuple[NetworkX MultiGraph | NetworkX MultiGraph]: Two networks only consisting of the common nodesets of these two networks
    """
        
    nodes_l1 = {n for n, layer in network1.nodes() if layer == l1}
    nodes_l2 = {n for n, layer in network2.nodes() if layer == l2}

    common_nodes = nodes_l1 & nodes_l2

    # Create subgraphs with the common nodes
    subnet1 = network1.subgraph((n,l1) for n in common_nodes).copy()
    subnet2 = network2.subgraph((n,l2) for n in common_nodes).copy()

    return subnet1, subnet2, common_nodes


def layer_similarity_metric(adj1, adj2, metric):
    """ Calculate the similarity of two non-directed networks based on their adjacency matrices.
        Similarity is calculated with the defined metric.

        Args:
            adj1 (numpy array): Adjacency matrix of one layer
            adj2 (numpy array): Adjacency matrix of one layer
            metric (string): Name of the similarity or distance metric
        
        Returns:
            float: Similarity value
    """
    
    # Get the indices for the upper-triangle of the adjacency matrices
    iu = np.triu_indices_from(adj1, k=1)
    v1 = adj1[iu]
    v2 = adj2[iu]
   
    if np.all(v1 == 0) and np.all(v2 == 0): 
        return 1.0
    if np.all(v1 == 0) or np.all(v2 == 0): 
        return 0.0

    if metric == "cosine":
        sim = cosine_similarity(v1.reshape(1,-1), v2.reshape(1,-1))
        return float(sim[0][0])
    
    return 0.0


def layer_similarity_weights(adj1, adj2):
    """ Calculate the similarity of two non-directed networks based on their adjacency matrices.
        Similarity is calculated as the absolute egde weight difference.
        
        Args:
            adj1 (numpy array): Adjacency matrix of one layer
            adj2 (numpy array): Adjacency matrix of one layer
        
        Returns:
            float: Similarity value
    """

    adj_diff = adj1-adj2
    nodes = adj_diff.shape[0]
    if nodes < 2:
        return 0.0
    adj_diff = adj_diff[np.triu_indices_from(adj_diff, k=1)]
    max_edges = (nodes * (nodes - 1)) / 2
    sim = 1 - (np.abs(adj_diff).sum() / max_edges)

    return float(sim)


def calc_pearson_corr(x, y):
    """ Calculate the pearson correlation coefficient of two arrays x and y, 
        handling special cases e.g. zero variance.

        Args:
            x (numpy array): Input array 
            y (numpy array): Input array 
        
        Returns:
            float: Correlation coefficient
    """
    
    sdx = np.std(x)
    sdy = np.std(y)
    
    if sdx == 0 and sdy == 0: 
        corr = 1.0 
    elif sdx == 0 or sdy == 0: 
        corr = 0.0 
    else:
        # Calc the correlation
        corr = pearsonr(x, y)[0]
        if np.isnan(corr):
            corr = 0.0
    return corr


def layer_correlation(adj1, adj2, n_perm):
    """ Calculate the correlation of two non-directed networks based on their adjacency matrices
        and the significance with permutation test. 
         
        Args:
            adj1 (numpy array): Adjacency matrix of one layer
            adj2 (numpy array): Adjacency matrix of one layer
            n_perm (int): Number of permutations
        
        Returns:
            tuple[float, float]: Correlation coefficient and significance value
    """

    # Get the upper-triangle of the adjacency matrices
    iu = np.triu_indices_from(adj1, k=1)
    v1 = adj1[iu]
    v2 = adj2[iu]

    if len(v1) < 2 or len(v2) < 2:
        return 0.0, 1.0
    
    corr = calc_pearson_corr(v1, v2)
 
    # Permutation test
    num_nodes = adj1.shape[0]
    perms = []
    for i in range(n_perm):
        node_perm = np.random.permutation(num_nodes)
        adj1_perm = adj1[node_perm][:, node_perm]
        v1_perm = adj1_perm[iu]
        corr_perm = calc_pearson_corr(v1_perm,v2)
        perms.append(corr_perm)
        
    p_value = (1 + len([p for p in perms if abs(p) >= abs(corr)])) / (1 + n_perm)

    return corr, p_value


def degree_correlation(subnet1, subnet2, l1, l2, n_perm):
    """ Calculate the correlation of two non-directed networks based on the nodes weighted degrees
        and the significance with permutation test.
        
        Args:
            subnet1 (NetworkX MultiGraph): Network of l1
            subnet2 (NetworkX MultiGraph): Network of l2
            l1 (str): Name of one layer
            l2 (str): Name of one layer
            n_perm (int): number of permutations
        
        Returns:
            tuple[float, float]: Correlation coefficient and significance value  
    """

    # Get the nodeIDs without layername
    node_ids = sorted([n for n,_ in subnet1.nodes()])
    num_nodes = len(node_ids)

    if num_nodes < 2:
        return 0.0, 1.0

    # Get the weighted degrees of each node in both networks    
    degrees_l1 = np.empty(num_nodes)
    degrees_l2 = np.empty(num_nodes)

    for idx, n in enumerate(node_ids):
        degrees_l1[idx] = subnet1.degree((n,l1), weight="weight")
        degrees_l2[idx] = subnet2.degree((n,l2), weight="weight")

    corr = calc_pearson_corr(degrees_l1, degrees_l2)

    # Permutation test
    perms = []
    for i in range(n_perm):
        node_perm = np.random.permutation(num_nodes)
        degrees_l1_perm = degrees_l1[node_perm]
        corr_perm = calc_pearson_corr(degrees_l1_perm, degrees_l2)
        perms.append(corr_perm)

    p_value = (1 + len([p for p in perms if abs(p) >= abs(corr)])) / (1 + n_perm)
   
    return corr, p_value


def statistics_difference(network1, network2, statistic):
    """ Calculate the difference of global statistics (avg clustering coefficient, avg eigenvector centrality).
        
        Args:
            network1 (NetworkX MultiGraph): Network of one layer
            network2 (NetworkX MultiGraph): Network of one layer
            statistic (str): Defines which statistic will be calculated
    
        Returns:
            float: Absolute difference of the selected statistic for the two layers
    """

    network1 = nx.Graph(network1)
    network2 = nx.Graph(network2)

    # Calc the aboslute difference of the average clustering coefficient
    if statistic == "clustering":
        cc1 = nx.average_clustering(network1, weight="weight")
        cc2 = nx.average_clustering(network2, weight="weight")
        return abs(cc1-cc2)

    # Calc the absolute difference of the average eigenvector centrality
    elif statistic == "eigenvector":
        try:
            ec1 = nx.eigenvector_centrality(network1, max_iter=100, tol=1e-06, weight="weight")
            avg1 = sum(ec1.values()) / len(ec1)
        except nx.exception.PowerIterationFailedConvergence as e:
            print(e)
            ec1 = pd.DataFrame()
            avg1 = 0.0
        try:
            ec2 = nx.eigenvector_centrality(network2, max_iter=100, tol=1e-06, weight="weight")
            avg2 = sum(ec2.values()) / len(ec2)
        except nx.exception.PowerIterationFailedConvergence as e:
            print(e)
            ec2 = pd.DataFrame()
            avg2 = 0.0
        return abs(avg1-avg2)

    return 0.0


def sna_layer_comparison(network_config, network, layers, edgetype):
    """ Calculate several layer comparison methods between all pairs of layers.
     
        Args:
            network_config (dict): General network configuration
            network (Py3plex multinet): Multilayer network
            layers (list[str]): All layernames
            edgetype (dict): Defining the basis for calculation of edges

        Returns:
            dict: Layer comparison results and relevant configuration data
    """
    
    if len(layers) == 0:
        return {"layer_comparison":[]}

    layer_comparison = [{"config":{"similarity_measure":network_config["similarity_measure"], "n_perm": network_config["n_perm"], 
                                   "normalization": network_config["normalization"], "layers":list(layers), 
                                   "edgetype":edgetype, "filter":network_config["filter"]}}]
    
    layer_names, layer_networks, _ = network.get_layers()

    for i, l1 in enumerate(layers):
        for j, l2 in enumerate(layers):
            if j < i: 
                continue
            if i == j:
                network1 = layer_networks[layer_names.index(l1)]
                nodes_l1 = {n for n, layer in network1.nodes() if layer == l1}
                layer_comparison.append({
                    "layer1":l1, "layer2":l2,
                    "crosslayer_degree_correlation":1.0,
                    "crosslayer_degree_correlation_perm_test": 0.0,
                    "num_common_nodes": nx.number_of_nodes(network1),
                    "common_nodes": str(sorted(nodes_l1)).replace("[","").replace("]", ""),
                    "layer_similarity_weights": 1.0,
                    "layer_similarity_cosine": 1.0,
                    "layer_similarity_pearson_corr": 1.0,
                    "layer_similarity_pearson_corr_perm_test": 0.0,
                    "edge_overlap": 1.0,
                    "clustering_coefficient": 0.0,
                    "avg_eigenvector_centrality": 0.0
                })
            else:
                network1 = layer_networks[layer_names.index(l1)]
                network2 = layer_networks[layer_names.index(l2)]
                subnet1, subnet2, common_nodes = subnetwork_common_nodes(network1, network2, l1, l2)
                if len(common_nodes) == 0:
                    common_nodes = ""
                adj1 = nx.to_numpy_array(subnet1, nodelist=sorted(subnet1.nodes()), weight="weight")
                adj2 = nx.to_numpy_array(subnet2, nodelist=sorted(subnet2.nodes()), weight="weight")
                pearson_corr, p_val = layer_correlation(adj1, adj2, network_config["n_perm"])
                deg_corr, p_val_deg = degree_correlation(subnet1, subnet2, l1, l2,network_config["n_perm"])
                layer_comparison_results = {"crosslayer_degree_correlation":deg_corr,
                                            "crosslayer_degree_correlation_perm_test": p_val_deg,
                                            "num_common_nodes": nx.number_of_nodes(subnet1),
                                            "common_nodes": str(sorted(common_nodes)).replace("[","").replace("]", ""),
                                            "layer_similarity_weights": layer_similarity_weights(adj1, adj2),
                                            "layer_similarity_cosine": layer_similarity_metric(adj1, adj2, "cosine"),
                                            "layer_similarity_pearson_corr": pearson_corr,
                                            "layer_similarity_pearson_corr_perm_test": p_val,
                                            "edge_overlap": edge_overlap(network, l1, l2),
                                            "clustering_coefficient": statistics_difference(network1, network2, "clustering"),
                                            "avg_eigenvector_centrality": statistics_difference(network1, network2, "eigenvector")}
           
                layer_comparison.append({"layer1":l1, "layer2":l2, **layer_comparison_results})
                layer_comparison.append({"layer1":l2, "layer2":l1, **layer_comparison_results}) # Symmetric


    return {"layer_comparison":layer_comparison}
