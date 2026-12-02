import pytest
import os
import sys
from py3plex.core import multinet
import networkx as nx
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from multilayer_similarity_analysis import subnetwork_common_nodes, layer_similarity_metric, layer_similarity_weights, calc_pearson_corr, layer_correlation, degree_correlation, statistics_difference, sna_layer_comparison


def test_subnetwork_common_nodes_no_common():
    # Test
    # - Multilayer network with 2 layers with no common nodes

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS3","type":"B"}])
    network.add_nodes([{"source":"FS4","type":"B"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS3","target":"FS4","source_type":"B","target_type":"B", "weight":0.5}])

    layer_names, layer_networks, _ = network.get_layers()
    network1 = layer_networks[layer_names.index("A")]
    network2 = layer_networks[layer_names.index("B")]
    subnet1, subnet2, common_nodes = subnetwork_common_nodes(network1, network2, "A", "B")

    assert len(subnet1.nodes()) == 0
    assert len(subnet1.edges()) == 0   
    assert len(subnet2.nodes()) == 0
    assert len(subnet2.edges()) == 0
    assert len(common_nodes) == 0


def test_subnetwork_common_nodes():
    # Test
    # - Multilayer network with 2 layers with 2 common nodes and 1 common edge

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS3","type":"A"}])
    network.add_nodes([{"source":"FS1","type":"B"}])
    network.add_nodes([{"source":"FS2","type":"B"}])
    network.add_nodes([{"source":"FS4","type":"B"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS1","target":"FS3","source_type":"A","target_type":"A","weight":0.8}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"B","target_type":"B", "weight":0.2}])
    network.add_edges([{"source":"FS2","target":"FS4","source_type":"B","target_type":"B", "weight":0.5}])

    expected_nodes = {"FS1", "FS2"}
    expected_nodes_net1 = {("FS1","A"),("FS2","A")}
    expected_nodes_net2 = {("FS1","B"),("FS2","B")}
    expected_edges_net1 = {("FS1","A"), ("FS2","A"), ("weight",0.5)}
    expected_edges_net2 = {("FS1","B"), ("FS2","B"), ("weight",0.2)}


    layer_names, layer_networks, _ = network.get_layers()
    network1 = layer_networks[layer_names.index("A")]
    network2 = layer_networks[layer_names.index("B")]
    result_net1, result_net2, result_nodes = subnetwork_common_nodes(network1, network2, "A", "B")
    
    assert result_nodes == expected_nodes
    assert set(result_net1.nodes()) == expected_nodes_net1
    assert [set((u,v,("weight", w["weight"]))) for u,v,w in result_net1.edges(data=True)][0] == expected_edges_net1
    assert set(result_net2.nodes()) == expected_nodes_net2
    assert [set((u,v,("weight", w["weight"]))) for u,v,w in result_net2.edges(data=True)][0] == expected_edges_net2


def test_layer_similarity_cosine_empty():
    # Test:
    # - 2 empty networks

    subnet1 = nx.Graph()
    subnet2 = nx.Graph()
    adj1 = nx.to_numpy_array(subnet1)
    adj2 = nx.to_numpy_array(subnet2)
   
    result = layer_similarity_metric(adj1, adj2, "cosine")

    assert result == 1.0


def test_layer_similarity_cosine_one_empty():
    # Test:
    # - 1 network without edges, 1 network with edges

    subnet1 = nx.Graph()
    subnet1.add_nodes_from(["FS1","FS2","FS3"])
    adj1 = nx.to_numpy_array(subnet1)
    
    subnet2 = nx.Graph()
    subnet2.add_nodes_from(["FS1","FS2","FS3"])
    subnet2.add_weighted_edges_from([["FS1","FS2",0.2], ["FS2","FS3",0.5]])
    adj2 = nx.to_numpy_array(subnet2)
   
    result = layer_similarity_metric(adj1, adj2, "cosine")

    assert result == 0.0


def test_layer_similarity_cosine():
    # Test:
    # - 2 network with 3 common nodes and 2 edges

    subnet1 = nx.Graph()
    subnet1.add_nodes_from(["FS1", "FS2", "FS3"])
    subnet1.add_weighted_edges_from([["FS1","FS2",0.5],["FS1","FS3",0.8]])

    subnet2 = nx.Graph()
    subnet2.add_nodes_from(["FS1","FS2","FS3"])
    subnet2.add_weighted_edges_from([["FS1","FS2",0.2], ["FS2","FS3",0.5]])

    adj1 = nx.to_numpy_array(subnet1)
    adj2 = nx.to_numpy_array(subnet2)
   
    expected = 0.1968
    
    result = layer_similarity_metric(adj1, adj2, "cosine")

    assert round(result,4) == expected
   

def test_layer_similarity_weights_empty():
    # Test:
    # - 2 empty networks

    subnet1 = nx.Graph()
    subnet2 = nx.Graph()
    adj1 = nx.to_numpy_array(subnet1)
    adj2 = nx.to_numpy_array(subnet2)
   
    result = layer_similarity_weights(adj1, adj2)

    assert result == 0.0
    

def test_layer_similarity_weights():
    # Test:
    # - 2 network with 3 common nodes and 2 edges

    subnet1 = nx.Graph()
    subnet1.add_nodes_from(["FS1", "FS2", "FS3"])
    subnet1.add_weighted_edges_from([["FS1","FS2",0.5],["FS1","FS3",0.8]])

    subnet2 = nx.Graph()
    subnet2.add_nodes_from(["FS1","FS2","FS3"])
    subnet2.add_weighted_edges_from([["FS1","FS2",0.2], ["FS2","FS3",0.5]])

    adj1 = nx.to_numpy_array(subnet1)
    adj2 = nx.to_numpy_array(subnet2)
   
    expected = 0.4667
    
    result = layer_similarity_weights(adj1, adj2)

    assert round(result, 4) == expected


def test_calc_pearson_corr_both_zero_std():
    # Test:
    # - Both arrays with std 0

    x = np.array([0,0])
    y = np.array([0,0])
    result = calc_pearson_corr(x,y)

    assert result == 1.0


def test_calc_pearson_corr_one_zero_std():
    # Test:
    # - One arrays with std 0

    x = np.array([0,0])
    y = np.array([0,0.5])
    result = calc_pearson_corr(x,y)

    assert result == 0.0
 

def test_calc_pearson_corr():
    # Test:
    # - Both arrays with std not 0

    x = np.array([0.5,0])
    y = np.array([0,0.5])
    result = calc_pearson_corr(x,y)

    assert result == -1.0


def test_layer_correlation_empty():
    # Test:
    # - 2 empty networks

    subnet1 = nx.Graph()
    subnet2 = nx.Graph()
    adj1 = nx.to_numpy_array(subnet1)
    adj2 = nx.to_numpy_array(subnet2)
   
    result_r, result_p = layer_correlation(adj1, adj2, 100)

    assert result_r == 0.0
    assert result_p == 1.0


def test_layer_correlation():
    # Test:
    # - 2 network with 3 common nodes and 2 edges

    subnet1 = nx.Graph()
    subnet1.add_nodes_from(["FS1", "FS2", "FS3"])
    subnet1.add_weighted_edges_from([["FS1","FS2",0.5],["FS1","FS3",0.8]])

    subnet2 = nx.Graph()
    subnet2.add_nodes_from(["FS1","FS2","FS3"])
    subnet2.add_weighted_edges_from([["FS1","FS2",0.2], ["FS1","FS3",0.5]])

    adj1 = nx.to_numpy_array(subnet1)
    adj2 = nx.to_numpy_array(subnet2)
   
    expected_r = 0.9668
    
    result_r, result_p = layer_correlation(adj1, adj2, 100)

    assert round(result_r, 4) == expected_r


def test_degree_correlation_empty():
    # Test:
    # - 2 empty networks

    subnet1 = nx.Graph()
    subnet2 = nx.Graph()
    result_r, result_p = degree_correlation(subnet1, subnet2, "A", "B", 100)
    
    assert result_r == 0.0
    assert result_p == 1.0


def test_degree_correlation():
    # Test:
    # - 2 network with 3 common nodes and 2 edges

    subnet1 = nx.Graph()
    subnet1.add_nodes_from([("FS1","A"), ("FS2","A"), ("FS3","A")])
    subnet1.add_weighted_edges_from([[("FS1","A"),("FS2","A"),0.5],[("FS1","A"),("FS3","A"),0.8]])

    subnet2 = nx.Graph()
    subnet2.add_nodes_from([("FS1","B"),("FS2","B"),("FS3","B")])
    subnet2.add_weighted_edges_from([[("FS1","B"),("FS2","B"),0.2], [("FS1","B"),("FS3","B"),0.5]])

    expected_r = 0.9668
    
    result_r, result_p = degree_correlation(subnet1, subnet2, "A", "B", 100)

    assert round(result_r, 4) == expected_r


def test_statistics_difference_clustering_no_common():
    # Test:
    # - Multilayer network with 2 layers with no common nodes and no edges

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"B"}])

    layer_names, layer_networks, _ = network.get_layers()
    network1 = layer_networks[layer_names.index("A")]
    network2 = layer_networks[layer_names.index("B")]
    result = statistics_difference(network1, network2, "clustering")

    assert result == 0.0


def test_statistics_difference_clustering():
    # Test
    # - Multilayer network with 2 layers
    # - 2 common nodes and 1 common edges
    # - Unique nodes and edges in each layer

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS3","type":"A"}])
    network.add_nodes([{"source":"FS1","type":"B"}])
    network.add_nodes([{"source":"FS2","type":"B"}])
    network.add_nodes([{"source":"FS4","type":"B"}])
    network.add_nodes([{"source":"FS5","type":"B"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS1","target":"FS3","source_type":"A","target_type":"A","weight":0.8}])
    network.add_edges([{"source":"FS2","target":"FS3","source_type":"A","target_type":"A","weight":1}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"B","target_type":"B", "weight":0.2}])
    network.add_edges([{"source":"FS2","target":"FS4","source_type":"B","target_type":"B", "weight":0.5}])
    network.add_edges([{"source":"FS2","target":"FS5","source_type":"B","target_type":"B", "weight":0.7}])

    expected = 0.7368

    layer_names, layer_networks, _ = network.get_layers()
    network1 = layer_networks[layer_names.index("A")]
    network2 = layer_networks[layer_names.index("B")]
    result = statistics_difference(network1, network2, "clustering")

    assert round(result, 4) == expected


def test_statistics_difference_eigenvector_no_common():
    # Test:
    # - Multilayer network with 2 layers with no common nodes and no edges

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"B"}])

    layer_names, layer_networks, _ = network.get_layers()
    network1 = layer_networks[layer_names.index("A")]
    network2 = layer_networks[layer_names.index("B")]

    result = statistics_difference(network1, network2, "eigenvector")
    
    assert result == 0.0


def test_statistics_difference_eigenvector():
    # Test
    # - Multilayer network with 2 layers
    # - 2 common nodes and 1 common edges
    # - Unique nodes and edges in each layer

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS3","type":"A"}])
    network.add_nodes([{"source":"FS1","type":"B"}])
    network.add_nodes([{"source":"FS2","type":"B"}])
    network.add_nodes([{"source":"FS4","type":"B"}])
    network.add_nodes([{"source":"FS5","type":"B"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS1","target":"FS3","source_type":"A","target_type":"A","weight":0.8}])
    network.add_edges([{"source":"FS2","target":"FS3","source_type":"A","target_type":"A","weight":1}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"B","target_type":"B", "weight":0.2}])
    network.add_edges([{"source":"FS2","target":"FS4","source_type":"B","target_type":"B", "weight":0.5}])
    network.add_edges([{"source":"FS2","target":"FS5","source_type":"B","target_type":"B", "weight":0.7}])

    expected = 0.1182

    layer_names, layer_networks, _ = network.get_layers()
    network1 = layer_networks[layer_names.index("A")]
    network2 = layer_networks[layer_names.index("B")]
    result = statistics_difference(network1, network2, "eigenvector")

    assert round(result, 4) == expected


def test_sna_layer_comparison_empty():
    # Test:
    # - Empty network

    network = multinet.multi_layer_network(directed=False)
    network_config = {"similarity_measure":"cosine",
                      "normalization":True,
                      "n_perm":100,
                      "filter":[]}
    edgetype = {"id":"type", "attribute":["type"],"display_name":"Type","display_groups":["type"]}   

    result = sna_layer_comparison(network_config, network, [], edgetype)
    
    assert result == {"layer_comparison":[]}


def test_sna_layer_comparison():
    # Test
    # - Multilayer network with 2 layers
    # - 2 common nodes and 1 common edges
    # - Unique nodes and edges in each layer
    # - Check schema

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS3","type":"A"}])
    network.add_nodes([{"source":"FS1","type":"B"}])
    network.add_nodes([{"source":"FS2","type":"B"}])
    network.add_nodes([{"source":"FS4","type":"B"}])
    network.add_nodes([{"source":"FS5","type":"B"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS1","target":"FS3","source_type":"A","target_type":"A","weight":0.8}])
    network.add_edges([{"source":"FS2","target":"FS3","source_type":"A","target_type":"A","weight":1}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"B","target_type":"B", "weight":0.2}])
    network.add_edges([{"source":"FS2","target":"FS4","source_type":"B","target_type":"B", "weight":0.5}])
    network.add_edges([{"source":"FS2","target":"FS5","source_type":"B","target_type":"B", "weight":0.7}])

    network_config = {"similarity_measure":"cosine",
                      "normalization":True,
                      "n_perm":100,
                      "filter":[]}
    edgetype = {"id":"type", "attribute":["type"],"display_name":"Type","display_groups":["type"]}
    
    expected_config_keys = {"similarity_measure", "n_perm", "normalization", 
                       "layers", "edgetype", "filter"}
    
    expected_keys = {"layer1", "layer2", "crosslayer_degree_correlation","crosslayer_degree_correlation_perm_test",
                     "num_common_nodes", "common_nodes", "layer_similarity_weights", "layer_similarity_cosine",
                     "layer_similarity_pearson_corr", "layer_similarity_pearson_corr_perm_test",
                     "edge_overlap", "clustering_coefficient", "avg_eigenvector_centrality"}


    result = sna_layer_comparison(network_config, network, ["A","B"], edgetype)

    assert isinstance(result, dict)
    assert result.keys() == {"layer_comparison"}
    assert isinstance(result["layer_comparison"], list) 
    assert len(result["layer_comparison"]) == 5
    assert isinstance(result["layer_comparison"][0], dict)
    assert result["layer_comparison"][0].keys() == {"config"}
    assert isinstance(result["layer_comparison"][0]["config"],dict)
    assert result["layer_comparison"][0]["config"].keys() == expected_config_keys
    assert isinstance(result["layer_comparison"][1], dict)
    assert result["layer_comparison"][1].keys() == expected_keys



def test_sna_layer_comparison_no_common():
    # Test
    # - Multilayer network with 2 layers with no common nodes
    # - Check the layers comparison with itself

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS3","type":"B"}])
    network.add_nodes([{"source":"FS4","type":"B"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS3","target":"FS4","source_type":"B","target_type":"B", "weight":0.5}])

    network_config = {"similarity_measure":"cosine",
                      "normalization":True,
                      "n_perm":100,
                      "filter":[]}
    edgetype = {"id":"type", "attribute":["type"],"display_name":"Type","display_groups":["type"]}
    
    result = sna_layer_comparison(network_config, network, ["A", "B"], edgetype)


    expected_result = {'layer_comparison': [{'config': {'similarity_measure': 'cosine', 'n_perm': 100,
                                                         'normalization': True, 'layers': ['A', 'B'], 
                                                         'edgetype': {'id': 'type', 'attribute': ['type'], 'display_name': 'Type', 'display_groups': ['type']},
                                                          'filter': []}},
                                            {'layer1': 'A', 'layer2': 'A', 'crosslayer_degree_correlation': 1.0, 'crosslayer_degree_correlation_perm_test': 0.0, 
                                             'num_common_nodes': 2, 'common_nodes': "'FS1', 'FS2'", 'layer_similarity_weights': 1.0, 'layer_similarity_cosine': 1.0,
                                             'layer_similarity_pearson_corr': 1.0, 'layer_similarity_pearson_corr_perm_test': 0.0, 'edge_overlap': 1.0, 
                                             'clustering_coefficient': 0.0, 'avg_eigenvector_centrality': 0.0}, 
                                            {'layer1': 'A', 'layer2': 'B', 'crosslayer_degree_correlation': 0.0, 'crosslayer_degree_correlation_perm_test': 1.0, 
                                             'num_common_nodes': 0, 'common_nodes': '', 'layer_similarity_weights': 0.0, 'layer_similarity_cosine': 1.0,
                                             'layer_similarity_pearson_corr': 0.0, 'layer_similarity_pearson_corr_perm_test': 1.0, 'edge_overlap': 0.0, 
                                             'clustering_coefficient': 0.0, 'avg_eigenvector_centrality': 0.0}, 
                                            {'layer1': 'B', 'layer2': 'A', 'crosslayer_degree_correlation': 0.0, 'crosslayer_degree_correlation_perm_test': 1.0,
                                             'num_common_nodes': 0, 'common_nodes': '', 'layer_similarity_weights': 0.0, 'layer_similarity_cosine': 1.0, 
                                             'layer_similarity_pearson_corr': 0.0, 'layer_similarity_pearson_corr_perm_test': 1.0, 'edge_overlap': 0.0, 
                                             'clustering_coefficient': 0.0, 'avg_eigenvector_centrality': 0.0}, 
                                            {'layer1': 'B', 'layer2': 'B', 'crosslayer_degree_correlation': 1.0, 'crosslayer_degree_correlation_perm_test': 0.0, 
                                             'num_common_nodes': 2, 'common_nodes': "'FS3', 'FS4'", 'layer_similarity_weights': 1.0, 'layer_similarity_cosine': 1.0, 
                                             'layer_similarity_pearson_corr': 1.0, 'layer_similarity_pearson_corr_perm_test': 0.0, 'edge_overlap': 1.0, 
                                             'clustering_coefficient': 0.0, 'avg_eigenvector_centrality': 0.0}
                                            ]
                        }
    

    assert result == expected_result

if __name__ == "__main__":
    test_sna_layer_comparison_no_common()
