import pytest
import json
import os
import sys


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from network_config_check import load_local_config, norm_attribute, check_config, check_config_schema, check_config_attributes


def test_load_local_config():
    # Test
    # - load local config file

    result = load_local_config()

    assert isinstance(result, dict)


def test_norm_attribute():
    # Test:
    # - normalize a string with special characters and white spaces

    test = " A Bc!#1_"
    expected = "a_bc_1"

    result = norm_attribute(test)
    
    assert result == expected


def test_check_config():
    # Test:
    # - correct input config
    # - normalization of id attribute (to lower case, replace special characters, strip)


    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json', 
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv'
                        },
              'network_settings': {'id_attribute':' _NORM | attribute'}
              }

    result = check_config(config)

    assert result["network_settings"]["id_attribute"] == "norm_attribute"


def test_check_config_schema():
    # Test:
    # - correct and complete input config
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json', 
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'similarity_measure': 'jaccard',
                                   'normalization': False, 
                                   'save_network_sna': True,
                                   'calc_layer_comparison': True, 
                                   'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'], 
                                   'layers_attribute': 'type',
                                   'layers_type':'discrete',
                                   'layers': [{'layer_name':'A', 'layer_values':['A']}, {'layer_name':'B','layer_values':['B']}], 
                                   'inter_layer_coupling':'categorical',
                                   'n_perm': 1000, 
                                   'aggregated_layer_data': True,
                                   'id_attribute':'id',
                                   'node_attribute':'findspot',
                                   'node_coordinates':'csv',
                                   'lat_attribute':'lat',
                                   'lon_attribute':'lon',
                                   'coin_description':['hoard'],
                                   'edgetypes': [{'id':'', 'attribute':['dataset-obverse','dataset-reverse'], 'display_name':'Av + Rv', 'display_groups':['dataset-obverse','dataset-reverse']}],
                                   'edge_weight_threshold': 0.0,
                                   'min_objects_per_node':1,
                                   'filter': [{'attribute':'findspot_remark_public', 'values':['Settlement']}],
                                   'filter_range_difference': [{'attribute1':'datefrom', 'attribute2':'dateto', 'max_difference':100}],
                                   'network_name':'sim',
                                   'run_id':'1',
                                   'run_name':'test'
                        }
              }

    result = check_config_schema(config)
    
    assert result == config

def test_check_config_schema_no_dict():
    # Test:
    # - config is not a dict

    config = ""

    result = check_config_schema(config)

    assert result == None


def test_check_config_schema_missing_section():
    # Test:
    # - config is missing a network setting section
    # - add default values

    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json', 
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'data.csv', 
                        }
              }
    
    expected = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json', 
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'data.csv',
                        'sna_output_directory':'',
                        'cache_dir':''
                        },
                'network_settings': {'similarity_measure': 'cosine',
                                   'normalization': True, 
                                   'save_network_sna': True,
                                   'calc_layer_comparison': False, 
                                   'network_export_format': [],
                                   'sna_results_export_format': [], 
                                   'network_name':'sim',
                                   'layers_attribute': 'type',
                                   'layers_type':'discrete',
                                   'layers': [], 
                                   'inter_layer_coupling':'none',
                                   'n_perm': 1000, 
                                   'aggregated_layer_data':True,
                                   'id_attribute':'id',
                                   'node_attribute':'findspot',
                                   'node_coordinates':'',
                                   'lat_attribute':'',
                                   'lon_attribute':'',
                                   'coin_description':[],
                                   'edgetypes': [],
                                   'edge_weight_threshold': 0.0,
                                   'min_objects_per_node':1,
                                   'filter':[],
                                   'filter_range_difference':[],
                                   'run_name':''
                }
              }
    
    result = check_config_schema(config)
    
    assert result == expected


def test_check_config_schema_section_no_dict():
    # Test:
    # - a config section is not a dict
    
    config = {'paths': "",
              'network_settings': {}
              }

    result = check_config_schema(config)

    assert result == None

def test_check_config_schema_missing_required_key():
    # Test:
    # - config is missing a required key

    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json', 
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'sna_output_directory': 'output', 
                        },
              'network_settings': {'similarity_measure': 'jaccard',
                                   'normalization': False, 
                                   'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'], 
                                   'n_perm': 1000, 
                                   'calc_layer_comparison': True, 
                                   'edgetypes': []
                        }
              }
    
    result = check_config_schema(config)
    
    assert result == None


