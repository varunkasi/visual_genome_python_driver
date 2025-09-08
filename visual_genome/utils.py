import json
import os
from os.path import dirname, realpath, join
from visual_genome.models import (Image, Object, Attribute, Relationship,
                                  Region, Graph, QA, QAObject, Synset)


def get_data_dir():
    """
    Get the local directory where the Visual Genome data is locally stored.
    """
    # Get the directory where this file is located, then go up one level and into 'data'
    current_dir = dirname(realpath(__file__))
    parent_dir = dirname(current_dir)
    data_dir = join(parent_dir, 'data')
    return data_dir


def load_json_file(filename, data_dir=None):
    """
    Helper method to load JSON data from local files.
    """
    if data_dir is None:
        data_dir = get_data_dir()
    
    file_path = join(data_dir, filename)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")
    
    with open(file_path, 'r') as f:
        return json.load(f)


def get_image_ids_from_data(data_dir=None):
    """
    Extract all image IDs from the local image data file.
    """
    image_data = load_json_file('image_data.json', data_dir)
    return [img['id'] if 'id' in img else img['image_id'] for img in image_data]


def find_image_data_by_id(image_id, data_dir=None):
    """
    Find specific image data by ID from local files.
    """
    image_data = load_json_file('image_data.json', data_dir)
    for img in image_data:
        img_id = img['id'] if 'id' in img else img['image_id']
        if img_id == image_id:
            return img
    return None


def find_region_descriptions_by_image_id(image_id, data_dir=None):
    """
    Find region descriptions for a specific image ID.
    """
    try:
        region_data = load_json_file('region_descriptions.json', data_dir)
        for region_set in region_data:
            if region_set['id'] == image_id:
                return region_set['regions']
    except FileNotFoundError:
        pass
    return None


def find_qas_by_image_id(image_id, data_dir=None):
    """
    Find QAs for a specific image ID.
    """
    try:
        qa_data = load_json_file('question_answers.json', data_dir)
        for qa_set in qa_data:
            if qa_set['id'] == image_id:
                return qa_set['qas']
    except FileNotFoundError:
        pass
    return None


def filter_qas_by_type(qtype, data_dir=None):
    """
    Filter all QAs by question type (what, where, when, why, who, how).
    """
    qa_data = load_json_file('question_answers.json', data_dir)
    filtered_qas = []
    
    for qa_set in qa_data:
        for qa in qa_set['qas']:
            question_lower = qa['question'].lower().strip()
            if question_lower.startswith(qtype.lower()):
                filtered_qas.append(qa)
    
    return filtered_qas


def get_scene_graph_data_by_id(image_id, data_dir=None):
    """
    Get scene graph data for a specific image ID from local files.
    """
    try:
        # Try to load from the by-id directory first (if available)
        if data_dir is None:
            data_dir = get_data_dir()
        
        by_id_dir = join(data_dir, 'by-id')
        if os.path.exists(by_id_dir):
            scene_graph_file = join(by_id_dir, f'{image_id}.json')
            if os.path.exists(scene_graph_file):
                with open(scene_graph_file, 'r') as f:
                    return json.load(f)
        
        # Fallback to main scene_graphs.json file
        scene_graphs = load_json_file('scene_graphs.json', data_dir)
        for sg in scene_graphs:
            if sg['image_id'] == image_id:
                return sg
    except FileNotFoundError:
        pass
    
    return None


def parse_synset(canon):
    """
    Helper to Extract Synset from canon object.
    """
    if len(canon) == 0:
        return None
    return Synset(canon[0]['synset_name'], canon[0]['synset_definition'])


def parse_graph(data, image):
    """
    Helper to parse a Graph object from local data.
    """
    objects = []
    object_map = {}
    relationships = []
    attributes = []
    
    # Create the Objects
    for obj in data['bounding_boxes']:
        names = []
        synsets = []
        for bbx_obj in obj['boxed_objects']:
            names.append(bbx_obj['name'])
            synsets.append(parse_synset(bbx_obj['object_canon']))
            object_ = Object(obj['id'], obj['x'], obj['y'], obj[
                             'width'], obj['height'], names, synsets)
            object_map[obj['id']] = object_
        objects.append(object_)
    
    # Create the Relationships
    for rel in data['relationships']:
        relationships.append(Relationship(rel['id'],
                                          object_map[rel['subject']],
                                          rel['predicate'],
                                          object_map[rel['object']],
                                          parse_synset(
                                          rel['relationship_canon'])))
    
    # Create the Attributes
    for atr in data['attributes']:
        attributes.append(Attribute(atr['id'], object_map[atr['subject']],
                                    atr['attribute'],
                                    parse_synset(atr['attribute_canon'])))
    
    return Graph(image, objects, relationships, attributes)


def parse_image_data(data):
    """
    Helper to parse the image data for one image.
    """
    img_id = data['id'] if 'id' in data else data['image_id']
    url = data['url']
    width = data['width']
    height = data['height']
    coco_id = data['coco_id']
    flickr_id = data['flickr_id']
    image = Image(img_id, url, width, height, coco_id, flickr_id)
    return image


def parse_region_descriptions(data, image):
    """
    Helper to parse region descriptions.
    """
    regions = []
    if 'region_id' in data[0]:
        region_id_key = 'region_id'
    else:
        region_id_key = 'id'
    for info in data:
        regions.append(Region(info[region_id_key], image, info['phrase'],
                              info['x'], info['y'], info['width'],
                              info['height']))
    return regions


def parse_QA(data, image_map):
    """
    Helper to parse a list of question answers.
    """
    qas = []
    for info in data:
        qos = []
        aos = []
        if 'question_objects' in info:
            for qo in info['question_objects']:
                synset = Synset(qo['synset_name'], qo['synset_definition'])
                qos.append(QAObject(qo['entity_idx_start'], qo[
                           'entity_idx_end'], qo['entity_name'], synset))
        if 'answer_objects' in info:
            for ao in info['answer_objects']:
                synset = Synset(ao['synset_name'], ao['synset_definition'])
                aos.append(QAObject(ao['entity_idx_start'], ao[
                           'entity_idx_end'], ao['entity_name'], synset))
        qas.append(QA(info['qa_id'], image_map[info['image_id']],
                      info['question'], info['answer'], qos, aos))
    return qas
