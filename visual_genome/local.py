import os
import gc
import json
import visual_genome.utils as utils
from visual_genome.models import (Image, Object, Attribute, Relationship,
                                  Graph, Synset)


# ================================================================================================
# Functions that replicate the original API functionality using local data
# ================================================================================================

def get_all_image_ids(data_dir=None):
    """
    Get all Image ids from local data.
    """
    return utils.get_image_ids_from_data(data_dir)


def get_image_ids_in_range(start_index=0, end_index=99, data_dir=None):
    """
    Get Image ids from start_index to end_index from local data.
    """
    all_ids = get_all_image_ids(data_dir)
    return all_ids[start_index:end_index + 1]


def get_image_data(id=61512, data_dir=None):
    """
    Get data about an image from local data.
    """
    data = utils.find_image_data_by_id(id, data_dir)
    if data is None:
        return None
    image = utils.parse_image_data(data)
    return image


def get_region_descriptions_of_image(id=61512, data_dir=None):
    """
    Get the region descriptions of an image from local data.
    """
    image = get_image_data(id=id, data_dir=data_dir)
    if image is None:
        return None
    
    region_data = utils.find_region_descriptions_by_image_id(id, data_dir)
    if region_data is None:
        return None
    
    return utils.parse_region_descriptions(region_data, image)


def get_region_graph_of_region(image_id=61512, region_id=1, data_dir=None):
    """
    Get Region Graph of a particular Region in an image from local data.
    Note: This functionality may be limited based on available local data structure.
    """
    image = get_image_data(id=image_id, data_dir=data_dir)
    if image is None:
        return None
    
    # For region graphs, we would need specific region-level scene graph data
    # This might require parsing the scene graph and filtering by region
    scene_graph_data = utils.get_scene_graph_data_by_id(image_id, data_dir)
    if scene_graph_data is None:
        return None
    
    # This is a simplified implementation - actual region graphs would need
    # more sophisticated filtering based on region boundaries
    return parse_graph_local(scene_graph_data, image)


def get_scene_graph_of_image(id=61512, data_dir=None):
    """
    Get Scene Graph of an image from local data.
    """
    image = get_image_data(id=id, data_dir=data_dir)
    if image is None:
        return None
    
    scene_graph_data = utils.get_scene_graph_data_by_id(id, data_dir)
    if scene_graph_data is None:
        return None
    
    return parse_graph_local(scene_graph_data, image)


def get_all_QAs(qtotal=100, data_dir=None):
    """
    Gets all the QA from the local dataset.
    qtotal: int       total number of QAs to return.
                      Set to None if all QAs should be returned
    """
    try:
        qa_data = utils.load_json_file('question_answers.json', data_dir)
    except FileNotFoundError:
        return []
    
    qas = []
    image_map = {}
    
    for qa_set in qa_data:
        image_id = qa_set['id']
        if image_id not in image_map:
            image_map[image_id] = get_image_data(id=image_id, data_dir=data_dir)
        
        if image_map[image_id] is not None:
            parsed_qas = utils.parse_QA(qa_set['qas'], {image_id: image_map[image_id]})
            qas.extend(parsed_qas)
            
            if qtotal is not None and len(qas) >= qtotal:
                return qas[:qtotal]
    
    return qas


def get_QA_of_type(qtype='why', qtotal=100, data_dir=None):
    """
    Get all QA's of a particular type from local data - example, 'why'
    qtype: string    possible values: what, where, when, why, who, how.
    qtotal: int      total number of QAs to return.
                     Set to None if all QAs should be returned
    """
    try:
        filtered_qas_data = utils.filter_qas_by_type(qtype, data_dir)
    except FileNotFoundError:
        return []
    
    qas = []
    image_map = {}
    
    for qa in filtered_qas_data:
        image_id = qa['image_id']
        if image_id not in image_map:
            image_map[image_id] = get_image_data(id=image_id, data_dir=data_dir)
        
        if image_map[image_id] is not None:
            parsed_qa = utils.parse_QA([qa], {image_id: image_map[image_id]})
            qas.extend(parsed_qa)
            
            if qtotal is not None and len(qas) >= qtotal:
                return qas[:qtotal]
    
    return qas


def get_QA_of_image(id=61512, data_dir=None):
    """
    Get all QAs for a particular image from local data.
    """
    image = get_image_data(id=id, data_dir=data_dir)
    if image is None:
        return []
    
    qa_data = utils.find_qas_by_image_id(id, data_dir)
    if qa_data is None:
        return []
    
    image_map = {id: image}
    return utils.parse_QA(qa_data, image_map)


# ================================================================================================
# Original local.py functions (preserved and updated)
# ================================================================================================

