""" Read local config and check configuration.

This module provides a function to read a local config file.
The configuration object is validated against defined schemas.
Logical interdependencies are checked and attribute names are normalized.

"""

__author__ = "Anna-Lena Buccoli"

import json
import os
import re

from exporter.export_manager import VALID_NETWORK_EXPORT_FORMATS, VALID_SNA_EXPORT_FORMATS
from data_to_network import VALID_METRICS


# Schema and subschema of the expected configuration to check the input,
# with datatypes, required-, allowed- and default-values
PATH_SCHEMA = {
        "findspot_data": {"type":str, "required":True},
        "dataset-obverse": {"type":str, "required":False, "default":""},
        "dataset-reverse": {"type":str, "required":False, "default":""},
        "images_obverse": {"type":str, "required":False, "default":""},
        "images_reverse": {"type":str, "required":False, "default":""},
        "sna_output_directory": {"type":str, "required":False, "default":""},
        "cache_dir": {"type":str, "required":False, "default":""}
    }
EDGETYPE_SCHEMA = {"id":{"type":str}, "attribute":{"type":list, "items":str}, "display_name":{"type":str}, "display_groups":{"type":list, "items":str}}
FILTER_SCHEMA = {"attribute":{"type":str}, "values":{"type":list, "items":str}}
FILTER_RANGE_SCHEMA = {"attribute1":{"type":str}, "attribute2":{"type":str}, "max_difference":{"type":(str,int,float)}}
LAYERS_SCHEMA = {"layer_name":{"type":str}, "layer_values":{"type":list, "items":(str,int,float)}}
NETWORK_SETTINGS_SCHEMA = {
        "similarity_measure": {"type":str, "required":False, "allowed":VALID_METRICS, "default":"cosine"},
        "normalization": {"type":bool, "required":False, "default":True},
        "save_network_sna": {"type":bool, "required":False, "default":True},
        "calc_layer_comparison": {"type":bool, "required":False, "default":False},
        "network_export_format": {"type":list, "items":str, "required":False, "allowed":VALID_NETWORK_EXPORT_FORMATS, "default":[]},
        "sna_results_export_format": {"type":list, "items":str, "required":False, "allowed":VALID_SNA_EXPORT_FORMATS, "default":[]},
        "layers_attribute": {"type":str, "required":False, "default":"type"},
        "layers_attribute_end": {"type":str, "required":False, "default":""},
        "layers_type":{"type":str, "required":False, "allowed":["discrete", "continuous"], "default":"discrete"},
        "layers": {"type":list, "items":dict, "subschema":LAYERS_SCHEMA, "required":False, "default":[]},
        "inter_layer_coupling": {"type":str, "required":False, "allowed":["ordinal","categorical","none"], "default":"none"},
        "n_perm": {"type":int, "required":False, "default":1000},
        "aggregated_layer_data":{"type":bool, "required":False, "default":True},
        "id_attribute": {"type":str, "required":False, "default":"id"},
        "node_attribute": {"type":str, "required":False, "default":"findspot"},
        "node_coordinates": {"type":str, "required":False, "allowed":["csv","osm",""], "default":""},
        "lat_attribute":{"type":str, "required":False,"default":""},
        "lon_attribute":{"type":str, "required":False,"default":""},
        "coin_description": {"type":list, "items":str, "required":False, "default":[]},
        "edgetypes": {"type":list, "items":dict, "subschema":EDGETYPE_SCHEMA, "required":False, "default":[]},
        "edge_weight_threshold": {"type":float, "required":False, "default":0.0},
        "min_objects_per_node": {"type":int, "required":False, "default":1},
        "filter": {"type":list, "items":dict, "subschema":FILTER_SCHEMA, "required":False, "default":[]},
        "filter_range_difference": {"type":list, "items":dict, "subschema":FILTER_RANGE_SCHEMA, "required":False, "default":[]},
        "network_name": {"type":str, "required":False, "default":"sim"},
        "run_id": {"type":str, "required":False},
        "run_name": {"type":str, "required":False, "default":""}
    }


