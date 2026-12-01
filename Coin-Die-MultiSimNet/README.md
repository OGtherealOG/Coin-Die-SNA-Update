# Coin-Die-MultiSimNet

**Coin-Die-MultiSimNet** is a network analysis tool for configuring, constructing and analyzing single- and multilayer similarity networks of ancient coins.
In multilayer networks, each layer is a similarity network.
The layers represents a specific dimension, such as time.
The tool provides flexible configuration and filter functionality to model and configure networks for specific datasets and research questions.

It is developed to be integrated as a submodule of the [**Coin-Die-SNA**](https://github.com/Frankfurt-BigDataLab/Coin-Die-SNA) web application, but can also be used as a standalone application.


## Installation & Dependencies

To run the application, download this repository and install necessary Python libraries.

```bash
pip install -r requirements.txt
```


## Configuration & Execution

There are two options for using the tool:

* **Usage as submodule**: Add this repository to the backend of the Coin-Die-SNA application. The configuration and execution are handled by the main program.

* **Usage as standalone**: 
    1. Configure all parameters in `local_config.json`
    2. Run the main function from the file `multi_sim_net.py`
    
    > No changes to the code are necessary to run the program. The parameters can be specified in the configuration file.

For an explanation of the config parameters and examples, see [**Configuration Documentation**](https://github.com/alvbu/Coin-Die-MultiSimNet/blob/main/local_config_doc_en.md).


## Input data

The paths to the input data have to be specified in the configuration.

The basis is a CSV file that contains one row per coin, with the coins identified by an unique ID. 
Additional coin attributions may be included, such as the findspot and GPS coordinates, the archaelogical context, coin types, estimated production date, etc.
This file is required.

In addition, results from coin die studies can be added from two JSON files (obverse and reverse). 
These must be in form of key-value pairs, where the key is the coin ID (the same as in the base CSV file). For a coin with the ID 'coin123', a JSON file could, for example, contain the entry {'coin123':'die_cluster456'}.

Furthermore, two paths to images of the coins (obverse and reverse) can be specified. 
The coin images should be separated into obverse and reverse and sorted into subfolders according to their coin types.
The program determines the coin types based on the names of the subfolders.
The filenames of the images must begin with the coin ID (the same as in the base CSV file), followed optional by a '_' seperator and a descriptive suffix and finally the file extension. For example, if the coin ID is 'coin123', valid file names are 'coin123.jpg' or 'coin123_obv.jpg', while 'obv_coin123.jpg' is not valid.

All of the provided data attributes (columns from the CSV file, the coin die study results from JSON files and the coin types based on the image sorting) can be used for network modeling.


## Results

The results are saved in the configured formats in the specified output directory.
These include the networks themselves, the metrics and communities, the results of the multilayer similartiy analysis and the configuration file.


## Example Use Cases

This repository contains example data, as well as results and configurations for example use cases. All data provided are examples and do not contain real data.
The following Use Case descriptions serve as examples that illustrate the usage of the tool.

* **Example data**: The example data can be found at [**tests/use_cases/**](https://github.com/alvbu/Coin-Die-MultiSimNet/tree/main/tests/use_cases). It contains a CSV file with coin data, two JSON files with die cluster assignments, and two folders with coin images. 

* **Example results**: The example results can be found at [**tests/use_cases_results/**](https://github.com/alvbu/Coin-Die-MultiSimNet/tree/main/tests/use_cases_results). All results are calculated using the example data and are saved as files named by execution date and time. They contain configuration files and exports of the resulting networks, the SNA metrics including the multilayer similarity analysis results, and the Community Detection results. The name of each configuration can be found in the config file. Subfolders named `X` contain the results for the single-layer network using the whole dataset, subfolders named `multilayer` contain the results for multilayer networks, and the remaining subfolders contain the results for the separate layers. 
    * Use Case 1: A **Coin Similarity Network** can be used to identify coins with similar properties. It is defined by using coin IDs as nodes and some similarity criteria, such as coin types or die clusters, as the basis for edge calculation. This network is a single-layer network.
    * Use Case 2: A **Findspot Similarity Network** can be used to inspect similarities between sites, which indicates cultural or economic exchange. It is defined by using the findspots as nodes and calculating the edges based on similar coin finds per findspot (where 'similar' is defined by a similarity criterion such as in Use Case 1). This network is a single-layer network.
    * Use Case 3: A **Temporal Multilayer Network** can be used to inspect similar structures or changes in networks over time. It is defined by using an attribute for temporal classification, such as coin types or dates, for layer definition. The layers can be defined for discrete values or continuous time ranges. Each layer contains a findspot network (analogous to Use Case 2). This network is a multilayer network.