def test_check_config_schema_set_default():
    # Test:
    # - set default values for not-required keys

    config = {'paths': {
                        'findspot_data': 'numisdata_bushel.csv'
                        },
              'network_settings': {}
              }
    
    expected_config = {'paths': {'dataset-obverse': '', 
                                'dataset-reverse': '', 
                                'images_obverse': '', 
                                'images_reverse': '', 
                                'findspot_data': 'numisdata_bushel.csv', 
                                'sna_output_directory': '', 
                                'cache_dir':''
                                },
                    'network_settings': {'similarity_measure': 'cosine',
                                   'normalization': True, 
                                   'save_network_sna': True,
                                   'calc_layer_comparison': False, 
                                   'network_export_format': [],
                                   'sna_results_export_format': [], 
                                   'network_name':'sim',
                                   'layers_attribute': 'type',
                                   'layers_type':'discrete',
                                   'layers': [], 
                                   'inter_layer_coupling':'none',
                                   'n_perm': 1000, 
                                   'aggregated_layer_data':True,
                                   'id_attribute':'id',
                                   'node_attribute':'findspot',
                                   'node_coordinates':'',
                                   'lat_attribute':'',
                                   'lon_attribute':'',
                                   'coin_description':[],
                                   'edgetypes': [],
                                   'edge_weight_threshold': 0.0,
                                   'min_objects_per_node':1,
                                   'filter':[],
                                   'filter_range_difference':[],
                                   'run_name':''
                                    }   
                    }

    result = check_config_schema(config)
    
    assert result == expected_config


def test_check_config_schema_no_list():
    # Test:
    # - an element is a string, but list is expected

    config = {'paths': {'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv'
                        },
              'network_settings': {'network_export_format': 'json'}
              }
    
    result = check_config_schema(config)
    
    assert result == None


def test_check_config_schema_list_elements():
    # Test:
    # - a list contains not only strings

    config = {'paths': {'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv'
                        },
              'network_settings': {'network_export_format': ['json', 1]}
              }
    
    result = check_config_schema(config)
    
    assert result == None


def test_check_config_schema_invalid_list_element():
    # Test:
    # - a list contains contains an invalid argument

    config = {'paths': {'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv'
                        },
              'network_settings': {'network_export_format': ['pdf']}
              }
    
    result = check_config_schema(config)
    
    assert result == None


def test_check_config_schema_invalid_type():
    # Test:
    # - an object has an invalid datatype

    config = {'paths': {'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv'
                        },
              'network_settings': {'n_perm': '1000'}
              }
    
    result = check_config_schema(config)
    
    assert result == None


def test_check_config_schema_invalid_element():
    # Test:
    # - an object has an invalid argument

    config = {'paths': {'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv',
                        },
              'network_settings': {'similarity_measure': 'test'}
              }
    
    result = check_config_schema(config)
    
    assert result == None


def test_check_config_attributes():
    # Test:
    # - correct input config
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'csv',
                                    'lat_attribute':'lat',
                                    'lon_attribute':'lon',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"type","attribute":["type"],"display_name":"Type","display_groups":["type"]}],
                                    'filter':[{"attribute":"findspot_remark_public","values":["Settlement"]}],
                                    'filter_range_difference':[{'attribute1':'datefrom','attribute2':'dateto','max_difference':100.0}],
                                    'coin_description':['hoard'],
                                    'network_name':'test'
                        }
              }

    result = check_config_attributes(config, ["type","findspot","findspot_remark_public",'hoard','lat','lon','datefrom','dateto'])
    
    assert result == config


