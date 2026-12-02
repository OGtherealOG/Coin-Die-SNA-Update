import pytest
import os
import sys
import json
import pandas as pd
import numpy as np


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from read_data import get_coin_types, read_json_data, read_csv_data, check_column_names, get_data


def test_get_coin_types_r(tmp_path):
    # Test:
    # - correct folder structure with two types as subfolders
    # - two coins, one of them is in both subfolder
    # - 'images_reverse' from config

    # Create folder and subfolder structure
    reverse_dir = os.path.join(tmp_path, "reverse")
    obverse_dir = os.path.join(tmp_path, "obverse")

    subfolder1_r = os.path.join(reverse_dir, "A")
    subfolder2_r = os.path.join(reverse_dir, "B")
    
    os.makedirs(subfolder1_r, exist_ok=True)
    os.makedirs(subfolder2_r, exist_ok=True)

    # Create empty test images
    open(os.path.join(subfolder1_r, "123_r.jpg"), "w").close()
    open(os.path.join(subfolder1_r, "234_r.jpg"), "w").close()
    open(os.path.join(subfolder2_r, "123_r.jpg"), "w").close()

    config = {"images_reverse": os.path.abspath(reverse_dir), "images_obverse": os.path.abspath(obverse_dir)}

    expected = {"123":["A", "B"], "234":["A"]}

    result = get_coin_types(config, "r")
    
    assert result == expected


def test_get_coin_types_a(tmp_path):
    # Test:
    # - correct folder structure with two types as subfolders
    # - two coins, one of them is in both subfolder
    # - 'images_obverse' from config

    # Create folder and subfolder structure
    reverse_dir = os.path.join(tmp_path, "reverse")
    obverse_dir = os.path.join(tmp_path, "obverse")

    subfolder1_o = os.path.join(obverse_dir, "A")
    subfolder2_o = os.path.join(obverse_dir, "B")
    
    os.makedirs(subfolder1_o, exist_ok=True)
    os.makedirs(subfolder2_o, exist_ok=True)

    # Create empty test images
    open(os.path.join(subfolder1_o, "123_r.jpg"), "w").close()
    open(os.path.join(subfolder1_o, "234_r.jpg"), "w").close()
    open(os.path.join(subfolder2_o, "123_r.jpg"), "w").close()

    config = {"images_reverse": os.path.abspath(reverse_dir), "images_obverse": os.path.abspath(obverse_dir)}

    expected = {"123":["A", "B"], "234":["A"]}

    result = get_coin_types(config, "a")
    
    assert result == expected


def test_get_coin_types_dir_ne():
    # Test:
    # - directory not exists

    config = {"images_reverse": os.path.abspath("tmp_test/test")}

    result = get_coin_types(config, "r")
    
    assert result == {}


def test_get_coin_types_subdir_ne(tmp_path):
    # Test:
    # - no subdir not exists

    reverse_dir = os.path.join(tmp_path,"reverse_test")
    os.makedirs(reverse_dir, exist_ok=True)

    config = {"images_reverse": os.path.abspath(reverse_dir)}

    result = get_coin_types(config, "r")
    
    assert result == {}


def test_read_json_data(tmp_path):
    # Test:
    # - correct file

    test_file = os.path.join(tmp_path,"test_data.json")

    test_data = {
        "123":"987",
        "234":"876",
        "345":"765"
    }

    with open(test_file, "w", encoding="utf-8") as f:
        json.dump(test_data, f, indent=4)

    result = read_json_data(os.path.abspath(test_file))

    assert result == test_data


def test_read_json_data_file_ne():
    # Test:
    # - file not exits

    result = read_json_data(os.path.abspath("tmp_test/test_data2.json"))

    assert result == {}


def test_read_json_data_empty(tmp_path):
    # Test:
    # - empty file

    test_file = os.path.join(tmp_path,"test_data.json")

    test_data = {}

    with open(test_file, "w", encoding="utf-8") as f:
        json.dump(test_data, f, indent=4)

    result = read_json_data(os.path.abspath(test_file))

    assert result == test_data
    

