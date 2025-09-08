# Visual Genome Python Driver - Local Edition

A Python wrapper for working with the [Visual Genome dataset](https://homes.cs.washington.edu/~ranjay/visualgenome/api.html) using local data files. This version provides local-only access to Visual Genome data without requiring API connectivity.

## Overview

The Visual Genome dataset contains rich structured annotations of images including:
- Object bounding boxes and labels
- Relationships between objects
- Attributes of objects
- Natural language region descriptions
- Question-answer pairs

This Python driver provides easy access to all this data from local JSON files.

## Installation

Clone this repository and install using pip:

```bash
git clone https://github.com/ranjaykrishna/visual_genome_python_driver.git
cd visual_genome_python_driver
pip install .
```
## Data Setup
You need to download the Visual Genome dataset and place the JSON files in a data/ directory within the project folder. The expected directory structure is:

``` text
visual_genome_python_driver/
├── data/
│   ├── image_data.json
│   ├── region_descriptions.json
│   ├── question_answers.json
│   ├── scene_graphs.json
│   ├── attributes.json
│   ├── synsets.json
│   └── by-id/              # Optional: individual scene graph files
│       ├── 1.json
│       ├── 2.json
│       └── ...
└── visual_genome/
    ├── __init__.py
    ├── local.py
    ├── models.py
    └── utils.py
```

## Downloading the Data
You can download the required JSON files from the Visual Genome website:

``` text
Image Data: Basic image information (URLs, dimensions, IDs)
Region Descriptions: Natural language descriptions of image regions
Question Answers: Question-answer pairs about images
Scene Graphs: Structured scene graph data with objects, attributes, and relationships
Attributes: Object attributes data
Synsets: WordNet synset information
```

## Usage Examples
### Basic Image Operations

```python
import visual_genome.local as vg
```

### Get all image IDs in the dataset
``` python
image_ids = vg.get_all_image_ids()
print(f"Total images: {len(image_ids)}")
print(f"First 5 image IDs: {image_ids[:5]}")
```

### Get a range of image IDs
``` python
subset_ids = vg.get_image_ids_in_range(start_index=100, end_index=200)
print(f"Images 100-200: {subset_ids}")
```

### Get detailed data for a specific image
``` python
image = vg.get_image_data(id=61512)
print(f"Image info: {image}")
```

### Working with Region Descriptions
```python
# Get region descriptions for an image
regions = vg.get_region_descriptions_of_image(id=61512)
if regions:
    print(f"Found {len(regions)} regions")
    for i, region in enumerate(regions[:3]):  # Show first 3 regions
        print(f"Region {i+1}: {region.phrase} at ({region.x}, {region.y})")
Scene Graph Analysis
python# Get the complete scene graph for an image
scene_graph = vg.get_scene_graph_of_image(id=61512)
if scene_graph:
    print(f"Objects: {[str(obj) for obj in scene_graph.objects[:5]]}")
    print(f"Relationships: {[str(rel) for rel in scene_graph.relationships[:3]]}")
    print(f"Attributes: {[str(attr) for attr in scene_graph.attributes[:3]]}")

```

# Load multiple scene graphs with filtering
``` python
scene_graphs = vg.get_scene_graphs(
    start_index=0,
    end_index=100,
    min_rels=5,  # Only graphs with at least 5 relationships
    data_dir='data/',
    image_data_dir='data/by-id/'
)
print(f"Loaded {len(scene_graphs)} scene graphs with 5+ relationships")
Question-Answer Data
python# Get all QAs for a specific image
qas = vg.get_QA_of_image(id=61512)
if qas:
    print(f"Found {len(qas)} Q&A pairs")
    for qa in qas[:3]:  # Show first 3
        print(f"Q: {qa.question}")
        print(f"A: {qa.answer}")
        print("---")

```

# Get QAs of a specific type
``` python
why_qas = vg.get_QA_of_type(qtype='why', qtotal=10)
print(f"Sample 'why' questions:")
for qa in why_qas[:3]:
    print(f"Q: {qa.question}")
    print(f"A: {qa.answer}")
    print("---")

```

# Get all QAs in the dataset (limited sample)
``` python
all_qas = vg.get_all_QAs(qtotal=50)
print(f"Total QAs loaded: {len(all_qas)}")
```
### Bulk Data Loading
```python
# Load all image data
all_images = vg.get_all_image_data()
print(f"Loaded {len(all_images)} images")
```

# Load all region descriptions
``` python
all_regions = vg.get_all_region_descriptions()
print(f"Loaded region descriptions for {len(all_regions)} images")
```

# Load all question-answer data
``` python
all_qa_sets = vg.get_all_qas()
print(f"Loaded QA data for {len(all_qa_sets)} images")
```
### Scene Graph Preprocessing
For better performance with large datasets, you can preprocess scene graphs into individual files:
```python
# Split the large scene_graphs.json into individual files
vg.save_scene_graphs_by_id(data_dir='data/', image_data_dir='data/by-id/')
```

### Add attributes to scene graphs (if they're stored separately)
``` python
vg.add_attrs_to_scene_graphs(data_dir='data/')
```

### Working with Visual Relationships Dataset (VRD)
If you also have VRD format data:
``` python
# Load VRD dataset
vrd_graphs = vg.get_scene_graphs_VRD(json_file='data/vrd/json/test.json')
print(f"Loaded {len(vrd_graphs)} VRD scene graphs")
```

## Data Models
The driver uses the following main data models (defined in visual_genome/models.py):

Image: Contains image metadata (ID, URL, dimensions, COCO/Flickr IDs)
Region: Represents a described region in an image (bounding box + text)
Object: An object in a scene graph (bounding box + labels + synsets)
Relationship: A relationship between two objects (subject-predicate-object)
Attribute: An attribute of an object (object + attribute description)
Graph: A complete scene graph (image + objects + relationships + attributes)
QA: A question-answer pair (question + answer + referenced objects)
Synset: WordNet synset information

## Error Handling
The driver gracefully handles missing data files:
```python
# Functions return None or empty lists when data is not available
regions = vg.get_region_descriptions_of_image(id=999999)  # Non-existent image
if regions is None:
    print("No region descriptions found for this image")

qas = vg.get_QA_of_image(id=999999)  # Returns empty list if no QAs found
print(f"Found {len(qas)} QAs")  # Will print "Found 0 QAs"
```

## Performance Tips

Use by-id directory: For scene graphs, use the save_scene_graphs_by_id() function to split large files into smaller, faster-loading individual files.
Limit data loading: Use parameters like qtotal to limit the amount of data loaded at once.
Cache image data: Load all image data once and reuse it:

```python
# Load once
all_images = vg.get_all_image_data()
image_dict = {img.id: img for img in all_images}

# Reuse for multiple operations
for image_id in [1, 2, 3, 4, 5]:
    if image_id in image_dict:
        image = image_dict[image_id]
        # Process image...
```

## Migration from API Version
If you were using the old API-based version, the function names remain the same, but now they work with local data:
```python
# Old API version (deprecated)
# import visual_genome.api as vg

# New local version
import visual_genome.local as vg

# All function calls remain the same!
image = vg.get_image_data(id=61512)
```

## Requirements
```
Python 3.6+
No external dependencies beyond the Python standard library
```

## License
```
MIT License - see LICENSE.txt for details.
```

## Questions and Contributions
```
If you encounter issues or have questions:

Check that your data files are in the correct format and location
Ensure all required JSON files are present in the data/ directory
Open an issue on GitHub for bugs or feature requests

Contributions are welcome! Please feel free to submit pull requests or suggest improvements.
```

## Citation
If you use this dataset in your research, please cite:

```
@inproceedings{krishna2017visual,
  title={Visual genome: Connecting language and vision using crowdsourced dense image annotations},
  author={Krishna, Ranjay and Zhu, Yuke and Groth, Oliver and Johnson, Justin and Hata, Kenji and Kravitz, Joshua and Chen, Stephanie and Kalantidis, Yannis and Li, Li-Jia and Shamma, David A and others},
  booktitle={International Journal of Computer Vision},
  volume={123},
  number={1},
  pages={32--73},
  year={2017},
  organization={Springer}
}
```