import pytest
import os
import sys
import copy
import pandas as pd
import networkx as nx
from py3plex.core import multinet
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from data_to_network import create_adjacency_matrix, create_incidence_matrix, group_coins_at_node, add_network_attributes, apply_filter, apply_range_filter, convert_to_float, prepare_data, filter_layer_data, create_network, create_multilayer_network, add_interlayer_edges_categorical, add_interlayer_edges_ordinal


def test_create_adjacency_matrix_binary():
    # Test:
    # - Binary adjacency matrix
    # - Edge weight threshold 0.0
    # - incidence matrix with absoulte frequencies

    incidence = pd.DataFrame({
        "1_a":[1,1,1],
        "2_a":[1,0,0],
        "1_r":[2,0,0],
        "2_r":[0,1,0],
        "3_r":[0,0,1],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    incidence.index.name = "findspot"
    incidence.columns.name = "val"

    expected = pd.DataFrame({
        "FS1":[0,1,1],
        "FS2":[1,0,1],
        "FS3":[1,1,0]
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "findspot"

    result = create_adjacency_matrix(incidence, "binarized", 0.0)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_adjacency_matrix_brainerd_robinson():
    # Test:
    # - Brainerd-robinson similarity
    # - Edge weight threshold 0.0
    # - incidence matrix with relative frequencies

    incidence = pd.DataFrame({
        "1_a":[0.25,0.5,0.5],
        "2_a":[0.25,0.0,0.0],
        "1_r":[0.5,0.0,0.0],
        "2_r":[0.0,0.5,0.0],
        "3_r":[0.0,0.0,0.5],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    incidence.index.name = "findspot"
    incidence.columns.name = "val"

    expected = pd.DataFrame({
        "FS1":[0.0,0.25,0.25],
        "FS2":[0.25,0.0,0.5],
        "FS3":[0.25,0.5,0.0]
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "findspot"

    result = create_adjacency_matrix(incidence, "brainerd-robinson", 0.0)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_adjacency_matrix_manhattan():
    # Test:
    # - Manhattan similarity
    # - Edge weight threshold 0.0
    # - incidence matrix with relative frequencies

    incidence = pd.DataFrame({
        "1_a":[0.25,0.5,0.5],
        "2_a":[0.25,0.0,0.0],
        "1_r":[0.5,0.0,0.0],
        "2_r":[0.0,0.5,0.0],
        "3_r":[0.0,0.0,0.5],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    incidence.index.name = "findspot"
    incidence.columns.name = "val"

    expected = pd.DataFrame({
        "FS1":[0.0,0.4,0.4],
        "FS2":[0.4,0.0,0.5],
        "FS3":[0.4,0.5,0.0]
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "findspot"
    
    result = create_adjacency_matrix(incidence, "manhattan", 0.0)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_adjacency_matrix_euclidean():
    # Test:
    # - Euclidean similarity
    # - Edge weight threshold 0.0
    # - incidence matrix with absolute frequencies

    incidence = pd.DataFrame({
        "1_a":[1,1,1],
        "2_a":[1,0,0],
        "1_r":[2,0,0],
        "2_r":[0,1,0],
        "3_r":[0,0,1],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    incidence.index.name = "findspot"
    incidence.columns.name = "val"

    expected = pd.DataFrame({
        "FS1":[0.0,0.289898,0.289898],
        "FS2":[0.289898,0.0,0.414214],
        "FS3":[0.289898,0.414214,0.0]
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "findspot"
    
    result = create_adjacency_matrix(incidence, "euclidean", 0.0)
    result = result.sort_index(axis=1)
    
    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_adjacency_matrix_jaccard():
    # Test:
    # - Jaccard similarity
    # - Edge weight threshold 0.3
    # - incidence matrix with absoulte frequencies

    incidence = pd.DataFrame({
        "1_a":[1,1,1],
        "2_a":[1,0,0],
        "1_r":[2,0,0],
        "2_r":[0,1,0],
        "3_r":[0,0,1],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    incidence.index.name = "findspot"
    incidence.columns.name = "val"

    expected = pd.DataFrame({
        "FS1":[0.0,0.0,0.0],
        "FS2":[0.0,0.0,(1/3)],
        "FS3":[0.0,(1/3),0.0]
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "findspot"
    
    result = create_adjacency_matrix(incidence, "jaccard", 0.3)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_adjacency_matrix_cosine():
    # Test:
    # - Cosine similarity
    # - Edge weight threshold 0.0
    # - incidence matrix with relative frequencies

    incidence = pd.DataFrame({
        "1_a":[0.25,0.5,0.5],
        "2_a":[0.25,0.0,0.0],
        "1_r":[0.5,0.0,0.0],
        "2_r":[0.0,0.5,0.0],
        "3_r":[0.0,0.0,0.5],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    incidence.index.name = "findspot"
    incidence.columns.name = "val"

    expected = pd.DataFrame({
        "FS1":[0.0,0.288675,0.288675],
        "FS2":[0.288675,0.0,0.5],
        "FS3":[0.288675,0.5,0.0]
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "findspot"
    
    result = create_adjacency_matrix(incidence, "cosine", 0.0)
    result = result.sort_index(axis=1)
    
    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_incidence_matrix_without_normalization():
    # Test:
    # - Test rows with different combinations
    # - Row and column with "" is filtered out
    # - Multiple columns are combined
    # - No normalization
    # - Layer attribute is not in row/column
    # - No number of min objects

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["FS1","FS1","FS2","FS3",np.nan, "FS3"],
        "dataset-obverse":["1_a","2_a","1_a","","3_a", "1_a"],
        "dataset-reverse":["1_r","1_r","2_r","3_r","4_r", ""],
        "type": [["A"], ["B"], ["A"], ["C"], ["A"], ["B"]],
        })
    data = data.set_index("id")
    
    expected = pd.DataFrame({
        "1_a":[1,1,1],
        "2_a":[1,0,0],
        "1_r":[2,0,0],
        "2_r":[0,1,0],
        "3_r":[0,0,1],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "val"

    result = create_incidence_matrix(data,"findspot",["dataset-obverse","dataset-reverse"], "type", "discrete", None, 1, False)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_incidence_matrix_with_normalization():
    # Test:
    # - Test rows with different combinations
    # - Row and column with "" is filtered out
    # - Multiple columns are combined
    # - Normalization
    # - Layer attribute is not in row/column
    # - No number of min objects

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["FS1","FS1","FS2","FS3",np.nan, "FS3"],
        "dataset-obverse":["1_a","2_a","1_a","","3_a", "1_a"],
        "dataset-reverse":["1_r","1_r","2_r","3_r","4_r", ""],
        "type": [["A"], ["B"], ["A"], ["C"], ["A"], ["B"]],
        })
    data = data.set_index("id")

    expected = pd.DataFrame({
        "1_a":[0.25,0.5,0.5],
        "2_a":[0.25,0.0,0.0],
        "1_r":[0.5,0.0,0.0],
        "2_r":[0.0,0.5,0.0],
        "3_r":[0.0,0.0,0.5],
    }, index=["FS1","FS2","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "val"

    result = create_incidence_matrix(data,"findspot",["dataset-obverse","dataset-reverse"], "type", "discrete",  None, 1, True)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_incidence_matrix_min_obj():
    # Test:
    # - Test rows with different combinations
    # - Row and column with "" is filtered out
    # - Multiple columns are combined
    # - No normalization
    # - Layer attribute is not in row/column
    # - Min 2 objects per node

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["FS1","FS1","FS2","FS3",np.nan, "FS3"],
        "dataset-obverse":["1_a","2_a","1_a","","3_a", "1_a"],
        "dataset-reverse":["1_r","1_r","2_r","3_r","4_r", ""],
        "type": [["A"], ["B"], ["A"], ["C"], ["A"], ["B"]],
        })
    data = data.set_index("id")
    
    expected = pd.DataFrame({
        "1_a":[1,1],
        "2_a":[1,0],
        "1_r":[2,0],
        "3_r":[0,1],
    }, index=["FS1","FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "val"

    result = create_incidence_matrix(data,"findspot",["dataset-obverse","dataset-reverse"], "type", "discrete", None, 2, False)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_incidence_matrix_with_discrete_layer():
    # Test:
    # - Test rows with different combinations
    # - Row and column with "" is filtered out
    # - Multiple columns are combined
    # - No Normalization
    # - Discrete Layer attribute is in column, Filter for layer attribute

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["","FS1","FS2","FS3","FS3","FS3"],
        "type":[["A"],["A","C"],["A"],["A","B"], "", ["B"]]
        })
    data = data.set_index("id")

    expected = pd.DataFrame({
        "A":[1, 1, 1]
    }, index=["FS1", "FS2", "FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "val"

    result = create_incidence_matrix(data,"findspot",["type"], "type", "discrete", ["A"], 1, False)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_create_incidence_matrix_with_continuous_layer():
    # Test:
    # - Test rows with different combinations
    # - Row and column with "" is filtered out
    # - Multiple columns are combined
    # - No Normalization
    # - Continuous Layer attribute is in column, Filter for layer attribute

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["","FS1","FS2","FS3","FS3","FS3"],
        "date":[[5],[8,15],[0],[5,8], "", [20]]
        })
    data = data.set_index("id")

    expected = pd.DataFrame({
        "5.0":[0,1],
        "8.0":[1,1]
    }, index=["FS1", "FS3"]).sort_index(axis=1)
    expected.index.name = "findspot"
    expected.columns.name = "val"

    result = create_incidence_matrix(data,"findspot",["date"], "date", "continuous", [5,10], 1, False)
    result = result.sort_index(axis=1)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_group_coins_at_node():
    # Test:
    # - Group by cluster
    # - Test rows with different combinations
    # - "" value
    # - Coins with description and without

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","FS3",""],
        "dataset-obverse":["1_a","2_a","1_a","","3_a"],
        "dataset-reverse":["1_r","1_r","2_r","3_r","3_r"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""]
        })
    data = data.set_index("id")
        
    expected = {
        "1_a":[("test1",""), ("test3","")],
        "2_a":[("test2","Hoard FS1")],
        "3_a":[("test5","")],
        "1_r":[("test1",""), ("test2","Hoard FS1")],
        "2_r":[("test3","")],
        "3_r":[("test4","Hoard FS3"),("test5","")],
        "":[("test4","Hoard FS3")]
    }
    
    result = group_coins_at_node(data, ["dataset-obverse","dataset-reverse"])

    assert result == expected


def test_coins_at_findspot_type():
    # Test:
    # - Group by type
    # - Test rows with different combinations
    # - Coin with multiple types
    # - Coins with description and without

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","FS3",""],
        "type_str": ["A","B","A","B,C","C"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""]
        })
    data = data.set_index("id")
        
    expected = {
        "A":[("test1",""), ("test3", "")],
        "B":[("test2","Hoard FS1")],
        "B,C":[("test4","Hoard FS3")],
        "C":[("test5","")]
    }
    
    result = group_coins_at_node(data, ["type"])

    assert result == expected


def test_coins_at_findspot_no_grouping():
    # Test:
    # - No grouping
    # - Test rows with different combinations
    # - Coin with multiple types
    # - Coins with description and without

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","FS3",""],
        "type_str": ["A","B","A","B,C","C"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""]
        })
    data = data.set_index("id")
        
    expected = {
        "dataset":[("test1",""), ("test2","Hoard FS1"), ("test3", ""), ("test4","Hoard FS3"), ("test5","")]
    }
    
    result = group_coins_at_node(data, ["not-grouped"])

    assert result == expected


def test_add_network_attributes_with_coords_osm():
    # Test:
    # - Graph with all data
    # - edges based on "dataset-obverse"
    # - coordinates from OpenStreetMap

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","FS3","Manching"],
        "dataset-obverse":["1_a","1_a","1_a","","3_a"],
        "dataset-reverse":["1_r","1_r","1_r","3_r","3_r"],
        "type": [["A"], ["B"], ["A"], ["C"], ["A"]],
        "type_str": ["A","B","A","C","A"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""]
        })
    data = data.set_index("id")
    network_data = copy.deepcopy(data)

    network_config = {"network_name":"sim",
                      "node_attribute":"findspot",
                      "node_coordinates":"osm",
                      "lat_attribute":"",
                      "lon_attribute":"",
                      "similarity_measure":"cosine",
                      "normalization":True}

    incidence = create_incidence_matrix(network_data, "findspot", ["dataset-obverse"], "type", "discrete", None, 1, network_config["normalization"])
    adjacency = create_adjacency_matrix(incidence, network_config["similarity_measure"], 0.0)
    network = nx.from_pandas_adjacency(adjacency)

    result = add_network_attributes(network, network_config, network_data, data, ["dataset-obverse","dataset-reverse"])

    assert result.nodes["Manching"]["category"] == "sim"
    assert result.nodes["Manching"]["node_name"] == "Manching"
    assert result.nodes["Manching"]["num_coins_at_node"] == 1
    assert result.nodes["Manching"]["num_relevant_coins_at_node"] == 1
    assert result.nodes["Manching"]["lat"] == 48.7171356
    assert result.nodes["Manching"]["lon"] == 11.4940685
    assert result.nodes["Manching"]["relevant_coins_at_node"] == {"3_a":[("test5","")], "3_r":[("test5","")]}
    assert result.nodes["Manching"]["not_relevant_coins_at_node"] == {}
    assert result["FS1"]["FS2"]["weight"] == 1
    assert result["FS1"]["FS2"]["distance"] == 1e-9


def test_add_network_attributes_with_coords_csv():
    # Test:
    # - Graph with all data
    # - edges based on "dataset-obverse"
    # - coordinates from csv columns (as str or float)

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","FS3","Manching"],
        "lat":[1,1,1,1,48.7171356],
        "lon":["1","1","1","1","11.4940685"],
        "dataset-obverse":["1_a","1_a","1_a","","3_a"],
        "dataset-reverse":["1_r","1_r","1_r","3_r","3_r"],
        "type": [["A"], ["B"], ["A"], ["C"], ["A"]],
        "type_str": ["A","B","A","C","A"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""]
        })
    data = data.set_index("id")
    network_data = copy.deepcopy(data)

    network_config = {"network_name":"sim",
                      "node_attribute":"findspot",
                      "node_coordinates":"csv",
                      "lat_attribute":"lat",
                      "lon_attribute":"lon",
                      "similarity_measure":"cosine",
                      "normalization":True}

    incidence = create_incidence_matrix(network_data, "findspot", ["dataset-obverse"], "type", "discrete", None, 1, network_config["normalization"])
    adjacency = create_adjacency_matrix(incidence, network_config["similarity_measure"], 0.0)
    network = nx.from_pandas_adjacency(adjacency)

    result = add_network_attributes(network, network_config, network_data, data, ["dataset-obverse","dataset-reverse"])

    assert result.nodes["Manching"]["category"] == "sim"
    assert result.nodes["Manching"]["node_name"] == "Manching"
    assert result.nodes["Manching"]["num_coins_at_node"] == 1
    assert result.nodes["Manching"]["num_relevant_coins_at_node"] == 1
    assert result.nodes["Manching"]["lat"] == 48.7171356
    assert result.nodes["Manching"]["lon"] == 11.4940685
    assert result.nodes["Manching"]["relevant_coins_at_node"] == {"3_a":[("test5","")], "3_r":[("test5","")]}
    assert result.nodes["Manching"]["not_relevant_coins_at_node"] == {}
    assert result["FS1"]["FS2"]["weight"] == 1
    assert result["FS1"]["FS2"]["distance"] == 1e-9


def test_add_network_attributes_without_coords():
    # Test:
    # - Graph with all data
    # - edges based on "dataset-obverse"
    # - no coordinates

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","FS3","Manching"],
        "dataset-obverse":["1_a","1_a","1_a","","3_a"],
        "dataset-reverse":["1_r","1_r","1_r","3_r","3_r"],
        "type": [["A"], ["B"], ["A"], ["C"], ["A"]],
        "type_str": ["A","B","A","C","A"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""]
        })
    data = data.set_index("id")
    network_data = copy.deepcopy(data)

    network_config = {"network_name":"sim",
                      "node_attribute":"findspot",
                      "node_coordinates":"",
                      "lat_attribute":"",
                      "lon_attribute":"",
                      "similarity_measure":"cosine",
                      "normalization":True}

    incidence = create_incidence_matrix(network_data, "findspot", ["dataset-obverse"], "type", "discrete", None, 1, network_config["normalization"])
    adjacency = create_adjacency_matrix(incidence, network_config["similarity_measure"], 0.0)
    network = nx.from_pandas_adjacency(adjacency)

    result = add_network_attributes(network, network_config, network_data, data, ["dataset-obverse","dataset-reverse"])

    assert result.nodes["Manching"]["category"] == "sim"
    assert result.nodes["Manching"]["node_name"] == "Manching"
    assert result.nodes["Manching"]["num_coins_at_node"] == 1
    assert result.nodes["Manching"]["num_relevant_coins_at_node"] == 1
    assert "lat" not in result.nodes["Manching"]
    assert "lon" not in result.nodes["Manching"]
    assert result.nodes["Manching"]["relevant_coins_at_node"] == {"3_a":[("test5","")], "3_r":[("test5","")]}
    assert result.nodes["Manching"]["not_relevant_coins_at_node"] == {}
    assert result["FS1"]["FS2"]["weight"] == 1
    assert result["FS1"]["FS2"]["distance"] == 1e-9


def test_apply_filter():
    # Test:
    # - Filter data for "findspot" "FS1" or "FS2" (string values in data)
    # - Filter data for "type" "A" (list values in data)
    
    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "type": [["A"],["B"],["A"],["A", "C"],["C"]]
        })
    data = data.set_index("id")

    filter = [{"attribute":"findspot", "values":["FS1","Manching"]},
              {"attribute":"type", "values":["A"]}]

    expected = pd.DataFrame({
        "id":["test1","test4"],
        "findspot": ["FS1","Manching"],
        "type": [["A"],["A","C"]]
        })
    expected = expected.set_index("id")

    result = apply_filter(data, filter)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_apply_range_filter():
    # Test:
    # - Filter data for date attributes with maximum difference less than 10
    # - Convert to float for comparison using different numerical notations
    # - Do not change original data types
    # - Ignore a filter which is defined for a not-numerical column

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "type": [["A"],["B"],["A"],["A", "C"],["C"]],
        "datefrom":[0, 0, 0, 0, 0],
        "dateto":["5.5", "10,0", "15", "", "20"]
        })
    data = data.set_index("id")

    filter = [{"attribute1":"datefrom", "attribute2":"dateto", "max_difference":10},
              {"attribute1":"findspot", "attribute2":"dateto", "max_difference":10}]

    expected = pd.DataFrame({
        "id":["test1","test2"],
        "findspot": ["FS1","FS1"],
        "type": [["A"],["B"]],
        "datefrom":[0, 0],
        "dateto":["5.5", "10,0"]
        })
    expected = expected.set_index("id")

    result = apply_range_filter(data, filter)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_convert_to_float():
    # Test:
    # - Valid and invalid values

    data = ["-10","5.5","A", ""]
    expected = [-10.0, 5.5]

    result = convert_to_float(data)

    assert result == expected


def test_prepare_data_list():
    # Test:
    # - Use a list attribute (type) for layers
    # - Use of attribute hoard for coin description
    # - Fill na with ""

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["FS1","FS1","FS2","Manching",np.nan,"FS1"],
        "type": [["A"],["B"],["A"],["B", "C"],["C"], np.nan],
        "hoard": [np.nan, "FS1", np.nan, "Manching", np.nan, np.nan]
        })
    data = data.set_index("id")
    
    network_config = {"node_attribute":"findspot",
                      "layers_attribute":"type",
                      "layers_type":"discrete",
                      "layers":[{"layer_name":"A", "layer_values":["A"]},
                                {"layer_name":"B", "layer_values":["B"]},
                                {"layer_name":"C", "layer_values":["C"]}],
                      "coin_description":["hoard"]}
    
    expected = pd.DataFrame({
        "id":["test1","test2","test3","test4", "test5", "test6"],
        "findspot": ["FS1","FS1","FS2","Manching", "", "FS1"],
        "type": [["A"],["B"],["A"],["B", "C"], ["C"], ""],
        "type_str": ["A","B","A","B,C", "C", ""],
        "hoard": ["", "FS1", "", "Manching", "", ""],
        "coin_description": ["", "Hoard FS1", "", "Hoard Manching", "", ""],
        "layers": [["A"],["B"],["A"],["B", "C"], ["C"], [""]]
        })
    expected = expected.set_index("id")
    
    result = prepare_data(network_config, data)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_prepare_data_str():
    # Test:
    # - Use a str attribute (type) for layers
    # - Use of attribute hoard for coin description
    # - Fill na with ""

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["FS1","FS1","FS2","Manching",np.nan,"FS1"],
        "type": ["A","B","A","B","C", np.nan],
        "hoard": [np.nan, "FS1", np.nan, "Manching", np.nan, np.nan]
        })
    data = data.set_index("id")
    
    network_config = {"node_attribute":"findspot",
                      "layers_attribute":"type",
                      "layers_type":"discrete",
                      "layers":[{"layer_name":"A", "layer_values":["A"]},
                                {"layer_name":"B", "layer_values":["B"]},
                                {"layer_name":"C", "layer_values":["C"]}],
                      "coin_description":["hoard"]}
    
    expected = pd.DataFrame({
        "id":["test1","test2","test3","test4", "test5", "test6"],
        "findspot": ["FS1","FS1","FS2","Manching", "", "FS1"],
        "type": ["A","B","A", "B", "C", ""],
        "type_str": ["A","B","A","B", "C", ""],
        "hoard": ["", "FS1", "", "Manching", "", ""],
        "coin_description": ["", "Hoard FS1", "", "Hoard Manching", "", ""],
        "layers": [["A"],["B"],["A"],["B"], ["C"], [""]]
        })
    expected = expected.set_index("id")
    
    result = prepare_data(network_config, data)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_prepare_data_continuous():
    # Test:
    # - No type attribute
    # - Continuous layers
    # - Convert layers attribute to float, ignore invalid values
    # - Use of attribute hoard for coin description
    # - Fill na with ""

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5","test6"],
        "findspot": ["FS1","FS1","FS2","Manching",np.nan,"FS1"],
        "date": ["-10","0","50","B","10", np.nan],
        "hoard": [np.nan, "FS1", np.nan, "Manching", np.nan, np.nan]
        })
    data = data.set_index("id")
    
    network_config = {"node_attribute":"findspot",
                      "layers_attribute":"date",
                      "layers_type":"continuous",
                      "layers":[{"layer_name":"-50-0", "layer_values":[-10,0]},
                                {"layer_name":"1-49", "layer_values":[1,49]},
                                {"layer_name":"50-100", "layer_values":[49,100]}],
                      "coin_description":["hoard"]}
    
    expected = pd.DataFrame({
        "id":["test1","test2","test3","test4", "test5", "test6"],
        "findspot": ["FS1","FS1","FS2","Manching", "", "FS1"],
        "date": ["-10","0","50","B","10", ""],
        "hoard": ["", "FS1", "", "Manching", "", ""],
        "coin_description": ["", "Hoard FS1", "", "Hoard Manching", "", ""],
        "layers": [[-10.0],[0.0],[50.0],[], [10.0], []]
        })
    expected = expected.set_index("id")
    
    result = prepare_data(network_config, data)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_filter_layer_data_discrete_one_val():
    # Test:
    # - layer defined for discrete data with one value
    # - one entry has mutlitple values for layers attribute, one included in defined layer

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [["A"],["B"],["A"],["B", "C"],["C"]],
        })
    data = data.set_index("id")

    expected = pd.DataFrame({
        "id":["test2","test4"],
        "findspot": ["FS1","Manching"],
        "layers": [["B"],["B", "C"]],
        })
    expected = expected.set_index("id")

    result = filter_layer_data(data, "discrete", ["B"])
    
    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_filter_layer_data_discrete_multi_val():
    # Test:
    # - layer defined for discrete data with multiple values
    # - one entry has mutlitple values for layers attribute, one included in defined layer

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [["A"],["B"],["A"],["B", "C"],["C"]],
        })
    data = data.set_index("id")

    expected = pd.DataFrame({
        "id":["test1","test2","test3","test4"],
        "findspot": ["FS1","FS1","FS2","Manching"],
        "layers": [["A"],["B"],["A"],["B", "C"]],
        })
    expected = expected.set_index("id")

    result = filter_layer_data(data, "discrete", ["A","B"])
    
    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_filter_layer_data_discrete_empty():
    # Test:
    # - layer defined for discrete data
    # - layer value as empty list

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [["A"],["B"],["A"],["B", "C"],["C"]],
        })
    data = data.set_index("id")

    result = filter_layer_data(data, "discrete", [])
    
    pd.testing.assert_frame_equal(result, data, check_like=True)