def load_local_config():
    """ Read the "local_config.json" file 

        Returns:
            dict: Configuration object
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "local_config.json")
    try:
        with open(path, "r") as f:
            config = json.load(f)
    except FileNotFoundError as e:
        print(e)
        return None

    return config


def norm_attribute(attr):
    """ Normalize a given attribtue name.

        Args:
            attr (str): Original attribute name

        Retruns:
            str: Normalized attribute name
    """

    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9_-]", "_", re.sub(r"\s+", "_", attr.lower()))).strip("_")


def check_config(config):
    """ Check the given configuration for schema and normalize the defined id attribute name.
    
        Args:
            config (dict): Configuration object

        Returns:
            dict | None: Validated configuration or None if it was not valid
    """

    config = check_config_schema(config)
    if config is not None:
        # Normalize id attribute
        config["network_settings"]["id_attribute"] = norm_attribute(config["network_settings"]["id_attribute"])
    
    return config


def check_config_schema(config):
    """ Check the given configuration for the defined schema.
     
        Args:
            config (dict): Configuration object

        Returns:
            dict: Validated configuration or None if it was not valid
    """
    

    if not isinstance(config, dict):
        print("Config must be a dict")
        return None
    
    validated_config = {"paths":{}, "network_settings":{}}

    # Check path configurations
    if not "paths" in config.keys():
        print("Config must contain paths")
        return None

    path_config = config.get("paths")

    if not isinstance(path_config, dict):
        print("Config section paths must be a dict")
        return None

    for key, rule in PATH_SCHEMA.items():
        if key not in path_config:
            if rule.get("required"):
                print(f"Config is missing {key}")
                return None
            if "default" in rule:
                validated_config["paths"][key] = rule["default"]
            continue
        
        if not isinstance(path_config.get(key), rule.get("type")):
            print(f"{key} must be of type {rule.get('type')}")
            return None
        validated_config["paths"][key] = path_config[key]
        

    # Check network settings configuration
    if not "network_settings" in config.keys():
        config["network_settings"] = {} # No parameters of network settings are required

    network_config = config.get("network_settings")
    
    if not isinstance(network_config, dict):
        print("Config section network settings must be a dict")
        return None

    for key, rule in NETWORK_SETTINGS_SCHEMA.items():
        if key not in network_config:
            if rule.get("required"):
                print(f"Config is missing {key}")
                return None
            if "default" in rule:
                validated_config["network_settings"][key] = rule["default"]
            continue

        if not isinstance(network_config.get(key), rule.get("type")):
            print(f"{key} must be of type {rule.get('type')}")
            return None
                
        if rule.get("type") == list and "subschema" not in rule:
            if len(network_config.get(key)) == 0 or network_config.get(key) == rule.get("default"):
                validated_config["network_settings"][key] = rule.get("default")
                continue
            allowed_items = []
            if "allowed" in rule:
                allowed_items = rule.get("allowed")
            for i in network_config.get(key):
                if not isinstance(i, rule.get("items")):
                    print(f"{key} must contain items of type {rule.get('items')}")
                    return None
                if len(allowed_items) > 0 and i not in allowed_items:
                    print(f"{key} contains an invalid value: {i}")
                    return None
            
            validated_config["network_settings"][key] = network_config[key]
                
        elif rule.get("type") == list and "subschema" in rule:
            if len(network_config.get(key)) == 0 or network_config.get(key) == rule.get("default"):
                validated_config["network_settings"][key] = rule.get("default")
                continue
            validated_subconfig = []
            for i in network_config.get(key):
                if len(i) == 0:
                    continue
                if not isinstance(i, rule.get("items")):
                    print(f"{key} must contain items of type {rule.get('items')}")
                    return None
            
                for k, r in rule.get("subschema").items():
                    if k not in i.keys():
                        print(f"Conifg section {key} is missing {k}")
                        return None
                    if not isinstance(i.get(k), r.get("type")):
                        print(f"{key} - {k} must be of type {r.get('type')}")
                        return None
                    if r.get("type") == list:
                        if len(i.get(k)) == 0:
                            print(f"{key} - {k} must contain an item")
                            return None
                        for j in i.get(k):
                            if not isinstance(j, r.get("items")):
                                print(f"{key} - {k} must contain items of type {r.get('items')}")
                                return None
                validated_subconfig.append(i)
            validated_config["network_settings"][key] = validated_subconfig
        
        elif rule.get("type") != list:
            if "allowed" in rule:
                if network_config.get(key) not in rule.get("allowed"):
                    print(f"{key} has an invalid value: {network_config.get(key)}")
                    return None

            validated_config["network_settings"][key] = network_config[key]


    return validated_config
    

def check_config_attributes(config, data_columns):
    """ Check logical interdependencies.
        Remove export formats, if no output directory is defined.
        Remove geojson export format, if data has no coordinates.
        Set normalization true for brainerd-robinson similarity meausre.
        Check whether configured layer, node, edgetype and filter attributes are present in the data and normalize the attribute names.

        Args:
            config (dict): Configuration object
            data_columns (list[str]): list of the exisitng attributes (columns) of the data

        Returns:
            dict | None: Normalized configuration or None if it was not valid
    """

    # If no output directory is defined, the export formats will be removed
    if ("sna_output_directory" not in config["paths"] or config["paths"]["sna_output_directory"] == ""):
        if (len(config["network_settings"]["network_export_format"]) > 0) or (len(config["network_settings"]["sna_results_export_format"]) > 0):
            print("No output directory")
            config["network_settings"]["network_export_format"] = []
            config["network_settings"]["sna_results_export_format"] = []

    if config["network_settings"]["node_coordinates"] == "csv":
        # Normalize and check lat attribute
        config["network_settings"]["lat_attribute"] = norm_attribute(config["network_settings"]["lat_attribute"])
        if config["network_settings"]["lat_attribute"] not in data_columns:
            print("Data for defined lat attribute does not exist. Result will be saved without coordinates.")
            config["network_settings"]["node_coordinates"] = ""

        # Normalize and check lon attribute
        config["network_settings"]["lon_attribute"] = norm_attribute(config["network_settings"]["lon_attribute"])
        if config["network_settings"]["lon_attribute"] not in data_columns:
            print("Data for defined lon attribute does not exist. Result will be saved without coordinates.")
            config["network_settings"]["node_coordinates"] = ""
    
    # Remove geosjon export format for data without coordinates
    if config["network_settings"]["node_coordinates"] == "":
        if "geojson" in config["network_settings"]["network_export_format"]:
            print("Network export as geojson file not possible for networks without coordinates")
            config["network_settings"]["network_export_format"].remove("geojson")

    # Set normalization true for brainerd-robinson similarity measure
    if config["network_settings"]["similarity_measure"] == "brainerd-robinson":
        config["network_settings"]["normalization"] = True


    # Check layers definitions, name and values are not allowed to be empty
    checked_layers = []
    for l in config["network_settings"]["layers"]:
        if len(l["layer_values"]) > 0:
            # Normalize layer name for file name
            layer_name_norm =  re.sub(r"_+","_",re.sub(r"[^A-Za-z0-9-]", "_", re.sub(r"\s+", "_", l["layer_name"]))).strip("_").replace("_","-")
            if layer_name_norm != "" and layer_name_norm not in [i["layer_name"] for i in checked_layers]:
                if config["network_settings"]["layers_type"] == "discrete":
                    checked_layers.append({"layer_name":layer_name_norm, "layer_values":l["layer_values"]})
                elif config["network_settings"]["layers_type"] == "continuous":
                    if len(l["layer_values"]) == 2:
                        try:
                            val1 = float(l["layer_values"][0])
                            val2 = float(l["layer_values"][1])
                        except:
                            print(f"Layer '{l["layer_name"]}' contains invalid values")
                            continue
                        if val1 <= val2:
                            checked_layers.append({"layer_name":layer_name_norm, "layer_values":[val1, val2]})
                        else:
                            print(f"Layer '{l["layer_name"]}' contains invalid values")
                    else:
                        print(f"Layer '{l["layer_name"]}' does not contain two values.")
            else:
                new_layer_name = layer_name_norm + str(len(checked_layers))
                print(f"Layer '{l["layer_name"]}' was renamed to {new_layer_name}")
                if config["network_settings"]["layers_type"] == "discrete":
                    checked_layers.append({"layer_name":new_layer_name, "layer_values":l["layer_values"]})
                elif config["network_settings"]["layers_type"] == "continuous":
                    if len(l["layer_values"]) == 2:
                        try:
                            val1 = float(l["layer_values"][0])
                            val2 = float(l["layer_values"][1])
                        except:
                            print(f"Layer '{l["layer_name"]}' contains invalid values")
                            continue
                        if val1 <= val2:
                            checked_layers.append({"layer_name":new_layer_name, "layer_values":[val1, val2]})
                        else:
                            print(f"Layer '{l["layer_name"]}' contains invalid values")
                    else:
                        print(f"Layer '{l["layer_name"]}' does not contain two values.")
        else:
            print(f"Layer {l["layer_name"]} contains no values")
    config["network_settings"]["layers"] = checked_layers

    # Normalize and check layers attribute
    if len(config["network_settings"]["layers"]) > 0:
        config["network_settings"]["layers_attribute"] = norm_attribute(config["network_settings"]["layers_attribute"])
    if config["network_settings"]["layers_attribute"] not in data_columns:
        print("Data for defined layers does not exist")
        return None

    # Optional end attribute for interval-based continuous layers
    end_attr = config["network_settings"].get("layers_attribute_end", "")
    if end_attr and config["network_settings"]["layers_type"] == "continuous":
        end_attr = norm_attribute(end_attr)
        if end_attr not in data_columns:
            print("Data for defined layers end attribute does not exist. Using start attribute only.")
            end_attr = ""
    else:
        end_attr = ""
    config["network_settings"]["layers_attribute_end"] = end_attr

    # Normalize and check node attribute
    config["network_settings"]["node_attribute"] = norm_attribute(config["network_settings"]["node_attribute"])
    if config["network_settings"]["node_attribute"] not in data_columns:
        print("Data for defined node attribute does not exist")
        return None
    
    # Normalize network name for file name
    config["network_settings"]["network_name"] = re.sub(r"_+","_",re.sub(r"[^a-z0-9-]", "_", re.sub(r"\s+", "_", config["network_settings"]["network_name"].lower()))).strip("_").replace("_","-")

    # Normalize and check edgetype attributes
    checked_edgetypes = []
    edge_ids = []
    for e in config["network_settings"]["edgetypes"]:
        if len(e) > 0:
            attribute_norm = [norm_attribute(col) for col in e["attribute"]] 
            missing = [col for col in attribute_norm if col not in data_columns]
            if missing:
                print(f"Data for defined edgetype {e['display_name']} does not exist (missing: {', '.join(missing)})")
            else:
                # Check attributes for display groups and switch if necessary
                display_groups_norm = [norm_attribute(col) for col in e["display_groups"]]
                if display_groups_norm == ["not-grouped"]:
                    # Normalize id for folder names
                    id_norm = re.sub(r"_+","_",re.sub(r"[^a-z0-9-]", "_", re.sub(r"\s+", "_", e["id"].lower()))).strip("_").replace("_","-")
                    if id_norm in edge_ids:
                        new_id_norm = f"{id_norm}{len(edge_ids)}"
                        print(f"ID of edge type changed from {id_norm} to {new_id_norm}")
                        id_norm = new_id_norm
                    edge_ids.append(id_norm)
                    checked_edgetypes.append({"id":id_norm,"display_name":e["display_name"], "attribute":attribute_norm, "display_groups":display_groups_norm})
                    continue
                missing = [col for col in display_groups_norm if col not in data_columns]
                if missing:
                    if "type" in data_columns:
                        print(f"Display groups for defined edgetype {e['display_name']} changed to 'type'")
                        # Normalize id for folder names
                        id_norm = re.sub(r"_+","_",re.sub(r"[^a-z0-9-]", "_", re.sub(r"\s+", "_", e["id"].lower()))).strip("_").replace("_","-")
                        if id_norm in edge_ids:
                            new_id_norm = f"{id_norm}{len(edge_ids)}"
                            print(f"ID of edge type changed from {id_norm} to {new_id_norm}")
                            id_norm = new_id_norm
                        edge_ids.append(id_norm)
                        checked_edgetypes.append({"id":id_norm,"display_name":e["display_name"], "attribute":attribute_norm, "display_groups":["type"]})
                    elif "dataset-obverse" in data_columns and "dataset-reverse" in data_columns:
                        print(f"Display groups for defined edgetype {e['display_name']} changed to 'dataset-obverse, dataset-reverse'")
                        # Normalize id for folder names
                        id_norm = re.sub(r"_+","_",re.sub(r"[^a-z0-9-]", "_", re.sub(r"\s+", "_", e["id"].lower()))).strip("_").replace("_","-")
                        if id_norm in edge_ids:
                            new_id_norm = f"{id_norm}{len(edge_ids)}"
                            print(f"ID of edge type changed from {id_norm} to {new_id_norm}")
                            id_norm = new_id_norm
                        edge_ids.append(id_norm)
                        checked_edgetypes.append({"id":id_norm,"display_name":e["display_name"], "attribute":attribute_norm, "display_groups":["dataset-obverse","dataset-reverse"]})
                    else:
                        print(f"Display groups for defined edgetype {e['display_name']} does not exist (missing: {', '.join(missing)}). Show coins ungrouped")
                         # Normalize id for folder names
                        id_norm = re.sub(r"_+","_",re.sub(r"[^a-z0-9-]", "_", re.sub(r"\s+", "_", e["id"].lower()))).strip("_").replace("_","-")
                        if id_norm in edge_ids:
                            new_id_norm = f"{id_norm}{len(edge_ids)}"
                            print(f"ID of edge type changed from {id_norm} to {new_id_norm}")
                            id_norm = new_id_norm
                        edge_ids.append(id_norm)
                        checked_edgetypes.append({"id":id_norm,"display_name":e["display_name"], "attribute":attribute_norm, "display_groups":["not-grouped"]})
                else:
                    # Normalize id for folder names
                    id_norm = re.sub(r"_+","_",re.sub(r"[^a-z0-9-]", "_", re.sub(r"\s+", "_", e["id"].lower()))).strip("_").replace("_","-")
                    if id_norm in edge_ids:
                        new_id_norm = f"{id_norm}{len(edge_ids)}"
                        print(f"ID of edge type changed from {id_norm} to {new_id_norm}")
                        id_norm = new_id_norm
                    edge_ids.append(id_norm)
                    checked_edgetypes.append({"id":id_norm,"display_name":e["display_name"], "attribute":attribute_norm, "display_groups":display_groups_norm})

    if len(checked_edgetypes) == 0:
        print("No valid edgetype definition")
        return None
    
    config["network_settings"]["edgetypes"] = checked_edgetypes

    # Normalize and check filter attributes
    checked_filter = []
    for f in config["network_settings"]["filter"]:
        if len(f) > 0:
            attribute_norm = norm_attribute(f["attribute"])
            filer_norm = {"attribute":attribute_norm, "values":f["values"]}
            if attribute_norm not in data_columns:
                print(f"Data for defined filter {f["attribute"]} does not exist")
            elif filer_norm not in checked_filter:
                checked_filter.append(filer_norm)

    config["network_settings"]["filter"] = checked_filter

    checked_range_filter = []
    for f in config["network_settings"]["filter_range_difference"]:
        if len(f) > 0:
            attribute1_norm = norm_attribute(f["attribute1"])
            attribute2_norm = norm_attribute(f["attribute2"])
            if attribute1_norm not in data_columns or attribute2_norm not in data_columns:
                print(f"Data for defined range filter {f["attribute1"], f["attribute2"]} does not exist")
                continue
            try:
                difference = float(f["max_difference"])
            except Exception:
                print(f"Value for defined range filter invalid: {f["max_difference"]}")
                continue
            
            filer_norm = {"attribute1":attribute1_norm, "attribute2":attribute2_norm, "max_difference":difference}
            if filer_norm not in checked_filter:
                checked_range_filter.append(filer_norm)
    
    config["network_settings"]["filter_range_difference"] = checked_range_filter

    # Normalize and check coin description attributes
    checked_description = []
    for a in config["network_settings"]["coin_description"]:
        if len(a) > 0:
            attribute_norm = norm_attribute(a)
            if attribute_norm not in data_columns:
                print(f"Data for defined coin description attribute {a} does not exist")
            elif attribute_norm not in checked_description:
                checked_description.append(attribute_norm)
    config["network_settings"]["coin_description"] = checked_description

    return config