# Configuration Documentation (`local_config.json`)

This config file manages the files paths and network calculation. 

### Usage & Compatability

This config file is used to run the program independently.

For integration of this project to the Coin-Die-SNA project, define all configuration parameters in their config file.
The structure of this projects config file is compatible with the Coin-Die-SNA and Coin-Die-SNA-Interface projects.

---

# 1. Overview

This configuration contains two sections:
1. **`paths`**: Paths to the input data and output directories
2. **`network_settings`**: Definition of all paramteres for network calculation, e.g filters or data attributes for network modelling

---

# 2. Paths

Defines paths to your input files and output directories.

> It is strongly recommended to **use absolute paths** to ensure consistent file access throughout the application.

| Key | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `findspot_data` | String | &#x2714; | Path to CSV-File with coin & findspot data |
| `dataset-obverse` | String | &#x2716; | Path to die study JSON-file for coin obverse |
| `dataset-reverse` | String | &#x2716; | Path to die study JSON-file for coin reverse |
| `images_obverse` | String | &#x2716; | Path to directory with images for coin obverse |
| `images_reverse` | String | &#x2716; | Path to directory with images for coin reverse |
| `sna_output_directory` | String | &#x2716; | Path to directory where network and sna results will be saved in the selected file formats |
| `cache_dir` | String | &#x2716; | Path to directory where network and sna results will be saved as JSON-files (e.g. for caching results for Coin-Die-SNA) |

---

# 3. Network settings

Defines the data attributes and general settings for network calculation.

## 3.1. General schema for `network_settings`

**Required** in the following table means that the parameters are necessary for network calculation.
None of them are strictly required for the program to run.
Default values are provided, but they may not match your data and could result in no output.
Therefore, **adjust all required parameters** to calculate networks based on your data.

| Key | Type | Required | Allowed values | Default value | Description |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `id_attribute` | String | &#x2714; | | `"id"` | Name of the coin identifier column from CSV-file |
| `node_attribute` | String | &#x2714; | | `"findspot"` | Name of the data attribute which will be used to create the nodes |
| `node_coordinates` | String | &#x2716; | `"osm"`, `"csv"`, `""` | `""` | Defines whether and how node coordinates are determined. (`"osm"` - retrieved from OpenStreetMap, `"csv"` - from columns from CSV-file, `""` - no coordinates) |
| `lat_attribute` | String | &#x2716; | | | Name of the column from CSV-file for Latitude (Required if `node_coordinates` is set to `csv`) |
| `lon_attribute` | String | &#x2716; | | | Name of the column from CSV-file for Longitude (Required if `node_coordinates` is set to `"csv"`) |
| `edgetypes` | List of Dictionaries (Subschema) | &#x2714; | | | Definitions of edge types (based on which data attributes the similarity of nodes will be calculated). For more details, see Section 3.2. |
| `layers_attribute` | String | &#x2714; | | `"type"` | Name of the data attribute which will be used to create the layers |
| `layers_type` | String | &#x2714; | `"discrete"`, `"continuous"` | `"discrete"` | Whether the layers should be defined for specific values (`"discrete"`) or ranges (`"continuous"`) |
| `layers` | List of Dictionaries (Subschema) | &#x2714; | | | Definitions of layers for multilayer network. For more details, see Section 3.3. and 3.4.  |
| `filter` | List of Dictionaries (Subschema) | &#x2716; | | | Define filters for the data for specific attributes and values. For more details, see Section 3.5. |
| `filter_range_difference` | List of Dictionaries (Subschema) | &#x2716; | | | Filter out data entries for which the difference of two specific attributes is larger than defined (e.g. large time ranges). For more details, see Section 3.6. |
| `edge_weight_threshold` | Float | &#x2716; | | `0.0` | Edges with lower weight will be removed (before metrics calculation). Edge weights range between 0 and 1 |
| `min_objects_per_node` | Integer | &#x2716; | | `1` | Nodes with less objects will be removed (before metrics calculation) |
| `coin_description` | List of Strings | &#x2716; | | | Name of data attributes which will be saved for each coin, additional to the identifier |
| `similarity_measure` | String | &#x2716; | `"cosine"`, `"jaccard"`, `"brainerd-robinson"`, `"manhattan"`, `"euclidean"`, `"binarized"` | `"cosine"` | Similarity measure to calculate the similarity of nodes |
| `normalization` | Boolean | &#x2716; | `true`, `false` | `true` | Whether to normalize the number of entries per node (calculate with relative frequencies) |
| `save_network_sna` | Boolean | &#x2716; | `true`, `false` | `true` | Whether to calculate and save sna metrics and networks |
| `calc_layer_comparison` | Boolean | &#x2716; | `true`, `false` | `false` | Whether to calculate and save layer comparison for multilayer networks |
| `network_export_format` | List of String | &#x2716; | Allowed list elements: `"json"`, `"csv"`, `"graphml"`, `"gexf"`, `"geojson"` | | Export formats for network export saved at defined `sna_output_directory` |
| `sna_results_export_format` | List of String | &#x2716; | Allowed list elements: `"json"`, `"csv"` | | Export formats for sna metrics and layer comparison result export saved at defined `sna_output_directory` |
| `aggregated_layer_data` | Boolean | &#x2716; | `true`, `false` | `true` | Whether to calculate the overall network only with aggregated data of defined layers (if `false` calculate based on the complete dataset) |
| `inter_layer_coupling` | String | &#x2716; | `"categorical"`, `"ordinal"`, `"none"` | `"none"` | Defines how edges connecting the same nodes in different layers are calculated (`"categorical"` - edges across all pairs of layers, `"ordinal"` - edges between consecutive layers, `"none"` - no edges between layers) |
| `n_perm` | Integer | &#x2716; | | `1000` | Number of permutations for testing the significance of the layer correlation and cross-layer degree correlation |
| `network_name` | String | &#x2716; | | `"sim"` | First part of the suffix for file names used when saving the results |
| `run_id` | String | &#x2716; | | Date and time: `YYYY-MM-DD_HH-MM-SS` | Second part of the suffix for file names used when saving the results to prevent overwriting previous results |
| `run_name` | String | &#x2716; | | | Customizable name for the configured run |