def test_filter_layer_data_discrete_none():
    # Test:
    # - layer defined for discrete data
    # - layer value is None

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [["A"],["B"],["A"],["B", "C"],["C"]],
        })
    data = data.set_index("id")

    result = filter_layer_data(data, "discrete", None)
    
    pd.testing.assert_frame_equal(result, data, check_like=True)


def test_filter_layer_data_continuous_one_val():
    # Test:
    # - layer defined for continuous data with one range
    # - one entry has mutlitple values for layers attribute, one included in defined range
    # - test edge cases: one entry with min val, one entry with max val
    # - test edge cases: two entries that are slightly outside the range

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [[19],[10],[9.9],[12, 20],[19.1]],
        })
    data = data.set_index("id")

    expected = pd.DataFrame({
        "id":["test1","test2","test4"],
        "findspot": ["FS1","FS1","Manching"],
        "layers": [[19],[10],[12,20]],
        })
    expected = expected.set_index("id")

    result = filter_layer_data(data, "continuous", [[10,19]])
    
    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_filter_layer_data_continuous_multi_val():
    # Test:
    # - layer defined for continuous data with multiple values
    # - one entry has mutlitple values for layers attribute, one included in defined range
    # - test edge cases: one entry with min val, one entry with max val
    # - test edge cases: two entries that are slightly outside the range

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [[15],[10],[9.9],[12, 20],[12.1]],
        })
    data = data.set_index("id")

    expected = pd.DataFrame({
        "id":["test1","test2","test4"],
        "findspot": ["FS1","FS1","Manching"],
        "layers": [[15],[10],[12,20]],
        })
    expected = expected.set_index("id")

    result = filter_layer_data(data, "continuous", [[10,12], [14,16]])
    
    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_filter_layer_data_continuous_empty():
    # Test:
    # - layer defined for continuous data
    # - layer value as empty list

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [[15],[10],[9.9],[12, 20],[12.1]],
        })
    data = data.set_index("id")

    result = filter_layer_data(data, "continous", [])
    
    pd.testing.assert_frame_equal(result, data, check_like=True)


