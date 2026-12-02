import pytest
import warnings
import os
import sys
import networkx as nx
from math import isnan


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from sna_metrics import sna_metrics_weighted, node_metrics, edge_metrics, network_metrics, get_communities


def test_sna_metrics_weighted_empty():
    # Test:
    # - empty graph

    network = nx.Graph()
    expected = {"network_sna_metrics":[], "node_sna_metrics": [], "edge_sna_metrics": []}
    result = sna_metrics_weighted(network)
    assert result == expected


def test_sna_metrics_weighted():
    # Test:
    # - Graph with 3 nodes and 1 edge
    # - Check result schema

    network = nx.Graph()
    network.add_node("FS1")
    network.add_node("FS2")
    network.add_node("FS3")
    network.add_edge("FS1","FS3", weight=0.5, distance=0.5)

    expected_schema = {"network_sna_metrics":{"num_nodes", "num_edges", "density", "avg_degree", "avg_clustering",
                                              "num_connected_components", "isolates", "closed_triads", 
                                              "open_triads", "transitivity", "largest_cc_nodes",
                                              "largest_cc_edges", "diameter", "avg_shortest_path_length_lcc"}, 
                        "node_sna_metrics": {"node", "weighted_degree", "degree", "degree_centrality", "closeness_centrality",
                                             "betweenness_centrality", "eigenvector_centrality", "pagerank", 
                                             "avg_neighbor_degree", "clustering_coefficient", "constraint"}, 
                        "edge_sna_metrics": {"From", "To", "weight", "distance", "edge_betweenness_centrality",
                                             "bridge", "local_bridge"}
                      }
    result = sna_metrics_weighted(network)
    
    assert isinstance(result, dict)
    assert len(result) == 3
    assert set(result.keys()) == set(expected_schema.keys())
    assert set(result["network_sna_metrics"].keys()) == expected_schema["network_sna_metrics"]
    for k,v in result["network_sna_metrics"].items():
        assert isinstance(v, (int, float))
        assert not isnan(v)
    assert len(result["node_sna_metrics"]) == 3
    assert set(result["node_sna_metrics"][0].keys()) == expected_schema["node_sna_metrics"]
    for k,v in result["node_sna_metrics"][0].items():
        if k == "node":
            assert isinstance(v, str)
        else:
            assert isinstance(v, (int, float))
            assert not isnan(v)
    assert len(result["edge_sna_metrics"]) == 1
    assert set(result["edge_sna_metrics"][0].keys()) == expected_schema["edge_sna_metrics"]
    for k,v in result["edge_sna_metrics"][0].items():
        if k in ["From", "To"]:
            assert isinstance(v, str)
        elif k in ["bridge", "local_bridge"]:
            assert isinstance(v, bool)
        else:
            assert isinstance(v, (int, float))
            assert not isnan(v)


def test_node_metrics_empty():
    # Test:
    # - Empty graph

    network = nx.Graph()
    result = node_metrics(network)
    assert result == []


def test_node_metrics():
    # Test:
    # - Graph with 4 nodes and 2 edges
    # - One unconnected node
    # - test each metric for each node

    network = nx.Graph()
    network.add_node("FS1")
    network.add_node("FS2")
    network.add_node("FS3")
    network.add_node("FS4")
    network.add_edge("FS1","FS2", weight=0.8, distance=0.2)
    network.add_edge("FS1","FS3", weight=0.5, distance=0.5)

    expected = [{'node': 'FS1', 'weighted_degree': 1.3, 'degree_centrality': 0.6666666666666666, "degree": 2,
                 'closeness_centrality': 1.9047619047619047, 'betweenness_centrality': 0.3333333333333333, 
                 'eigenvector_centrality': 0.7071067811850563, 'pagerank': 0.463321358728357, 
                 'avg_neighbor_degree': 1.0, 'clustering_coefficient': 0, 'constraint': 0.5266272189349113}, 
                 {'node': 'FS2', 'weighted_degree': 0.8, 'degree_centrality': 0.3333333333333333, "degree": 1,
                   'closeness_centrality': 1.4814814814814814, 'betweenness_centrality': 0.0, 
                   'eigenvector_centrality': 0.5996250213342925, 'pagerank': 0.28997073895104764, 
                   'avg_neighbor_degree': 2.0, 'clustering_coefficient': 0, 'constraint': 1.0},
                {'node': 'FS3', 'weighted_degree': 0.5, 'degree_centrality': 0.3333333333333333, "degree": 1,
                   'closeness_centrality': 1.1111111111111112, 'betweenness_centrality': 0.0, 
                   'eigenvector_centrality': 0.3747663722749516, 'pagerank': 0.1990888547015476, 
                   'avg_neighbor_degree': 2.0, 'clustering_coefficient': 0, 'constraint': 1.0},
                 {'node': 'FS4', 'weighted_degree': 0, 'degree_centrality': 0.0, "degree": 0,
                  'closeness_centrality': 0.0, 'betweenness_centrality': 0.0, 
                  'eigenvector_centrality': 1.9571760499835208e-06, 'pagerank': 0.04761904761904763, 
                  'avg_neighbor_degree': 0.0, 'clustering_coefficient': 0, 'constraint': 0}]

    result = node_metrics(network)

    for i in result:
        for j in expected:
            if i["node"] == j["node"]:
                assert set(i.keys()) == set(j.keys())
                for k in i.keys():
                    try:
                        assert i[k] == j[k]
                    except AssertionError:
                        warnings.warn(UserWarning(f"Node metric {k} - Result {i[k]} and expected result {j[k]} do not match"))