## 3.2. Subschema for `edge_types`

The following table describes the parameter to define one edge type.
Edge types define based on which data the similarity of nodes will be calculated.
A defined edge type must contain all of the following parameters.
It is possible to define multiple edge types in a configuration.
Networks will be calculated for each defined edge type.

| Key | Type | Required | Allowed values | Description |
| :--- | :--- | :---: | :-- | :--- |
| `id` | String | &#x2714; | | Determines in which subfolder the results will be saved |
| `attribute` | List of Strings | &#x2714; | | Name of data attributes for edge calculation |
| `display_name` | String | &#x2714; | | Customizable name for this edge type |
| `display_groups` | List of Strings | &#x2714; | `["dataset-obverse", "dataset-reverse"]`, `["type"]`, `["not-grouped"]`| Determines based on which categorization the data entries will be grouped for saving (will be changed automatically if data for choosen category is not available) |

In the following example, an edge type is defined which calculates the simiarity of nodes based on the 'dataset-obverse' and 'dataset-reverse' values.

````json
{
    "id": "a", 
    "attribute": ["dataset-obverse"], 
    "display_name": "Av", 
    "display_groups": ["dataset-obverse", "dataset-reverse"]
}
````


## 3.3. Subschema for `layers` with `discrete` values

The following table describes the parameter to define a layer.
Coins where the value at the defined attribute is defined in the layers values will be considered for this layer.
A defined layer must contain all of the following parameters.
Multiple layers can be defined.

| Key | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `layer_name` | String | &#x2714; | Customizable name for this layer |
| `layer_values` | List of Strings | &#x2714; | Values of the data attribute which will be considered in the layer |

In the following example, a layer is defined which includes the coins with values 'A', 'B' or 'C' at the defined `layers_attribute`.

````json
{
    "layer_name": "Layer with multiple values", 
    "layer_values": ["A", "B", "C"]
}
````


## 3.4. Subschema for `layers` with `continuous` values

The following table describes the parameter to define a layer.
Coins where the value at the defined attribute is greater or equal than the minimum layer value and less or equal than the maximum value will be considered for this layer.
A defined layer must contain all of the following parameters.
Multiple layers can be defined.