def test_filter_layer_data_continuous_none():
    # Test:
    # - layer defined for continuous data
    # - layer value is None

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "layers": [[15],[10],[9.9],[12, 20],[12.1]],
        })
    data = data.set_index("id")

    result = filter_layer_data(data, "continous", None)
    
    pd.testing.assert_frame_equal(result, data, check_like=True)


def test_create_network_all_data():
    # Test:
    # - Network with all data
    # - edges based on "type" 
    # - no filter

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","Manching",""],
        "type": [["A"],["B"],["A"],["B", "C"],["C"]],
        "type_str": ["A","B","A","B,C","C"],
        "coin_description": ["", "Hoard FS1", "", "Hoard Manching", ""]
        })
    data = data.set_index("id")

    network_config = {"network_name":"sim",
                      "node_attribute":"findspot",
                      "node_coordinates":"",
                      "lat_attribute":"",
                      "lon_attribute":"",
                      "min_objects_per_node":1,
                      "edge_weight_threshold":0.0,
                      "similarity_measure":"cosine",
                      "normalization":True,
                      "layers_attribute":"type",
                      "layers_type":"discrete",
                      "layers":[],
                      "filter":[],
                      "filter_range_difference":[]}
    
    edgetype = {"id":"type","attribute":["type"],"display_name":"Type","display_groups":["type"]}

    result = create_network(network_config, data, edgetype)

    assert isinstance(result, nx.Graph)
    assert set(result.nodes()) == {"FS1", "FS2", "Manching"}
    assert set(result.edges()) == {("FS1", "FS2"), ("FS1","Manching")}
   