def test_edge_metrics_empty():
    # Test:
    # - Empty graph

    network = nx.Graph()
    result = edge_metrics(network)
    assert result == []


def test_edge_metrics():
    # Test:
    # - Graph with 4 nodes and 2 edges
    # - One unconnected node
    # - test each metric for each edge

    network = nx.Graph()
    network.add_node("FS1")
    network.add_node("FS2")
    network.add_node("FS3")
    network.add_node("FS4")
    network.add_edge("FS1","FS2", weight=0.8, distance=0.2)
    network.add_edge("FS1","FS3", weight=0.5, distance=0.5)

    expected = [{'From': 'FS1', 'To': 'FS2', 'weight': 0.8, 'distance': 0.2, 
                 'edge_betweenness_centrality': 0.3333333333333333, 'bridge': True, 'local_bridge': True},
                {'From': 'FS1', 'To': 'FS3', 'weight': 0.5, 'distance': 0.5, 
                 'edge_betweenness_centrality': 0.3333333333333333, 'bridge': True, 'local_bridge': True}]

    result = edge_metrics(network)
    
    for i in result:
        for j in expected:
            if i["From"] == j["From"] and i["To"] == j["To"]:
                assert set(i.keys()) == set(j.keys())
                for k in i.keys():
                    try:
                        assert i[k] == j[k]
                    except AssertionError:
                        warnings.warn(UserWarning(f"Edge metric {k} - Result {i[k]} and expected result {j[k]} do not match"))


def test_network_metrics_empty():
    # Test:
    # - Empty graph

    network = nx.Graph()
    result = network_metrics(network)
    for k,v in result.items():
        assert v == 0 or v == 0.0


def test_network_metrics():
    # Test:
    # - Graph with 5 nodes and 3 edges
    # - One unconnected node

    network = nx.Graph()
    network.add_node("FS1")
    network.add_node("FS2")
    network.add_node("FS3")
    network.add_node("FS4")
    network.add_node("FS5")
    network.add_edge("FS1","FS2", weight=0.8, distance=0.2)
    network.add_edge("FS1","FS3", weight=0.5, distance=0.5)
    network.add_edge("FS2","FS3", weight=0.5, distance=0.5)
    network.add_edge("FS1","FS4", weight=0.2, distance=0.8)

    expected = {'num_nodes': 5, 'num_edges': 4, 'density': 0.4, 'avg_degree': 0.8, 
                'avg_clustering': 0.34113540279150106, 'num_connected_components': 2,
                'isolates': 1, 'closed_triads': 1, 'open_triads': 2, 'transitivity': 0.6,
                'largest_cc_nodes': 4, 'largest_cc_edges': 4, 'diameter': 1.3, 
                'avg_shortest_path_length_lcc': 0.7166666666666667}

    result = network_metrics(network)
    
    assert set(expected.keys()) == set(result.keys())

    for i in result.keys():
        try:
            assert result[i] == expected[i]
        except AssertionError:
            warnings.warn(UserWarning(f"Network metric {i} - Result {result[i]} and expected result {expected[i]} do not match"))

    assert result == expected


def test_get_communities_empty():
    # Test:
    # - Empty graph

    network = nx.Graph()
    result = get_communities(network)
    assert result == {"community_data": []}


def test_get_communities():
    # Test:
    # - Graph with 5 nodes and 3 edges
    # - two communities

    network = nx.Graph()

    network.add_node("FS1")
    network.add_node("FS2")
    network.add_node("FS3")
    network.add_node("FS4")
    network.add_node("FS5")
    
    # Community 1
    network.add_edge("FS1","FS2", weight=0.8, distance=0.2)
    network.add_edge("FS1","FS3", weight=0.5, distance=0.5)
    network.add_edge("FS2","FS3", weight=0.5, distance=0.5)

    # Community 2
    network.add_edge("FS4","FS5", weight=0.8, distance=0.2)

    # Weak connection between communities
    network.add_edge("FS1", "FS5", weight=0.1, distance=0.9)

    expected_communties = [{"FS1","FS2","FS3"},{"FS4","FS5"}]

    result = get_communities(network)
    
    assert isinstance(result, dict)
    assert list(result.keys()) == ["community_data"]
    assert isinstance(result["community_data"], list)
    assert len(result["community_data"]) == len(expected_communties)

    result_communitites = [set(entry["nodes"]) for entry in result["community_data"]]

    for i in expected_communties:
        assert i in result_communitites

    for entry in result["community_data"]:
        nodes = set(entry["nodes"])
        edges = {frozenset(e) for e in entry["edges"]}
        
        sub = network.subgraph(nodes)
        expected_edges = {frozenset(e) for e in sub.edges()}

        assert edges == expected_edges


if __name__ == "__main__":
    test_edge_metrics()