def test_check_config_attributes_norm_attributes():
    # Test:
    # - normalization of attribute names and network_name
    # - layers defined as continuous ranges
    # - remove layer with discrete values or too many values or not enough values
    # - conversion of range defintions to floats
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'csv',
                                    'lat_attribute':' LAT',
                                    'lon_attribute':'LON ',
                                    'layers_attribute':' Date From',
                                    'layers_type':'continuous',
                                    'layers':[{'layer_name':'AB', 'layer_values':['A', 'B']}, {'layer_name':'-100to-50', 'layer_values':['-100','-50']}, {'layer_name':'-49to0', 'layer_values':[-49,0]}, 
                                              {'layer_name':'1to50', 'layer_values':[1.0,'50']},  {'layer_name':'50to100', 'layer_values':[51,75,100]}, {'layer_name':'101to150', 'layer_values':[101]}],
                                    'node_attribute':'Findspot',
                                    'edgetypes':[{"id":"type","attribute":["type_"],"display_name":"Type","display_groups":["type"]}],
                                    'filter':[{"attribute":"Findspot | Remark Public","values":["Settlement"]}],
                                    'filter_range_difference':[{'attribute1':'Date From','attribute2':'Date To','max_difference':'100'}],
                                    'coin_description':['Hoard'],
                                    'network_name': ' _test?'
                        }
              }

    expected_result = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                                 'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                                'images_obverse': 'obverse', 
                                'images_reverse': 'reverse', 
                                'findspot_data': 'numisdata_bushel.csv', 
                                'sna_output_directory': 'output', 
                                'cache_dir':'cache'
                                },
                        'network_settings': {'network_export_format': ['json'],
                                            'sna_results_export_format': ['json'],
                                            'similarity_measure':'cosine',
                                            'normalization':False,
                                            'node_coordinates':'csv',
                                            'lat_attribute':'lat',
                                            'lon_attribute':'lon',
                                            'layers_attribute':'date_from',
                                            'layers_type':'continuous',
                                            'layers':[{'layer_name':'-100to-50', 'layer_values':[-100.0,-50.0]}, {'layer_name':'-49to0', 'layer_values':[-49.0,0.0]}, {'layer_name':'1to50', 'layer_values':[1.0,50.0]}],
                                            'node_attribute':'findspot',
                                            'edgetypes':[{"id":"type","attribute":["type"],"display_name":"Type","display_groups":["type"]}],
                                            'filter':[{"attribute":"findspot_remark_public","values":["Settlement"]}],
                                            'filter_range_difference':[{'attribute1':'date_from','attribute2':'date_to','max_difference':100.0}],
                                            'coin_description':['hoard'],
                                            'network_name':'test'
                                }
                        }


    result = check_config_attributes(config, ["type","findspot", "findspot_remark_public", "hoard", "lat", "lon", "date_from", "date_to"])
    
    assert result == expected_result


def test_check_config_attributes_missing_layer():
    # Test:
    # - defined layer attribute not in data
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"a","attribute":["dataset-obverse"],"display_name":"Av","display_groups":["dataset-obverse","dataset-reverse"]}],
                                    'filter':[],
                                    'filter_range_difference':[],
                                    'coin_description':[]
                        }
              }

    result = check_config_attributes(config, ["findspot","dataset-obverse","dataset-reverse"])
     
    assert result == None


def test_check_config_attributes_empty_layer():
    # Test:
    # - defined layer has empty layer name: should be renamed
    # - defined layer has empty values list: should be removed
    # - defined layer has values list with "": allowed, should be unchanged
    # - duplicate layer names: one should be renamed
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'', 'layer_values':['A']}, {'layer_name':'B','layer_values':[]}, {'layer_name':'C', 'layer_values':['']}, {'layer_name':'C', 'layer_values':['C']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"a","attribute":["dataset-obverse"],"display_name":"Av","display_groups":["dataset-obverse","dataset-reverse"]}],
                                    'filter':[],
                                    'filter_range_difference':[],
                                    'coin_description':[],
                                    'network_name':''
                        }
              }

    expected = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'0', 'layer_values':['A']}, {'layer_name':'C', 'layer_values':['']}, {'layer_name':'C2', 'layer_values':['C']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"a","attribute":["dataset-obverse"],"display_name":"Av","display_groups":["dataset-obverse","dataset-reverse"]}],
                                    'filter':[],
                                    'filter_range_difference':[],
                                    'coin_description':[],
                                    'network_name':''
                        }
              }

    result = check_config_attributes(config, ["type","findspot","dataset-obverse","dataset-reverse"])

    assert result == expected


def test_check_config_attributes_missing_node():
    # Test:
    # - defined node attribute not in data
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"a","attribute":["dataset-obverse"],"display_name":"Av","display_groups":["dataset-obverse","dataset-reverse"]}],
                                    'filter':[],
                                    'filter_range_difference':[],
                                    'coin_description':[]
                        }
              }

    result = check_config_attributes(config, ["type","dataset-obverse","dataset-reverse"])
     
    assert result == None