def test_create_network_filtered_data():
    # Test:
    # - Network with data filtered for layer "A"
    # - edges based on "dataset-obverse" and "dataset-reverse" 
    # - Filter for "findspot_remark_public" "cult place"

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS3","FS2","FS3",""],
        "dataset-obverse":["1_a","2_a","1_a","","3_a"],
        "dataset-reverse":["1_r","1_r","2_r","3_r","3_r"],
        "type": [["A"],["A"],["A"],["B", "C"],["C"]],
        "type_str": ["A","A","A","B,C","C"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""],
        "findspot_remark_public":["Cult place","","Cult place", "Cult place", ""],
        "layers": [["A"],["A"],["A"],["B", "C"],["C"]]
        })
    data = data.set_index("id")

    network_config = {"network_name":"sim",
                      "node_attribute":"findspot",
                      "node_coordinates":"",
                      "lat_attribute":"",
                      "lon_attribute":"",
                      "min_objects_per_node":1,
                      "edge_weight_threshold":0.0,
                      "similarity_measure":"cosine",
                      "normalization":True,
                      "layers_attribute":"type",
                      "layers_type":"discrete",
                      "layers":[],
                      "filter": [{"attribute":"findspot_remark_public", "values":["Cult place"]}],
                      "filter_range_difference":[]}
    
    edgetype = {"id":"","attribute":["dataset-obverse","dataset-reverse"],"display_name":"Av + Rv","display_groups":["dataset-obverse","dataset-reverse"]}

    result = create_network(network_config, data, edgetype, "A")

    assert isinstance(result, nx.Graph)
    assert set(result.nodes()) == {"FS1", "FS2"}
    assert set(result.edges()) == {("FS1", "FS2")}
   