| Key | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `layer_name` | String | &#x2714; | Customizable name for this layer |
| `layer_values` | List of Strings/Integers/Floats | &#x2714; | Values of the data attribute which will be considered in the layer. List has to be of length 2. First value will be used as minimum value, the second value as maximum value. |

In the following example, a layer is defined which includes the coins with values ranging from 50 to 100 at the defined `layers_attribute`.

````json
{
    "layer_name": "Layer for the range 50 to 100", 
    "layer_values": [50, 100]
}
````

## 3.5. Subschema for `filter`

The following table describes the parameter to define a filter.
Coins where the value at the defined attribute is not defined in the filter values will not be considered in the network calculation.
A defined filter must contain all of the following parameters.
Multiple filters can be defined.

| Key | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `attribute` | String | &#x2714; | Name of one data attribute |
| `values` | List of Strings | &#x2714; | Values of the data attribute which will be considered in the network |

The following example specifies that only coins for which the value of 'findspot_remark' is 'Settlement' or 'Single find' will be included in the network calculation.

````json
{
    "attribute": "findspot_remark", 
    "values": ["Settlement", "Single find"]
}
````


## 3.6. Subschema for `filter_range_difference`

The following table describes the parameter to define a filter for a maximum difference.
Coins where the absolute difference between the values of the defined attributes are larger than the defined maximum difference will not be considered in the network calculation.
A defined filter must contain all of the following parameters.

| Key | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `attribute1` | String | &#x2714; | Name of one data attribute (entries must be numerical) |
| `attribute2` | String | &#x2714; | Name of one data attribute (entries must be numerical) |
| `max_difference` | String, Integer or Float | &#x2714; | Defintion of the maximum difference |

The following example specifies that only coins for which the difference between the values of 'datefrom' and 'dateto' is less than or equal to 50 are included in the network calculation.

````json
{
    "attribute1": "datefrom",
    "attribute2": "dateto", 
    "max_difference": 50
}
````


---

# 4. Complete example

The following example shows a valid configuration with all available parameters, including all optional ones.
The layers are defined for discrete values in this example.
Change the paths and network settings according to your requirements.


````json

{
    "paths": {
        "findspot_data": "C:/data/numisdata_bushel.csv", 
        "dataset-obverse": "C:/data/rsc/die_studie_obverse_12_aglp.json", 
        "dataset-reverse": "C:/data/rsc/die_studie_reverse_14_projhdbscan.json", 
        "images_obverse": "C:/data/obverse", 
        "images_reverse": "C:/data/reverse",
        "sna_output_directory": "C:/output/sna_results", 
        "cache_dir": "cache"
    },
    "network_settings": {
        "id_attribute": "id",
        "node_attribute": "findspot", 
        "node_coordinates": "csv", 
        "lat_attribute": "lat", 
        "lon_attribute": "lon", 
        "edgetypes": [
            {
                "id": "", 
                "attribute": ["dataset-obverse", "dataset-reverse"], 
                "display_name": "Av + Rv", 
                "display_groups": ["dataset-obverse", "dataset-reverse"]
            }
        ],
        "layers_attribute": "type", 
        "layers_type": "discrete", 
        "layers": [
            {
                "layer_name": "A", 
                "layer_values": ["A"]
            },
            {
                "layer_name": "B",
                "layer_values": ["B"]
            },
            {
                "layer_name": "C, D and E",
                "layer_values": ["C", "D", "E"]
            }
        ],
        "filter": [
            {
                "attribute": "findspot_remark", 
                "values": ["Settlement", "Single find"]
            }
        ],
        "filter_range_difference": [
            {
                "attribute1": "datefrom",
                "attribute2": "dateto", 
                "max_difference": 50
            }
        ], 
        "edge_weight_threshold": 0.0, 
        "min_objects_per_node": 1, 
        "coin_description": [
            "type"
        ],
        "similarity_measure": "cosine", 
        "normalization": false,
        "save_network_sna": true, 
        "calc_layer_comparison": true, 
        "network_export_format": [
            "json",
            "graphml"
        ], 
        "sna_results_export_format": [
            "json"
        ], 
        "aggregated_layer_data": true, 
        "inter_layer_coupling": "categorical", 
        "n_perm": 1000, 
        "network_name": "sim", 
        "run_id": "1", 
        "run_name": "Findspot network"
    }
}
````