def test_read_csv_data(tmp_path):
    # Test:
    # - correct file

    test_file = os.path.join(tmp_path,"test_data.csv")

    test_data = (
        "id;findspot;findspot_remark\n"
        "123;FS1;Hoard\n"
        "234;FS1;Single\n"
        "345;FS2;Hoard\n"
    )

    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_data)

    expected = pd.DataFrame({
        "id":[123,234,345],
        "findspot":["FS1", "FS1", "FS2"],
        "findspot_remark":["Hoard","Single","Hoard"]
    }, index=["123","234","345"]).sort_index(axis=1)
    expected.index.name = "id"

    result = read_csv_data(os.path.abspath(test_file),"id")

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_read_csv_data_invalid_id(tmp_path):
    # Test:
    # - invalid id

    test_file = os.path.join(tmp_path,"test_data.csv")

    test_data = (
        "id;findspot;findspot_remark\n"
        "123;FS1;Hoard\n"
        "234;FS1;Single\n"
        "345;FS2;Hoard\n"
    )

    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_data)

    expected = pd.DataFrame({
        "id":[123,234,345],
        "findspot":["FS1", "FS1", "FS2"],
        "findspot_remark":["Hoard","Single","Hoard"]
    }, index=["0","1","2"]).sort_index(axis=1)

    result = read_csv_data(os.path.abspath(test_file),"id2")

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_read_csv_data_file_ne():
    # Test:
    # - file not exist

    result = read_csv_data(os.path.abspath("tmp_test/test_data2.csv"),"id")

    assert result.empty


def test_read_csv_data_empty(tmp_path):
    # Test:
    # - empty file

    test_file = os.path.join(tmp_path,"test_data.csv")

    test_data = ("")

    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_data)

    result = read_csv_data(os.path.abspath(test_file),"id")
    
    assert result.empty


def test_check_column_names():
    # Test
    # - no duplicate column names

    data = pd.DataFrame({
        "id":[123,234,345],
        "findspot":["FS1", "FS1", "FS2"],
        "findspot_remark":["Hoard","Single","Hoard"]
    }, index=["123","234","345"]).sort_index(axis=1)
    data.index.name = "id"

    reserved_column_names = ["type"]

    result = check_column_names(data, reserved_column_names)

    pd.testing.assert_frame_equal(result, data, check_like=True)


def test_check_column_names_rename():
    # Test
    # - duplicate column names

    data = pd.DataFrame({
        "id":[123,234,345],
        "findspot":["FS1", "FS1", "FS2"],
        "type":["A","B","A"]
    }, index=["123","234","345"]).sort_index(axis=1)
    data.index.name = "id"

    reserved_column_names = ["type"]

    expected = pd.DataFrame({
        "id":[123,234,345],
        "findspot":["FS1", "FS1", "FS2"],
        "type_1":["A","B","A"]
    }, index=["123","234","345"]).sort_index(axis=1)
    expected.index.name = "id"

    result = check_column_names(data, reserved_column_names)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