def test_create_network_no_data():
    # Test:
    # - No data left after filtering

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS3","FS2","FS3",""],
        "dataset-obverse":["1_a","2_a","1_a","","3_a"],
        "dataset-reverse":["1_r","1_r","2_r","3_r","3_r"],
        "type": [["A"],["A"],["A"],["B", "C"],["C"]],
        "type_str": ["A","A","A","B,C","C"],
        "coin_description": ["", "Hoard FS1", "", "Hoard FS3", ""],
        "findspot_remark_public":["Cult place","","Cult place", "Cult place", ""],
        "layers": [["A"],["A"],["A"],["B", "C"],["C"]]
        })
    data = data.set_index("id")

    network_config = {"network_name":"sim",
                      "node_attribute":"findspot",
                      "node_coordinates":"",
                      "lat_attribute":"",
                      "lon_attribute":"",
                      "min_objects_per_node":1,
                      "edge_weight_threshold":0.0,
                      "similarity_measure":"cosine",
                      "normalization":True,
                      "layers_attribute":"type",
                      "layers_type":"discrete",
                      "layers":[],
                      "filter": [{"attribute":"findspot_remark_public", "values":["Settlement"]}],
                      "filter_range_difference":[]}
    
    edgetype = {"id":"","attribute":["dataset-obverse","dataset-reverse"],"display_name":"Av + Rv","display_groups":["dataset-obverse","dataset-reverse"]}

  
    result = create_network(network_config, data, edgetype)

    assert result == None


