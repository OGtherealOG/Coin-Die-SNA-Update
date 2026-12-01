""" Calculate SNA metrics and communities for a weighted network.

This module provides functions to calculate SNA network, node and edge metrics for a NetworkX Graph with weighted edges.
Communities are calculated using the Louvain community detection algorithm.


References:
    The functions `node_metrics`, `edge_metrics` and `get_communities` were adapted from an existing implementation. See the functions docstrings for source, license and modifications.
"""

__author__ = "Anna-Lena Buccoli"

import networkx as nx
import pandas as pd
from math import isinf, isnan
from networkx.algorithms.community import louvain_communities


def sna_metrics_weighted(network):
    """ Calculate node, edge and network metrics for weighted networks.
    
        Args:
            network (NetworkX Graph): Network object

        Returns:
            dict: Network-, node- and edge metric results
      
    """

    if network.number_of_nodes() == 0:
        return {"network_sna_metrics":[], "node_sna_metrics": [], "edge_sna_metrics": []}

    # Calc node metrics
    sna_node_metrics = node_metrics(network)

    # Calc edge metrics
    sna_edge_metrics = edge_metrics(network)

    # Calc network metrics
    sna_network_metrics = network_metrics(network)
   
    return {"network_sna_metrics":sna_network_metrics, "node_sna_metrics": sna_node_metrics, "edge_sna_metrics": sna_edge_metrics}


def node_metrics(network):
    """ Calculation of node metrics.
     
        Args:
            network (NetworkX Graph): Network object

        Returns:
            list[dict]: Node metric results for all nodes

        Adapted from: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
        Modifications: adjust calulcations for weighted networks, add metrics, add error handling, remove the functions for saving results directly
    """

    metrics = []

    degree_centrality = nx.degree_centrality(network)
    closeness_centrality = nx.closeness_centrality(network, distance="distance")

    k_min = min(30, len([n for n, d in network.degree() if d > 0]) - 1)
    if k_min <= 0:
        k_min = None
    betweenness_centrality = nx.betweenness_centrality(network, weight="distance", k=k_min)
    try:
        eigenvector_centrality = nx.eigenvector_centrality(network, weight="weight", max_iter=100, tol=1e-06)        
    except nx.exception.PowerIterationFailedConvergence as e:
        print(e)
        eigenvector_centrality = pd.DataFrame()
    except nx.exception.NetworkXPointlessConcept:
        eigenvector_centrality = pd.DataFrame()

    try:
        pagerank = nx.pagerank(network, weight="weight", max_iter=100, tol=1e-06)
    except nx.exception.PowerIterationFailedConvergence as e:
        print(e)
        pagerank = pd.DataFrame()

    avg_neighbor_degree = nx.average_neighbor_degree(network,weight="weight")
    weighted_degree = dict(network.degree(weight="weight"))
    degree = dict(network.degree())
    clustering_coefficient = nx.clustering(network, weight="weight")
    try:
        constraint = nx.constraint(network, weight="weight")
    except nx.exception.NetworkXError:
        constraint = 0

    for node in network.nodes():
        node_constraint = constraint.get(node,0)
        if isnan(node_constraint):
            node_constraint = 0
        node_betweenness = betweenness_centrality.get(node, 0)
        if isnan(node_betweenness):
            node_betweenness = 0
        metrics.append(
            {
                "node": node,
                "degree": degree.get(node,0),
                "weighted_degree": weighted_degree.get(node, 0),
                "degree_centrality": degree_centrality.get(node, 0),
                "closeness_centrality": closeness_centrality.get(node, 0),
                "betweenness_centrality": node_betweenness,
                "eigenvector_centrality": eigenvector_centrality.get(node, 0),
                "pagerank": pagerank.get(node, 0),
                "avg_neighbor_degree": avg_neighbor_degree.get(node, 0),
                "clustering_coefficient": clustering_coefficient.get(node,0),
                "constraint": node_constraint
            })

    return metrics