def get_all_image_data(data_dir=None):
    """
    Get all image data from local files.
    """
    if data_dir is None:
        data_dir = utils.get_data_dir()
    
    try:
        data = utils.load_json_file('image_data.json', data_dir)
        return [utils.parse_image_data(image) for image in data]
    except FileNotFoundError:
        return []


def get_all_region_descriptions(data_dir=None):
    """
    Get all region descriptions from local files.
    """
    if data_dir is None:
        data_dir = utils.get_data_dir()
    
    try:
        image_data = get_all_image_data(data_dir)
        image_map = {d.id: d for d in image_data}
        
        region_data = utils.load_json_file('region_descriptions.json', data_dir)
        output = []
        
        for region_set in region_data:
            image_id = region_set['id']
            if image_id in image_map:
                output.append(utils.parse_region_descriptions(
                    region_set['regions'], image_map[image_id]))
        
        return output
    except FileNotFoundError:
        return []


def get_all_qas(data_dir=None):
    """
    Get all question answers from local files.
    """
    if data_dir is None:
        data_dir = utils.get_data_dir()
    
    try:
        image_data = get_all_image_data(data_dir)
        image_map = {d.id: d for d in image_data}
        
        qa_data = utils.load_json_file('question_answers.json', data_dir)
        output = []
        
        for qa_set in qa_data:
            image_id = qa_set['id']
            if image_id in image_map:
                output.append(utils.parse_QA(qa_set['qas'], {image_id: image_map[image_id]}))
        
        return output
    except FileNotFoundError:
        return []


# --------------------------------------------------------------------------------------------------
# Scene graph functions (preserved from original)
# --------------------------------------------------------------------------------------------------