def test_create_multilayer_network():
    # Test
    # - Create network with three layers
    # - Two layers with one value
    # - One layer with several values (B and C)
    # - edges based on "dataset-obverse" and "dataset-reverse"
    # - inter-layer coupling ordinal
    # - no filter

    data = pd.DataFrame({
        "id":["test1","test2","test3","test4","test5"],
        "findspot": ["FS1","FS1","FS2","FS3","FS4"],
        "dataset-obverse":["1_a","2_a","1_a","","3_a"],
        "dataset-reverse":["1_r","1_r","2_r","3_r","3_r"],
        "type":[["A"],["B"],["A"],["B"],["C"]],
        "type_str": ["A","B","A","B","C"],
        "coin_description": ["", "", "", "", ""],
        "layers":[["A"],["B"],["A"],["B"],["C"]],
        })
    data = data.set_index("id")

    network_config = {"network_name":"sim",
                      "node_attribute":"findspot",
                      "node_coordinates":"",
                      "lat_attribute":"",
                      "lon_attribute":"",
                      "min_objects_per_node":1,
                      "edge_weight_threshold":0.0,
                      "inter_layer_coupling":"ordinal",
                      "similarity_measure":"cosine",
                      "normalization":True,
                      "layers_attribute":"type",
                      "layers_type":"discrete",
                      "layers":[{"layer_name":"A", "layer_values":["A"]},
                                {"layer_name":"B", "layer_values":["B"]},
                                {"layer_name":"BC", "layer_values":["B", "C"]}],
                      "filter":[],
                      "filter_range_difference":[]}
    
    edgetype = {"id":"","attribute":["dataset-obverse","dataset-reverse"],"display_name":"Av + Rv","display_groups":["dataset-obverse","dataset-reverse"]}

    result_network, result_layer = create_multilayer_network(network_config, data, edgetype)

    assert list(result_network.get_nodes()) == [("FS1","A"), ("FS2","A"), ("FS1","B"), ("FS3","B"), ("FS1","BC"), ("FS3","BC"), ("FS4","BC")]
    assert list(result_network.get_edges(data=True)) == [(("FS1","A"), ("FS2","A"), {"weight":0.5, "distance": 0.5+1e-9}), (("FS1","A"), ("FS1","B"), {"weight":0}), 
                                                         (("FS1", "B"), ("FS1","BC"), {"weight": 0}), (("FS3", "B"), ("FS3", "BC"), {"weight": 0}), 
                                                         (("FS3", "BC"), ("FS4", "BC"), {"weight": 0.7071067812, "distance": 0.2928932198})]
    assert result_layer == ["A", "B", "BC"]