def test_get_data(tmp_path):
    # Test:
    # - all input files exist

    # Findspot data
    test_file = os.path.join(tmp_path,"test_data.csv")
    test_data = (
        "id;findspot;findspot_remark\n"
        "123;FS1;Hoard\n"
        "234;FS1;Single\n"
        "345;FS2;Hoard\n"
    )
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_data)

    # Cluster file obverse
    test_file_o = os.path.join(tmp_path,"test_data_obverse.json")
    test_data = {
        "123":"9",
        "234":"8",
        "345":"7"
    }
    with open(test_file_o, "w", encoding="utf-8") as f:
        json.dump(test_data, f, indent=4)

    # Cluster file reverse
    test_file_r = os.path.join(tmp_path,"test_data_reverse.json")
    test_data = {
        "123":"6",
        "234":"5",
        "345":"4"
    }
    with open(test_file_r, "w", encoding="utf-8") as f:
        json.dump(test_data, f, indent=4)

    # Images obverse & reverse
    reverse_dir = os.path.join(tmp_path,"reverse")
    obverse_dir = os.path.join(tmp_path,"obverse")

    subfolder1_r = os.path.join(reverse_dir, "A")
    subfolder2_r = os.path.join(reverse_dir, "B")
    subfolder1_o = os.path.join(obverse_dir, "A")
    subfolder2_o = os.path.join(obverse_dir, "B")
    
    os.makedirs(subfolder1_r, exist_ok=True)
    os.makedirs(subfolder2_r, exist_ok=True)
    os.makedirs(subfolder1_o, exist_ok=True)
    os.makedirs(subfolder2_o, exist_ok=True)

    open(os.path.join(subfolder1_r, "123_r.jpg"), "w").close()
    open(os.path.join(subfolder1_r, "234_r.jpg"), "w").close()
    open(os.path.join(subfolder2_r, "123_r.jpg"), "w").close()
    open(os.path.join(subfolder1_o, "123_r.jpg"), "w").close()
    open(os.path.join(subfolder1_o, "234_r.jpg"), "w").close()
    open(os.path.join(subfolder2_o, "123_r.jpg"), "w").close()
    open(os.path.join(subfolder2_o, "345_r.jpg"), "w").close()


    config = {"paths": {
            "findspot_data": os.path.abspath(test_file),
            "dataset-obverse": os.path.abspath(test_file_o),
            "dataset-reverse": os.path.abspath(test_file_r),
            "images_obverse": os.path.abspath(obverse_dir),
            "images_reverse": os.path.abspath(reverse_dir)
        }, 
        "network_settings": {
            "id_attribute":"id"
        }
    }


    expected = pd.DataFrame({
        "id":[123,234,345],
        "findspot":["FS1", "FS1", "FS2"],
        "findspot_remark":["Hoard","Single","Hoard"],
        "type":[["A","B"], ["A"], ["B"]],
        "dataset-obverse":["9_a","8_a","7_a"],
        "dataset-reverse":["6_r","5_r","4_r"]
    }, index=["123","234","345"]).sort_index(axis=1)
    expected.index.name = "id"
    
    result = get_data(config)

    pd.testing.assert_frame_equal(result, expected, check_like=True)



def test_get_data_not_all_data(tmp_path):
    # Test:
    # - no all data given
    # - duplicated column names

    # Findspot data
    test_file = os.path.join(tmp_path,"test_data.csv")
    test_data = (
        "id;findspot;findspot_remark;type\n"
        "123;FS1;Hoard;Coin\n"
        "234;FS1;Single;Coin\n"
        "345;FS2;Hoard;Coin\n"
    )
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_data)

    # Cluster file obverse
    test_file_o = os.path.join(tmp_path,"test_data_obverse.json")
    test_data = {
        "123":"9",
        "234":"8",
        "345":"7"
    }
    with open(test_file_o, "w", encoding="utf-8") as f:
        json.dump(test_data, f, indent=4)

    # Images reverse
    reverse_dir = os.path.join(tmp_path,"reverse")

    subfolder1_r = os.path.join(reverse_dir, "A")
    subfolder2_r = os.path.join(reverse_dir, "B")

    os.makedirs(subfolder1_r, exist_ok=True)
    os.makedirs(subfolder2_r, exist_ok=True)

    open(os.path.join(subfolder1_r, "123_r.jpg"), "w").close()
    open(os.path.join(subfolder1_r, "234_r.jpg"), "w").close()
    open(os.path.join(subfolder2_r, "123_r.jpg"), "w").close()


    config = {"paths": {
            "findspot_data": os.path.abspath(test_file),
            "dataset-obverse": os.path.abspath(test_file_o),
            "dataset-reverse": "",
            "images_obverse": "",
            "images_reverse": os.path.abspath(reverse_dir) 
        }, 
        "network_settings": {
            "id_attribute":"id"
        }
    }

    expected = pd.DataFrame({
        "id":[123,234,345],
        "findspot":["FS1", "FS1", "FS2"],
        "findspot_remark":["Hoard","Single","Hoard"],
        "type_1":["Coin","Coin","Coin"],
        "type":[["A","B"], ["A"], np.nan],
        "dataset-obverse":["9_a","8_a","7_a"],
    }, index=["123","234","345"]).sort_index(axis=1)
    expected.index.name = "id"
    
    result = get_data(config)

    pd.testing.assert_frame_equal(result, expected, check_like=True)


if __name__ == "__main__":
    test_read_csv_data_file_ne()