def edge_metrics(network):
    """ Calculation of edge metrics.
    
        Args:
            network (NetworkX Graph): Network object

        Returns:
            list[dict]: Edge metric results for all edges

        Adapted from: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
        Modifications: adjust calulcations for weighted networks, add metrics, remove the functions for saving results directly
    """

    metrics = []
    local_bridges = list(nx.local_bridges(network, with_span=True, weight="distance"))
    
    k_min = min(30, len([n for n, d in network.degree() if d > 0]) - 1)
    if k_min <= 0:
        k_min = None
    edge_betweeness_centrality = nx.edge_betweenness_centrality(network, weight="distance", k=k_min)

    for a, b, w in network.edges(data=True):
        key = tuple(sorted((a, b)))
        bridge = False
        local_bridge = False
        bridge_lst = [(u,v,s) for (u,v,s) in local_bridges if {u,v} == {a,b}]
        if bridge_lst: 
            if isinf(bridge_lst[0][2]): 
                bridge = True 
                local_bridge = True
            else:
                local_bridge = True

        edge_betweenness = edge_betweeness_centrality.get(key, 0)
        if isnan(edge_betweenness):
            edge_betweenness = 0

        metrics.append({"From": a, "To": b, "weight": w["weight"], "distance": w["distance"], 
                                 "edge_betweenness_centrality": edge_betweenness,
                                 "bridge": bridge, "local_bridge": local_bridge})
    return metrics


def network_metrics(network):
    """ Calculation of network metrics.

        Args:
            network (NetworkX Graph): Network object

        Returns:
            dict: Network metric results
    """
    
    # Get the largest connected component
    try:
        largest_subgraph = network.subgraph(max(nx.connected_components(network), key=len))
    except ValueError:
        largest_subgraph = nx.Graph()

    metrics = {}
    metrics["num_nodes"] = nx.number_of_nodes(network)
    metrics["num_edges"] = nx.number_of_edges(network)
    metrics["density"] = nx.density(network) if metrics["num_nodes"] > 1 else 0.0 
    metrics["avg_degree"] = sum(dict(network.degree(weight="weight")).values()) / metrics["num_nodes"] if metrics["num_nodes"] > 1 else 0.0
    metrics["avg_clustering"] = nx.average_clustering(network, weight="weight") if metrics["num_nodes"] > 1 else 0.0
    metrics["num_connected_components"] = nx.number_connected_components(network)
    metrics["isolates"] = nx.number_of_isolates(network)

    try: 
        metrics["closed_triads"] = sum(nx.triangles(network).values()) // 3 
    except Exception: 
        metrics["closed_triads"] = 0

    metrics["transitivity"] = nx.transitivity(network)

    connected_triples = sum((deg * (deg-1)) // 2 for _, deg in network.degree()) 
    metrics["open_triads"] = connected_triples - 3 * metrics["closed_triads"]

    metrics["largest_cc_nodes"] = nx.number_of_nodes(largest_subgraph)
    metrics["largest_cc_edges"] = nx.number_of_edges(largest_subgraph)

    if nx.number_of_nodes(largest_subgraph) > 1: 
        try: 
            metrics["diameter"] = nx.diameter(largest_subgraph, weight="distance")
        except Exception: 
            metrics["diameter"] = 0 
    else: 
        metrics["diameter"] = 0

    if nx.number_of_nodes(largest_subgraph) > 1: 
        try: 
            metrics["avg_shortest_path_length_lcc"] = nx.average_shortest_path_length(largest_subgraph, weight="distance")
        except Exception: 
            metrics["avg_shortest_path_length_lcc"] = 0 
    else: 
        metrics["avg_shortest_path_length_lcc"] = 0 

    return metrics


def get_communities(network):
    """ Calculation of communities with louvain algorithm.
    
        Args:
            network (NetworkX Graph): Network object

        Returns:
            dict: Community results

        Adapted from: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
        Modifications: use louvain community detection algorithm, remove the functions for saving results directly
    """

    communities = list(louvain_communities(network, weight="weight", seed=42))
    communities = [community for community in communities if len(community) > 1]
    community_data = []

    for counter, entry in enumerate(communities):
        subgraph = network.subgraph(entry).copy()
        nodes = list(subgraph.nodes())
        edges = list(subgraph.edges())
        community_data.append({"id": counter, "nodes": nodes, "edges": [list(edge) for edge in edges]})

    return {"community_data":community_data}