def get_scene_graph(image_id, images='data/',
                    image_data_dir='data/by-id/',
                    synset_file='data/synsets.json'):
    """
    Load a single scene graph from a .json file.
    """
    if type(images) is str:
        # Instead of a string, we can pass this dict as the argument `images`
        images = {img.id: img for img in get_all_image_data(images)}

    fname = str(image_id) + '.json'
    image = images[image_id]
    
    try:
        with open(os.path.join(image_data_dir, fname), 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        return None

    scene_graph = parse_graph_local(data, image)
    scene_graph = init_synsets(scene_graph, synset_file)
    return scene_graph


def get_scene_graphs(start_index=0, end_index=-1,
                     data_dir='data/', image_data_dir='data/by-id/',
                     min_rels=0, max_rels=100):
    """
    Get scene graphs given locally stored .json files;
    requires `save_scene_graphs_by_id`.
    """
    images = {img.id: img for img in get_all_image_data(data_dir)}
    scene_graphs = []

    if not os.path.exists(image_data_dir):
        return scene_graphs

    img_fnames = os.listdir(image_data_dir)
    if (end_index < 1):
        end_index = len(img_fnames)

    for fname in img_fnames[start_index: end_index]:
        if fname.endswith('.json'):
            image_id = int(fname.split('.')[0])
            scene_graph = get_scene_graph(
                image_id, images, image_data_dir, os.path.join(data_dir, 'synsets.json'))
            if scene_graph is not None:
                n_rels = len(scene_graph.relationships)
                if (min_rels <= n_rels <= max_rels):
                    scene_graphs.append(scene_graph)

    return scene_graphs


def map_object(object_map, obj):
    """
    Use object ids as hashes to `visual_genome.models.Object` instances.
    """
    oid = obj['object_id']
    obj['id'] = oid
    del obj['object_id']

    if oid in object_map:
        object_ = object_map[oid]
    else:
        if 'attributes' in obj:
            attrs = obj['attributes']
            del obj['attributes']
        else:
            attrs = []
        if 'w' in obj:
            obj['width'] = obj['w']
            obj['height'] = obj['h']
            del obj['w'], obj['h']

        object_ = Object(**obj)
        object_.attributes = attrs
        object_map[oid] = object_

    return object_map, object_


global count_skips
count_skips = [0, 0]


def parse_graph_local(data, image, verbose=False):
    """
    Modified version of `utils.parse_graph` for local data.
    """
    global count_skips
    objects = []
    object_map = {}
    relationships = []
    attributes = []

    for obj in data['objects']:
        object_map, o_ = map_object(object_map, obj)
        objects.append(o_)
    
    for rel in data['relationships']:
        if rel['subject_id'] in object_map and rel['object_id'] in object_map:
            object_map, s = map_object(
                object_map, {'object_id': rel['subject_id']})
            v = rel['predicate']
            object_map, o = map_object(
                object_map, {'object_id': rel['object_id']})
            rid = rel['relationship_id']
            relationships.append(Relationship(rid, s, v, o, rel['synsets']))
        else:
            count_skips[0] += 1
    
    if 'attributes' in data:
        for attr in data['attributes']:
            a = attr['attribute']
            if a['object_id'] in object_map:
                attributes.append(Attribute(attr['attribute_id'],
                                            Object(a['object_id'], a['x'],
                                                   a['y'], a['w'], a['h'],
                                                   a['names'], a['synsets']),
                                            a['attributes'], a['synsets']))
            else:
                count_skips[1] += 1
    
    if verbose:
        print('Skipped {} rels, {} attrs total'.format(*count_skips))
    
    return Graph(image, objects, relationships, attributes)


def init_synsets(scene_graph, synset_file):
    """
    Convert synsets in a scene graph from strings to Synset objects.
    """
    try:
        with open(synset_file, 'r') as f:
            syn_data = json.load(f)
        
        syn_class = {s['synset_name']: Synset(
            s['synset_name'], s['synset_definition']) for s in syn_data}

        for obj in scene_graph.objects:
            obj.synsets = [syn_class[sn] for sn in obj.synsets if sn in syn_class]
        for rel in scene_graph.relationships:
            rel.synset = [syn_class[sn] for sn in rel.synset if sn in syn_class]
        for attr in scene_graph.attributes:
            attr.synset = [syn_class[sn] for sn in attr.synset if sn in syn_class]
    except FileNotFoundError:
        # If synsets file is not available, keep synsets as strings
        pass

    return scene_graph


# --------------------------------------------------------------------------------------------------
# Preprocessing functions (preserved from original)
# --------------------------------------------------------------------------------------------------

def save_scene_graphs_by_id(data_dir='data/', image_data_dir='data/by-id/'):
    """
    Save a separate .json file for each image id in `image_data_dir`.
    """
    if not os.path.exists(image_data_dir):
        os.makedirs(image_data_dir)

    try:
        all_data = utils.load_json_file('scene_graphs.json', data_dir)
        for sg_data in all_data:
            img_fname = str(sg_data['image_id']) + '.json'
            with open(os.path.join(image_data_dir, img_fname), 'w') as f:
                json.dump(sg_data, f)

        del all_data
        gc.collect()
    except FileNotFoundError:
        print("scene_graphs.json not found in data directory")


def add_attrs_to_scene_graphs(data_dir='data/'):
    """
    Add attributes to `scene_graphs.json`, extracted from `attributes.json`.
    """
    try:
        attr_data = utils.load_json_file('attributes.json', data_dir)
        sg_data = utils.load_json_file('scene_graphs.json', data_dir)
        sg_dict = {sg['image_id']: sg for sg in sg_data}

        id_count = 0
        for img_attrs in attr_data:
            attrs = []
            for attribute in img_attrs['attributes']:
                a = img_attrs.copy()
                del a['attributes']
                a['attribute'] = attribute
                a['attribute_id'] = id_count
                attrs.append(a)
                id_count += 1
            iid = img_attrs['image_id']
            if iid in sg_dict:
                sg_dict[iid]['attributes'] = attrs

        with open(os.path.join(data_dir, 'scene_graphs.json'), 'w') as f:
            json.dump(list(sg_dict.values()), f)
        
        del attr_data, sg_dict
        gc.collect()
    except FileNotFoundError as e:
        print(f"Required file not found: {e}")


# --------------------------------------------------------------------------------------------------
# VRD dataset functions (preserved from original)
# --------------------------------------------------------------------------------------------------

def get_scene_graphs_VRD(json_file='data/vrd/json/test.json'):
    """
    Load VRD dataset into scene graph format.
    """
    scene_graphs = []
    try:
        with open(json_file, 'r') as f:
            D = json.load(f)
        scene_graphs = [parse_graph_VRD(d) for d in D]
    except FileNotFoundError:
        print(f"VRD file not found: {json_file}")
    
    return scene_graphs


def parse_graph_VRD(d):
    """
    Parse VRD dataset format into scene graph.
    """
    image = Image(d['photo_id'], d['filename'], d[
                  'width'], d['height'], '', '')

    id2obj = {}
    objs = []
    rels = []
    atrs = []

    for i, o in enumerate(d['objects']):
        b = o['bbox']
        obj = Object(i, b['x'], b['y'], b['w'], b['h'], o['names'], [])
        id2obj[i] = obj
        objs.append(obj)

        for j, a in enumerate(o['attributes']):
            atrs.append(Attribute(j, obj, a['attribute'], []))

    for i, r in enumerate(d['relationships']):
        s = id2obj[r['objects'][0]]
        o = id2obj[r['objects'][1]]
        v = r['relationship']
        rels.append(Relationship(i, s, v, o, []))

    return Graph(image, objs, rels, atrs)
