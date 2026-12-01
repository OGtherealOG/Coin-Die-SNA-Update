""" Read input data from defined file paths.

This module reads data from CSV and JSON files.
Coin types are determined based on the image folder structure.
All input data is combined into a Pandas DataFrame.


References:
    The function `get_coin_types` was adapted from an existing implementation. See the function docstring for source, license and modifications.
"""


__author__ = "Anna-Lena Buccoli"

import json
import glob
import os
import pandas as pd
import chardet


def get_coin_types(config, side):
    """ Get coin types based on the folder structure of coin images.

        Args:
            config (dict): Paths to coin images
            side (str): Coin side ("r" - reverse, "a" - averse)
    
        Returns:
            Dict: Mapping from coin_id to list of types { coind_id: [type] }

        Adapted from: https://github.com/Mcsim13/Coin-Die-SNA (CC BY-NC-SA 4.0)
        Modifications: Remove mapping cluster to types, Remove extension from image id, Allow multiple types per coin
    """

    folder = config["images_reverse"] if side == "r" else config["images_obverse"]

    img_paths = glob.glob(folder + "/**/*")

    coin_times = {}
    for path in img_paths:
        img_file = os.path.basename(path)
        time = os.path.basename(os.path.dirname(path))
        img_without_ext = os.path.splitext(img_file)[0]
        img_id = img_without_ext.split("_")[0]
        if img_id in coin_times:
            coin_times[img_id].append(time)
        else:
            coin_times[img_id] = [time]

    return coin_times


def read_json_data(path_data):
    """ Read data from JSON file.

        Args:
            path_data (str): Path to JSON file 

        Returns:
            Dict: Data from JSON file
    """

    try:
        with open(path_data, "r") as f:
            data = json.load(f)
    except Exception as e:
        print(e)
        return {}

    return data


def read_csv_data(path_data, idx):
    """ Read data from a CSV file.

        Args:
            path_data (str): Path to CSV file
            idx (str): Name of the column which will be set as index
    
        Returns:
            DataFrame: All data from CSV file 
    """

    try:
        with open(path_data, "rb") as f:
            result = chardet.detect(f.read())
    except Exception as e:
        print(e)
        return pd.DataFrame()

    data = pd.DataFrame()
    best_data = pd.DataFrame()
    best_cols = 0
    allowed_delimiters = [",", ";", "\t", "|"]
    for i in allowed_delimiters:
        try:
            candidate = pd.read_csv(path_data, header=0, encoding=result["encoding"], delimiter=i)
        except Exception as e:
            print(e)
            continue
        if candidate.shape[1] > best_cols:
            best_data = candidate
            best_cols = candidate.shape[1]

    data = best_data
    
    if data.empty:
        return pd.DataFrame()

    # Normalize column names
    data.columns = (data.columns.str.lower().str.replace(r"\s+", "_", regex=True).str.replace(r"[^a-z0-9_-]", "_", regex=True).str.replace(r"_+","_",regex=True).str.strip("_"))

    if idx in data.columns:
        data = data.set_index(idx, drop=False)
    data.index = data.index.astype(str)

    return data


def check_column_names(data, reserved_column_names):
    """ Check whether the column names already exists and rename them, if necessary.

        Args:
            data (DataFrame): Coin data from csv file
            reserved_column_names (list[str]): Names of columns which will be added

        Returns:
            DataFrame: Coin data
    """

    valid_column_names = {}

    for col in data.columns:
        if col not in reserved_column_names:
            valid_column_names[col] = col
        else:
            i = 1
            new_column_name = f"{col}_{i}"
            while new_column_name in data.columns or new_column_name in valid_column_names.values():
                i += 1
                new_column_name = f"{col}_{i}"
            valid_column_names[col] = new_column_name
    data = data.rename(columns=valid_column_names)

    return data


def get_data(config):
    """ Collect all data from defined files into a DataFrame.
        With coinIDs as index, all columns from csv file, "type" from image folders, 
        "dataset-obverse" from die studies dataset-obverse, "dataset-reverse" from die studies dataset-reverse.

        Args:
            config (dict): All paths to the files

        Returns:
            DataFrame: Coin data
    """

    # Read data from csv file
    path_findspot_data = config["paths"]["findspot_data"]
    data = read_csv_data(path_findspot_data, config["network_settings"]["id_attribute"])
    if len(data) < 1:
        return pd.DataFrame()

    reserved_column_names = ["layers", "coin_description"]
    if "dataset-obverse" in config["paths"] and config["paths"]["dataset-obverse"] != "":
        reserved_column_names.append("dataset-obverse")
    if "dataset-reverse" in config["paths"] and config["paths"]["dataset-reverse"] != "":
        reserved_column_names.append("dataset-reverse")
    if ("images_obverse" in config["paths"] and config["paths"]["images_obverse"] != "") or ("images_reverse" in config["paths"] and config["paths"]["images_reverse"] != ""):
        reserved_column_names.append("type")
        reserved_column_names.append("type_str")
    
    data = check_column_names(data, reserved_column_names)

    # Add data from die studies for coin obverse, if defined
    if "dataset-obverse" in config["paths"] and config["paths"]["dataset-obverse"] != "":
        path_cluster_obverse = config["paths"]["dataset-obverse"]
        cluster_a = read_json_data(path_cluster_obverse)
        data["dataset-obverse"] = cluster_a
        data["dataset-obverse"] = data["dataset-obverse"].str.cat(["_a"] * len(data), na_rep=None)

    # Add data from die studies for coin reverse, if defined
    if "dataset-reverse" in config["paths"] and config["paths"]["dataset-reverse"] != "":
        path_cluster_reverse = config["paths"]["dataset-reverse"]
        cluster_r = read_json_data(path_cluster_reverse)
        data["dataset-reverse"] = cluster_r
        data["dataset-reverse"] = data["dataset-reverse"].str.cat(["_r"] * len(data), na_rep=None)

    # Add type-data from image folder structure (obverse and reverse combined)
    coin_times_a = {}
    coin_times_r = {}
    if "images_obverse" in config["paths"] and config["paths"]["images_obverse"] != "":
        coin_times_a = get_coin_types(config["paths"], "a")
    if "images_reverse" in config["paths"] and config["paths"]["images_reverse"] != "":
        coin_times_r = get_coin_types(config["paths"], "r")
    combined_coin_times = {k:sorted(set(coin_times_a.get(k, []) + coin_times_r.get(k, []))) 
                           for k in set(coin_times_a) | set(coin_times_r)}
    if any(len(v) > 0 for v in combined_coin_times.values()):
        data["type"] = combined_coin_times
    
    return data