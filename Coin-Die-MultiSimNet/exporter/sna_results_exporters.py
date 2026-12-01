""" Export functions for SNA results.

This module provides functions to export SNA metrics and community detection results in several formats.

"""

__author__ = "Anna-Lena Buccoli"

import json
import csv
import copy

def export_sna_json(result, directory, multilayer=False):
    """ Export SNA results as JSON file.

        Args:
            result (dict | list[dict]): Data which will be saved
            directory (str): Path where to save the data
            multilayer (boolean): Whether the data is from a multilayer network
    """

    results = copy.deepcopy(result)
    
    if len(results) == 0:
        results.append({})
    
    if isinstance(results, dict): 
        results = [results]

    for row in results: 
        for k, v in row.items(): 
            # For mutlilayer networks, nodeIDs are transformed to "nodeID_layer"
            if multilayer and isinstance(v, tuple) and k in ["From", "To", "node", "nodes", "edges"]:
                row[k] = f"{v[0]}_{v[1]}" 
            elif multilayer and isinstance(v, list) and k in ["From", "To", "node", "nodes", "edges"]:
                r = []
                for i in v:
                    if isinstance(i, list):
                        obj = []
                        for j in i:
                            obj.append(f"{j[0]}_{j[1]}") 
                        r.append(obj)
                    else:
                        r.append(f"{i[0]}_{i[1]}") 
                row[k] = r
            else: 
                row[k] = v

    if "config" in directory:
        results = results[0]

    export_data = json.dumps(results, indent=2)
    with open(directory, "w") as f:
        f.write(export_data)


def export_sna_csv(result, directory, multilayer=False):
    """ Export SNA results as CSV file.

        Args:
            result (dict | list[dict]): Data which will be saved
            directory (str): Path where to save the data
            multilayer (boolean): Whether the data is from a multilayer network
    """

    results = copy.deepcopy(result)

    if len(results) == 0:
        results.append({})
    
    if isinstance(results, dict): 
        results = [results]

    with open(directory, "w", newline="") as f:
        if "config" in results[0]:
            f.write(json.dumps(results[0]["config"],ensure_ascii=False))
            f.write("\n\n")
            fieldnames = list(results[1].keys())

        else:
            fieldnames = list(results[0].keys())

        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for row in results:
            if "config" in row:
                continue 
            new_row = {} 
            for k, v in row.items(): 
                # For mutlilayer networks, nodeIDs are transformed to "nodeID_layer"
                if multilayer and isinstance(v, tuple) and k in ["From", "To", "node", "nodes", "edges"]:
                    new_row[k] = f"{v[0]}_{v[1]}" 
                elif multilayer and isinstance(v, list) and k in ["From", "To", "node", "nodes", "edges"]:
                    r = []
                    for i in v:
                        if isinstance(i, list):
                            obj = []
                            for j in i:
                                obj.append(f"{j[0]}_{j[1]}") 
                            r.append(obj)
                        else:
                            r.append(f"{i[0]}_{i[1]}") 
                    new_row[k] = json.dumps(r, ensure_ascii=False) 
                elif isinstance(v, (list, dict, tuple)): 
                    new_row[k] = json.dumps(v, ensure_ascii=False) 
                else: 
                    new_row[k] = v 
            writer.writerow(new_row)