def test_add_interlayer_edges_ordinal():
    # Test
    # - Add interlayer edge between A and B for FS1
    # - edgeweight 1

    layer_matrices = {"A":["FS1","FS2"], "B":["FS1","FS3"], "C":["FS1","FS2"]}

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS1","type":"B"}])
    network.add_nodes([{"source":"FS3","type":"B"}])
    network.add_nodes([{"source":"FS1","type":"C"}])
    network.add_nodes([{"source":"FS2","type":"C"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS1","target":"FS3","source_type":"B","target_type":"B", "weight":0.2}])

    result = add_interlayer_edges_ordinal(network, layer_matrices, 1)
    assert list(result.get_edges(data=True)) == [(("FS1","A"), ("FS2","A"),{"weight":0.5}), (("FS1","A"), ("FS1","B"),{"weight":1}), (("FS1","B"), ("FS3","B"),{"weight":0.2}),
                                                  (("FS1","B"), ("FS1","C"),{"weight":1})]


def test_add_interlayer_edges_categorical():
    # Test
    # - Add interlayer edge between A and B for FS1
    # - edgeweight 1

    layer_matrices = {"A":["FS1","FS2"], "B":["FS1","FS3"], "C":["FS1","FS2"]}

    network = multinet.multi_layer_network(directed=False)
    network.add_nodes([{"source":"FS1","type":"A"}])
    network.add_nodes([{"source":"FS2","type":"A"}])
    network.add_nodes([{"source":"FS1","type":"B"}])
    network.add_nodes([{"source":"FS3","type":"B"}])
    network.add_nodes([{"source":"FS1","type":"C"}])
    network.add_nodes([{"source":"FS2","type":"C"}])
    network.add_edges([{"source":"FS1","target":"FS2","source_type":"A","target_type":"A","weight":0.5}])
    network.add_edges([{"source":"FS1","target":"FS3","source_type":"B","target_type":"B", "weight":0.2}])

    result = add_interlayer_edges_categorical(network, layer_matrices, 1)
    
    assert list(result.get_edges(data=True)) == [(("FS1","A"), ("FS2","A"),{"weight":0.5}), (("FS1","A"), ("FS1","B"),{"weight":1}), (("FS1","A"), ("FS1","C"),{"weight":1}),
                                                 (("FS2","A"), ("FS2","C"),{"weight":1}), (("FS1","B"), ("FS3","B"),{"weight":0.2}), (("FS1","B"), ("FS1","C"),{"weight":1})]

if __name__ == "__main__":
    test_prepare_data_list()