def test_check_config_attributes_missing_edge():
    # Test:
    # - defined edge type attribute not in data
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json','geojson'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"a","attribute":["dataset-obverse"],"display_name":"Av","display_groups":["dataset-obverse","dataset-reverse"]}],
                                    'filter':[],
                                    'filter_range_difference':[],
                                    'coin_description':[],
                                    'network_name':''
                        }
              }

    result = check_config_attributes(config, ["type","findspot","dataset-reverse"])
     
    assert result == None



def test_check_config_attributes_changes():
    # Test:
    # - no output directory defined, so export formats will be removed
    # - set normalization True because of brainerd-robinson
    # - change display groups for edge type to 'type'
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': '', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'brainerd-robinson',
                                    'normalization':False,
                                    'node_coordinates':'',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"type","attribute":["type"],"display_name":"Type","display_groups":["dataset-obverse"]}],
                                    'filter':[],
                                    'filter_range_difference':[],
                                    'coin_description':[],
                                    'network_name':''
                        }
              }

    expected_result = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                                 'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                                'images_obverse': 'obverse', 
                                'images_reverse': 'reverse', 
                                'findspot_data': 'numisdata_bushel.csv', 
                                'sna_output_directory': '', 
                                'cache_dir':'cache'
                                },
                        'network_settings': {'network_export_format': [],
                                            'sna_results_export_format': [],
                                            'similarity_measure':'brainerd-robinson',
                                            'normalization':True,
                                            'node_coordinates':'',
                                            'layers_attribute':'type',
                                            'layers_type':'discrete',
                                            'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                            'node_attribute':'findspot',
                                            'edgetypes':[{"id":"type","attribute":["type"],"display_name":"Type","display_groups":["type"]}],
                                            'filter':[],
                                            'filter_range_difference':[],
                                            'coin_description':[],
                                            'network_name':''
                                }
                        }


    result = check_config_attributes(config, ["type","findspot"])
    
    assert result == expected_result


def test_check_config_attributes_no_coord():
    # Test:
    # - remove geojson from export formats because nodes have no coordinates
    
    config = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                        'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                        'images_obverse': 'obverse', 
                        'images_reverse': 'reverse', 
                        'findspot_data': 'numisdata_bushel.csv', 
                        'sna_output_directory': 'output', 
                        'cache_dir':'cache'
                        },
              'network_settings': {'network_export_format': ['json','geojson'],
                                   'sna_results_export_format': ['json'],
                                   'similarity_measure':'cosine',
                                    'normalization':False,
                                    'node_coordinates':'',
                                    'layers_attribute':'type',
                                    'layers_type':'discrete',
                                    'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                    'node_attribute':'findspot',
                                    'edgetypes':[{"id":"type","attribute":["type"],"display_name":"Type","display_groups":["type"]}],
                                    'filter':[],
                                    'filter_range_difference':[],
                                    'coin_description':[],
                                    'network_name':''
                        }
              }

    expected_result = {'paths': {'dataset-obverse': 'die_studie_obverse_12_aglp.json',
                                 'dataset-reverse': 'die_studie_reverse_14_projhdbscan.json', 
                                'images_obverse': 'obverse', 
                                'images_reverse': 'reverse', 
                                'findspot_data': 'numisdata_bushel.csv', 
                                'sna_output_directory': 'output', 
                                'cache_dir':'cache'
                                },
                        'network_settings': {'network_export_format': ['json'],
                                            'sna_results_export_format': ['json'],
                                            'similarity_measure':'cosine',
                                            'normalization':False,
                                            'node_coordinates':'',
                                            'layers_attribute':'type',
                                            'layers_type':'discrete',
                                            'layers':[{'layer_name':'A', 'layer_values':['A']}],
                                            'node_attribute':'findspot',
                                            'edgetypes':[{"id":"type","attribute":["type"],"display_name":"Type","display_groups":["type"]}],
                                            'filter':[],
                                            'filter_range_difference':[],
                                            'coin_description':[],
                                            'network_name':''
                                }
                        }


    result = check_config_attributes(config, ["type","findspot"])
    
    assert result == expected_result


if __name__ == "__main__":
    test_norm_attribute()